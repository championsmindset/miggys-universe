// Guarda la app en la tablet para que funcione sin internet.
// Si cambias index.html, sube el nÃºmero de versiÃ³n para que la tablet descargue la nueva.
const CACHE = 'mi-universo-v30';
importScripts('assets.js'); // self.ASSETS: todas las ilustraciones de img/ (se genera al importar imÃ¡genes)
const FILES = ['./', './index.html', './assets.js', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png', './icons/icon-maskable-512.png', './icons/apple-touch-icon.png', ...(self.ASSETS || [])];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
// Con internet: trae la versiÃ³n mÃ¡s nueva y la guarda. Sin internet: usa la guardada.
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(
    // cache:'no-cache' = siempre pregunta al servidor si hay versiÃ³n nueva (evita copias viejas)
    fetch(e.request.url, { cache: 'no-cache', credentials: 'same-origin' }).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
      return res;
    }).catch(() => caches.match(e.request, { ignoreSearch: true })
      // solo la pÃ¡gina misma cae en index.html; un sonido o imagen que falte, falla normal
      .then(hit => hit || (e.request.mode === 'navigate' ? caches.match('./index.html') : Response.error())))
  );
});
