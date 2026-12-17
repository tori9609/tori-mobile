// 画面の部品は手元の控えからすぐ開き、新しい版は裏で取ってくる(次に開いたときに切り替わる)。
// 取引の数字(Supabaseとの通信)はここを通さない。
const CACHE = "tori-v11.7";
const SHELL = ["./", "index.html", "config.js", "manifest.json", "icon-180.png?v=2"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL))); self.skipWaiting(); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))));
  self.clients.claim();
});
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  const key = u.pathname.endsWith("/") ? "./" : e.request;
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(key, { ignoreSearch: false });
    const net = fetch(e.request, { cache: "no-cache" }).then(r => { if (r.ok) c.put(key, r.clone()); return r; });
    if (hit) { e.waitUntil(net.catch(() => {})); return hit; }
    return net.catch(() => c.match("index.html"));
  }));
});
