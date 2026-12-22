# TikTok "2026 comes to an end – the year I married the love of my life" (9:16)
import json,subprocess,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/367810150951/scratchpad'; T=f'{S}/tt2'; os.makedirs(f'{T}/seg',exist_ok=True)
OUT='/home/user/Hochzeit/film/instagram'
cat={x['id']:x for x in json.load(open(f'{S}/review/catalog.json'))}
SND=sys.argv[2] if len(sys.argv)>2 else None
W,H,FPS=1080,1920,30
GRADE='eq=contrast=1.03:saturation=0.95,colorbalance=rs=0.025:bs=-0.03:rm=0.015:bm=-0.02'
# (clip, start, dur, cx)   cuts on beats of the sound (0.35 s grid)
CUT=[('V017',0.4,3.62,0.47),('V018',0.0,3.86,0.6),('V109',13.3,13.77,0.5),('V121',10.0,4.6,0.5)]
END=sum(c[2] for c in CUT)
def seg(i,v,t0,d,cx):
    out=f'{T}/seg/{i}_{v}.mp4'; c=cat[v]
    vf=(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})/2,"
        f"fps={FPS},{GRADE},format=yuv420p,tpad=stop_mode=clone:stop_duration=2")
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t0),'-i',f"{S}/drive/{c['path']}",'-vf',vf,'-an',
                    '-frames:v',str(round(d*FPS)),'-c:v','libx264','-crf','17','-preset','medium',out],check=True)
    return out
def text_png(p):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',50)
    lines=['2026 comes to an end –','the year I married','the love of my life']
    y0=int(H*0.21); lh=66; d=ImageDraw.Draw(im)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for k,l in enumerate(lines):
        w=d.textlength(l,font=f); x=(W-w)/2; y=y0+k*lh
        ds.text((x,y+2),l,font=f,fill=(0,0,0,170)); d.text((x,y),l,font=f,fill=(255,255,255,255))
    sh=sh.filter(ImageFilter.GaussianBlur(4)); Image.alpha_composite(sh,im).save(p)
mode=sys.argv[1]
if mode=='preview':
    t=f'{T}/text.png'; text_png(t); print('END',END)
if mode=='render':
    segs=[seg(i,*c) for i,c in enumerate(CUT)]
    lst=f'{T}/seg/list.txt'; open(lst,'w').write(''.join(f"file '{s}'\n" for s in segs))
    t=f'{T}/text.png'; text_png(t)
    base=f'{T}/base.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',t,'-filter_complex',
        f"[0:v][1:v]overlay=format=auto,fade=t=in:st=0:d=0.25,fade=t=out:st={END-0.5}:d=0.5,format=yuv420p[v]",
        '-map','[v]','-c:v','libx264','-crf','18','-preset','medium','-movflags','+faststart',base],check=True)
    name='TikTok_2026_the_year_I_married_the_love_of_my_life'
    subprocess.run(['ffmpeg','-v','error','-y','-i',base,'-c','copy','-an',f'{OUT}/{name}_ohne_Musik.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',base,'-i',SND,'-filter_complex',
        f"[1:a]atrim=0:{END},asetpts=N/SR/TB,afade=t=out:st={END-0.8}:d=0.8,loudnorm=I=-14:TP=-1.5[a]",
        '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{OUT}/{name}_mit_Musik.mp4'],check=True)
    print('ok',END)
