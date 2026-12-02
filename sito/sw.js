/* Escape Room Sepsi - funzionamento senza rete. La versione cambia a ogni costruzione. */
const VERSIONE = 'ers-0d8c6a6695b4';
const FILE = ["./", "index.html", "config.js", "manifest.webmanifest", "en/", "en/index.html", "en/manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png", "icons/favicon-32.png"];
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
