# Fotobuch 30x30 cm, 3 mm Beschnitt, 300 dpi
import os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageOps
from concurrent.futures import ProcessPoolExecutor
S='/tmp/claude-0/s/367810150951/scratchpad'; PG=f'{S}/buch/pages'
OUT='/home/user/Hochzeit/film/fotobuch'
src=open(f'{S}/scripts/leinwand2.py').read().split('def save(')[0].replace("os.makedirs(OUT, exist_ok=True)","")
ns={}; exec(src,ns); film, crop_ratio, load = ns['film'], ns['crop_ratio'], ns['load']
GV,CG=ns['GV'],ns['CG']
Image.MAX_IMAGE_PIXELS=None
MM=300/25.4; P=round(306*MM); BL=round(3*MM)          # 3614 px
M=BL+round(17*MM); G=round(5*MM)                     # Rand, Abstand
IW=P-2*M
CREAM=(250,246,240); INK=(92,52,44); GREY=(120,100,92)
def font(p,size,w=None):
    f=ImageFont.truetype(p,size)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def get(k):
    if k.startswith('V:'): return Image.open(f'/home/user/Hochzeit/film/fotos_aus_videos/{k[2:]}.jpg').convert('RGB'), True
    return load(k), False
def ph(spec,w,h):
    k,cx,cy=(spec+(0.5,0.5))[:3] if isinstance(spec,tuple) else (spec,0.5,0.5)
    im,done=get(k); im=crop_ratio(im,w/h,cx,cy,1.0).resize((w,h),Image.LANCZOS)
    return im if done else film(im)
def ctext(d,y,txt,f,fill=INK,cx=P//2):
    b=d.textbbox((0,0),txt,font=f); d.text((cx-(b[2]-b[0])//2-b[0],y),txt,font=f,fill=fill)
def page(): return Image.new('RGB',(P,P),CREAM)
def caption(im,txt,y=None):
    d=ImageDraw.Draw(im); ctext(d,y if y else P-M+40,txt,font(CG,64,400),GREY)
def title(im,txt,y):
    ctext(ImageDraw.Draw(im),y,txt,font(GV,200))
# ---------- Vorlagen ----------
def L_full(a,cap=None,ttl=None):
    im=ph(a,P,P)
    if ttl:
        from PIL import ImageFilter
        f=font(GV,260); d=ImageDraw.Draw(im); b=d.textbbox((0,0),ttl,font=f); x=(P-(b[2]-b[0]))//2-b[0]; y=P-M-420
        sh=Image.new('L',(P,P),0); ImageDraw.Draw(sh).text((x+5,y+6),ttl,font=f,fill=170); sh=sh.filter(ImageFilter.GaussianBlur(12))
        im.paste((25,15,10),(0,0),sh); d.text((x,y),ttl,font=f,fill=(255,255,255))
    return im
def L_single(a,ratio=3/2,cap=None,ttl=None):
    im=page(); w=IW; h=round(w/ratio)
    if h>IW-(300 if ttl else 0): h=IW-(300 if ttl else 0); w=round(h*ratio)
    y=(P-h)//2+(150 if ttl else 0); im.paste(ph(a,w,h),((P-w)//2,y))
    if ttl: title(im,ttl,y-330)
    if cap: caption(im,cap,y+h+50)
    return im
def L_stack2(a,b,cap=None):
    im=page(); h=(IW-G)//2
    im.paste(ph(a,IW,h),(M,M)); im.paste(ph(b,IW,h),(M,M+h+G))
    if cap: caption(im,cap)
    return im
def L_three(a,b,c,cap=None):
    im=page(); h=(IW-G)//2; w2=(IW-G)//2
    im.paste(ph(a,IW,h),(M,M)); im.paste(ph(b,w2,h),(M,M+h+G)); im.paste(ph(c,w2,h),(M+w2+G,M+h+G))
    if cap: caption(im,cap)
    return im
def L_grid(items,cols,rows,cap=None):
    im=page(); w=(IW-(cols-1)*G)//cols; h=(IW-(rows-1)*G)//rows
    for i,a in enumerate(items): im.paste(ph(a,w,h),(M+(i%cols)*(w+G),M+(i//cols)*(h+G)))
    if cap: caption(im,cap)
    return im
def L_row(items,ratio=2/3,ttl=None,cap=None):
    im=page(); n=len(items); w=(IW-(n-1)*G)//n; h=round(w/ratio)
    y=(P-h)//2+(120 if ttl else 0)
    for i,a in enumerate(items): im.paste(ph(a,w,h),(M+i*(w+G),y))
    if ttl: title(im,ttl,y-330)
    if cap: caption(im,cap,y+h+50)
    return im
def L_text(lines,small=None,img=None):
    im=page(); d=ImageDraw.Draw(im); y=P//2-(480 if img else 350)
    for t,sz,fn in lines: ctext(d,y,t,font(fn,sz,500 if fn==CG else None)); y+=sz+90
    if img:
        w=round(IW*0.62); h=round(w/1.5); im.paste(ph(img,w,h),((P-w)//2,y+60))
    return im
# ---------- Seiten ----------
PAGES=[
 ('L_text',dict(lines=[('Celine & Josef',300,GV),('12. DEZEMBER 2026',90,CG)],img=('P009',0.5,0.5))),
 ('L_full',dict(a=('P005',0.42,0.5),ttl='Der Morgen')),
 ('L_grid',dict(items=['P015','P017','P018',('P002',0.5,0.45)],cols=2,rows=2)),
 ('L_full',dict(a='V:02_Kapelle_und_Berge',ttl='Die Kapelle')),
 ('L_three',dict(a=('P010',0.5,0.55),b=('P195',0.5,0.45),c=('P012',0.5,0.5))),
 ('L_stack2',dict(a=('V:01_Ankunft_an_der_Kapelle',0.42,0.5),b=('P021',0.45,0.55))),
 ('L_row',dict(items=['V:18_Einzug_mit_Papa_Tuer_2x3','V:19_Einzug_mit_Papa_Gang_2x3','V:17_Einzug_mit_Papa_2x3'],ttl='Mit Papa zum Altar')),
 ('L_three',dict(a=('P023',0.5,0.45),b=('P052',0.55,0.35),c=('P057',0.35,0.45))),
 ('L_full',dict(a=('P075',0.45,0.45))),
 ('L_grid',dict(items=[('P059',0.6,0.5),('P033',0.55,0.5),('P032',0.5,0.5),('P041',0.45,0.5)],cols=2,rows=2)),
 ('L_single',dict(a=('V:04_Lachen_am_Altar',0.5,0.45),ratio=4/5)),
 ('L_grid',dict(items=[('P051',0.5,0.4),('P078',0.5,0.4),('P080',0.4,0.4),('P083',0.5,0.4)],cols=2,rows=2)),
 ('L_three',dict(a=('P063',0.5,0.5),b=('P029',0.5,0.4),c=('P048',0.5,0.5))),
 ('L_stack2',dict(a='V:05_Auszug_aus_der_Kapelle',b='V:06_Jubel_vor_der_Kapelle')),
 ('L_full',dict(a=('V:07_Gaestekreis_von_oben',0.45,0.5))),
 ('L_stack2',dict(a=('P068',0.5,0.6),b=('P070',0.5,0.5))),
 ('L_full',dict(a=('P086',0.5,0.5),ttl='Am See')),
 ('L_row',dict(items=[('V:10_Kuss_unterm_Lichterbaum_4x5',0.5,0.5),('P093',0.5,0.5)],ratio=2/3)),
 ('L_stack2',dict(a=('V:11_Kuss_am_See',0.5,0.55),b=('V:12_Umarmung_am_Lichterbaum',0.45,0.55))),
 ('L_grid',dict(items=[('P096',0.5,0.6),('P099',0.5,0.6),('P101',0.5,0.6),('P108',0.5,0.6)],cols=2,rows=2)),
 ('L_single',dict(a=('P104',0.5,0.6),ratio=3/2,ttl='Alle zusammen')),
 ('L_three',dict(a=('V:08_Blaue_Stunde_am_See',0.5,0.55),b=('P095',0.55,0.5),c=('P107',0.4,0.5))),
 ('L_full',dict(a=('V:14_Hotel_bei_Nacht',0.5,0.5),ttl='Das Fest')),
 ('L_grid',dict(items=[('P092',0.5,0.5),('P114',0.55,0.5),('P117',0.45,0.5),('P122',0.5,0.5)],cols=2,rows=2)),
 ('L_three',dict(a=('P124',0.5,0.6),b=('P118',0.5,0.6),c=('P123',0.5,0.5))),
 ('L_grid',dict(items=[('P127',0.5,0.5),('P128',0.4,0.5),('P133',0.4,0.5),('P134',0.6,0.5)],cols=2,rows=2)),
 ('L_grid',dict(items=[('P146',0.5,0.45),('P148',0.5,0.45),('P150',0.5,0.45),('P151',0.4,0.45)],cols=2,rows=2,cap='Die Torte')),
 ('L_grid',dict(items=[('P264',0.5,0.4),('P265',0.5,0.4),('P268',0.5,0.4),('P271',0.5,0.4)],cols=2,rows=2)),
 ('L_stack2',dict(a=('V:15_Erster_Tanz',0.5,0.45),b=('V:16_Erster_Tanz_Lachen',0.5,0.45),cap='Unser erster Tanz')),
 ('L_full',dict(a=('P154',0.5,0.35))),
 ('L_grid',dict(items=[('P153',0.5,0.4),('P156',0.4,0.4),('P160',0.4,0.4),('P161',0.5,0.4),('P164',0.4,0.4),('P171',0.5,0.4)],cols=3,rows=2)),
 ('L_three',dict(a=('P182',0.5,0.38),b=('P170',0.42,0.45),c=('P180',0.47,0.4))),
 ('L_stack2',dict(a=('P178',0.5,0.45),b=('P126',0.5,0.5))),
 ('L_text',dict(lines=[('Danke',300,GV),('für den schönsten Tag unseres Lebens',80,CG)],img=('V:09_Brautpaar_vor_dem_Lichterbaum',0.5,0.5))),
]
def make(i):
    fn,kw=PAGES[i]; im=globals()[fn](**kw)
    p=f'{PG}/s{i+1:02d}.jpg'; im.save(p,quality=88,subsampling=0,dpi=(300,300)); return p
def cover():
    im=page(); h=round(P*0.74)
    im.paste(ph(('P087',0.5,0.58),P,h),(0,0)); d=ImageDraw.Draw(im)
    ctext(d,h+90,'Celine & Josef',font(GV,260)); ctext(d,h+470,'12. DEZEMBER 2026',font(CG,84,500))
    im.save(f'{OUT}/Cover_vorne_30x30.jpg',quality=92,subsampling=0,dpi=(300,300))
if __name__=='__main__':
    sel=[int(a)-1 for a in sys.argv[1:] if a.isdigit()] or ([] if 'cover' in sys.argv else list(range(len(PAGES))))
    if sel:
        with ProcessPoolExecutor(2) as ex: print(list(ex.map(make,sel))[-1])
    if not sys.argv[1:] or 'cover' in sys.argv: cover()
    print(len(PAGES),'Seiten')
