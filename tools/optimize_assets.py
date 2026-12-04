#!/usr/bin/env python3
"""HTML 안에 base64로 들어 있는 이미지를 가볍게 만든다 (여러 번 돌려도 결과가 같다).
사용: python3 tools/optimize_assets.py <html> [출력 html]   (출력을 안 주면 제자리 수정)
build_pwa.py도 빌드할 때 이 함수를 불러서, 프로토에 원본 그림이 새로 들어와도 index.html은 항상 가벼운 상태가 된다.

1) 몬스터·보스 스프라이트 시트(SPR, 셀레네 'me' 제외): 모든 칸에서 그림이 있는 영역의 합집합만 남기고
   칸마다 빈 여백을 잘라 낸다. 잘라 낸 칸 크기·위치는 SPR 항목에 cw/ch/ox/oy로 적고,
   화면에서는 padding + background-clip:content-box로 원래 칸 크기·위치에 그대로 그린다 (픽셀 동일).
2) PNG -> 무손실 WebP (픽셀 동일).
3) 손실 WebP(사진풍 배경·아이콘 아틀라스)는 품질 80으로 다시 저장하되 15% 이상 줄 때만 바꾼다
   (이미 줄인 그림을 또 깎지 않도록).
"""
import base64, io, json, re, sys
from PIL import Image
import numpy as np

LOSSY_Q = 80


def b64img(u):
    m = re.match(r'data:image/([a-z]+);base64,(.*)$', u, re.S)
    return m.group(1), base64.b64decode(m.group(2))


def webp_uri(im, lossless=True, q=LOSSY_Q):
    b = io.BytesIO()
    if lossless:
        im.save(b, 'WEBP', lossless=True, quality=100, method=6, exact=False)
    else:
        im.save(b, 'WEBP', quality=q, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()


def is_lossy_webp(raw):
    return raw[12:16] == b'VP8 '


def crop_sheet(d):
    """SPR 항목 하나: 칸 여백 자르기. 바뀌면 True"""
    if 'cw' in d:
        return False
    _, raw = b64img(d['u'])
    im = Image.open(io.BytesIO(raw)).convert('RGBA')
    C = d.get('cs', 64)
    W, H = im.size
    cols, rows = W // C, H // C
    if cols * C != W or rows * C != H:
        return False
    a = np.array(im)
    mask = np.zeros((C, C), bool)
    for r in range(rows):
        for c in range(cols):
            mask |= a[r * C:(r + 1) * C, c * C:(c + 1) * C, 3] > 0
    ys, xs = np.where(mask)
    if not len(xs):
        return False
    ox, oy, cw, ch = int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
    if cw * ch > C * C * .9:
        return False
    out = np.zeros((rows * ch, cols * cw, 4), np.uint8)
    for r in range(rows):
        for c in range(cols):
            out[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = a[r * C + oy:r * C + oy + ch, c * C + ox:c * C + ox + cw]
    d['u'] = webp_uri(Image.fromarray(out, 'RGBA'))
    d.update(cw=cw, ch=ch, ox=ox, oy=oy)
    if 'sz' in d:
        d['sz'] = f'{cols * cw}px {rows * ch}px'
    return True


def recompress(u):
    kind, raw = b64img(u)
    im = Image.open(io.BytesIO(raw))
    im.load()
    if kind == 'webp' and is_lossy_webp(raw):
        n = webp_uri(im.convert('RGB') if im.mode != 'RGBA' else im, lossless=False)
        return n if len(n) < len(u) * .85 else u
    if kind != 'png':
        return u  # 무손실 WebP는 그대로 (빌드마다 다시 압축하면 느림. 새 스프라이트 시트는 crop_sheet에서 다시 저장됨)
    im = im.convert('RGBA') if im.mode not in ('RGB', 'RGBA') else im
    n = webp_uri(im)
    return n if len(n) < len(u) else u


def optimize(s):
    # 1) 스프라이트 시트 여백 자르기
    m = re.search(r'const SPR=(\{[^\n]*\});\n', s)
    if m:
        spr = json.loads(m.group(1))
        ch = False
        for k, d in spr.items():
            if k != 'me':
                ch |= crop_sheet(d)
        if ch:
            s = s[:m.start(1)] + json.dumps(spr, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
    # 2)·3) 나머지 이미지 재압축
    return re.sub(r'data:image/(?:png|webp);base64,[A-Za-z0-9+/=]+', lambda x: recompress(x.group(0)), s)


if __name__ == '__main__':
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else src
    s = open(src, encoding='utf-8').read()
    n0 = len(s.encode())
    s = optimize(s)
    open(out, 'w', encoding='utf-8').write(s)
    print(f'{n0:,} -> {len(s.encode()):,} bytes')
