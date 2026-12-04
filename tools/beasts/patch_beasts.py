import sys, re, json, base64
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def must(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a, c); s = s.replace(a, b)
if "spr:'demon'" in s:
    print('already patched'); sys.exit(0)
# 비인간형 몬스터(Gothicvania, CC0): 일반 몹 9종 그림 교체·이름 정리, 중간 보스 3종
import os
BD = os.environ.get('BEASTS_DIR') or os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(os.path.join(BD, 'meta.json')):  # 저장소: tools/beasts → assets/beasts
    BD = os.path.join(BD, '..', '..', 'assets', 'beasts')
def _webp(k):
    w = os.path.join(BD, f'{k}.webp')
    if os.path.exists(w): return open(w, 'rb').read()
    import io; from PIL import Image
    b = io.BytesIO(); Image.open(os.path.join(BD, f'{k}.png')).save(b, 'WEBP', lossless=True); return b.getvalue()
BM = json.load(open(os.path.join(BD,'meta.json')))
i = s.index('const SPR=') + len('const SPR='); j = s.index('};', i) + 1
SPR = json.loads(s[i:j])
for k in ('m21', 'm31', 'm52'): SPR.pop(k, None)
for k, v in BM.items():
    e = {'u': 'data:image/webp;base64,' + base64.b64encode(_webp(k)).decode(), 'sz': v['sz'], 'm': v['m']}
    if v['cs'] != 64: e['cs'] = v['cs']
    SPR[k] = e
s = s[:i] + json.dumps(SPR, ensure_ascii=False, separators=(',', ':')) + s[j:]
for a, b in (("dog:'dog'", "dog:'hound'"), ("deul:'dog'", "deul:'hound_ash'"), ("san:'rak'", "san:'gato'"), ("bulS:'dog'", "bulS:'gato_red'"),
             ("mu:'shaman'", "mu:'ghost'"), ("chang:'skel'", "chang:'wraith'"), ("beo:'gob'", "beo:'beast'"), ("jeom:'shaman'", "jeom:'fskull'"), ("pa:'rak'", "pa:'night'"),
             ("spr:'m21'", "spr:'gato'"), ("spr:'m31'", "spr:'beast'"), ("spr:'m52'", "spr:'demon'")):
    must(a, b)
for a, b in (('메아리 술사', '메아리 망령'), ('절벽 감시병', '절벽 망령'), ('오염 포자체', '오염 마수'), ('점화술사', '점화 해골'), ('봉인파괴자', '봉인파괴 악몽마'),
             ('포자 군락왕', '오염 마수왕'), ('집행기사 선봉장', '균열 대악마'), ('선봉장의 투구', '대악마의 투구'), ('쇠뇌꾼이', '쇠뇌병이'), ('쇠뇌꾼', '쇠뇌병'), ('우편함', '보상함')):
    s = s.replace(a, b)
must("ba:'대검 베기',sm:'선봉 강타',smG:'집'", "ba:'흑염 할퀴기',sm:'흑염 숨결',smG:'염'")

s, n = re.subn(r"\.sp\[data-k=(san|mu|chang|deul|beo|bulS|jeom|pa)\] \.bd\.spr\{[^}]*\}\n?", "", s); assert n == 8, n

if "spr:'gato',sk:'san',ba:'사슬 채찍',sm:'사슬 휘감기'" in s: s = s.replace("spr:'gato',sk:'san',ba:'사슬 채찍',sm:'사슬 휘감기'", "spr:'gato',sk:'san',ba:'그림자 할퀴기',sm:'도약 덮치기'")
_c = '/* D-66 큰 몬스터가 이름표·체력바를 가리지 않게 윗여백 */#app .sp .bd.spr.s_hound.s_hound,#app .sp .bd.spr.s_hound_ash.s_hound_ash{margin-top:-12px!important}#app .sp .bd.spr.s_beast.s_beast{margin-top:-3px!important}#app .sp .bd.spr.s_fskull.s_fskull{margin-top:2px!important}#app .sp .bd.spr.s_demon.s_demon{margin-top:0!important}'
if 'D-66 큰 몬스터' not in s: s = s.replace('/* ===== D-49 무리·스킬 VFX ===== */', _c + '\n' + '/* ===== D-49 무리·스킬 VFX ===== */', 1)
_a = '장판 테두리·파편·혼불·이동 표시는 직접 찍은 도트.</p>'
if 'Gothicvania' not in s and _a in s:
    s = s.replace(_a, _a + '\n<p style="font-size:12px;margin-top:6px">마수·망령·해골·악몽마·대악마 스프라이트: Gothicvania Collection · Gothicvania Cemetery (ansimuz), CC0. 걷기·공격 프레임 재배치, 좌우 반전·색 변경.</p>')

open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
