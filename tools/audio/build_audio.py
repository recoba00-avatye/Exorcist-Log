#!/usr/bin/env python3
"""효과음·배경음 가공 (D-65). 원본 출처는 assets/audio/CREDITS.md.
사용: python3 tools/audio/build_audio.py <원본 폴더> <출력 폴더(assets/audio)>
효과음: 앞 무음 제거 → 구간 자르기 → 끝 페이드 → 최대 -1 dBFS 정규화 → mp3 모노 32 kHz 56 kbps (sfx/*.mp3)
배경음: -16 LUFS 근처로 맞춤 → mp3 스테레오 44.1 kHz 96 kbps (bgm_*.mp3). 루프 길이는 원본 그대로."""
import json, os, subprocess, sys

src, out = sys.argv[1], sys.argv[2]
# 키: (원본 파일, 시작초, 길이초, 끝 페이드초, 같이 섞을 파일)
SFX = {
 'swing': ('swing.ogg', 0, .32, .08, None), 'hit1': ('hit1.ogg', 0, .4, .1, None), 'hit2': ('hit2.ogg', 0, .4, .1, None),
 'hit3': ('hit3.ogg', 0, .4, .1, None), 'crit': ('crit1.ogg', 0, .6, .15, 'crit2.ogg'), 'fswing': ('fswing.wav', 0, .34, .08, None),
 'hurt': ('hurt1.ogg', 0, .45, .12, None), 'block': ('block.ogg', 0, .5, .15, None), 'tg': ('tg.ogg', 0, .5, .1, None),
 'tgbig': ('tgbig.ogg', 0, 1.0, .15, None), 'boom': ('boom2.ogg', 0, 1.0, .35, 'boom1.ogg'), 'dodge': ('dodge.wav', 0, .25, .06, None),
 'kill': ('kill.ogg', 0, .35, .1, None), 'growl1': ('growl1.wav', 0, .4, .1, None), 'growl2': ('growl2.wav', 0, .4, .1, None),
 'fire': ('fire.ogg', .45, 1.0, .4, None), 'zap': ('zap.ogg', 0, .6, .15, None), 'bell': ('bell.ogg', 0, 1.4, .5, None),
 'shield': ('shield.ogg', 0, .9, .3, None), 'holy': ('holy.ogg', 0, .8, .25, None), 'slash': ('slash.ogg', 0, .45, .1, None),
 'ice': ('ice.ogg', 0, .6, .2, None), 'slime': ('slime.ogg', 0, .6, .2, None), 'silence': ('silence.ogg', 0, .7, .2, None),
 'heal': ('heal.ogg', 0, .6, .15, None), 'coin': ('coin.ogg', 0, .7, .2, None), 'drop': ('drop.ogg', 0, .6, .15, None),
 'lvup': ('lvup.ogg', 0, 1.5, .3, None), 'clear': ('clear.ogg', 0, 1.0, .25, None), 'lose': ('lose.ogg', 0, 1.4, .3, None),
 'win': ('win.wav', 0, 2.6, .6, None), 'bossin': ('bossin.ogg', 0, 5.5, .8, None), 'hurry': ('hurry.ogg', 0, 1.5, .3, None),
 'tap': ('tap.wav', 0, .1, .03, None), 'card': ('card.wav', 0, .3, .08, None),
}
BGM = {'field': 'bgm_field.ogg', 'boss': 'bgm_boss.ogg'}

def run(a):
    return subprocess.run(a, capture_output=True, text=True, check=True)

def peak(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True)
    for l in r.stderr.splitlines():
        if 'max_volume' in l:
            return float(l.split(':')[1].split()[0])
    return 0.0

os.makedirs(os.path.join(out, 'sfx'), exist_ok=True)
meta = {}
for k, (f, ss, dur, fo, mix) in SFX.items():
    tmp = f'/tmp/_a_{k}.wav'
    pre = f'silenceremove=start_periods=1:start_threshold=-50dB,atrim={ss}:{ss + dur},asetpts=N/SR/TB,afade=t=out:st={max(0, dur - fo)}:d={fo}'
    if mix:
        run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(src, f), '-i', os.path.join(src, mix), '-filter_complex',
             f'[0:a]aformat=channel_layouts=mono,aresample=32000,{pre}[a];[1:a]aformat=channel_layouts=mono,aresample=32000,{pre}[b];[a][b]amix=inputs=2:normalize=0[o]',
             '-map', '[o]', tmp])
    else:
        run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(src, f), '-ac', '1', '-ar', '32000', '-af', pre, tmp])
    g = -1.0 - peak(tmp)
    o = os.path.join(out, 'sfx', k + '.mp3')
    run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', f'volume={g:.2f}dB', '-ac', '1', '-ar', '32000', '-c:a', 'libmp3lame', '-b:a', '56k', o])
    meta[k] = os.path.getsize(o)
for k, f in BGM.items():
    o = os.path.join(out, f'bgm_{k}.mp3')
    run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(src, f), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '96k', o])
    meta['bgm_' + k] = os.path.getsize(o)
print(json.dumps(meta, indent=0))
