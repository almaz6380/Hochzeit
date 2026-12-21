import json, os, sys, subprocess, runpy
from concurrent.futures import ThreadPoolExecutor

S = '/tmp/claude-0/s/367810150951/scratchpad'
TW = f'{S}/trailer'
os.makedirs(f'{TW}/seg', exist_ok=True); os.makedirs(f'{TW}/sub', exist_ok=True)
mode = sys.argv[1] if len(sys.argv) > 1 else 'plan'

argv = sys.argv; sys.argv = ['x', 'none']
R = runpy.run_path(f'{S}/scripts/render3.py'); sys.argv = argv
G = R['render'].__globals__; G['WORK'] = TW          # Segmente in eigenen Ordner
FPS, W, H, cat, E = R['FPS'], R['W'], R['H'], R['cat'], R['E']
IN, OUT = E.IN, E.OUT
bC = json.load(open(f'{S}/music/v3_beats.json'))['v2_song2']
SONG2 = f'{S}/music/v2_song2.wav'
SPEECH = (888.3, 895.8)                      # "Denn, Josef: Ich durfte mit Celine aufwachsen ... Auf euch beide!"
M0 = 183.30                                   # Musik-Einstieg (Bridge von The Climb)
T0 = 6.7                                      # Filmzeit, ab der die Musik läuft (nach dem Jubel)
SONG_END = R['adur'](SONG2)
TOTAL = T0 + (SONG_END - M0) + 0.6

# (id, tin, Beats, Optionen); 0 Beats = bis Ende
SHOTS = [
    # Bridge: ruhiger Aufbau, Wechsel alle 2 Beats (~1,5 s)
    ('V103', 0.5, 4, dict(spd=0.85)),                 # Drohne Kirche im Schnee + Titel
    ('P005', None, 2, dict(kb=IN)),                   # Kleid
    ('V001', 4.0, 2, {}),                             # Getting Ready
    ('P015', None, 2, dict(kb=OUT)),                  # Strauß
    ('V010', 51.0, 2, {}),                            # Ankunft
    ('V097', 40.0, 2, {}),                            # Einzug mit Papa
    ('V015', 10.0, 2, {}),                            # Trauung
    ('P057', None, 2, dict(kb=OUT)),                  # am Altar
    ('P059', None, 2, dict(kb=OUT)),                  # Hände
    ('V017', 1.0, 2, {}),                             # Ringe
    ('V018', 0.0, 2, {}),                             # Brautpaar lacht
    ('V021', 1.0, 2, {}),                             # Auszug, Jubel
    # letzter Refrain: Wechsel auf jedem Beat (~0,77 s)
    ('V022', 28.0, 2, {}),                            # Drohne Gratulation
    ('V023', 3.0, 1, {}),
    ('V121', 5.0, 1, {}),
    ('V033', 4.0, 2, {}),                             # Drohne Lichterbaum
    ('P094', None, 1, dict(kb=IN)),
    ('V037', 10.0, 1, {}),
    ('V040', 40.0, 1, {}),
    ('P104', None, 1, dict(kb=OUT)),
    ('V060', 281.0, 1, dict(crop=(0.45, 0.0, 1.0, 1.06))),    # Trauzeuge, Glas hoch
    ('V060', 1138.0, 1, dict(crop=(0.55, 0.55, 1.10, 1.20))), # Papa
    ('V060', 749.0, 2, dict(crop=(0.58, 0.55, 1.25, 1.40))),  # Umarmung Schwester
    ('V068', 95.0, 2, {}),                            # Eröffnungstanz
    ('V069', 84.0, 1, {}),
    ('V069', 100.0, 1, {}),
    ('V068', 200.0, 1, {}),
    ('V075', 96.0, 1, dict(rot=1)),                   # Tanz mit Papa
    ('V074', 76.0, 1, {}),
    ('V075', 146.0, 1, {}),
    ('P264', None, 1, dict(kb=OUT)),                  # Torte
    ('P146', None, 1, dict(kb=IN)),
    ('V083', 66.0, 1, {}),
    ('P147', None, 1, dict(kb=IN)),
    ('P151', None, 1, dict(kb=IN)),
    ('P154', None, 1, dict(kb=IN)),                   # Party
    ('V071', 180.0, 1, {}),
    ('P163', None, 1, dict(kb=OUT)),
    ('V079', 26.0, 1, {}),
    ('P158', None, 1, dict(kb=IN)),
    ('V078', 3.0, 1, {}),
    ('P160', None, 1, dict(kb=OUT)),
    ('P161', None, 1, dict(kb=IN)),
    ('V070', 9.0, 1, {}),
    ('P176', None, 1, dict(kb=OUT)),
    ('V034', 1.0, 2, {}),                             # Drohne Paar am Baum
    ('V069', 168.0, 2, {}),                           # Eröffnungstanz Schluss
    ('V038', 10.0, 0, dict(spd=0.8)),                 # Hotel bei Nacht + Abspann
]

shots = [dict(id='V060', tin=SPEECH[0], t0=0.0, t1=T0, x=0.0, spd=1.0, kb=None, rot=0,
              crop=(0.50, 0.52, 1.35, 1.55), src=cat['V060'])]
bi = min(range(len(bC)), key=lambda k: abs(bC[k] - M0))
ft = lambda song_t: T0 + song_t - M0
for k, (sid, tin, nb, o) in enumerate(SHOTS):
    t0 = T0 if k == 0 else ft(bC[bi])
    if nb == 0: t1 = TOTAL
    else: bi += nb; t1 = ft(bC[bi])
    shots.append(dict(id=sid, tin=tin, t0=t0, t1=t1, x=0.0, spd=o.get('spd', 1.0), kb=o.get('kb'), rot=o.get('rot', 0),
                      crop=o.get('crop'), src=cat[sid]))
for i, s in enumerate(shots):
    s['i'] = i; s['n'] = round(s['t1'] * FPS) - round(s['t0'] * FPS)

if mode == 'plan':
    for s in shots: print(f"{s['i']:3d} {s['id']} {str(s['tin']):>7} {s['t0']:6.2f}-{s['t1']:6.2f} ({s['t1']-s['t0']:.2f}s)")
    print('Musik ab', round(T0, 2), 'Länge', round(TOTAL, 2))

if mode == 'segments':
    todo = [s for s in shots if not os.path.exists(f"{TW}/seg/{s['i']:03d}.mp4")]
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(R['render'], todo))
    print('fertig', sum(1 for r in res if r), 'von', len(todo))

if mode == 'final':
    out = sys.argv[2]
    src = f"{R['DRIVE']}/{cat['V060']['path']}"
    d = SPEECH[1] - SPEECH[0]
    # "Auf euch beide!" (893.34-894.0) anheben, Jubel danach etwas leiser, dann ausblenden
    fa = (f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=90,lowpass=f=10000,afftdn=nf=-28:nr=10,"
          f"volume='if(between(t,4.7,5.8),1.25,if(gt(t,5.85),0.5,1))':eval=frame,"
          f"acompressor=threshold=-30dB:ratio=3:attack=5:release=150,volume=VOLDB,"
          f"afade=in:d=0.3,afade=out:st=6.2:d=1.3[sp]")
    fb = f"[1:a]afade=in:d=0.08,adelay={int(T0*1000)}|{int(T0*1000)}[mu]"
    fm = f"[sp][mu]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95,apad,atrim=0:{TOTAL:.3f},afade=out:st={TOTAL-2.2:.3f}:d=2.2[a]"
    import re
    probe = fa.replace('volume=VOLDB,', '').replace('[sp]', ',ebur128[sp]')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', str(SPEECH[0]), '-t', f'{d:.3f}', '-i', src, '-filter_complex', probe, '-map', '[sp]', '-f', 'null', '-'], capture_output=True, text=True)
    I = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r.stderr)[-1]); gain = -16.0 - I; print('Sprache', I, 'LUFS -> +', round(gain, 1), 'dB')
    fa = fa.replace('VOLDB', f'{gain:.2f}dB')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(SPEECH[0]), '-t', f'{d:.3f}', '-i', src, '-ss', str(M0), '-i', SONG2,
                    '-filter_complex', ';'.join([fa, fb, fm]), '-map', '[a]', '-ar', '48000', f'{TW}/audio.wav'], check=True)
    lst = f'{TW}/list.txt'; open(lst, 'w').write(''.join(f"file 'seg/{s['i']:03d}.mp4'\n" for s in shots))
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-y', f'{TW}/video.mp4'], check=True)
    R['title_png'](f'{TW}/title1.png', 'Celine & Josef', '12. DEZEMBER 2026', 330)
    R['title_png'](f'{TW}/title2.png', 'Celine & Josef', 'DER FILM', 360)
    subs = [(888.5, 891.0, 'Denn, Josef: Ich durfte mit Celine aufwachsen –'), (891.0, 892.9, 'und jetzt darfst du mit ihr alt werden.'),
            (893.25, 894.9, 'Auf euch beide!')]
    ins, fc = [], []
    for k, (a, b, txt) in enumerate(subs):
        R['sub_png'](f'{TW}/sub/{k}.png', txt); ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{TOTAL:.2f}', '-i', f'{TW}/sub/{k}.png']
    for p in ('title1', 'title2'): ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{TOTAL:.2f}', '-i', f'{TW}/{p}.png']
    cur = '[0:v]'
    for k, (a, b, txt) in enumerate(subs):
        ta, tb = a - SPEECH[0], min(b - SPEECH[0], T0 - 0.05)
        fc.append(f"[{k+1}:v]format=rgba,fade=in:st={ta:.2f}:d=0.2:alpha=1,fade=out:st={tb-0.2:.2f}:d=0.2:alpha=1[s{k}]")
        fc.append(f"{cur}[s{k}]overlay=x=0:y={H-230}:enable='between(t,{ta-0.05:.2f},{tb+0.05:.2f})'[q{k}]"); cur = f'[q{k}]'
    n = len(subs)
    e0 = shots[-1]['t0'] + 0.6
    fc.append(f"[{n+1}:v]format=rgba,fade=in:st={T0+0.25:.2f}:d=0.6:alpha=1,fade=out:st={T0+2.45:.2f}:d=0.55:alpha=1[t1]")
    fc.append(f"[{n+2}:v]format=rgba,fade=in:st={e0:.2f}:d=1.2:alpha=1[t2]")
    fc.append(f"{cur}[t1]overlay=enable='between(t,{T0:.2f},{T0+3.05:.2f})'[u1]")
    fc.append(f"[u1][t2]overlay=enable='gte(t,{e0:.2f})',fade=in:st=0:d=0.6,fade=out:st={TOTAL-1.8:.2f}:d=1.8,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TW}/video.mp4'] + ins + ['-i', f'{TW}/audio.wav',
                    '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', f'{n+3}:a', '-t', f'{TOTAL:.3f}',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k',
                    '-movflags', '+faststart', out], check=True)
    print('ok', out)
