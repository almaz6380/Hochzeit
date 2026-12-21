# Instagram-Reels 9:16 (1080x1920), auf Taktraster geschnitten. Modi: preview | render
import json, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/367810150951/scratchpad'; DRIVE=f'{S}/drive'; WORK=f'{S}/reels'
OUT='/home/user/Hochzeit/film/instagram'; os.makedirs(OUT,exist_ok=True)
cat={x['id']:x for x in json.load(open(f'{S}/review/catalog.json'))}
BEATS=json.load(open(f'{S}/music/v3_beats.json'))
SONG={'s1':(f'{S}/music/v3_song1.wav',BEATS['v3_song1']),'s2':(f'{S}/music/v2_song2.wav',BEATS['v2_song2'])}
FPS,W,H=30,1080,1920
GRADE='eq=contrast=1.03:saturation=0.94,colorbalance=rs=0.03:bs=-0.035:rm=0.02:bm=-0.025'
GV=f'{S}/fonts/GreatVibes-Regular.ttf'; CG=f'{S}/fonts/CormorantGaramond%5Bwght%5D.ttf'
# Shot: (Video, Startzeit, Takte, cx, opts)   cx = horizontale Bildmitte des 9:16-Ausschnitts (0..1)
R={
 'Reel1_Lichterbaum': dict(song='s1', m0=134.0, title=True, shots=[
   ('V033',0.5,4,0.50,{}),('V033',5.0,4,0.50,{}),('V034',7.0,4,0.50,{}),('V037',7.5,4,0.30,{}),
   ('V033',12.5,4,0.50,{}),('V037',14.5,4,0.45,{}),('V038',6.0,5,0.50,{'spd':0.8})]),
 'Reel2_Tanz': dict(song='s2', m0=130.0, title=False, shots=[
   ('V069',52.0,4,0.60,{}),('V069',55.5,4,0.50,{}),('V069',58.0,4,0.50,{}),('V068',108.0,4,0.50,{}),('V069',141.0,4,0.50,{}),
   ('V069',145.5,4,0.45,{}),('V069',149.5,4,0.45,{}),('V069',169.5,4,0.45,{}),('V069',173.0,5,0.55,{})]),
 'Reel3_Papa_und_ich': dict(song='s1', m0=56.0, title=False, shots=[
   ('V097',48.0,4,0.5,{}),('V097',53.0,4,0.5,{}),('V097',58.0,4,0.5,{}),('V075',4.0,4,0.5,{}),('V075',14.0,4,0.5,{}),
   ('V075',58.0,4,0.5,{'rot':1}),('V075',84.0,4,0.5,{}),('V075',102.0,4,0.5,{'rot':1}),('V075',18.0,5,0.5,{})]),
 'Reel4_Highlights': dict(song='s2', m0=184.0, title=True, shots=[
   ('V009',14.0,2,0.45,{}),('V010',51.0,2,0.45,{}),('V097',37.4,2,0.5,{}),('V018',0.5,2,0.55,{}),('V017',1.0,2,0.5,{}),
   ('V023',3.0,2,0.50,{}),('V022',28.0,2,0.50,{}),('V022',60.0,2,0.50,{}),('V033',4.0,2,0.50,{}),('V034',1.0,2,0.50,{}),
   ('V037',10.0,2,0.50,{}),('V069',100.0,2,0.50,{}),('V083',70.0,2,0.50,{}),('V068',95.0,2,0.50,{}),('V069',145.5,2,0.45,{}),
   ('V087',14.0,2,0.50,{}),('V069',67.4,2,0.5,{'rot':2}),('V038',6.0,4,0.50,{'spd':0.8})]),
}
def vf(vid,cx,rot):
    c=cat[vid]; w,h=c['w'],c['h']
    if c.get('rot') in (90,-90) and w>h: w,h=h,w   # Metadaten-Drehung
    pre=('transpose=1,' if rot==2 else 'transpose=2,') if rot else ''
    if rot: w,h=h,w
    if h>w:   # Hochformat: direkt
        return f"{pre}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    cw=round(h*9/16/2)*2
    return f"{pre}crop={cw}:{h}:max(0\\,min(iw-{cw}\\,{cx}*iw-{cw}/2)):0,scale={W}:{H}:flags=lanczos"
def beat_t(song,m0):
    b=SONG[song][1]; i=min(range(len(b)),key=lambda k:abs(b[k]-m0)); return b,i
def plan(name):
    r=R[name]; b,i=beat_t(r['song'],r['m0']); t0=b[i]; segs=[]; k=i
    for j,(vid,tin,nb,cx,o) in enumerate(r['shots']):
        n=round((b[k+nb]-b[k])*FPS) if k+nb<len(b) else round(nb*0.8*FPS)
        segs.append(dict(j=j,vid=vid,tin=tin,n=n,cx=cx,rot=o.get('rot',0),spd=o.get('spd',1.0))); k+=nb
    return t0,segs
def render_seg(name,s):
    out=f"{WORK}/{name}_{s['j']:02d}.mp4"
    if os.path.exists(out): return out
    src=f"{DRIVE}/{cat[s['vid']]['path']}"; need=s['n']/FPS*s['spd']
    f=f"setpts=(PTS-STARTPTS)/{s['spd']},fps={FPS},{vf(s['vid'],s['cx'],s['rot'])},{GRADE},format=yuv420p,tpad=stop_mode=clone:stop_duration=2"
    cmd=['ffmpeg','-v','error','-ss',f"{s['tin']:.3f}",'-t',f'{need+1:.3f}','-i',src,'-filter_complex',f,'-an','-c:v','libx264','-preset','veryfast','-crf','16','-r',str(FPS),'-frames:v',str(s['n']),'-threads','2','-y',out]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: print('FEHLER',name,s,r.stderr[-400:]); return None
    return out
def title_png(path):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    def put(txt,f,y,a=255):
        b=d.textbbox((0,0),txt,font=f); x=(W-(b[2]-b[0]))//2-b[0]
        sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).text((x+3,y+4),txt,font=f,fill=160); sh=sh.filter(ImageFilter.GaussianBlur(7))
        im.paste((20,12,8,200),(0,0),sh); d.text((x,y),txt,font=f,fill=(255,255,255,a))
    put('Celine & Josef',ImageFont.truetype(GV,150),1180)
    f=ImageFont.truetype(CG,54); 
    try: f.set_variation_by_axes([500])
    except Exception: pass
    put('12. DEZEMBER 2026',f,1400)
    im.save(path)
def build(name):
    t0,segs=plan(name); r=R[name]
    with ThreadPoolExecutor(2) as ex: files=list(ex.map(lambda s:render_seg(name,s),segs))
    lst=f'{WORK}/{name}.txt'; open(lst,'w').write(''.join(f"file '{f}'\n" for f in files))
    total=sum(s['n'] for s in segs)/FPS
    vid=f'{WORK}/{name}_v.mp4'
    vchain='[0:v]null[v]'
    inputs=['-f','concat','-safe','0','-i',lst]
    if r['title']:
        tp=f'{WORK}/{name}_title.png'; title_png(tp); last=segs[-1]['n']/FPS; ts=total-last+0.3
        inputs+=['-loop','1','-i',tp]
        vchain=f"[1:v]format=rgba,fade=t=in:st={ts:.2f}:d=0.8:alpha=1[t];[0:v][t]overlay=shortest=1[v]"
    subprocess.run(['ffmpeg','-v','error']+inputs+['-filter_complex',vchain+f";[v]fade=t=out:st={total-0.6:.2f}:d=0.6[vo]",'-map','[vo]','-t',f'{total:.3f}','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-y',vid],check=True)
    song=SONG[r['song']][0]
    af=f"atrim=start={t0:.3f}:duration={total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={total-2.0:.2f}:d=2.0,loudnorm=I=-14:TP=-1.5:LRA=11"
    common=['-c:v','libx264','-preset','slow','-crf','19','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-movflags','+faststart']
    subprocess.run(['ffmpeg','-v','error','-i',vid,'-i',song,'-filter_complex',f'[1:a]{af}[a]','-map','0:v','-map','[a]']+common+['-c:a','aac','-b:a','192k','-ar','48000','-shortest','-y',f'{OUT}/{name}_mit_Musik.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-i',vid,'-f','lavfi','-t',f'{total:.3f}','-i','anullsrc=r=48000:cl=stereo','-map','0:v','-map','1:a']+common+['-c:a','aac','-b:a','128k','-shortest','-y',f'{OUT}/{name}_ohne_Musik.mp4'],check=True)
    print(name,f'{total:.1f}s',flush=True)
def preview(name):
    t0,segs=plan(name); ims=[]
    for s in segs:
        p=f"{WORK}/pv_{name}_{s['j']:02d}.jpg"; mid=s['tin']+s['n']/FPS*s['spd']/2
        subprocess.run(['ffmpeg','-v','error','-ss',f'{mid:.2f}','-i',f"{DRIVE}/{cat[s['vid']]['path']}",'-frames:v','1','-vf',vf(s['vid'],s['cx'],s['rot'])+',scale=270:480','-y',p],check=True)
        ims.append(Image.open(p))
    o=Image.new('RGB',(len(ims)*275,500),(30,30,30)); d=ImageDraw.Draw(o)
    for i,(im,s) in enumerate(zip(ims,segs)): o.paste(im,(i*275,0)); d.text((i*275+4,484),f"{s['vid']} {s['tin']}",fill=(255,255,0))
    o.save(f'{WORK}/preview_{name}.jpg',quality=85)
if __name__=='__main__':
    mode=sys.argv[1]; names=sys.argv[2:] or list(R)
    for n in names: (preview if mode=='preview' else build)(n)
