#!/usr/bin/env python3
"""프로토타입 HTML -> PWA index.html 변환.
사용: python3 tools/build_pwa.py <전투씬_프로토.html> [index.html]
프로토는 그대로 두고, PWA에 필요한 부분(메타/매니페스트, 화면 고정, 세이프에어리어,
전투 영역 42% 상한, 서비스워커 등록)만 덧씌운다. 패턴을 못 찾으면 실패한다."""
import re, sys

src = open(sys.argv[1], encoding='utf-8').read().replace('\r\n', '\n')
out = sys.argv[2] if len(sys.argv) > 2 else 'index.html'

HEAD = '''<meta name="theme-color" content="#10132a">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="요괴실록">
<link rel="manifest" href="manifest.json">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
'''
APP = ('#app{position:fixed;top:0;bottom:0;left:0;right:0;max-width:480px;margin:0 auto;display:flex;flex-direction:column;'
       'background:var(--ink) linear-gradient(#10132a,#10132a) top/100% env(safe-area-inset-top) no-repeat;'
       'padding-top:env(safe-area-inset-top)}\n'
       'html,body{overscroll-behavior:none;touch-action:manipulation}')
SW = '''<script>
if('serviceWorker' in navigator&&location.protocol!=='file:'){let hadCtl=!!navigator.serviceWorker.controller,rl=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{if(hadCtl&&!rl){rl=true;location.reload()}});addEventListener('load',()=>navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(r=>{r.update();document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')r.update()})}).catch(()=>{}))}
</script>
'''

def sub(pat, rep, s, flags=0):
    s2, n = re.subn(pat, lambda m: rep(m) if callable(rep) else rep, s, count=1, flags=flags)
    if n != 1:
        sys.exit(f'패턴 없음: {pat}')
    return s2

s = src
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
print('ok', out, len(s))
