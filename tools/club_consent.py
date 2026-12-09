"""Public consent controls; no tracker is advertised before a stream is verified."""
from html import escape as e

COPY = {
 'hu': ('Adatvédelmi beállítások', 'Cookie-k és külső tartalmak',
 'Az elfogadással a YouTube-videó és a Google Naptár automatikusan betöltődik a megfelelő oldalon. A betöltés adatokat küld a Google-nak, amely cookie-kat is használhat. Mindkettő külön kikapcsolható.',
 'Analitika: jelenleg nincs bekapcsolva. A webhelyhasználat megértését szolgáló mérés csak külön engedéllyel indulhat.',
 'Összes engedélyezése', 'Összes elutasítása', 'Egyéni beállítások', 'Beállítások mentése', 'Adatvédelem'),
 'en': ('Privacy settings', 'Cookies and embedded content',
 'Accepting automatically loads the YouTube video and Google Calendar on their respective pages. Loading them sends data to Google, which may also use cookies. You can turn either one off separately.',
 'Analytics is currently off. Any future analytics to understand how visitors use this site will require a separate choice.',
 'Allow all', 'Reject all', 'Individual settings', 'Save preferences', 'Privacy notice'),
 'de': ('Datenschutzeinstellungen', 'Cookies und eingebettete Inhalte',
 'Bei Zustimmung laden das YouTube-Video und Google Kalender auf den jeweiligen Seiten automatisch. Dabei werden Daten an Google übertragen; Google kann auch Cookies verwenden. Beide Dienste lassen sich einzeln deaktivieren.',
 'Die Webanalyse ist derzeit nicht aktiv. Eine künftige Analyse der Websitenutzung erfordert eine gesonderte Einwilligung.',
 'Alle erlauben', 'Alle ablehnen', 'Einzelne Einstellungen', 'Einstellungen speichern', 'Datenschutzhinweise'),
}

def controls(locale, policy):
 settings,title,description,analytics,accept,reject,custom,save,privacy=COPY[locale]
 cal={'hu':'Google Naptár','en':'Google Calendar','de':'Google Kalender'}[locale]
 return (f'<div id="vip-privacy-trigger" hidden><button type="button" class="vip-consent-button" data-consent-open aria-controls="vip-privacy-panel" aria-expanded="false">{e(settings)}</button></div>'
 f'<section id="vip-privacy-panel" aria-labelledby="vip-privacy-title" hidden><h2 id="vip-privacy-title" tabindex="-1">{e(title)}</h2><p>{e(description)}</p><p>{e(analytics)} '
 f'<a href="{e(policy,quote=True)}">{e(privacy)}</a></p>'
 f'<div class="vip-consent-actions"><button type="button" class="vip-consent-button" data-consent-all="allow">{e(accept)}</button><button type="button" class="vip-consent-button" data-consent-all="reject">{e(reject)}</button></div>'
 f'<details><summary>{e(custom)}</summary><div data-consent-form><label><input type="checkbox" name="youtube"> YouTube</label>'
 f'<label><input type="checkbox" name="calendar"> {e(cal)}</label><button class="vip-consent-button" type="button" data-consent-save>{e(save)}</button></div></details></section>')


def place_in_footer(source, locale, policy, on_policy=False):
    """Use one localized legal navigation and keep the consent panel independent."""
    import re

    foot = re.compile(r'<footer\b[^>]*>.*?</footer>', re.S)
    trigger_re = r'<div id="vip-privacy-trigger"[^>]*>.*?</div>'
    panel_re = r'<section id="vip-privacy-panel"[^>]*>.*?</section>'
    source = re.sub(trigger_re + '|' + panel_re, '', source, flags=re.S)
    trigger, panel = controls(locale, policy).split('<section', 1)
    prefix = policy.rsplit('adatvedelem.html', 1)[0]
    labels = {
        'hu': ('Jogi információk', 'Adatvédelem', 'Impresszum', 'AI Trust'),
        'en': ('Legal information', 'Privacy notice', 'Legal notice', 'AI Trust'),
        'de': ('Rechtliche Informationen', 'Datenschutz', 'Impressum', 'AI Trust'),
    }[locale]
    links = ''.join(f'<a href="{e(prefix+path, quote=True)}">{e(label)}</a>'
                    for path, label in zip(('adatvedelem.html', 'impresszum.html', 'ai-trust.html'), labels[1:]))
    nav = f'<nav class="vip-footer-legal" aria-label="{labels[0]}">{links}</nav>'
    legal_link = r'<a\b[^>]*\bhref="(?:[^"#]*/)?(?:adatvedelem|impresszum|ai-trust)\.html"[^>]*>[^<]*</a>'

    def update(match):
        value = re.sub(r'<nav class="vip-footer-legal"[^>]*>.*?</nav>', '', match[0], flags=re.S)
        value = re.sub(r'<div(?: class="footer-trust-links")?>\s*(?:<h2>[^<]+</h2>\s*)?(?:' + legal_link + r'\s*)+</div>', '', value)
        value = re.sub(r'<span>\s*' + legal_link + r'\s*</span>', '', value)
        # Keep distinct legal anchors such as Terms; remove only duplicated documents.
        value = re.sub(legal_link + r'\s*·\s*|\s*·\s*' + legal_link, '', value)
        return value.replace('</footer>', nav + '</footer>', 1)

    source, count = foot.subn(update, source, count=1)
    if count != 1:
        raise ValueError('VIPACH consent page is missing its footer')
    if on_policy:
        source, count = re.subn(r'(<section id="optional-content">.*?)(</section>)', lambda m: m[1]+trigger+m[2], source, count=1, flags=re.S)
        if count != 1:
            raise ValueError('VIPACH privacy page is missing its optional-content section')
    return source.replace('</body>', '<section' + panel + '</body>', 1)
