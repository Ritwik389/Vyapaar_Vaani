// VyapaarVaani service worker: lets the app open with no connection when the server is far away.
// The page is network-first (a new deploy shows at once); built assets are cache-first (their names are
// hashed). The API, the customer pages and statements are never cached: they must always be live.
const CACHE = 'vv-shell-v1'
const SHELL = ['/', '/static/manifest.webmanifest', '/static/icon.svg']

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE)
    await cache.addAll(SHELL)
    // Also cache the scripts and styles the current page uses, so the first offline open works.
    const html = await (await cache.match('/')).text()
    const assets = [...html.matchAll(/\/static\/assets\/[^"']+/g)].map(m => m[0])
    await cache.addAll([...new Set(assets)])
    await self.skipWaiting()
  })())
})

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key !== CACHE) await caches.delete(key)
    await self.clients.claim()
  })())
})

self.addEventListener('fetch', event => {
  const req = event.request
  const url = new URL(req.url)
  if (req.method !== 'GET' || url.origin !== self.location.origin) return
  if (/^\/(api|c|statement)\//.test(url.pathname) || url.pathname === '/sw.js') return
  if (url.pathname.startsWith('/static/assets/')) {
    event.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)) }
      return res
    })))
    return
  }
  if (req.mode === 'navigate' || SHELL.includes(url.pathname)) {
    const key = req.mode === 'navigate' ? '/' : url.pathname
    event.respondWith(fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(key, copy)) }
      return res
    }).catch(() => caches.match(key)))
  }
})
