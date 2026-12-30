// Offline shell: cache-first for static assets, network-first for public
// pages. Private/account/checkout/admin and error responses are never cached.
const CACHE = 'wc-v9'; // round17: /fa/ Dari routes + subset fonts, purge old shell
const SHELL = ['/', '/fa/', '/offline.html', '/manifest.webmanifest', '/icon-192.png'];
const PRIVATE = ['/account', '/admin', '/checkout', '/reset-password', '/wishlist', '/compare'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.startsWith('/api/')) return; // never cache orders/auth
  const bare = url.pathname.replace(/^\/fa(?=\/|$)/, '') || '/';
  if (PRIVATE.some(p => bare === p || bare.startsWith(p + '/'))) {
    e.respondWith(fetch(e.request).catch(() => caches.match('/offline.html')));
    return;
  }
  if (/\.(?:js|css|webp|png|woff2?)$/.test(url.pathname)) {
    e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
      if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); }
      return r;
    })));
    return;
  }
  e.respondWith(fetch(e.request).then(r => {
      if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); }
      return r;
    })
    .catch(() => caches.match(e.request).then(hit => hit || caches.match('/offline.html'))));
});

// Push notifications (only fires when VAPID is configured server-side and the
// user granted permission; payload is JSON {title, body, url}).
self.addEventListener('push', e => {
  let d = {}; try { d = e.data ? e.data.json() : {}; } catch {}
  e.waitUntil(self.registration.showNotification(d.title || 'Sample Atelier', {
    body: d.body || '', icon: '/icon-192.png', data: { url: d.url || '/' },
  }));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(clients.openWindow((e.notification.data && e.notification.data.url) || '/'));
});
