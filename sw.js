// 아스트라 PWA 서비스워커: 앱 파일은 네트워크 우선, 오프라인이면 캐시 사용
// 새 버전은 대기하다가 화면의 [새로고침]을 누르면 교체됨 (CACHE 이름은 tools/build_pwa.py가 빌드마다 갱신)
const CACHE = 'astra-f817a820';
const CORE = ['./', './index.html', './manifest.json', './icons/icon-192.png', './icons/icon-512.png', './icons/apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)));
});
self.addEventListener('message', e => {
  if (e.data === 'SKIP_WAITING') self.skipWaiting();
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === location.origin && url.pathname.includes('/assets/')) {
    // 배경음 등 큰 에셋: 캐시 우선 (보스↔사냥 전환 때마다 다시 받지 않음). 빌드마다 CACHE 이름이 바뀌어 새 버전은 다시 받음
    e.respondWith(caches.match(req).then(r => r || fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); } return res;
    })));
  } else if (url.origin === location.origin) {
    // 같은 출처: 네트워크 우선, 실패 시 캐시
    e.respondWith(fetch(req, { cache: 'no-store' }).then(res => {
      const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); return res;
    }).catch(() => caches.match(req).then(r => r || caches.match('./index.html'))));
  } else if (/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) {
    // 구글 폰트: 캐시 우선
    e.respondWith(caches.match(req).then(r => r || fetch(req).then(res => {
      const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); return res;
    })));
  }
});
