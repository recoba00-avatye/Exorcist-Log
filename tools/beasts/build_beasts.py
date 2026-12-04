# Gothicvania(CC0) 옆모습 몬스터 → 게임 시트(walk 4행·atk 4행·hurt 1행·idle 1행) 변환
import json, os, sys, colorsys
from PIL import Image, ImageOps, ImageEnhance
import numpy as np
R = '/tmp/dl/raw/'
G = R + 'ansimuz-gothicvania-collection/2D/fantasy/'
CM = R + 'ansimuz-gothicvania-cemetery/2D/seasonal-holiday/PNG/Sprites/'
OUT = '/home/user/work/beasts/'
def strip(fn, n=None, w=None):
    im = Image.open(fn).convert('RGBA'); W, H = im.size
    if w is None: w = W // n
    n = W // w
    return [im.crop((i * w, 0, (i + 1) * w, H)) for i in range(n)]
def seq(prefix, n):
    return [Image.open(f'{prefix}-{i}.png').convert('RGBA') for i in range(1, n + 1)]
def trim(fr):
    bb = None
    for f in fr:
        b = f.getbbox()
        if b: bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    return [f.crop(bb) for f in fr]
def hue(im, dh=0, ds=1.0, dv=1.0):
    a = np.asarray(im).astype(float) / 255; rgb = a[..., :3]
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(float) / 255
    hsv[..., 0] = (hsv[..., 0] + dh) % 1; hsv[..., 1] = np.clip(hsv[..., 1] * ds, 0, 1); hsv[..., 2] = np.clip(hsv[..., 2] * dv, 0, 1)
    rgb = Image.fromarray((hsv * 255).astype('uint8'), 'HSV').convert('RGB'); rgb.putalpha(im.getchannel('A')); return rgb
def pick(fr, n):
    return [fr[int(i * len(fr) / n) % len(fr)] for i in range(n)]
def build(name, walk, atk, idle=None, sc=1.0, fly=0, face='L', tint=None):
    allf = trim(walk + atk + (idle or []))
    nw, na = len(walk), len(atk)
    walk, atk, idle = allf[:nw], allf[nw:nw + na], allf[nw + na:] or None
    def S(f):
        if sc != 1: f = f.resize((max(1, round(f.size[0] * sc)), max(1, round(f.size[1] * sc))), Image.NEAREST)
        if tint: f = hue(f, *tint)
        return f
    walk = [S(f) for f in walk]; atk = [S(f) for f in atk]; idle = [S(f) for f in idle] if idle else None
    mw = max(f.size[0] for f in walk + atk + (idle or [])); mh = max(f.size[1] for f in walk + atk + (idle or []))
    C = 64
    while C < mw + 4 or (C - 64) // 2 + 60 - fly < mh: C += 16
    base = (C - 64) // 2 + 60 - fly
    def cell(f, flip=False):
        if flip: f = ImageOps.mirror(f)
        c = Image.new('RGBA', (C, C)); c.paste(f, ((C - f.size[0]) // 2, base - f.size[1]), f); return c
    L = face == 'L'
    def rowset(fr):  # 행: 위·왼쪽·아래·오른쪽
        return [[cell(f, not L) for f in fr], [cell(f, not L) for f in fr], [cell(f, not L) for f in fr], [cell(f, L) for f in fr]]
    W9 = [walk[0]] + pick(walk, 8)
    A6 = pick(atk, 6)
    D6 = []
    for i in range(6):
        f = cell(walk[0], not L); a = np.asarray(f).astype(float); a[..., 3] *= (1 - i / 6); a[..., :3] *= (1 - i * .08)
        D6.append(Image.fromarray(a.astype('uint8'), 'RGBA'))
    I8 = [cell(f, not L) for f in pick(idle or walk, 8)]
    cols = 9; rows = 4 + 4 + 1 + 1
    sh = Image.new('RGBA', (cols * C, rows * C))
    for r, fr in enumerate(rowset(W9)):
        for i, c in enumerate(fr): sh.paste(c, (i * C, r * C))
    for r, fr in enumerate(rowset(A6)):
        for i, c in enumerate(fr): sh.paste(c, (i * C, (4 + r) * C))
    for i, c in enumerate(D6): sh.paste(c, (i * C, 8 * C))
    for i, c in enumerate(I8): sh.paste(c, (i * C, 9 * C))
    sh.save(OUT + name + '.png'); sh.save(OUT + name + '.webp', 'WEBP', lossless=True)
    return {'m': {'walk': {'y': 0, 'n': 9, 'rows': 4, 'c': 8}, 'atk': {'y': 4 * C, 'n': 6, 'rows': 4}, 'hurt': {'y': 8 * C, 'n': 6, 'rows': 1}, 'idle': {'y': 9 * C, 'n': 8, 'rows': 1}},
            'cs': C, 'sz': f'{cols * C}px {rows * C}px'}
M = {}
hw = strip(G + 'Hell-Hound-Files/PNG/hell-hound-walk.png', w=64)
hj = strip(G + 'Hell-Hound-Files/PNG/hell-hound-jump.png', w=65)
hi = strip(G + 'Hell-Hound-Files/PNG/hell-hound-idle.png', w=64)
M['hound'] = build('hound', hw, hj, hi, sc=1.25)
M['hound_ash'] = build('hound_ash', hw, hj, hi, sc=1.25, tint=(0, .15, 1.25))
gt = seq(CM + 'hell-gato/hell-gato', 4)
M['gato'] = build('gato', gt, gt[1:] + gt[:1], None, sc=.8)
M['gato_red'] = build('gato_red', gt, gt[1:] + gt[:1], None, sc=.7, tint=(.25, 1.1, 1.1))
gi = strip(G + 'Ghost-Files/PNG/ghost-idle.png', w=64); gs = strip(G + 'Ghost-Files/PNG/ghost-shriek.png', w=64)
M['ghost'] = build('ghost', gi, gs, gi, sc=.85, fly=6)
cg = seq(CM + 'ghost/ghost', 4)
M['wraith'] = build('wraith', cg, cg[::-1], cg, sc=.9, fly=4, tint=(.55, .8, 1.15))
bi = strip(R + 'ansimuz-gothicvania-collection/2D/fantasy/Hell-Beast-Files/PNG/without-stroke/hell-beast-idle.png', w=55)
bb = strip(R + 'ansimuz-gothicvania-collection/2D/fantasy/Hell-Beast-Files/PNG/without-stroke/hell-beast-breath.png', w=64)
M['beast'] = build('beast', bi, bb, bi, sc=.85, tint=(.28, .9, 1.05))
fs = strip(G + 'Fire-Skull-Files/PNG/fire-skull.png', w=96)
M['fskull'] = build('fskull', fs, fs[4:] + fs[:4], fs, sc=.5, fly=10, face='R')
ng = strip(G + 'Nightmare-Files/PNG/nightmare-galloping.png', w=144); ni = strip(G + 'Nightmare-Files/PNG/nightmare-idle.png', w=128)
M['night'] = build('night', ng, ng[2:] + ng[:2], ni, sc=.55)
di = strip(G + 'demon-Files/PNG/demon-idle.png', w=160); da = strip(G + 'demon-Files/PNG/demon-attack.png', w=240)
M['demon'] = build('demon', di, da[5:], di, sc=.5)
json.dump(M, open(OUT + 'meta.json', 'w'), indent=1)
for k, v in M.items(): print(k, v['cs'], v['sz'], os.path.getsize(OUT + k + '.webp'))
