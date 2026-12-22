# Film 16:9: Standesamt (24.10.) + kirchliche Trauung (25.10.) auf "Hallelujah" (Justin Bieber)
import json,subprocess,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/367810150951/scratchpad'; O=f'{S}/ort'; SEG=f'{O}/seg'; os.makedirs(SEG,exist_ok=True)
OUT='/home/user/Hochzeit/film/standesamt_und_trauung'; os.makedirs(OUT,exist_ok=True)
m=json.load(open(f'{S}/jr/meta_all.json')); byn={v['n']:v for v in m.values() if 'n' in v}
B=json.load(open(f'{O}/music/beats.json'))['beats']
SONG=f'{O}/music/song.wav'; END_T=163.0
W,H,FPS=1920,1080,30
GRADE='eq=contrast=1.03:saturation=0.95,colorbalance=rs=0.025:bs=-0.03:rm=0.015:bm=-0.02'
GV=f'{S}/fonts/GreatVibes-Regular.ttf'; CG=f'{S}/fonts/CormorantGaramond%5Bwght%5D.ttf'
# Foto: ('F123',beats,cy)   Video: ('O06',beats,start)
SHOTS=[
 ('F266',8,.5),
 ('F268',4,.5),('F270',4,.5),('F277',4,.5),('F280',4,.5),('F290',4,.5),('F302',4,.5),
 ('F304',3,.5),('F306',3,.5),('F316',3,.5),('F320',3,.5),
 ('F327',4,.5),('F341',3,.5),('F350',4,.5),('F352',4,.5),('F368',4,.5),('F370',4,.5),('F377',4,.5),
 # 25.10.
 ('F406',6,.5),('F411',4,.5),('F414',4,.5),('O01',6,5.0),('O02',6,23.0),('O02',4,32.0),('F423',4,.5),('F425',4,.5),
 ('O05',6,20.0),('O06',6,39.0),
 ('O07',6,8.0),('F426',4,.5),('F433',4,.5),('F449',4,.5),('O06',6,624.0),('F457',4,.5),('F459',4,.5),('O08',6,968.0),
 ('O07',6,120.0),('F467',4,.5),('O08',6,1046.0),
 ('F486',4,.5),('O09',6,330.0),('F503',4,.5),('F507',4,.5),('F542',4,.5),('F552',4,.5),('F521',3,.5),('F523',3,.5),
 ('F540',4,.5),('F543',4,.5),('F469',99,.5)]
TITLES=[(0,'Celine & Josef','Standesamt · 24. Oktober 2026'),('F406',None,'Kirchliche Trauung · 25. Oktober 2026')]
def bg_fit(im,tw,th):
    w,h=im.size; r=max(tw/w,th/h); bg=im.resize((round(w*r),round(h*r))); bx=(bg.width-tw)//2; by=(bg.height-th)//2
    bg=bg.crop((bx,by,bx+tw,by+th)).filter(ImageFilter.GaussianBlur(50)); bg=Image.blend(bg,Image.new('RGB',bg.size,'black'),0.3)
    r=min(tw/w,th/h); fg=im.resize((round(w*r),round(h*r)),Image.LANCZOS); bg.paste(fg,((tw-fg.width)//2,(th-fg.height)//2)); return bg
def photo_src(n,cy,big=2,cx=.5):
    im=Image.open(byn[n]['file']).convert('RGB'); w,h=im.size; tw,th=W*big,H*big
    p=f'{SEG}/src_{n}.jpg'
    if (h>w*0.9)!=(H>W): bg_fit(im,tw,th).save(p,quality=93); return p
    r=max(tw/w,th/h); im=im.resize((round(w*r),round(h*r)),Image.LANCZOS); w,h=im.size
    x=min(max(0,round(cx*w-tw/2)),w-tw); y=min(max(0,round(cy*h-th/2)),h-th); im.crop((x,y,x+tw,y+th)).save(p,quality=93); return p
def seg_photo(j,n,dur,cy,zin):
    out=f'{SEG}/{j:02d}_{n}.mp4'
    if os.path.exists(out): return out
    p=photo_src(n,cy); N=round(dur*FPS)+2; z0,z1=(1.0,1.06) if zin else (1.06,1.0)
    zp=f"zoompan=z='{z0}+({z1}-{z0})*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s={W}x{H}:fps={FPS}"
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',p,'-vf',f'{zp},{GRADE},format=yuv420p','-frames:v',str(round(dur*FPS)),'-c:v','libx264','-crf','18','-preset','medium',out],check=True)
    return out
def seg_video(j,n,dur,t0):
    out=f'{SEG}/{j:02d}_{n}_{int(t0)}.mp4'
    if os.path.exists(out): return out
    src=f'{O}/work/{n}.mp4'
    w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(','))
    if (h>w)!=(H>W):  # anderes Format: unscharfer Hintergrund
        fc=(f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.08[bg];"
            f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={FPS},{GRADE},format=yuv420p,tpad=stop_mode=clone:stop_duration=3[v]")
    else:
        fc=f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},{GRADE},format=yuv420p,tpad=stop_mode=clone:stop_duration=3[v]"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t0),'-i',src,'-filter_complex',fc,'-map','[v]','-an','-frames:v',str(round(dur*FPS)),'-c:v','libx264','-crf','18','-preset','medium',out],check=True)
    return out
def plan():
    segs=[]; k=0
    for s in SHOTS:
        n,nb=s[0],s[1]; t=B[k] if k else 0.0
        if k+nb>=len(B) or B[min(k+nb,len(B)-1)]>=END_T: d=END_T+0.5-t; last=True
        else: d=B[k+nb]-t; last=False
        segs.append(dict(n=n,t=t,dur=d,p=s[2])); k+=nb
        if last: break
    return segs
def title_png(path,big,small,yf=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    y=H*(yf if yf else (0.40 if big else 0.80))
    if big:  # weicher dunkler Verlauf hinter dem Namen
        g=Image.new('L',(1,H),0)
        for yy in range(H):
            dy=abs(yy-(y+20))/230; g.putpixel((0,yy),int(120*max(0,1-dy*dy)))
        im=Image.composite(Image.new('RGBA',(W,H),(0,0,0,255)),im,g.resize((W,H))); d=ImageDraw.Draw(im)
        f=ImageFont.truetype(GV,150); w=d.textlength(big,font=f); ds.text(((W-w)/2,y-95+3),big,font=f,fill=(0,0,0,150)); d.text(((W-w)/2,y-95),big,font=f,fill=(255,255,255,255)); y+=110
    f=ImageFont.truetype(CG,46); f.set_variation_by_axes([500]); t=small.upper(); sp=' '.join(t) if False else t
    w=d.textlength(t,font=f); ds.text(((W-w)/2,y+2),t,font=f,fill=(0,0,0,160)); d.text(((W-w)/2,y),t,font=f,fill=(255,255,255,235))
    sh=sh.filter(ImageFilter.GaussianBlur(5)); Image.alpha_composite(sh,im).save(path)
if __name__=='__main__':
    mode=sys.argv[1]; segs=plan(); print('segs',len(segs),'end',segs[-1]['t']+segs[-1]['dur'])
    if mode=='preview':
        th=[]
        for s in segs:
            if s['n'].startswith('O'):
                f=f"{SEG}/pv_{s['n']}_{int(s['p'])}.jpg"
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['p']+s['dur']/2),'-i',f"{O}/work/{s['n']}.mp4",'-frames:v','1','-vf','scale=384:-2',f],check=True); im=Image.open(f)
            else: im=Image.open(photo_src(s['n'],s['p'],big=1)); im.thumbnail((384,216))
            dd=ImageDraw.Draw(im); dd.text((4,4),f"{segs.index(s)} {s['n']} {s['t']:.1f}",fill='yellow'); th.append(im)
        cols=8; rows=(len(th)+cols-1)//cols; sheet=Image.new('RGB',(384*cols,216*rows))
        for i,im in enumerate(th): sheet.paste(im,((i%cols)*384,(i//cols)*216))
        sheet.save(f'{O}/preview.jpg',quality=80)
    if mode=='render':
        files=[]
        for j,s in enumerate(segs):
            if s['n'].startswith('O'): files.append(seg_video(j,s['n'],s['dur'],s['p']))
            else: files.append(seg_photo(j,s['n'],s['dur'],s['p'],j%2==0))
        lst=f'{SEG}/list.txt'; open(lst,'w').write(''.join(f"file '{f}'\n" for f in files))
        t1=f'{O}/t1.png'; title_png(t1,'Celine & Josef','Standesamt · 24. Oktober 2026',0.66)
        t2=f'{O}/t2.png'; title_png(t2,None,'Kirchliche Trauung · 25. Oktober 2026')
        t3=f'{O}/t3.png'; title_png(t3,'Celine & Josef','Oktober 2026',0.68)
        ts2=[s['t'] for s in segs if s['n']=='F406'][0]; tl=segs[-1]['t']; end=segs[-1]['t']+segs[-1]['dur']
        fc=(f"[0:v][1:v]overlay=enable='between(t,0.8,{B[7]})':format=auto[v1];"
            f"[v1][2:v]overlay=enable='between(t,{ts2+0.3},{ts2+3.6})':format=auto[v2];"
            f"[3:v]fade=t=in:st={tl+0.8}:d=1.2:alpha=1[t3];[v2][t3]overlay=enable='gte(t,{tl+0.8})':format=auto,"
            f"fade=t=in:st=0:d=1.2,fade=t=out:st={end-1.5}:d=1.5,format=yuv420p[v];"
            f"[4:a]atrim=0:{end},asetpts=N/SR/TB,afade=t=in:st=0:d=0.3,afade=t=out:st={end-5}:d=5,loudnorm=I=-16:TP=-1.5[a]")
        name=f'{OUT}/Standesamt_und_Trauung_Oktober_2026.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-loop','1','-i',t1,'-loop','1','-i',t2,'-loop','1','-i',t3,'-i',SONG,
            '-filter_complex',fc,'-map','[v]','-map','[a]','-t',str(end),'-c:v','libx264','-crf','19','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',name],check=True)
        print('ok',name)
