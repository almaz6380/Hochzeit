# 3x3 Bilderwand: 9 Motive, Schwarz-Weiß, 2:3 hochkant (20x30 cm @300dpi)
import json, numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw
S='/tmp/claude-0/s/367810150951/scratchpad'; OUT='/home/user/Hochzeit/film/bilderwand'
cat={x['id']:x for x in json.load(open(f'{S}/review/catalog.json'))}
FV='/home/user/Hochzeit/film/fotos_aus_videos'; LW='/home/user/Hochzeit/film/leinwand'
TW,TH=2400,3600
rng=np.random.default_rng(9)
# (Name, Quelle, cx, cy, Höhenanteil)
M=[('1_Kapelle_im_Schnee','P009',0.33,0.5,1.0),
   ('2_Brautpaar_am_See','P086',0.50,0.5,1.0),
   ('3_Einzug_mit_Papa',f'{FV}/18_Einzug_mit_Papa_Tuer_2x3.jpg',0.5,0.5,1.0),
   ('4_Braut','P075',0.24,0.5,1.0),
   ('5_Haende','P059',0.47,0.5,1.0),
   ('6_Am_Altar','P063',0.52,0.52,0.9),
   ('7_Kuss_unterm_Lichterbaum',f'{FV}/10_Kuss_unterm_Lichterbaum_4x5.jpg',0.5,0.5,1.0),
   ('8_Brautstrauss','P015',0.52,0.5,1.0),
   ('9_Erster_Tanz',f'{LW}/13_Eroeffnungstanz_Leuchtstaebe_4x5.jpg',0.38,0.55,0.86)]
def load(s):
    p=s if s.startswith('/') else f"{S}/drive/{cat[s]['path']}"
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')
def crop(im,cx,cy,hf,r=2/3):
    w,h=im.size; h2=h*hf
    if w/h2>r: nw,nh=round(h2*r),round(h2)
    else: nw,nh=w,round(w/r)
    x=min(max(0,round(cx*w-nw/2)),w-nw); y=min(max(0,round(cy*h-nh/2)),h-nh)
    return im.crop((x,y,x+nw,y+nh))
def bw(im):
    a=np.asarray(im).astype(np.float32)/255
    L=a[...,0]*0.38+a[...,1]*0.47+a[...,2]*0.15
    lo,hi=np.percentile(L,0.6),np.percentile(L,99.6); L=np.clip((L-lo)/(hi-lo+1e-6),0,1)
    m=np.median(L); g=np.log(0.46)/np.log(max(min(m,0.85),0.12)); L=L**(0.5*g+0.5)   # Mitten angleichen
    L=L+0.28*(L-L**2)*(2*L-1)                                                      # S-Kurve
    L=0.03+0.95*L
    img=Image.fromarray((L*255).astype(np.uint8))
    img=img.filter(ImageFilter.UnsharpMask(radius=40,percent=18,threshold=0))      # Klarheit
    return img
for n,s,cx,cy,hf in M:
    im=crop(load(s),cx,cy,hf); src=im.size
    g=bw(im).resize((TW,TH),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.5,percent=45,threshold=2))
    a=np.asarray(g).astype(np.float32)/255
    gr=rng.normal(0,1,(TH//2,TW//2)).astype(np.float32); gr=np.asarray(Image.fromarray(gr).resize((TW,TH),Image.BILINEAR))
    a=np.clip(a+0.014*gr*(0.4+2.4*a*(1-a)),0,1)
    out=Image.fromarray((a*255+0.5).astype(np.uint8)).convert('RGB')
    out.save(f'{OUT}/{n}.jpg',quality=95,subsampling=0,dpi=(300,300)); print(n,src)
# Vorschau: Rahmen mit Passepartout auf Wand
FW,FH,BD,MAT=300,400,14,48  # px je Rahmen (30x40), Ausschnitt 20x30
gap=50; W=3*FW+2*gap+240; H=3*FH+2*gap+200
wall=Image.new('RGB',(W,H),(236,233,228)); d=ImageDraw.Draw(wall)
for i,(n,*_) in enumerate(M):
    x=120+(i%3)*(FW+gap); y=100+(i//3)*(FH+gap)
    sh=Image.new('L',(FW+30,FH+30),0); ImageDraw.Draw(sh).rectangle((15,15,FW+15,FH+15),fill=90); sh=sh.filter(ImageFilter.GaussianBlur(9))
    wall.paste((150,148,144),(x-9,y-5),sh)
    d.rectangle((x,y,x+FW,y+FH),fill=(22,22,22)); d.rectangle((x+BD,y+BD,x+FW-BD,y+FH-BD),fill=(250,249,246))
    pw,ph=200,300; px=x+(FW-pw)//2; py=y+(FH-ph)//2
    wall.paste(Image.open(f'{OUT}/{n}.jpg').resize((pw,ph),Image.LANCZOS),(px,py))
    d.line((px-1,py-1,px+pw,py-1),fill=(205,203,198),width=2)
wall.save(f'{OUT}/Vorschau_Bilderwand.jpg',quality=92)
