import json, os, sys, subprocess, math, importlib.util
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps, ImageFilter, ImageEnhance, ImageDraw, ImageFont

S = '/tmp/claude-0/s/367810150951/scratchpad'
DRIVE, WORK = f'{S}/drive', f'{S}/render'
FPS, W, H = 30, 1920, 1080
mode = sys.argv[1] if len(sys.argv) > 1 else 'plan'
os.makedirs(f'{WORK}/seg', exist_ok=True); os.makedirs(f'{WORK}/img', exist_ok=True)

spec = importlib.util.spec_from_file_location('edl', f'{S}/scripts/edl.py'); edl = importlib.util.module_from_spec(spec); spec.loader.exec_module(edl)
cat = {x['id']: x for x in json.load(open(f'{S}/review/catalog.json'))}
beats = json.load(open(f'{S}/music/st_beats.json'))
AUDIO = f'{S}/music/soundtrack.wav'
adur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',AUDIO],capture_output=True,text=True).stdout)

# ---- Zeitleiste ----
shots, bi = [], 0
for k, (sid, tin, nb, o) in enumerate(edl.SHOTS):
    t0 = 0.0 if k == 0 else beats[bi]
    if nb == 0 or k == len(edl.SHOTS) - 1:
        t1 = adur; bi_end = len(beats)
    else:
        bi_end = bi + nb; t1 = beats[bi_end]
    shots.append(dict(i=k, id=sid, tin=tin, nb=nb, t0=t0, t1=t1, x=o.get('x', 0.0), spd=o.get('spd', 1.0), kb=o.get('kb'), src=cat[sid]))
    bi = bi_end
# Überblendungen: Einstellung k beginnt x/2 früher, k-1 endet x/2 später
for k, s in enumerate(shots):
    s['a'] = s['t0'] - s['x'] / 2
    s['b'] = s['t1'] + (shots[k+1]['x'] / 2 if k + 1 < len(shots) else 0)
    s['n'] = round(s['b'] * FPS) - round(s['a'] * FPS)

if mode == 'plan':
    for s in shots:
        print(f"{s['i']:3d} {s['id']} {str(s['tin']):>7} beats={s['nb']:2d} {s['t0']:7.2f}-{s['t1']:7.2f} ({s['t1']-s['t0']:4.1f}s) x={s['x']} {s['src']['path'][-34:]}")
    print('audio', adur)

GRADE = 'eq=contrast=1.04:saturation=1.07'

def prep_photo(s):
    out = f"{WORK}/img/{s['id']}.jpg"
    if os.path.exists(out): return out
    im = ImageOps.exif_transpose(Image.open(f"{DRIVE}/{s['src']['path']}")).convert('RGB')
    TW, TH = 3840, 2160
    if im.width / im.height >= 1.3:
        im = ImageOps.fit(im, (TW, TH), Image.LANCZOS)
    else:
        bg = ImageOps.fit(im, (TW // 8, TH // 8), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)).resize((TW, TH), Image.LANCZOS)
        bg = ImageEnhance.Brightness(bg).enhance(0.7)
        fg = ImageOps.contain(im, (TW, TH), Image.LANCZOS)
        bg.paste(fg, ((TW - fg.width) // 2, (TH - fg.height) // 2)); im = bg
    im.save(out, quality=94); return out

def render(s):
    out = f"{WORK}/seg/{s['i']:03d}.mp4"
    if os.path.exists(out): return out
    n = s['n']; dur = n / FPS
    enc = ['-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-frames:v', str(n), '-threads', '2', '-y', out + '.tmp.mp4']
    if s['src']['type'] == 'photo':
        img = prep_photo(s); z0, z1, px0, py0, px1, py1 = s['kb'] or edl.IN
        f = (f"zoompan=z='{z0}+({z1}-{z0})*in/{n}':x='(iw-iw/zoom)*({px0}+({px1}-{px0})*in/{n})':"
             f"y='(ih-ih/zoom)*({py0}+({py1}-{py0})*in/{n})':d=1:s={W}x{H}:fps={FPS},{GRADE},format=yuv420p")
        cmd = ['ffmpeg', '-v', 'error', '-loop', '1', '-framerate', str(FPS), '-i', img, '-vf', f] + enc
    else:
        src = s['src']; need = dur * s['spd']
        tin = s['tin'] - s['x'] / 2 * s['spd']
        if tin + need > src['dur'] - 0.1:
            print(f"  ! {s['id']} zu kurz ab {tin:.1f}: verschiebe Einstieg", flush=True); tin = max(0, src['dur'] - 0.1 - need)
        tin = max(0, tin)
        portrait = src['h'] > src['w']
        if portrait:
            core = (f"split[a][b];[a]scale={W//4}:{H//4}:force_original_aspect_ratio=increase,crop={W//4}:{H//4},gblur=sigma=8,scale={W}:{H},eq=brightness=-0.09[bg];"
                    f"[b]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0")
        else:
            core = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
        f = f"setpts=(PTS-STARTPTS)/{s['spd']},fps={FPS},{core},{GRADE},format=yuv420p,tpad=stop_mode=clone:stop_duration=2"
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{tin:.3f}', '-t', f'{need + 1:.3f}', '-i', f"{DRIVE}/{src['path']}", '-filter_complex', f] + enc
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print('FEHLER', s['id'], r.stderr[-800:], flush=True); return None
    os.rename(out + '.tmp.mp4', out); print(f"ok {s['i']:3d} {s['id']} {n}f", flush=True); return out

def titles():
    gv = f'{S}/fonts/GreatVibes-Regular.ttf'; cg = f'{S}/fonts/CormorantGaramond%5Bwght%5D.ttf'
    def make(path, big, small, y):
        fb = ImageFont.truetype(gv, 180); fs = ImageFont.truetype(cg, 58)
        try: fs.set_variation_by_name('SemiBold')
        except Exception: pass
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        band = Image.new('L', (W, H), 0); db = ImageDraw.Draw(band)
        db.ellipse((W*0.18, y - 40, W*0.82, y + 330), fill=120)
        band = band.filter(ImageFilter.GaussianBlur(70))
        im.paste((0, 0, 0, 255), (0, 0), band)
        d = ImageDraw.Draw(im)
        bw = d.textlength(big, font=fb); sw = d.textlength(small, font=fs)
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.text(((W - bw) / 2, y), big, font=fb, fill=(0, 0, 0, 200)); ds.text(((W - sw) / 2, y + 225), small, font=fs, fill=(0, 0, 0, 220))
        sh = sh.filter(ImageFilter.GaussianBlur(6)); im = Image.alpha_composite(im, sh); d = ImageDraw.Draw(im)
        d.text(((W - bw) / 2, y), big, font=fb, fill=(255, 251, 242, 255))
        d.text(((W - sw) / 2, y + 225), small, font=fs, fill=(255, 251, 242, 255))
        im.save(path)
    make(f'{WORK}/title_intro.png', 'Celine & Josef', '12. DEZEMBER 2026', 330)
    make(f'{WORK}/title_end.png', 'Celine & Josef', '12. 12. 2026', 360)

if mode == 'segments':
    todo = [s for s in shots if not os.path.exists(f"{WORK}/seg/{s['i']:03d}.mp4")]
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(render, todo))
    print('fertig', sum(1 for r in res if r), 'von', len(todo))

if mode == 'final':
    titles()
    # Kapitel an Überblendungen trennen
    chapters, cur = [], []
    for s in shots:
        if s['x'] > 0 and cur: chapters.append(cur); cur = []
        cur.append(s)
    chapters.append(cur)
    inputs, lens = [], []
    for ci, ch in enumerate(chapters):
        lst = f'{WORK}/ch{ci}.txt'
        open(lst, 'w').write(''.join(f"file 'seg/{s['i']:03d}.mp4'\n" for s in ch))
        p = f'{WORK}/ch{ci}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-y', p], check=True)
        inputs.append(p); lens.append(sum(s['n'] for s in ch) / FPS)
    fc, last, acc = [], '[0:v]', lens[0]
    for ci in range(1, len(chapters)):
        x = chapters[ci][0]['x']; off = acc - x
        fc.append(f"{last}[{ci}:v]xfade=transition=fade:duration={x}:offset={off:.4f}[v{ci}]"); last = f'[v{ci}]'
        acc = acc + lens[ci] - x
    nt = len(chapters)
    tin_s, tin_e = 1.6, 9.5
    end_start = shots[-1]['t0'] + 0.8
    fc.append(f"[{nt}:v]format=rgba,fade=in:st={tin_s}:d=1.4:alpha=1,fade=out:st={tin_e}:d=1.3:alpha=1[t1]")
    fc.append(f"[{nt+1}:v]format=rgba,fade=in:st={end_start:.2f}:d=1.6:alpha=1[t2]")
    fc.append(f"{last}[t1]overlay=enable='between(t,0,{tin_e+1.4})'[o1];[o1][t2]overlay=enable='gte(t,{end_start:.2f})',fade=in:st=0:d=1.5,fade=out:st={adur-2.5:.2f}:d=2.5,format=yuv420p[vout]")
    fc.append(f"[{nt+2}:a]afade=out:st={adur-3:.2f}:d=3[aout]")
    cmd = ['ffmpeg', '-v', 'error', '-stats']
    for p in inputs: cmd += ['-i', p]
    cmd += ['-loop', '1', '-framerate', str(FPS), '-t', f'{adur:.3f}', '-i', f'{WORK}/title_intro.png',
            '-loop', '1', '-framerate', str(FPS), '-t', f'{adur:.3f}', '-i', f'{WORK}/title_end.png', '-i', AUDIO,
            '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-t', f'{adur:.3f}',
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-y', sys.argv[2]]
    print(' '.join(cmd[-30:]))
    subprocess.run(cmd, check=True)
    print('Videolänge Kapitel:', acc, 'Audio:', adur)
