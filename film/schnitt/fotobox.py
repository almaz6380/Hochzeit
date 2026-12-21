# Fotobox-Best-of: Collage (Druck) + Hochkant-Video 1080x1920
import json, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/367810150951/scratchpad'; WORK=f'{S}/fbox'; OUT='/home/user/Hochzeit/film/fotobox_best_of'
src=open(f'{S}/scripts/leinwand2.py').read().split('def save(')[0].replace("os.makedirs(OUT, exist_ok=True)","")
ns={}; exec(src,ns); film, crop_ratio, load = ns['film'], ns['crop_ratio'], ns['load']; GV,CG=ns['GV'],ns['CG']
cat={x['id']:x for x in json.load(open(f'{S}/review/catalog.json'))}
CREAM=(250,246,240); INK=(92,52,44)
PH=['P003','P002','P195','P192','P196','P231','P242','P204','P250','P219','P263','P210','P225','P194','P191',
    'P111','P230','P238','P233','P234','P236','P240','P245','P249','P251','P255','P264','P265','P268','P271']
def font(p,s,w=None):
    f=ImageFont.truetype(p,s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def collage():
    W,H=7200,4800; M=150; G=36; cols,rows=8,4
    cw=(W-2*M-(cols-1)*G)//cols; ch=(H-2*M-(rows-1)*G)//rows
    im=Image.new('RGB',(W,H),CREAM); slots=[(c,r) for r in range(rows) for c in range(cols)]
    title={(3,1),(4,1),(3,2),(4,2)}; slots=[s for s in slots if s not in title]
    def cell(k): return film(crop_ratio(load(k),cw/ch,0.5,0.45,1.0).resize((cw,ch),Image.LANCZOS))
    with ThreadPoolExecutor(4) as ex: cells=list(ex.map(cell,PH[:len(slots)]))
    for (c,r),ci in zip(slots,cells): im.paste(ci,(M+c*(cw+G),M+r*(ch+G)))
    d=ImageDraw.Draw(im); x0=M+3*(cw+G); y0=M+1*(ch+G); tw=2*cw+G; th=2*ch+G
    def ct(t,f,y):
        b=d.textbbox((0,0),t,font=f); d.text((x0+(tw-(b[2]-b[0]))//2-b[0],y),t,font=f,fill=INK)
    ct('Eure',font(GV,230),y0+th//2-560); ct('Schnappschüsse',font(GV,230),y0+th//2-300)
    ct('Celine & Josef',font(GV,150),y0+th//2+90); ct('12. DEZEMBER 2026',font(CG,80,500),y0+th//2+330)
    im.save(f'{OUT}/Gaeste_Collage_60x40.jpg',quality=92,subsampling=0,dpi=(300,300))
    t=im.copy(); t.thumbnail((1800,1800)); t.save(f'{WORK}/collage_small.jpg',quality=85)
# ---------- Video ----------
FPS,VW,VH=30,1080,1920
BEATS=json.load(open(f'{S}/music/v3_beats.json'))['v2_song2']; SONG=f'{S}/music/v2_song2.wav'
GRADE='eq=contrast=1.03:saturation=0.95,colorbalance=rs=0.03:bs=-0.035:rm=0.02:bm=-0.025'
SHOTS=[ # (Quelle, Startzeit/Zoom, Takte)
 ('V000',4,2),('P003',0,2),('P002',0,2),('P195',0,2),('P192',0,2),('V097',21,2),('V097',52,2),('V099',24,2),
 ('P206',0,2),('V108',0.2,2),('V101',48,2),('P203',0,2),('P218',0,2),('V109',13,2),('V109',20,2),('P204',0,2),
 ('P223',0,2),('V121',6,2),('P210',0,2),('P194',0,2),('P191',0,2),('P230',0,2),('P238',0,2),('V089',11,2),
 ('P233',0,2),('V090',10,2),('V091',17,2),('P234',0,2),('V094',18,2),('V095',5,2),('V111',81,2),('P249',0,2),
 ('P251',0,2),('P255',0,2),('P264',0,2),('P265',0,2),('P268',0,2),('V123',101,2),('V114',117,2),('P271',0,4)]
def prep_photo(k):
    p=f'{WORK}/{k}.jpg'
    if not os.path.exists(p):
        film(crop_ratio(load(k),9/16,0.5,0.45,1.0).resize((1350,2400),Image.LANCZOS)).save(p,quality=93)
    return p
def seg(i,s,n):
    k,t,_=s; out=f'{WORK}/seg{i:02d}.mp4'
    if os.path.exists(out): return out
    enc=['-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-r',str(FPS),'-frames:v',str(n),'-y',out]
    if k.startswith('P'):
        img=prep_photo(k); z0,z1=(1.0,1.08) if i%2 else (1.08,1.0)
        f=f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.45':d=1:s={VW}x{VH}:fps={FPS},format=yuv420p"
        cmd=['ffmpeg','-v','error','-loop','1','-framerate',str(FPS),'-i',img,'-vf',f]+enc
    else:
        f=f"fps={FPS},scale={VW}:{VH}:force_original_aspect_ratio=increase:flags=lanczos,crop={VW}:{VH},{GRADE},format=yuv420p,tpad=stop_mode=clone:stop_duration=2"
        cmd=['ffmpeg','-v','error','-ss',str(t),'-t',str(n/FPS+1),'-i',f"{S}/drive/{cat[k]['path']}",'-vf',f]+enc
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: print('FEHLER',k,r.stderr[-300:])
    return out
def video(m0=55.5):
    i0=min(range(len(BEATS)),key=lambda k:abs(BEATS[k]-m0)); t0=BEATS[i0]; k=i0; plan=[]
    for i,s in enumerate(SHOTS):
        n=round((BEATS[k+s[2]]-BEATS[k])*FPS); plan.append((i,s,n)); k+=s[2]
    with ThreadPoolExecutor(3) as ex: files=list(ex.map(lambda a:seg(*a),plan))
    total=sum(p[2] for p in plan)/FPS
    open(f'{WORK}/list.txt','w').write(''.join(f"file '{f}'\n" for f in files))
    # Titel am Anfang
    tp=f'{WORK}/title.png'; im=Image.new('RGBA',(VW,VH),(0,0,0,0)); d=ImageDraw.Draw(im)
    from PIL import ImageFilter
    for txt,f,y in [('Fotobox',font(GV,170),1250),('Best of',font(GV,130),1450)]:
        b=d.textbbox((0,0),txt,font=f); x=(VW-(b[2]-b[0]))//2-b[0]
        sh=Image.new('L',(VW,VH),0); ImageDraw.Draw(sh).text((x+3,y+4),txt,font=f,fill=170); sh=sh.filter(ImageFilter.GaussianBlur(7))
        im.paste((20,12,8,210),(0,0),sh); d.text((x,y),txt,font=f,fill=(255,255,255,255))
    im.save(tp)
    af=f"atrim=start={t0:.3f}:duration={total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st={total-2.5:.2f}:d=2.5,loudnorm=I=-14:TP=-1.5"
    subprocess.run(['ffmpeg','-v','error','-f','concat','-safe','0','-i',f'{WORK}/list.txt','-loop','1','-i',tp,'-i',SONG,
      '-filter_complex',f"[1:v]format=rgba,fade=t=out:st=2.6:d=0.6:alpha=1[t];[0:v][t]overlay=shortest=1,fade=t=out:st={total-0.8:.2f}:d=0.8[v];[2:a]{af}[a]",
      '-map','[v]','-map','[a]','-t',f'{total:.3f}','-c:v','libx264','-preset','slow','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p',
      '-c:a','aac','-b:a','192k','-movflags','+faststart','-y',f'{OUT}/Fotobox_Best_of.mp4'],check=True)
    print('video',round(total,1))
if __name__=='__main__':
    if 'collage' in sys.argv: collage()
    if 'video' in sys.argv: video()
