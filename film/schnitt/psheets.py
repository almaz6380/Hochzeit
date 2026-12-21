import json, sys
from PIL import Image, ImageOps, ImageDraw
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/367810150951/scratchpad'
C=json.load(open(f'{S}/review/catalog.json'))
which=sys.argv[1]  # 'main' or 'box'
P=[x for x in C if x['type']=='photo' and ((which=='box')==x['path'].startswith('trauzeit'))]
P.sort(key=lambda x:x['local'])
T=300; cols=8; per=40
def th(x):
    im=Image.open(f"{S}/drive/{x['path']}"); im.draft('RGB',(T*2,T*2)); im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((T,T)); return im
with ThreadPoolExecutor(4) as ex: ths=list(ex.map(th,P))
for s in range(0,len(P),per):
    o=Image.new('RGB',(cols*T,((min(per,len(P)-s)+cols-1)//cols)*(T+18)),(30,30,30)); d=ImageDraw.Draw(o)
    for i in range(s,min(s+per,len(P))):
        k=i-s; x=(k%cols)*T; y=(k//cols)*(T+18); im=ths[i]
        o.paste(im,(x+(T-im.width)//2,y+(T-im.height)//2)); d.text((x+4,y+T+2),f"{P[i]['id']} {P[i]['local'][11:16]}",fill=(255,255,0))
    o.save(f'{S}/buch/{which}_{s//per:02d}.jpg',quality=82)
print(len(P))
