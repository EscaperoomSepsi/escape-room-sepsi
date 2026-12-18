#!/usr/bin/env python3
"""Costruisce la versione autonoma (senza Claude) di Escape Room Sepsi come app web installabile."""
import base64, hashlib, json, os, shutil
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + os.sep
SRC_IT = ROOT + 'src/index.html'
SRC_EN = ROOT + 'build/en/index.html'
NM = ROOT + 'tools/node_modules/'
OUT = ROOT + 'sito/'
ACCENT, ALARM, SUN, INK = '#0a5c8a', '#c8321f', '#e3eaef', '#07446a'

FONTS = [
    ('IBM Plex Sans', '400', '@fontsource/ibm-plex-sans/files/ibm-plex-sans-latin-400-normal.woff2'),
    ('IBM Plex Sans', '500', '@fontsource/ibm-plex-sans/files/ibm-plex-sans-latin-500-normal.woff2'),
    ('IBM Plex Sans', '600', '@fontsource/ibm-plex-sans/files/ibm-plex-sans-latin-600-normal.woff2'),
    ('IBM Plex Sans', '700', '@fontsource/ibm-plex-sans/files/ibm-plex-sans-latin-700-normal.woff2'),
    ('IBM Plex Mono', '500', '@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2'),
    ('IBM Plex Mono', '600', '@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-600-normal.woff2'),
]


def font_css():
    out = []
    for fam, w, path in FONTS:
        b = base64.b64encode(open(NM + path, 'rb').read()).decode()
        out.append('@font-face{font-family:"%s";font-style:normal;font-weight:%s;font-display:swap;'
                   'src:url(data:font/woff2;base64,%s) format("woff2")}' % (fam, w, b))
    return '<style>\n/* Caratteri IBM Plex Sans e IBM Plex Mono: licenza SIL OFL 1.1, inclusi nel file */\n' + '\n'.join(out) + '\n</style>'


CONFIG = '''/* Configurazione della versione autonoma di Escape Room Sepsi.
   endpoint: indirizzo del server che riceve i risultati a fine partita.
   Vuoto = i risultati restano sul dispositivo (CSV e riga da copiare). */
window.ERS_CONFIG = {
  endpoint: ''
};
'''


def rep(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90])
    return s.replace(a, b)


BLOB = ("function blobSave(n,t){try{var b=new Blob([t],{type:(/\\.csv$/.test(n)?'text/csv':'text/plain')+';charset=utf-8'}),"
        "u=URL.createObjectURL(b),a=document.createElement('a');a.href=u;a.download=n;a.style.display='none';"
        "document.body.appendChild(a);a.click();setTimeout(function(){a.remove();URL.revokeObjectURL(u)},1500);return true}"
        "catch(e){throw {code:'unavailable'}}}\n")


def transform(src, lang, up):
    s = open(src, encoding='utf8').read()
    # 1) caratteri dentro il file, niente Google Fonts
    a = s.find('<link rel="preconnect" href="https://fonts.googleapis.com">')
    b = s.find('rel="stylesheet">', a) + len('rel="stylesheet">')
    assert 0 < a < b and 'fonts.googleapis.com/css2' in s[a:b]
    s = s[:a] + font_css() + s[b:]
    assert 'fonts.googleapis' not in s and 'fonts.gstatic' not in s
    # 2) intestazione da app installabile
    short = 'Sepsi' if lang == 'it' else 'Sepsis'
    head = ('<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="%s">\n'
            '<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-capable" content="yes">\n'
            '<meta name="apple-mobile-web-app-title" content="%s">\n'
            '<link rel="icon" type="image/png" sizes="32x32" href="%sicons/favicon-32.png">\n'
            '<link rel="apple-touch-icon" href="%sicons/apple-touch-icon.png">\n') % (ACCENT, short, up, up)
    s = rep(s, '<meta name="viewport" content="width=device-width, initial-scale=1">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + head)
    if lang == 'en':
        s = s.replace('<html lang="it">', '<html lang="en">')
    # 3) download del CSV senza Claude
    s = rep(s, "function saveFile(name,text,boxEl){return cap('downloads').then(function(d){if(!d)throw {code:'unavailable'};return d.save({filename:name,data:text})})",
            BLOB + "function saveFile(name,text,boxEl){return cap('downloads').then(function(d){if(!d)return blobSave(name,text);return d.save({filename:name,data:text})})")
    # 3b) configurazione (indirizzo a cui inviare i risultati)
    k = s.find('<script>\n(function(){\n"use strict"')
    if k < 0:
        k = s.find('(function(){\n"use strict"'); k = s.rfind('<script', 0, k)
    assert k > 0
    s = s[:k] + '<script src="%sconfig.js"></script>\n' % up + s[k:]
    # 4) funzionamento senza rete dopo la prima apertura
    sw = ("<script>if('serviceWorker' in navigator&&/^https?:$/.test(location.protocol)){window.addEventListener('load',function(){"
          "var t0=Date.now(),had=!!navigator.serviceWorker.controller;"
          "navigator.serviceWorker.addEventListener('controllerchange',function(){if(had&&!window.ERS_IN_GAME&&!window.ERS_RL&&Date.now()-t0<60000){window.ERS_RL=1;location.reload()}});"
          "navigator.serviceWorker.register('%ssw.js').catch(function(){})})}</script>\n</body>") % up
    i = s.rfind('</body>')
    assert i > 0
    s = s[:i] + sw + s[i + len('</body>'):]
    return s


def icon(size, maskable=False):
    S = size * 4
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if maskable:
        d.rectangle([0, 0, S, S], fill=ACCENT)
        k = 0.62
    else:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=ACCENT)
        k = 0.78
    # porta
    w, h = S * k * 0.56, S * k * 0.86
    x0, y0 = (S - w) / 2, (S - h) / 2 + S * 0.01
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(S * 0.035), fill='white')
    # traccia ECG sulla porta
    ym = y0 + h * 0.40
    pts = [(x0 + w * .10, ym), (x0 + w * .30, ym), (x0 + w * .40, ym - h * .16), (x0 + w * .52, ym + h * .20),
           (x0 + w * .62, ym - h * .07), (x0 + w * .70, ym), (x0 + w * .90, ym)]
    d.line(pts, fill=ALARM, width=max(4, int(S * 0.028)), joint='curve')
    # maniglia
    r = S * 0.034
    cx, cy = x0 + w * 0.80, y0 + h * 0.66
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SUN, outline=INK, width=max(2, int(S * 0.006)))
    return im.resize((size, size), Image.LANCZOS)


def main():
    cfg = open(OUT + 'config.js', encoding='utf8').read() if os.path.exists(OUT + 'config.js') else CONFIG  # la configurazione esistente non si perde
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT + 'icons')
    os.makedirs(OUT + 'en')
    os.makedirs(OUT + 'licenze')
    open(OUT + 'index.html', 'w', encoding='utf8').write(transform(SRC_IT, 'it', ''))
    open(OUT + 'en/index.html', 'w', encoding='utf8').write(transform(SRC_EN, 'en', '../'))
    open(OUT + 'config.js', 'w', encoding='utf8').write(cfg)
    icon(192).save(OUT + 'icons/icon-192.png')
    icon(512).save(OUT + 'icons/icon-512.png')
    icon(512, True).save(OUT + 'icons/icon-maskable-512.png')
    bg = Image.new('RGB', (180, 180), ACCENT)
    ap = icon(180, True)
    bg.paste(ap, (0, 0), ap)
    bg.save(OUT + 'icons/apple-touch-icon.png')
    icon(32).save(OUT + 'icons/favicon-32.png')

    def manifest(lang, up):
        it = lang == 'it'
        return {
            'name': 'Escape Room Sepsi' if it else 'Sepsis Escape Room',
            'short_name': 'Sepsi' if it else 'Sepsis',
            'description': ('Gioco di squadra per imparare a riconoscere la sepsi. Materiale didattico, casi di fantasia.' if it else
                            'Team game for learning to recognise sepsis. Teaching material, fictional cases.'),
            'lang': lang, 'dir': 'ltr', 'start_url': './', 'scope': './', 'id': './',
            'display': 'standalone', 'orientation': 'any',
            'background_color': '#f2f5f7', 'theme_color': ACCENT,
            'categories': ['education', 'medical'],
            'icons': [
                {'src': up + 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
                {'src': up + 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
                {'src': up + 'icons/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
            ]}
    json.dump(manifest('it', ''), open(OUT + 'manifest.webmanifest', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    json.dump(manifest('en', '../'), open(OUT + 'en/manifest.webmanifest', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

    shell = ['./', 'index.html', 'config.js', 'manifest.webmanifest', 'en/', 'en/index.html', 'en/manifest.webmanifest',
             'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png', 'icons/favicon-32.png']
    hh = hashlib.sha256()
    for f in ['index.html', 'config.js', 'en/index.html', 'manifest.webmanifest', 'en/manifest.webmanifest']:
        hh.update(open(OUT + f, 'rb').read())
    ver = hh.hexdigest()[:12]
    sw = """/* Escape Room Sepsi - funzionamento senza rete. La versione cambia a ogni costruzione. */
const VERSIONE = 'ers-%s';
const FILE = %s;
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSIONE).then(c => c.addAll(FILE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('ers-') && k !== VERSIONE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== self.location.origin) return;
  if (new URL(r.url).pathname.endsWith('/config.js')) {
    // la configurazione si legge prima dalla rete, cosi' un nuovo indirizzo del server arriva subito
    e.respondWith(fetch(r).then(res => { if (res && res.ok) caches.open(VERSIONE).then(c => c.put(r, res.clone())); return res; })
      .catch(() => caches.match(r, {ignoreSearch: true})));
    return;
  }
  e.respondWith(caches.open(VERSIONE).then(c => c.match(r, {ignoreSearch: true}).then(hit => hit || fetch(r).then(res => {
    if (res && res.ok) c.put(r, res.clone());
    return res;
  }))));
});
""" % (ver, json.dumps(shell))
    open(OUT + 'sw.js', 'w', encoding='utf8').write(sw)
    for fam, path in [('IBM-Plex-Sans', FONTS[0][2]), ('IBM-Plex-Mono', FONTS[4][2])]:
        shutil.copy(NM + path.split('/files/')[0] + '/LICENSE', OUT + 'licenze/OFL-' + fam + '.txt')
    open(OUT + 'licenze/three.js-MIT.txt', 'w').write(open(ROOT + 'tools/licenze/three.js-MIT.txt').read())
    print('versione', ver)
    for root, _, files in os.walk(OUT):
        for f in sorted(files):
            p = os.path.join(root, f)
            print('%9d  %s' % (os.path.getsize(p), p[len(OUT):]))


main()
