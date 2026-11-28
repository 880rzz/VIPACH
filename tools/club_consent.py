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
