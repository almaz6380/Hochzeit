# Pick sharpest frame within a window around each chosen moment
import json, subprocess, sys, os, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/367810150951/scratchpad'
cat={x['id']:x for x in json.load(open(f'{S}/review/catalog.json'))}
M=[ # name, vid, t, halfwindow, region (x0,y0,x1,y1 rel) for sharpness
 ('D01','V033',6.5,0.8,None),('D02','V033',1.0,0.8,None),('D03','V033',14,0.8,None),
 ('D04','V034',9,1.2,None),('D05','V037',9,1.0,None),('D06','V037',16,1.0,None),
 ('D07','V022',64,3.0,None),('D08','V022',20,1.5,None),('D09','V009',15,1.0,None),
 ('D10','V038',9,1.0,None),('D11','V010',54,1.0,None),
 ('G01','V018',3.0,0.7,None),('G02','V018',0.6,0.6,None),('G03','V040',70,3.0,None),
 ('G04','V023',9,1.2,None),('G05','V083',76,1.5,None),('G06','V083',69,1.2,None),
 ('G07','V068',110,3.0,None),('G08','V069',100,2.0,None),('G09','V069',148,2.0,None),
 ('G10','V069',172,2.0,None),('G11','V069',10,2.0,None),('G12','V074',60,3.0,None),
 ('E01','V097',42,1.0,None),('E02','V097',51,1.0,None),('E03','V097',57.5,1.0,None),('E04','V097',62,1.0,None),('E05','V097',70,1.0,None),('E06','V097',45,1.0,None),
]
only=sys.argv[1:]
def lapvar(a):
    a=a.astype(np.float32)
    l=4*a[1:-1,1:-1]-a[:-2,1:-1]-a[2:,1:-1]-a[1:-1,:-2]-a[1:-1,2:]
    return float(l.var())
def do(m):
    name,vid,t,hw,reg=m
    src=f"{S}/drive/{cat[vid]['path']}"
    d=f'{S}/stills/cand/{name}'; os.makedirs(d,exist_ok=True)
    for f in os.listdir(d): os.remove(f'{d}/{f}')
    a=max(0,t-hw)
    subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',src,'-t',str(2*hw),'-q:v','3',f'{d}/f%04d.jpg'],check=True)
    best=None
    for f in sorted(os.listdir(d)):
        im=Image.open(f'{d}/{f}').convert('L')
        im=im.resize((im.width//2,im.height//2),Image.BILINEAR)
        v=lapvar(np.asarray(im))
        if best is None or v>best[0]: best=(v,f)
    fps=30
    # extract the best as lossless png
    idx=int(best[1][1:5])-1
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()
    n,dn=r.split(',')[0].split('\n')[0].split('/'); fps=float(n)/float(dn)
    tb=a+idx/fps
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{tb:.4f}','-i',src,'-frames:v','1',f'{S}/stills/cand/{name}.png'],check=True)
    import shutil; shutil.rmtree(d)
    return name,vid,round(tb,2),round(best[0],1)
L=[m for m in M if not only or m[0] in only]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(do,L): print(*r,flush=True)
