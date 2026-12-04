#!/usr/bin/env python3
"""프로토타입 HTML -> PWA index.html 변환.
사용: python3 tools/build_pwa.py <전투씬_프로토.html> [index.html]
프로토는 그대로 두고, PWA에 필요한 부분(메타/매니페스트, 화면 고정, 세이프에어리어,
전투 영역 42% 상한, 서비스워커 등록)만 덧씌운다. 패턴을 못 찾으면 실패한다."""
import os, re, sys

src = open(sys.argv[1], encoding='utf-8').read().replace('\r\n', '\n')
out = sys.argv[2] if len(sys.argv) > 2 else 'index.html'

HEAD = '''<meta name="theme-color" content="#10132a">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="아스트라">
<link rel="manifest" href="manifest.json">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
'''
APP = ('#app{position:fixed;top:0;bottom:0;left:0;right:0;max-width:480px;margin:0 auto;display:flex;flex-direction:column;'
       'background:var(--ink) linear-gradient(#10132a,#10132a) top/100% env(safe-area-inset-top) no-repeat;'
       'padding-top:env(safe-area-inset-top)}\n'
       'html,body{overscroll-behavior:none;touch-action:manipulation}')
SW = '''<div id="updBar" style="display:none;position:fixed;left:50%;transform:translateX(-50%);top:calc(env(safe-area-inset-top) + 8px);z-index:9999;width:min(92vw,440px);align-items:center;gap:10px;padding:10px 12px;border-radius:12px;background:#efe6d2;color:#2a2418;border:2px solid #e2b54a;box-shadow:0 6px 20px #000a;font:14px/1.3 'Noto Sans KR',sans-serif"><b style="flex:1">업데이트됐어요</b><button id="updBtn" style="flex:none;border:0;border-radius:9px;padding:8px 14px;background:#d23a2a;color:#fff;font:700 14px 'Noto Sans KR',sans-serif;cursor:pointer">새로고침</button></div>
<script>
if('serviceWorker' in navigator&&location.protocol!=='file:'){(function(){
 let reg=null,go=false;const bar=document.getElementById('updBar');
 const show=()=>{bar.style.display='flex'};
 const watch=w=>{if(!w)return;w.addEventListener('statechange',()=>{if(w.state==='installed'&&navigator.serviceWorker.controller)show()})};
 document.getElementById('updBtn').onclick=()=>{go=true;const w=reg&&reg.waiting;if(w)w.postMessage('SKIP_WAITING');else location.reload()};
 navigator.serviceWorker.addEventListener('controllerchange',()=>{if(go)location.reload()});
 const chk=()=>{if(reg)reg.update().catch(()=>{})};
 addEventListener('load',()=>navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(r=>{reg=r;
  if(r.waiting&&navigator.serviceWorker.controller)show();
  watch(r.installing);r.addEventListener('updatefound',()=>watch(r.installing));
  chk();setInterval(chk,5*60*1000);
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')chk()});
  addEventListener('focus',chk)}).catch(()=>{}))})()}
</script>
'''

def sub(pat, rep, s, flags=0):
    s2, n = re.subn(pat, lambda m: rep(m) if callable(rep) else rep, s, count=1, flags=flags)
    if n != 1:
        sys.exit(f'패턴 없음: {pat}')
    return s2

s = src
# 이미지 경량화(스프라이트 여백 자르기·무손실 WebP). 이미 줄인 프로토면 그대로 지나감
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from optimize_assets import optimize
s = optimize(s)
s = sub(r'(<meta name="viewport"[^>]*>\n)', lambda m: m.group(1) + HEAD, s)
s = sub(r'#app\{[^}]*\}', APP, s)
# 하단 여백: #nav에 safe-area의 절반만
s = sub(r'(#nav\{[^}]*?)\}', lambda m: m.group(1) + ';padding-bottom:max(4px,calc(env(safe-area-inset-bottom) * .5))}', s)
# 전투 영역 높이 상한 42%
s = sub(r"(function fit\(\)\{const a=\$\('app'\),w=a\.clientWidth,h=a\.clientHeight,)bh=[^;]*;",
        lambda m: m.group(1) + "bh=Math.max(200,Math.min(Math.round(w*.75),Math.round(h*.42)));", s)
idx = s.rfind('</body>')
if idx < 0:
    sys.exit('</body> 없음')
s = s[:idx] + SW + s[idx:]
open(out, 'w', encoding='utf-8').write(s)
# 서비스워커 캐시 이름을 빌드 내용 해시로 바꿔서, 빌드마다 '업데이트됐어요' 안내가 뜨게 함
import hashlib, os
swp = os.path.join(os.path.dirname(os.path.abspath(out)), 'sw.js')
if os.path.exists(swp):
    h = hashlib.sha1(s.encode('utf-8')).hexdigest()[:8]
    sw = open(swp, encoding='utf-8').read()
    sw, n = re.subn(r"const CACHE = '[^']*';", f"const CACHE = 'astra-{h}';", sw)
    if n != 1:
        sys.exit('sw.js CACHE 줄 없음')
    open(swp, 'w', encoding='utf-8').write(sw)
    print('sw cache', f'astra-{h}')
print('ok', out, len(s))
