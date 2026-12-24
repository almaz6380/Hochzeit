# Party-Zusammenschnitt 16:9 auf "Unwritten" (Remix). Originalton nur bei V080 (dort läuft derselbe Remix, taktgenau).
import json,subprocess,os,sys
sys.path.insert(0,'/tmp/claude-0/s/367810150951/scratchpad/scripts')
from PIL import Image,ImageDraw
import ort_cut as oc
S='/tmp/claude-0/s/367810150951/scratchpad'; P=f'{S}/party'; SEG=f'{P}/seg'; os.makedirs(SEG,exist_ok=True)
OUT='/home/user/Hochzeit/film/party'; os.makedirs(OUT,exist_ok=True)
REC=f'{P}/music/rec.wav'; B=json.load(open(f'{P}/music/beats.json'))['beats']
T0=B[0]-0.03; END_REC=157.4; SYNC080=103.70
W,H,FPS=1920,1080,30
GRADE='hqdn3d=2:2:4:4,eq=brightness=0.025:contrast=1.06:saturation=1.06,colorbalance=rs=0.02:bs=-0.02'
cat={x['id']:x for x in json.load(open(f'{S}/review/catalog.json'))}
MOV={'G':'V093','PO':'V094','M10':'V091','M9':'V089','M8':'V090','M14':'V096','M15':'V095'}
def src(n): return f"{S}/drive/{cat[MOV.get(n,n)]['path']}"
# (clip, beats, start, fx)  fx: f=Blitz, p=Punch-Zoom, s=Zeitlupe, sync=V080 taktgenau
SECTIONS={
 'intro':(97,[
  ('V066',8,4.0,''),('V064',4,20.0,''),('V066',4,52.0,''),('V069',4,22.0,''),('V068',4,95.0,''),('V069',4,84.0,''),
  ('V068',4,175.0,''),('V069',4,136.0,''),('V074',4,40.0,''),('V074',4,112.0,''),('V083',4,64.0,''),('V067',4,1.0,'p'),
  ('M10',4,9.0,''),('M9',4,40.0,''),('V066',4,210.0,'p'),('V070',2,3.0,''),('V078',2,21.0,''),('V079',2,9.0,''),('V072',2,4.0,''),
  ('M8',2,7.0,''),('V073',2,5.0,''),('V071',2,13.0,''),('V067',2,11.0,''),('V074',2,124.0,''),('V087',2,14.0,''),('V079',2,32.0,''),('V070',2,6.0,''),
  ('V072',1,8.0,''),('V079',1,26.0,''),('V078',1,9.0,''),('V073',1,8.0,''),('V071',1,52.0,''),('V067',1,18.0,''),('V072',1,36.0,''),('V070',1,11.0,''),('V076',1,9.0,'')]),
 'drop1':(60,[
  ('V071',2,72.0,'fp'),('V072',2,52.0,'p'),('V079',2,40.0,''),('V078',2,3.0,'p'),('M10',2,21.0,''),('V071',2,180.0,'p'),
  ('V073',1,2.0,''),('V073',1,6.0,''),('V067',2,5.0,'p'),('V070',2,2.0,''),('V072',2,92.0,'p'),('M15',2,9.0,''),
  ('V071',2,303.0,'p'),('V076',2,23.0,''),('V066',2,245.0,'p'),('M8',2,12.0,''),('V072',2,100.0,'p'),('V074',2,56.0,''),
  ('V079',2,18.0,'p'),('V071',2,140.0,''),('V078',2,14.0,'p'),('V079',2,4.0,''),('V088',2,4.0,'p'),('V072',2,60.0,''),
  ('V071',2,226.0,'p'),('V076',2,33.0,''),('V079',2,36.0,'p'),('V072',2,24.0,''),('V067',2,8.0,'p'),('V087',2,17.0,'p'),('V074',2,8.0,'')]),
 'break':(100,[
  ('G',10,7.0,''),('G',8,19.0,''),('G',8,37.0,''),
  ('PO',8,5.5,''),('PO',6,12.5,''),('PO',4,16.5,''),('PO',4,20.3,''),('PO',4,25.0,''),
  ('M10',4,13.0,''),('M14',4,7.0,''),('V081',4,20.0,''),('M9',4,30.0,''),('M10',4,26.0,''),('V069',4,165.0,'s'),('M15',4,12.5,''),
  ('V080',6,0,'sync'),('V072',2,40.0,''),('V080',2,0,'sync'),('V071',2,250.0,''),
  ('V080',1,0,'sync'),('V079',1,30.0,''),('V080',1,0,'sync'),('V073',1,9.0,''),('V080',1,0,'sync'),('V071',1,95.0,''),('V080',1,0,'sync'),('V072',1,72.0,'')]),
 'final':(57,[
  ('V080',2,0,'fp sync'),('V071',2,78.0,'p'),('V080',2,0,'sync'),('V072',1,46.0,''),('V079',1,42.0,''),('V080',2,0,'sync p'),
  ('M10',2,22.0,''),('V080',2,0,'sync'),('V078',2,22.0,'p'),('V071',1,186.0,''),('V067',1,20.0,''),('V080',2,0,'sync p'),
  ('V074',2,148.0,''),('V080',2,0,'sync'),('V072',2,102.0,'p'),('M15',2,15.0,''),('V080',2,0,'sync p'),('V071',2,236.0,''),
  ('V080',4,0,'sync'),('V076',2,26.0,'p'),('V080',2,0,'sync'),('V088',2,40.0,''),('V079',2,22.0,'p'),('V080',4,0,'sync'),
  ('V071',1,308.0,''),('V072',1,30.0,''),('V080',1,0,'sync'),('V073',1,3.0,''),('V080',2,0,'sync'),('V071',1,190.0,''),('V080',2,0,'sync p')]),
 'end':(0,[('M15',99,17.0,'s')]),
}
def plan():
    shots=[]; k=0
    for name in ['intro','drop1','break','final','end']:
        nb,lst=SECTIONS[name]; tot=sum(s[1] for s in lst)
        if name!='end' and tot!=nb: print('WARN',name,tot,'!=',nb)
        for s in lst: shots.append(s)
    segs=[]; k=0
    for n,nb,p,fx in shots:
        t=B[k]
        if k+nb>=len(B): d=END_REC-t; last=True
        else: d=B[k+nb]-t; last=False
        if 'sync' in fx: p=t-SYNC080
        segs.append(dict(n=n,t=t-T0,rec=t,dur=d,p=p,fx=fx)); k+=nb
        if last: break
    return segs
def geom(n):
    f=src(n); r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:stream_side_data=rotation','-of','json',f],capture_output=True,text=True).stdout
    j=json.loads(r)['streams'][0]; w,h=j['width'],j['height']; rot=0
    for sd in j.get('side_data_list',[]): rot=sd.get('rotation',0)
    if n=='G': return w,h,True  # falsch markiertes Querformat
    if abs(rot)==90: w,h=h,w
    return w,h,False
def seg(j,s):
    n,dur,t0,fx=s['n'],s['dur'],s['p'],s['fx']; out=f"{SEG}/{j:03d}_{n}_{t0:.2f}_{fx.replace(' ','')}.mp4"
    if os.path.exists(out): return out
    w,h,norot=geom(n); spd=0.6 if 's' in fx.split() or fx=='s' else 1.0
    need=dur*spd+0.5
    if h>w:
        v=(f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.10[bg];"
           f"[b]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0")
    else:
        v=f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    v+=f",setpts=(PTS-STARTPTS)/{spd},fps={FPS},{GRADE}"
    if 'p' in fx.replace('sync','').split() or 'p' in fx.replace('sync','').replace(' ',''):
        v+=f",scale=w='trunc({W}*(1+0.14*max(0\\,1-t/0.45))/2)*2':h='trunc({H}*(1+0.14*max(0\\,1-t/0.45))/2)*2':eval=frame,crop={W}:{H}"
    if 'f' in fx.replace('sync',''):
        v+=",fade=t=in:st=0:d=0.28:color=white"
    v+=",format=yuv420p,tpad=stop_mode=clone:stop_duration=3[v]"
    cmd=['ffmpeg','-v','error','-y']+(['-noautorotate'] if norot else [])+['-ss',f'{t0:.3f}','-t',f'{need:.3f}','-i',src(n),'-filter_complex',v,'-map','[v]','-an',
         '-frames:v',str(round((s['t']+dur)*FPS)-round(s['t']*FPS)),'-c:v','libx264','-crf','18','-preset','veryfast',out]
    subprocess.run(cmd,check=True); return out
if __name__=='__main__':
    mode=sys.argv[1]; segs=plan(); end=segs[-1]['t']+segs[-1]['dur']; print('segs',len(segs),'end',round(end,2))
    if mode=='preview':
        th=[]
        for i,s in enumerate(segs):
            f=f"{SEG}/pv_{i}.jpg"; w,h,norot=geom(s['n'])
            subprocess.run(['ffmpeg','-v','error','-y']+(['-noautorotate'] if norot else [])+['-ss',str(s['p']+s['dur']/2),'-i',src(s['n']),'-frames:v','1','-vf','scale=-2:180',f],check=True)
            im=Image.open(f); c=Image.new('RGB',(320,180)); c.paste(im,((320-im.width)//2,0)); d=ImageDraw.Draw(c); d.text((4,4),f"{i} {s['n']} {s['t']:.1f} {s['fx']}",fill='yellow'); th.append(c)
        cols=10; rows=(len(th)+cols-1)//cols; sh=Image.new('RGB',(320*cols,180*rows))
        for i,im in enumerate(th): sh.paste(im,((i%cols)*320,(i//cols)*180))
        sh.save(f'{P}/preview.jpg',quality=80)
    if mode=='render':
        files=[seg(j,s) for j,s in enumerate(segs)]
        lst=f'{SEG}/list.txt'; open(lst,'w').write(''.join(f"file '{f}'\n" for f in files))
        t1=f'{P}/t1.png'; oc.title_png(t1,'Celine & Josef','Die Party · 12. Dezember 2026',0.66)
        t3=f'{P}/t3.png'; oc.title_png(t3,'Celine & Josef','12. Dezember 2026',0.68)
        tl=segs[-1]['t']; t_in=B[8]-T0
        # Originalton V080 (taktgenau) leise unter dem Song, ab dem ersten V080-Shot bis Ende
        first080=min(s['t'] for s in segs if s['n']=='V080'); a080=first080+T0-SYNC080
        fc=(f"[0:v][1:v]overlay=enable='between(t,0.6,{t_in})':format=auto[v1];"
            f"[2:v]fade=t=in:st={tl+0.6}:d=1.0:alpha=1[t3];[v1][t3]overlay=enable='gte(t,{tl+0.6})':format=auto,"
            f"fade=t=in:st=0:d=0.8,fade=t=out:st={end-1.4}:d=1.4,format=yuv420p[v];"
            f"[3:a]atrim={T0}:{END_REC},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st={end-2.5}:d=2.5[m];"
            f"[4:a]atrim={a080},asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=1.5,adelay={int(first080*1000)}|{int(first080*1000)},afade=t=out:st={end-3}:d=2.5[o];"
            f"[m][o]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.2[a]")
        name=f'{OUT}/Party_Celine_und_Josef_12-12-2026.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-loop','1','-i',t1,'-loop','1','-i',t3,'-i',REC,'-i',src('V080'),
            '-filter_complex',fc,'-map','[v]','-map','[a]','-t',str(end),'-c:v','libx264','-b:v','4500k','-preset','slow','-maxrate','6500k','-bufsize','9000k','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart',name],check=True)
        print('ok',name)
