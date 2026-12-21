import json,subprocess,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageOps
S='/tmp/claude-0/s/367810150951/scratchpad/jr'; SEG=f'{S}/seg'; os.makedirs(SEG,exist_ok=True)
OUT='/home/user/Hochzeit/jahresrueckblick'; os.makedirs(OUT,exist_ok=True)
m=json.load(open(f'{S}/meta_all.json')); byn={v['n']:v for v in m.values() if 'n' in v}
byn['KUSS']=dict(file='/home/user/Hochzeit/film/fotos_aus_videos/10_Kuss_unterm_Lichterbaum_4x5.jpg')
B=json.load(open(f'{S}/music/beats.json'))['beats']
W,H,FPS=1080,1920,30
GRADE='eq=contrast=1.03:saturation=0.96,colorbalance=rs=0.025:bs=-0.03:rm=0.015:bm=-0.02'
# (id, beats, cx, cy, start_for_video, zoom_dir)
INTRO=('F733',13,0.5,0.5,None)
SHOTS=[('F001',2,.3,.5),('F005',2,.5,.5),('V01',2,.5,.5,2.0),('F010',1,.5,.5),('F018',2,.5,.5),
 ('F025',2,.5,.5),('F029',2,.5,.5),('V06',2,.5,.5,12.0),
 ('F034',1,.5,.5),('F036',1,.5,.5),('F138',2,None,.5),('F041',2,.5,.45),('V15',2,.5,.5,22.0),('F147',2,.5,.5),('F253',2,.5,.5),
 ('V27',2,.5,.5,15.0),('F290',1,.6,.5),('F302',1,.6,.5),('F370',2,.5,.5),('F413',2,.5,.5),('F470',2,.5,.45),('V34',2,.5,.5,0.2),
 ('F592',1,.5,.5),('F594',1,.5,.5),('V54',2,.45,.5,47.0),('F712',1,.5,.5),('V48',2,.5,.5,19.0),('F720',2,.5,.6),('KUSS',2,.5,.5),
 ('V55',2,.5,.5,13.0),('F734',2,.45,.5),('V64',3,.5,.5,8.0)]
FINALE=('V65',5.0)   # start time in clip; runs to end of song + tail
def photo_src(n,cx,cy,big=2):
    v=byn[n]; im=Image.open(v['file']).convert('RGB'); w,h=im.size; tw,th=W*big,H*big
    if cx is None:  # Gruppenfoto: ganz zeigen, unscharfer Hintergrund
        from PIL import ImageFilter
        r=max(tw/w,th/h); bg=im.resize((round(w*r),round(h*r))); bx=(bg.width-tw)//2; by=(bg.height-th)//2
        bg=bg.crop((bx,by,bx+tw,by+th)).filter(ImageFilter.GaussianBlur(60)); bg=Image.blend(bg,Image.new('RGB',bg.size,'black'),0.25)
        r=tw/w; fg=im.resize((tw,round(h*r)),Image.LANCZOS); bg.paste(fg,(0,(th-fg.height)//2))
        p=f'{SEG}/src_{n}.jpg'; bg.save(p,quality=93); return p
    r=max(tw/w,th/h); im=im.resize((round(w*r),round(h*r)),Image.LANCZOS); w,h=im.size
    x=min(max(0,round(cx*w-tw/2)),w-tw); y=min(max(0,round(cy*h-th/2)),h-th)
    p=f'{SEG}/src_{n}.jpg'; im.crop((x,y,x+tw,y+th)).save(p,quality=93); return p
def seg_photo(j,n,dur,cx,cy,zin=True):
    out=f'{SEG}/{j:02d}_{n}.mp4'
    if os.path.exists(out): return out
    p=photo_src(n,cx,cy); N=round(dur*FPS)+2; z0,z1=(1.0,1.07) if zin else (1.07,1.0)
    zp=f"zoompan=z='{z0}+({z1}-{z0})*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s={W}x{H}:fps={FPS}"
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',p,'-vf',f'{zp},{GRADE},format=yuv420p','-frames:v',str(round(dur*FPS)),'-c:v','libx264','-crf','18','-preset','medium',out],check=True)
    return out
def seg_video(j,n,dur,t0,cx):
    out=f'{SEG}/{j:02d}_{n}.mp4'
    if os.path.exists(out): return out
    v=byn[n]
    vf=f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})/2,fps={FPS},{GRADE},format=yuv420p,tpad=stop_mode=clone:stop_duration=3"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t0),'-i',v['file'],'-vf',vf,'-an','-frames:v',str(round(dur*FPS)),'-c:v','libx264','-crf','18','-preset','medium',out],check=True)
    return out
def plan():
    segs=[]; k=0
    segs.append(dict(n=INTRO[0],t=0.0,dur=B[13],cx=INTRO[2],cy=INTRO[3],v=None)); k=13
    for s in SHOTS:
        n,nb=s[0],s[1]; t=B[k]; d=B[k+nb]-B[k]
        segs.append(dict(n=n,t=t,dur=d,cx=s[2],cy=s[3],v=s[4] if n.startswith('V') else None)); k+=nb
    end=B[-1]+1.6
    segs.append(dict(n=FINALE[0],t=B[k],dur=end-B[k],cx=.5,cy=.5,v=FINALE[1]))
    return segs
def title_png(text,size,path,sub=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/tmp/claude-0/s/367810150951/scratchpad/fonts/GreatVibes-Regular.ttf',size) if os.path.exists('/tmp/claude-0/s/367810150951/scratchpad/fonts/GreatVibes-Regular.ttf') else ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',size)
    b=d.textbbox((0,0),text,font=f); x=(W-(b[2]-b[0]))//2-b[0]; y=int(H*0.40)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((x+4,y+5),text,font=f,fill=(0,0,0,150))
    from PIL import ImageFilter; sh=sh.filter(ImageFilter.GaussianBlur(10)); im=Image.alpha_composite(sh,im); d=ImageDraw.Draw(im)
    d.text((x,y),text,font=f,fill=(255,255,255,255)); im.save(path)
if __name__=='__main__':
    mode=sys.argv[1]; segs=plan()
    print('total',round(sum(s['dur'] for s in segs),2),'segs',len(segs))
    if mode=='preview':
        ims=[]
        for j,s in enumerate(segs):
            v=byn[s['n']]
            if not s['n'].startswith('V'): p=photo_src(s['n'],s['cx'],s['cy'],big=1); im=Image.open(p)
            else:
                p=f'{SEG}/pv_{j}.jpg'; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['v']+s['dur']/2),'-i',v['file'],'-frames:v','1','-vf',f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{s['cx']}:(ih-{H})/2",p]); im=Image.open(p)
            im=im.resize((216,384)); ImageDraw.Draw(im).text((4,4),f"{j} {s['n']} {s['t']:.1f}",fill=(255,255,0)); ims.append(im)
        C=11; R=(len(ims)+C-1)//C; sh=Image.new('RGB',(C*216,R*384))
        for i,im in enumerate(ims): sh.paste(im,((i%C)*216,(i//C)*384))
        sh.save(f'{S}/preview.jpg',quality=82)
    if mode=='render':
        files=[]
        for j,s in enumerate(segs):
            if not s['n'].startswith('V'): files.append(seg_photo(j,s['n'],s['dur'],s['cx'],s['cy'],zin=(j%2==0)))
            else: files.append(seg_video(j,s['n'],s['dur'],s['v'],s['cx']))
        open(f'{SEG}/list.txt','w').write(''.join(f"file '{f}'\n" for f in files))
        vid=f'{SEG}/video.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{SEG}/list.txt','-c','copy',vid],check=True)
        title_png('2026',300,f'{SEG}/t2026.png')
        title_png('2026',260,f'{SEG}/tend.png')
        T=sum(s['dur'] for s in segs); fin=segs[-1]['t']
        fc=(f"[0:v][2:v]overlay=enable='between(t,0.6,{B[13]-0.1})':format=auto[v1];"
            f"[3:v]format=rgba,fade=in:st={T-3.2}:d=1.0:alpha=1[e];[v1][e]overlay=enable='gte(t,{T-3.2})'[v2];"
            f"[v2]fade=in:st=0:d=0.5,fade=out:st={T-0.9}:d=0.9[v];"
            f"[1:a]atrim=0:{T},afade=out:st={T-1.5}:d=1.5,loudnorm=I=-14:TP=-1.5[a]")
        subprocess.run(['ffmpeg','-v','error','-y','-i',vid,'-i',f'{S}/music/song.wav','-loop','1','-i',f'{SEG}/t2026.png','-loop','1','-i',f'{SEG}/tend.png',
            '-filter_complex',fc,'-map','[v]','-map','[a]','-t',str(T),'-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',f'{OUT}/Jahresrueckblick_2026.mp4'],check=True)
        print('ok',T)
