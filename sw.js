// Offline support: app files + Python (Pyodide) are cached after the first visit.
const CACHE = "metro-v2";
const APP = ["./", "index.html", "py_bundle.js", "icon.svg", "manifest.webmanifest"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(APP)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  const sameOrigin = u.origin === location.origin, pyodide = u.hostname === "cdn.jsdelivr.net" && u.pathname.includes("/pyodide@");
  if (!sameOrigin && !pyodide) return;
  // Pyodide files never change for a fixed version: cache first. App files: network first, cache as fallback.
  e.respondWith(pyodide
    ? caches.match(e.request).then((hit) => hit || fetch(e.request).then((r) => { const cp = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, cp)); return r; }))
    : fetch(e.request).then((r) => { const cp = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, cp)); return r; }).catch(() => caches.match(e.request)));
});
