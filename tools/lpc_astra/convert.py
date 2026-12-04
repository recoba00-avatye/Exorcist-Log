#!/usr/bin/env python3
"""조선 퇴마 프로토 → 아스트라 프로토 변환 (명칭·아이콘·스프라이트).
사용: python3 convert.py <원본 전투씬_프로토.html> <출력.html> <스프라이트 출력 폴더> <lucide icons 폴더>"""
import sys, re, json, base64, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from astra_map import PAIRS, HANJA

src, dst, sprd, icd = sys.argv[1:5]
s = open(src, encoding='utf-8').read()

def must(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (a[:80], c)
    s = s.replace(a, b)

# 1) 챕터 이름은 5-10 스테이지 이름(귀문 심처)과 겹쳐서 먼저 바꾼다
must("CHN={1:'한양도성',2:'통곡재',3:'잿빛 대숲',4:'침묵의 봉인사',5:'귀문 심처'}",
     "CHN={1:'아스트라 주둔지',2:'통곡의 절벽',3:'잿빛 수림',4:'침묵의 봉인성소',5:'균열의 심장부'}")
for a, b in sorted(PAIRS, key=lambda p: -len(p[0])):
    s = s.replace(a, b)

must("${BOSS.nm}의 ${BOSS.smG} 예고를 피하세요", "${BOSS.nm}의 ${BOSS.sm} 예고를 피하세요")
must('<span id="mWarn">破 예고</span>', '<span id="mWarn">강타 예고</span>')
# 2) 한자 아이콘. UI 아이콘은 사용자 영역 문자(PUA) → 화면에서 Lucide SVG로 바꿔 그림. 데이터 표식(적·스킬북·부위)은 한글 한 글자.
UI = {'金': 'coins', '寶': 'gem', '石': 'hammer', '印': 'diamond', '片': 'scroll-text', '牌': 'medal', '丸': 'flask-round', '經': 'star',
      '鐵': 'recycle', '箱': 'package', '函': 'mail', '囊': 'backpack', '圖': 'map', '錄': 'notebook-pen', '令': 'list-checks', '鑑': 'book-open',
      '設': 'settings', '著': 'info', '試': 'flask-conical', '製': 'anvil', '市': 'store', '具': 'shield', '褓': 'shield', '得': 'circle-check',
      '敗': 'circle-x', '升': 'arrow-big-up', '分': 'recycle', '滿': 'triangle-alert', '鎖': 'lock', '退': 'user', '進': 'chevrons-right',
      '人': 'user-round', '門': 'castle', '書': 'book', '袍': 'shield', '符': 'sparkles'}
# 데이터 쪽에 같이 쓰인 글자(적 g·보스 smG·부위 ICON·스킬북 g·CSS content)는 먼저 데이터 글자로 바꾼다
for ch in '石令鐵袍符':
    s = re.sub(r"((?:g|smG|bu|do):')" + ch + "'", lambda m: m.group(1) + HANJA[ch] + "'", s)
must('.vx.talis::before{content:"符"}', '.vx.talis::before{content:"잔"}')
PUA = {}
for i, (ch, name) in enumerate(UI.items()):
    PUA[ch] = chr(0xE000 + i)
    s = s.replace(ch, PUA[ch])
for a, b in HANJA.items():
    s = s.replace(a, b)
left = sorted(set(re.findall(r'[一-鿿]', s)))
assert not left, left

def svg_inner(name):
    t = open(f'{icd}/{name}.svg', encoding='utf-8').read()
    return re.sub(r'\s+', ' ', t[t.index('>', t.index('<svg')) + 1:t.rindex('</svg>')]).strip()
ICO = {PUA[ch]: svg_inner(n) for ch, n in UI.items()}
ICON_JS = ('<script>/* UI 아이콘: Lucide (ISC). PUA 글자 하나뿐인 글자 노드를 SVG로 바꾼다 */\n(function(){const I=' + json.dumps(ICO, ensure_ascii=False) +
 ';const NS="http://www.w3.org/2000/svg";function mk(k){const v=document.createElementNS(NS,"svg");v.setAttribute("viewBox","0 0 24 24");v.setAttribute("class","lic");v.setAttribute("aria-hidden","true");v.innerHTML=I[k];return v}'
 'function fixT(t){const d=t.data;if(d.length===1&&I[d])t.parentNode.replaceChild(mk(d),t)}'
 'function scan(n){if(n.nodeType===3){fixT(n);return}if(n.nodeType!==1||n.namespaceURI===NS)return;const w=document.createTreeWalker(n,4),a=[];while(w.nextNode()){const t=w.currentNode;if(t.data.length===1&&I[t.data])a.push(t)}a.forEach(fixT)}'
 'scan(document.body);new MutationObserver(ms=>{for(const m of ms){if(m.type==="characterData"){fixT(m.target);continue}for(const n of m.addedNodes)scan(n)}}).observe(document.body,{childList:true,subtree:true,characterData:true})})();</script>\n'
 '<style>.lic{width:1em;height:1em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;vertical-align:-.14em;flex:none}:where(i,b,em,span):has(>svg.lic){flex:none}/* 장비·스킬북 아이콘은 등급 테두리가 그림에 포함 → 칸 테두리·바탕을 빼고 아이콘이 칸을 채움 */.gi:has(.gic,.bic),.sq:has(.gic,.bic){border-color:transparent!important;background:none!important}.gi:has(.gic,.bic):not(.on){box-shadow:none}.gi:has(.gic,.bic) .gb,.sq:has(.gic,.bic) .gb{width:100%!important;height:100%!important;margin:0!important}.gic,.bic{border-radius:6px}.sk .bic{inset:6%}</style>\n')
i = s.rindex('</body>')
s = s[:i] + ICON_JS + s[i:]

# 3) 스프라이트: 셀레네(me) 교체, 챕터 보스 b1~b5·중간 보스 m11~m52 추가
M = json.load(open(f'{sprd}/meta.json'))
i = s.index('const SPR=') + len('const SPR='); j = s.index(';\n', i)
SPR = json.loads(s[i:j])
for n, v in M.items():
    e = {'u': 'data:image/webp;base64,' + base64.b64encode(open(f'{sprd}/{n}.webp', 'rb').read()).decode(), 'sz': v['sz'], 'm': v['m']}
    if v['cs'] != 64:
        e['cs'] = v['cs']
    SPR[n] = e
del SPR['boss']
s = s[:i] + json.dumps(SPR, ensure_ascii=False, separators=(',', ':')) + s[j:]
must("const m=M[sec],row=(sec==='hurt'||m.rows===1)?0:(o.dir??2);return `-${f*64}px -${m.y+row*64}px`}",
     "const m=M[sec],C=SPR[key].cs||64,row=(sec==='hurt'||m.rows===1)?0:(o.dir??2);return `-${f*C}px -${m.y+row*C}px`}")
must("${SPR[k].sm?';image-rendering:auto!important':''}}`",
     "${SPR[k].sm?';image-rendering:auto!important':''}${SPR[k].cs?(c=>`;width:${c}px!important;height:${c}px!important;margin:${-10-(c-64)/2}px ${-(c-64)/2}px ${-8-(c-64)/2}px!important`)(SPR[k].cs):''}}`")
must("BOSSES[c*SPC]={...B0[c*10],sk:'b'+c*10,wall:1};", "BOSSES[c*SPC]={...B0[c*10],sk:'b'+c*10,spr:'b'+c,wall:1};")
s = s.replace("(BOSS.spr||'boss')", "(BOSS.spr||'b1')")
mi = s.index('const MB={'); mj = s.index('};', mi)
order = iter(['m11', 'm12', 'm21', 'm22', 'm31', 'm32', 'm41', 'm42', 'm51', 'm52'])
s = s[:mi] + re.sub(r"spr:'[a-z]+'", lambda m: "spr:'" + next(order) + "'", s[mi:mj]) + s[mj:]
s, n = re.subn(r"\.sp\[data-k=b[2-5]0\] \.bd\.spr\{[^}]*\}\n", "", s); assert n == 4, n
must("#app .sp.me .bd.spr.s_me{margin-top:2px!important}",
     "#app .sp.boss .bd.spr{filter:none}#app .sp.boss.rage .bd.spr{filter:drop-shadow(0 0 4px #d23a2a)}")

authors = open(f'{sprd}/authors.txt', encoding='utf-8').read().strip()
ci = s.index('<div class="rib">크레딧</div>'); cj = s.index('<p style="font-size:12px;margin-top:10px">타격', ci)
s = s[:ci] + ('<div class="rib">크레딧</div><p style="font-size:12px;margin-top:12px">셀레네·보스·몬스터 스프라이트는 Liberated Pixel Cup(LPC) 에셋을 Universal LPC Spritesheet Character Generator로 합성·색 변경해 썼어요. 라이선스: OGA-BY 3.0 · CC-BY 3.0 · CC0(레이어별, 공유 조건 없는 쪽 선택).</p>'
    f'<p class="note" style="line-height:1.6">{authors}</p><p class="note">레이어별 출처·라이선스: 프로토타입/assets/lpc/CREDITS.md · 프로토타입/assets/lpc_astra/CREDITS.md</p>'
    '<p style="font-size:12px;margin-top:10px">UI 아이콘: Lucide (lucide.dev), ISC 라이선스.</p>') + s[cj:]

# 장비·스킬북 아이콘: 사용자 제공 아스트라 시트(테두리 포함)
import io
from PIL import Image as _I
def _webp(fn):
    b = io.BytesIO(); _I.open(fn).save(b, 'WEBP', quality=88, method=6); return base64.b64encode(b.getvalue()).decode()
for cls, fn in (('.gic{', '/home/user/work/icons/gear_atlas.png'), ('.bic{', '/home/user/work/icons/book_atlas.png')):
    i = s.index(cls); a = s.index('url(data:image/', i); b = s.index(')', a)
    s = s[:a] + 'url(data:image/webp;base64,' + _webp(fn) + s[b:]

# 버그: 저장된 clrW(마지막 클리어 웨이브 번호)가 재접속 뒤 다시 같은 웨이브 번호에 걸리면 클리어 처리가 막혀 멈춤 → 스테이지 시작 때 초기화
must("function startStage(n){S.stage=n;", "function startStage(n){S.stage=n;S.clrW=null;")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst, len(s))
