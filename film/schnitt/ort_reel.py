# Reel 9:16 – Refrain "Hallelujah": Standesamt + kirchliche Trauung
import sys,os,subprocess
sys.path.insert(0,'/tmp/claude-0/s/367810150951/scratchpad/scripts')
import ort_cut as oc
from PIL import Image,ImageDraw
oc.W,oc.H=1080,1920; oc.SEG=f'{oc.O}/seg_reel'; os.makedirs(oc.SEG,exist_ok=True)
B=oc.B; K0=70; K1=116; T0=B[K0]; TEND=B[K1]+1.2
SHOTS=[('F382',3,.5),('F383',3,.5),('F352',3,.5),('F368',3,.5),('F370',3,.5),('F386',3,.5),
       ('F406',3,.5),('F411',3,.5),('F414',3,.5),('O01',6,5.0),('F507',3,.5),('F543',3,.5),('F470',99,.5)]
def plan():
    segs=[]; k=K0
    for n,nb,p in SHOTS:
        t=B[k]-T0
        if k+nb>=K1: segs.append(dict(n=n,t=t,dur=TEND-B[k],p=p)); break
        segs.append(dict(n=n,t=t,dur=B[k+nb]-B[k],p=p)); k+=nb
    return segs
mode=sys.argv[1]; segs=plan(); end=segs[-1]['t']+segs[-1]['dur']; print('segs',len(segs),'dur',round(end,2))
if mode=='preview':
    th=[]
    for i,s in enumerate(segs):
        if s['n'].startswith('O'):
            f=f"{oc.SEG}/pv.jpg"; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['p']+1),'-i',f"{oc.O}/work/{s['n']}.mp4",'-frames:v','1','-vf','scale=-2:480',f],check=True); im=Image.open(f).copy()
        else: im=Image.open(oc.photo_src(s['n'],s['p'],big=1)); im.thumbnail((270,480))
        ImageDraw.Draw(im).text((4,4),f"{i} {s['n']}",fill='yellow'); th.append(im)
    sh=Image.new('RGB',(270*len(th),480))
    for i,im in enumerate(th): sh.paste(im,(i*270,0))
    sh.save(f'{oc.O}/preview_reel.jpg',quality=80)
if mode=='render':
    files=[]
    for j,s in enumerate(segs):
        files.append(oc.seg_video(j,s['n'],s['dur'],s['p']) if s['n'].startswith('O') else oc.seg_photo(j,s['n'],s['dur'],s['p'],j%2==0))
    lst=f'{oc.SEG}/list.txt'; open(lst,'w').write(''.join(f"file '{f}'\n" for f in files))
    t3=f'{oc.O}/t_reel.png'; oc.title_png(t3,'Celine & Josef','Oktober 2026',0.70); tl=segs[-1]['t']
    fc=(f"[1:v]fade=t=in:st={tl+0.3}:d=1.0:alpha=1[t];[0:v][t]overlay=enable='gte(t,{tl+0.3})':format=auto,"
        f"fade=t=in:st=0:d=0.4,fade=t=out:st={end-0.8}:d=0.8,format=yuv420p[v];"
        f"[2:a]atrim={T0}:{T0+end},asetpts=N/SR/TB,afade=t=in:st=0:d=0.4,afade=t=out:st={end-1.6}:d=1.6,loudnorm=I=-14:TP=-1.5[a]")
    base=f'{oc.OUT}/Reel_Hallelujah_Standesamt_und_Trauung'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-loop','1','-i',t3,'-i',oc.SONG,'-filter_complex',fc,
        '-map','[v]','-map','[a]','-t',str(end),'-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',base+'_mit_Musik.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',base+'_mit_Musik.mp4','-an','-c','copy',base+'_ohne_Musik.mp4'],check=True)
    print('ok')
