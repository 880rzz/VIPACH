// VIPACH — dependency-free accessible navigation and privacy-first forms
(() => {
  'use strict';

  const q = (s, root = document) => root.querySelector(s);
  const qa = (s, root = document) => Array.from(root.querySelectorAll(s));

  document.addEventListener('DOMContentLoaded', () => {
    // Generated legacy pages historically used H4 labels in the footer and some
    // compact EN/DE landing pages jump directly from H1 to card H3s. Normalize
    // the rendered outline without changing visual hierarchy. CI protects this.
    qa('.site-footer h4').forEach((heading) => {
      const label = document.createElement('p');
      label.className = 'footer-heading';
      label.textContent = heading.textContent;
      label.style.fontWeight = '700';
      label.style.margin = heading.style.margin || '0 0 .75rem';
      label.style.fontSize = 'inherit';
      heading.replaceWith(label);
    });

    const main = q('main');
    if (main && !q('h2', main) && q('.grid .card-body > h3', main)) {
      const grid = q('.grid', main);
      const section = grid?.closest('section');
      if (section) {
        const outlineHeading = document.createElement('h2');
        const lang = document.documentElement.lang || 'en';
        outlineHeading.textContent = lang.startsWith('de') ? 'Schwerpunkte' : lang.startsWith('hu') ? 'Kiemelt témák' : 'Highlights';
        outlineHeading.style.position = 'absolute';
        outlineHeading.style.width = '1px';
        outlineHeading.style.height = '1px';
        outlineHeading.style.padding = '0';
        outlineHeading.style.margin = '-1px';
        outlineHeading.style.overflow = 'hidden';
        outlineHeading.style.clip = 'rect(0,0,0,0)';
        outlineHeading.style.whiteSpace = 'nowrap';
        outlineHeading.style.border = '0';
        section.prepend(outlineHeading);
      }
    }

    const toggle = q('.menu-toggle');
    const nav = q('.nav-links');

    const setMenu = (open) => {
      if (!toggle || !nav) return;
      nav.classList.toggle('open', open);
      if (!open) qa('.vip-nav-group[open]', nav).forEach((group) => { group.open = false; });
      toggle.setAttribute('aria-expanded', String(open));
      document.documentElement.classList.toggle('menu-open', open);
    };

    if (toggle && nav) {
      toggle.setAttribute('aria-expanded', 'false');
      const mobileMenu = window.matchMedia('(max-width: 1240px)');
      toggle.addEventListener('click', () => {
        const opening = !nav.classList.contains('open');
        setMenu(opening);
        if (opening) q('summary, a[href]', nav)?.focus({ preventScroll: true });
      });
      nav.addEventListener('click', (event) => {
        if (event.target.closest('a') && mobileMenu.matches) setMenu(false);
      });
      mobileMenu.addEventListener('change', (event) => {
        if (!event.matches && nav.classList.contains('open')) setMenu(false);
      });
    }

    qa('.has-sub > .top-link').forEach((control) => {
      control.addEventListener('click', (event) => {
        if (window.innerWidth > 1240) return;
        const item = control.closest('.has-sub');
        if (!item) return;
        event.preventDefault();
        const open = !item.classList.contains('open');
        item.classList.toggle('open', open);
        if (control.tagName === 'BUTTON') control.setAttribute('aria-expanded', String(open));
      });
    });

    document.addEventListener('click', (event) => {
      if (!nav || nav.contains(event.target)) return;
      qa('.vip-nav-group[open]', nav).forEach((group) => { group.open = false; });
    });

    document.addEventListener('keydown', (event) => {
      if (event.key !== 'Escape') return;
      const expanded = nav && q('.vip-nav-group[open]', nav);
      if (expanded) {
        expanded.open = false;
        q('summary', expanded)?.focus();
        event.preventDefault();
        return;
      }
      const mainWasOpen = nav?.classList.contains('open');
      setMenu(false);
      qa('.has-sub.open').forEach((item) => item.classList.remove('open'));
      if (mainWasOpen) toggle?.focus();
    });

    // Static hosting: never fake a successful server submission.
    // Build a mailto draft locally instead; no form data is sent to a third party.
    qa('form[data-static-form]').forEach((form) => {
      form.addEventListener('submit', (event) => {
        event.preventDefault();
        if (!form.reportValidity()) return;
        const data = new FormData(form);
        const subject = `VIPACH kapcsolatfelvétel — ${data.get('name') || 'weboldal'}`;
        const body = Array.from(data.entries())
          .filter(([, value]) => String(value).trim())
          .map(([key, value]) => `${key}: ${value}`)
          .join('\n');
        window.location.href = `mailto:office@vipach.at?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      });
    });
  });
})();
