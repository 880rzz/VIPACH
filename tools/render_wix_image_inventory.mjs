import { chromium } from 'playwright-core';
import fs from 'node:fs/promises';
import path from 'node:path';

const BASE = 'https://www.vipach.at/';
const HOSTS = new Set(['www.vipach.at', 'vipach.at']);
const OUT = path.resolve('images/wix-mirror/rendered-inventory.json');
const MAX_PAGES = 400;
const CONCURRENCY = 6;

function internalPage(raw, base = BASE) {
  try {
    const u = new URL(raw, base);
    if (!['http:', 'https:'].includes(u.protocol) || !HOSTS.has(u.hostname)) return null;
    if (u.pathname === '/post' || u.pathname.startsWith('/post/')) return null;
    if (/\.xml$/i.test(u.pathname)) return null;
    if (/\.(?:jpe?g|png|webp|gif|svg|avif|pdf|zip|mp4|mov|mp3|woff2?|ttf|ico)$/i.test(u.pathname)) return null;
    u.hash = '';
    u.hostname = 'www.vipach.at';
    return u.href;
  } catch { return null; }
}

function wixMedia(raw) {
  if (!raw) return null;
  try {
    const s = raw.replaceAll('\\/', '/').replaceAll('&amp;', '&');
    const u = new URL(s, BASE);
    if (u.hostname !== 'static.wixstatic.com' || !u.pathname.startsWith('/media/')) return null;
    return `https://static.wixstatic.com${u.pathname.split('/v1/')[0]}`;
  } catch { return null; }
}

async function sitemapSeeds(url, seen = new Set()) {
  if (seen.has(url) || seen.size > 30) return [];
  seen.add(url);
  try {
    const r = await fetch(url, { headers: { 'user-agent': 'VIPACH-cutover-image-mirror/3.1' } });
    if (!r.ok) return [];
    const xml = await r.text();
    const locs = [...xml.matchAll(/<loc>(.*?)<\/loc>/gsi)].map(m => m[1].trim().replaceAll('&amp;', '&'));
    const pages = locs.filter(x => !/sitemap.*\.xml(?:\?|$)/i.test(x)).map(x => internalPage(x)).filter(Boolean);
    for (const n of locs.filter(x => /sitemap.*\.xml(?:\?|$)/i.test(x))) pages.push(...await sitemapSeeds(n, seen));
    return pages;
  } catch { return []; }
}

async function systemChrome() {
  const candidates = [process.env.CHROME_PATH, '/usr/bin/google-chrome-stable', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].filter(Boolean);
  for (const c of candidates) {
    try { await fs.access(c); return c; } catch {}
  }
  throw new Error(`No system Chrome/Chromium found; checked ${candidates.join(', ')}`);
}

const browser = await chromium.launch({ headless: true, executablePath: await systemChrome(), args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const context = await browser.newContext({
  viewport: { width: 1440, height: 1100 },
  deviceScaleFactor: 1,
  locale: 'hu-HU',
  userAgent: 'Mozilla/5.0 VIPACH-cutover-image-mirror/3.1',
});

async function crawlOne(url) {
  let lastError = null;
  for (let attempt = 1; attempt <= 2; attempt++) {
    const page = await context.newPage();
    const responseImages = new Set();
    page.on('response', res => {
      const m = wixMedia(res.url());
      if (m) responseImages.add(m);
    });
    try {
      const res = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: attempt === 1 ? 35000 : 60000 });
      if (!res || res.status() >= 400) throw new Error(`HTTP ${res?.status() ?? 'no-response'}`);
      await page.waitForTimeout(350);
      await page.evaluate(async () => {
        const h = Math.max(document.body.scrollHeight, document.documentElement.scrollHeight);
        const step = Math.max(800, Math.floor(innerHeight * 0.9));
        for (let y = 0; y < h; y += step) {
          scrollTo(0, y);
          await new Promise(r => setTimeout(r, 70));
        }
        scrollTo(0, 0);
      });
      await page.waitForTimeout(300);
      const payload = await page.evaluate(() => {
        const images = new Set();
        for (const img of document.querySelectorAll('img')) {
          for (const v of [img.currentSrc, img.src]) if (v) images.add(v);
          for (const part of (img.getAttribute('srcset') || '').split(',')) {
            const v = part.trim().split(/\s+/)[0]; if (v) images.add(v);
          }
        }
        for (const source of document.querySelectorAll('source[srcset]')) {
          for (const part of source.srcset.split(',')) {
            const v = part.trim().split(/\s+/)[0]; if (v) images.add(v);
          }
        }
        for (const el of document.querySelectorAll('body *')) {
          const bg = getComputedStyle(el).backgroundImage;
          if (!bg || bg === 'none') continue;
          for (const m of bg.matchAll(/url\(["']?(.*?)["']?\)/g)) if (m[1]) images.add(m[1]);
        }
        return { images: [...images], links: [...document.querySelectorAll('a[href]')].map(a => a.href) };
      });
      const media = new Set(responseImages);
      for (const raw of payload.images) { const m = wixMedia(raw); if (m) media.add(m); }
      await page.close();
      return { url, media: [...media], links: payload.links, warning: null };
    } catch (e) {
      lastError = e;
      await page.close();
      if (attempt < 2) await new Promise(r => setTimeout(r, 1200));
    }
  }
  return { url, media: [], links: [], warning: `PAGE ${url}: ${lastError?.message || 'unknown crawl failure'} after retry` };
}

const initial = [BASE, ...(await sitemapSeeds(new URL('/sitemap.xml', BASE).href))];
const queue = [...new Set(initial.map(x => internalPage(x)).filter(Boolean))];
const queued = new Set(queue);
const seen = new Set();
const byImage = new Map();
const warnings = [];

while (queue.length && seen.size < MAX_PAGES) {
  const batch = [];
  while (queue.length && batch.length < CONCURRENCY && seen.size + batch.length < MAX_PAGES) {
    const u = queue.shift(); queued.delete(u);
    if (u && !seen.has(u)) batch.push(u);
  }
  const results = await Promise.all(batch.map(crawlOne));
  for (const result of results) {
    seen.add(result.url);
    if (result.warning) { warnings.push(result.warning); console.error(result.warning); }
    for (const m of result.media) {
      if (!byImage.has(m)) byImage.set(m, new Set());
      byImage.get(m).add(result.url);
    }
    for (const raw of result.links) {
      const n = internalPage(raw, result.url);
      if (n && !seen.has(n) && !queued.has(n)) { queue.push(n); queued.add(n); }
    }
    console.log(`${seen.size}/${Math.min(MAX_PAGES, seen.size + queue.length)} ${result.url} -> ${result.media.length} Wix images`);
  }
}

if (queue.length) warnings.push(`CRAWL_LIMIT reached at ${MAX_PAGES}; ${queue.length} URLs remained`);
await browser.close();
await fs.mkdir(path.dirname(OUT), { recursive: true });
const inventory = {
  sourceSite: BASE,
  generatedAt: new Date().toISOString(),
  blogRoutesExcluded: true,
  crawledPages: [...seen],
  imageCount: byImage.size,
  images: [...byImage].sort(([a],[b]) => a.localeCompare(b)).map(([sourceUrl, pages]) => ({ sourceUrl, sourcePages: [...pages].sort() })),
  warnings,
};
await fs.writeFile(OUT, JSON.stringify(inventory, null, 2) + '\n');
console.log(`Rendered inventory: ${seen.size} pages, ${byImage.size} unique Wix images, ${warnings.length} warnings`);
if (!byImage.size || warnings.length) process.exitCode = 1;
