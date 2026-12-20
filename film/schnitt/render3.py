import json, os, sys, subprocess, importlib.util
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps, ImageFilter, ImageEnhance, ImageDraw, ImageFont

S = '/tmp/claude-0/s/367810150951/scratchpad'
DRIVE, WORK = f'{S}/drive', f'{S}/render3'
FPS, W, H = 30, 1920, 1080
mode = sys.argv[1] if len(sys.argv) > 1 else 'plan'
for d in ('seg', 'img', 'sub'): os.makedirs(f'{WORK}/{d}', exist_ok=True)
spec = importlib.util.spec_from_file_location('edl3', f'{S}/scripts/edl3.py'); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
cat = {x['id']: x for x in json.load(open(f'{S}/review/catalog.json'))}
B = json.load(open(f'{S}/music/v3_beats.json'))
SONG1, SONG2 = f'{S}/music/v3_song1.wav', f'{S}/music/v2_song2.wav'
def adur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
dA, dC = adur(SONG1), adur(SONG2)
tB0 = dA - 2.5
piece_d = [b - a for a, b in E.SPEECH_PIECES]
tB1 = tB0 + sum(piece_d)
bC = B['v2_song2']; tC0 = tB1 - bC[4]
TOTAL = tC0 + dC + 1.0
SPEECH_SRC = cat['V060']

shots = []
def beat_part(lst, beats, off, start_bi, end_t):
    bi = start_bi
    for k, (sid, tin, nb, o) in enumerate(lst):
        t0 = off + (0.0 if (k == 0 and start_bi == 0) else beats[bi])
        last = (nb == 0 or k == len(lst) - 1)
        if last: t1 = end_t
        else: bi += nb; t1 = off + beats[bi]
        shots.append(dict(id=sid, tin=tin, t0=t0, t1=t1, x=o.get('x', 0.0), spd=o.get('spd', 1.0), kb=o.get('kb'), rot=o.get('rot', 0), crop=o.get('crop'), src=cat[sid]))
    return bi

beat_part(E.PART_A, B['v3_song1'], 0.0, 0, tB0 + 1.0)
# Teil B: Quellzeit -> Filmzeit
def speech_t(src_t):
    acc = tB0
    for (a, b), d in zip(E.SPEECH_PIECES, piece_d):
        if a - 1e-6 <= src_t <= b + 1e-6: return acc + (src_t - a)
        acc += d
    raise ValueError(src_t)
for k, (a, b, crop) in enumerate(E.PART_B):
    t0 = speech_t(a); t1 = speech_t(b) if k < len(E.PART_B) - 1 else tB1
    if k == 0: a, t0 = a + 1.0, t0 + 1.0
    shots.append(dict(id='V060', tin=a, t0=t0, t1=t1, x=(1.2 if k == 0 else 0.0), spd=1.0, kb=None, rot=0, crop=crop, src=SPEECH_SRC))
beat_part(E.PART_C, bC, tC0, 4, TOTAL)

for i, s in enumerate(shots):
    s['i'] = i
    s['a'] = s['t0'] - s['x'] / 2
    s['b'] = s['t1'] + (shots[i+1]['x'] / 2 if i + 1 < len(shots) else 0)
    s['n'] = round(s['b'] * FPS) - round(s['a'] * FPS)

if mode == 'plan':
    for s in shots:
        print(f"{s['i']:3d} {s['id']} {str(s['tin']):>7} {s['t0']:7.2f}-{s['t1']:7.2f} ({s['t1']-s['t0']:4.1f}s) x={s['x']} rot={s['rot']} {s['src']['path'][-30:]}")
    print(f'A={dA:.2f} B={tB0:.2f}-{tB1:.2f} C ab {tC0:.2f} Ende {TOTAL:.2f}')

GRADE = 'eq=contrast=1.04:saturation=1.07'

def prep_photo(s):
    out = f"{WORK}/img/{s['id']}.jpg"
    if os.path.exists(out): return out
    im = ImageOps.exif_transpose(Image.open(f"{DRIVE}/{s['src']['path']}")).convert('RGB')
    TW, TH = 3840, 2160
    if im.width / im.height >= 1.3: im = ImageOps.fit(im, (TW, TH), Image.LANCZOS)
    else:
        bg = ImageOps.fit(im, (TW // 8, TH // 8), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)).resize((TW, TH), Image.LANCZOS)
        bg = ImageEnhance.Brightness(bg).enhance(0.7); fg = ImageOps.contain(im, (TW, TH), Image.LANCZOS)
        bg.paste(fg, ((TW - fg.width) // 2, (TH - fg.height) // 2)); im = bg
    im.save(out, quality=94); return out

def render(s):
    out = f"{WORK}/seg/{s['i']:03d}.mp4"
    if os.path.exists(out): return out
    n = s['n']; dur = n / FPS
    enc = ['-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-frames:v', str(n), '-threads', '2', '-y', out + '.tmp.mp4']
    if s['src']['type'] == 'photo':
        img = prep_photo(s); z0, z1, px0, py0, px1, py1 = s['kb'] or E.IN
        f = (f"zoompan=z='{z0}+({z1}-{z0})*in/{n}':x='(iw-iw/zoom)*({px0}+({px1}-{px0})*in/{n})':"
             f"y='(ih-ih/zoom)*({py0}+({py1}-{py0})*in/{n})':d=1:s={W}x{H}:fps={FPS},{GRADE},format=yuv420p")
        cmd = ['ffmpeg', '-v', 'error', '-loop', '1', '-framerate', str(FPS), '-i', img, '-vf', f] + enc
    else:
        src = s['src']; need = dur * s['spd']
        tin = s['tin'] - s['x'] / 2 * s['spd']
        if tin + need > src['dur'] - 0.1:
            print(f"  ! {s['id']} zu kurz ab {tin:.1f}", flush=True); tin = max(0, src['dur'] - 0.1 - need)
        tin = max(0, tin)
        w, h = (src['h'], src['w']) if s['rot'] else (src['w'], src['h'])
        pre = 'transpose=2,' if s['rot'] else ''
        if s['crop']:
            cx, cy, z0, z1 = s['crop']
            nf = max(1, round(dur * FPS))
            z = f"({z0}+({z1}-{z0})*on/{nf})"
            core = (f"scale=3840:2160:flags=lanczos,zoompan=z='{z}':x='max(0,min(iw-iw/zoom,{cx}*iw-iw/zoom/2))':"
                    f"y='max(0,min(ih-ih/zoom,{cy}*ih-ih/zoom/2))':d=1:s={W}x{H}:fps={FPS},unsharp=5:5:0.5,setsar=1")
        elif h > w:
            core = (f"split[a][b];[a]scale={W//4}:{H//4}:force_original_aspect_ratio=increase,crop={W//4}:{H//4},gblur=sigma=8,scale={W}:{H},eq=brightness=-0.09[bg];"
                    f"[b]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0")
        else:
            core = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
        f = f"setpts=(PTS-STARTPTS)/{s['spd']},fps={FPS},{pre}{core},{GRADE},format=yuv420p,tpad=stop_mode=clone:stop_duration=2"
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{tin:.3f}', '-t', f'{need + 1:.3f}', '-i', f"{DRIVE}/{src['path']}", '-filter_complex', f] + enc
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print('FEHLER', s['i'], s['id'], r.stderr[-600:], flush=True); return None
    os.rename(out + '.tmp.mp4', out); print(f"ok {s['i']:3d} {s['id']} {n}f", flush=True); return out

GV, CG = f'{S}/fonts/GreatVibes-Regular.ttf', f'{S}/fonts/CormorantGaramond%5Bwght%5D.ttf'
def title_png(path, big, small, y):
    fb = ImageFont.truetype(GV, 180); fs = ImageFont.truetype(CG, 58)
    try: fs.set_variation_by_name('SemiBold')
    except Exception: pass
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    band = Image.new('L', (W, H), 0); ImageDraw.Draw(band).ellipse((W*0.18, y - 40, W*0.82, y + 330), fill=120)
    im.paste((0, 0, 0, 255), (0, 0), band.filter(ImageFilter.GaussianBlur(70)))
    d = ImageDraw.Draw(im); bw = d.textlength(big, font=fb); sw = d.textlength(small, font=fs)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text(((W - bw) / 2, y), big, font=fb, fill=(0, 0, 0, 200)); ds.text(((W - sw) / 2, y + 225), small, font=fs, fill=(0, 0, 0, 220))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
    d.text(((W - bw) / 2, y), big, font=fb, fill=(255, 251, 242, 255)); d.text(((W - sw) / 2, y + 225), small, font=fs, fill=(255, 251, 242, 255))
    im.save(path)

def sub_png(path, text):
    fs = ImageFont.truetype(CG, 54)
    try: fs.set_variation_by_name('Medium')
    except Exception: pass
    im = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=fs)
    if tw > 1700:
        fs = ImageFont.truetype(CG, int(54 * 1700 / tw))
        try: fs.set_variation_by_name('Medium')
        except Exception: pass
        tw = d.textlength(text, font=fs)
    sh = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text(((W - tw) / 2, 70), text, font=fs, fill=(0, 0, 0, 255))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5)))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(2)))
    ImageDraw.Draw(im).text(((W - tw) / 2, 70), text, font=fs, fill=(255, 251, 242, 255))
    im.save(path)

if mode == 'segments':
    import runpy
    def key(s): return json.dumps([s['id'], s['tin'], s['n'], s['x'], s['spd'], s['kb'], s['rot'], s['crop']])
    old_argv = sys.argv; sys.argv = ['x', 'none']
    g = runpy.run_path(f'{S}/scripts/render2.py'); sys.argv = old_argv
    old = {key(s): f"{S}/render2/seg/{s['i']:03d}.mp4" for s in g['shots']}
    reuse = 0
    for s in shots:
        o = f"{WORK}/seg/{s['i']:03d}.mp4"
        if not os.path.exists(o) and key(s) in old and os.path.exists(old[key(s)]): os.link(old[key(s)], o); reuse += 1
    print('wiederverwendet', reuse)
    todo = [s for s in shots if not os.path.exists(f"{WORK}/seg/{s['i']:03d}.mp4")]
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(render, todo))
    print('fertig', sum(1 for r in res if r), 'von', len(todo))

if mode == 'audio':
    sp = E.SPEECH_PIECES; src = f"{DRIVE}/{SPEECH_SRC['path']}"
    ins, fc = [], []
    for k, (a, b) in enumerate(sp):
        ins += ['-ss', str(a), '-t', f'{b - a:.3f}', '-i', src]
        fc.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=90,lowpass=f=10000,afftdn=nf=-28:nr=10,afade=in:d=0.04,afade=out:st={b - a - 0.04:.3f}:d=0.04[p{k}]")
    fc.append(''.join(f'[p{k}]' for k in range(len(sp))) + f"concat=n={len(sp)}:v=0:a=1,acompressor=threshold=-24dB:ratio=3:attack=10:release=200,loudnorm=I=-17:TP=-2:LRA=9,afade=in:d=0.8,afade=out:st={tB1 - tB0 - 3.2:.3f}:d=3.2[sp]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[sp]', '-ar', '48000', f'{WORK}/speech.wav'], check=True)
    fc = [f"[1:a]adelay={int(tB0*1000)}|{int(tB0*1000)}[b]", f"[2:a]afade=in:d=1.5,adelay={int(tC0*1000)}|{int(tC0*1000)}[c]",
          f"[0:a][b][c]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95,apad,atrim=0:{TOTAL:.3f},afade=out:st={TOTAL-2.5:.3f}:d=2.5[out]"]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SONG1, '-i', f'{WORK}/speech.wav', '-i', SONG2, '-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', f'{WORK}/soundtrack.wav'], check=True)
    print('audio ok', adur(f'{WORK}/soundtrack.wav'), 'soll', TOTAL)

if mode == 'final':
    out = sys.argv[2]
    title_png(f'{WORK}/title_intro.png', 'Celine & Josef', '12. DEZEMBER 2026', 330)
    title_png(f'{WORK}/title_end.png', 'Celine & Josef', '12. 12. 2026', 360)
    subs = json.load(open(f'{S}/scripts/subs3.json'))
    for k, (a, b, txt) in enumerate(subs): sub_png(f'{WORK}/sub/{k:02d}.png', txt)
    chapters, cur = [], []
    for s in shots:
        if s['x'] > 0 and cur: chapters.append(cur); cur = []
        cur.append(s)
    chapters.append(cur)
    inputs, lens = [], []
    for ci, ch in enumerate(chapters):
        lst = f'{WORK}/ch{ci}.txt'; open(lst, 'w').write(''.join(f"file 'seg/{s['i']:03d}.mp4'\n" for s in ch))
        p = f'{WORK}/ch{ci}.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-y', p], check=True)
        inputs.append(p); lens.append(sum(s['n'] for s in ch) / FPS)
    fc, last, acc = [], '[0:v]', lens[0]
    for ci in range(1, len(chapters)):
        x = chapters[ci][0]['x']; off = acc - x
        fc.append(f"{last}[{ci}:v]xfade=transition=fade:duration={x}:offset={off:.4f}[v{ci}]"); last = f'[v{ci}]'; acc += lens[ci] - x
    n0 = len(chapters); end_start = shots[-1]['t0'] + 1.5
    extra = ['-loop', '1', '-framerate', str(FPS), '-t', f'{TOTAL:.3f}', '-i', f'{WORK}/title_intro.png',
             '-loop', '1', '-framerate', str(FPS), '-t', f'{TOTAL:.3f}', '-i', f'{WORK}/title_end.png']
    fc.append(f"[{n0}:v]format=rgba,fade=in:st=1.6:d=1.4:alpha=1,fade=out:st=9.0:d=1.3:alpha=1[t1]")
    fc.append(f"[{n0+1}:v]format=rgba,fade=in:st={end_start:.2f}:d=1.6:alpha=1[t2]")
    fc.append(f"{last}[t1]overlay=enable='between(t,0,10.4)'[o0]")
    cur = '[o1]'; fc.append(f"[o0][t2]overlay=enable='gte(t,{end_start:.2f})'[o1]")
    for k, (a, b, txt) in enumerate(subs):
        ta, tb = speech_t(a), speech_t(b)
        idx = n0 + 2 + k; extra += ['-loop', '1', '-framerate', str(FPS), '-t', f'{TOTAL:.3f}', '-i', f'{WORK}/sub/{k:02d}.png']
        fc.append(f"[{idx}:v]format=rgba,fade=in:st={ta:.2f}:d=0.25:alpha=1,fade=out:st={tb - 0.25:.2f}:d=0.25:alpha=1[s{k}]")
        fc.append(f"{cur}[s{k}]overlay=x=0:y={H - 230}:enable='between(t,{ta - 0.05:.2f},{tb + 0.05:.2f})'[q{k}]"); cur = f'[q{k}]'
    fc.append(f"{cur}fade=in:st=0:d=1.5,fade=out:st={TOTAL - 2.5:.2f}:d=2.5,format=yuv420p[vout]")
    aidx = n0 + 2 + len(subs)
    cmd = ['ffmpeg', '-v', 'error', '-stats']
    for p in inputs: cmd += ['-i', p]
    cmd += extra + ['-i', f'{WORK}/soundtrack.wav', '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', f'{aidx}:a', '-t', f'{TOTAL:.3f}',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-y', out]
    subprocess.run(cmd, check=True)
    print('Video', acc, 'Soll', TOTAL)
