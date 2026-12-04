#!/usr/bin/env python3
"""LPC 생성기(Universal LPC Spritesheet Character Generator) 레이어로 셀레네·보스 시트를 합성한다.
사용: python3 build_astra_sprites.py <LPC 저장소 경로> <출력 폴더>
- 공유 조건(SA)·GPL만 있는 레이어는 쓰지 않는다(D-48 원칙). 쓰인 레이어의 저작자·라이선스는 credits.json으로 남긴다.
- 출력 시트: 구간마다 [walk 4행, atk 4행, (cast 4행), hurt 1행, idle 1행(정면)]. 칸 크기 cs(64 또는 큰 무기용 확대 칸).
"""
import json, os, sys, glob
from PIL import Image

R = sys.argv[1].rstrip('/') + '/'
OUT = sys.argv[2]
SP = R + 'spritesheets/'
os.makedirs(OUT, exist_ok=True)
OKL = {'CC0', 'OGA-BY 3.0', 'CC-BY 3.0', 'CC-BY 4.0'}

def pal(kind, name):
    d = json.load(open(R + f'palette_definitions/{kind}/{kind}_ulpc.json'))
    return [c.lower() for c in d[name]]
BASE = {'body': 'light', 'cloth': 'white', 'hair': 'orange', 'metal': 'steel', 'eye': None}

def recolor(im, kind, name, base=None):
    if not kind or not name:
        return im
    src = pal(kind, base or BASE[kind]); dst = pal(kind, name)
    m = {tuple(int(a[i:i+2], 16) for i in (1, 3, 5)): tuple(int(b[i:i+2], 16) for i in (1, 3, 5)) for a, b in zip(src, dst)}
    px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a and (r, g, b) in m:
                px[x, y] = m[(r, g, b)] + (a,)
    return im

def load(d, anim, variant=None):
    for p in ([f'{SP}{d}{anim}/{variant}.png'] if variant else []) + [f'{SP}{d}{anim}.png']:
        if os.path.exists(p):
            return Image.open(p).convert('RGBA')
    dd = f'{SP}{d}{anim}'
    if os.path.isdir(dd):
        fs = sorted(f for f in os.listdir(dd) if f.endswith('.png'))
        if fs:
            return Image.open(os.path.join(dd, fs[0])).convert('RGBA')
    return None

CRED = {}
def credit(defn, used):
    if not defn:
        return
    d = json.load(open(R + 'sheet_definitions/' + defn))
    cs = [c for c in d['credits'] if any(u.startswith(c['file'].rstrip('/')) for u in used)] or d['credits']
    for c in cs:
        L = [l for l in c['licenses'] if l in OKL]
        assert L, f'SA/GPL 전용 레이어: {defn}'
        pick = 'CC0' if 'CC0' in L else ('OGA-BY 3.0' if 'OGA-BY 3.0' in L else L[0])
        CRED[c['file']] = {'name': d.get('name'), 'authors': c['authors'], 'licenses': c['licenses'], 'pick': pick, 'urls': c.get('urls', [])}

# L(z, 폴더, 정의json, 재질, 색, base, 구간별 다른 폴더/애니메이션 {'atk':('폴더','anim')}, 변형)
def L(z, d, defn=None, kind=None, color=None, base=None, over=None, variant=None):
    return dict(z=z, d=d, defn=defn, kind=kind, color=color, base=base, over=over or {}, variant=variant)

ANIM = {'walk': 'walk', 'hurt': 'hurt', 'idle': 'idle'}

def frame_grid(im, cs):
    """원본 시트(칸 크기 sz)를 cs 칸으로 옮긴다. 64 칸이면 가운데 정렬."""
    return im

def build(name, layers, atk, cast=None, idle=True, cs=64):
    secs = [('walk', 'walk', 4), ('atk', atk, 4)] + ([('cast', cast, 4)] if cast else []) + [('hurt', 'hurt', 1)] + ([('idle', 'idle', 1)] if idle else [])
    for l in layers:
        credit(l['defn'], [l['d']] + [v[0] for v in l['over'].values() if v[0]])
    rows = []; meta = {}; y = 0
    for key, an, nrows in secs:
        canvas = None; ncols = 0
        for l in sorted(layers, key=lambda l: l['z']):
            d, a = l['over'].get(key, (l['d'], an))
            if d is None:
                continue
            im = load(d, a, l['variant'])
            if im is None:
                continue
            im = recolor(im, l['kind'], l['color'], l['base'])
            # 원본 칸 크기: 4행(또는 hurt 1행)으로 나눈다
            srows = 1 if key == 'hurt' else 4
            sz = im.size[1] // srows
            cols = im.size[0] // sz
            if key == 'idle':
                # 정면(아래) 행만, 2칸 → 8칸으로 늘려 느린 숨쉬기
                src = im.crop((0, 2 * sz, im.size[0], 3 * sz)); srows = 1
                seq = [0, 0, 0, 0, 1, 1, 1, 1] if cols >= 2 else [0] * 8
                tmp = Image.new('RGBA', (sz * 8, sz))
                for i, c in enumerate(seq):
                    tmp.paste(src.crop((c * sz, 0, c * sz + sz, sz)), (i * sz, 0))
                im = tmp; cols = 8
            if canvas is None:
                canvas = Image.new('RGBA', (cs * 13, cs * (1 if key in ('hurt', 'idle') else 4)))
            ncols = max(ncols, cols)
            off = (cs - sz) // 2
            for r in range(1 if key in ('hurt', 'idle') else 4):
                for c in range(cols):
                    fr = im.crop((c * sz, r * sz, c * sz + sz, r * sz + sz))
                    if sz > cs:
                        k = (sz - cs) // 2
                        fr = fr.crop((k, k, k + cs, k + cs)); o = 0
                    else:
                        o = off
                    lay = Image.new('RGBA', (cs, cs)); lay.paste(fr, (o, o))
                    base = canvas.crop((c * cs, r * cs, c * cs + cs, r * cs + cs))
                    base.alpha_composite(lay)
                    canvas.paste(base, (c * cs, r * cs))
        if canvas is None:
            continue
        canvas = canvas.crop((0, 0, ncols * cs, canvas.size[1]))
        meta[key] = {'y': y, 'n': ncols, 'rows': canvas.size[1] // cs}
        if key == 'walk':
            meta[key]['c'] = 8
        rows.append(canvas); y += canvas.size[1]
    W = max(r.size[0] for r in rows); out = Image.new('RGBA', (W, y)); yy = 0
    for r in rows:
        out.paste(r, (0, yy)); yy += r.size[1]
    out.save(f'{OUT}/{name}.png', optimize=True)
    out.save(f'{OUT}/{name}.webp', lossless=True, quality=100, method=6)
    return {'m': meta, 'cs': cs, 'sz': f'{W}px {y}px'}

if __name__ == '__main__':
    from sprite_specs import SPECS
    M = {}
    for nm, spec in SPECS.items():
        M[nm] = build(nm, **spec)
        print(nm, M[nm]['sz'], M[nm]['cs'])
    json.dump(M, open(f'{OUT}/meta.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(CRED, open(f'{OUT}/credits.json', 'w'), ensure_ascii=False, indent=1)
