# Danksagungskarten A6 quer (148x105 mm) + 3 mm Beschnitt, 300 dpi
import json, os, sys
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/367810150951/scratchpad'
OUT='/home/user/Hochzeit/film/danksagungskarten'
src=open(f'{S}/scripts/leinwand2.py').read().split('def save(')[0].replace("os.makedirs(OUT, exist_ok=True)","")
ns={}; exec(src,ns); film, crop_ratio, load = ns['film'], ns['crop_ratio'], ns['load']
GV,CG=ns['GV'],ns['CG']
MM=300/25.4
W,H=round(154*MM),round(111*MM)   # inkl. 3 mm Beschnitt
BL=round(3*MM)
CREAM=(250,246,240); INK=(92,52,44)
QR_URL=sys.argv[1] if len(sys.argv)>1 else None
def font(p,size,w=None):
    f=ImageFont.truetype(p,size)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def ctext(d,y,txt,f,fill,cx=W//2):
    b=d.textbbox((0,0),txt,font=f); d.text((cx-(b[2]-b[0])//2-b[0],y),txt,font=f,fill=fill)
def shadow_text(im,xy,txt,f,fill=(255,255,255),blur=6,alpha=150):
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).text((xy[0]+3,xy[1]+4),txt,font=f,fill=alpha)
    sh=sh.filter(ImageFilter.GaussianBlur(blur))
    im.paste((30,20,15),(0,0),sh); ImageDraw.Draw(im).text(xy,txt,font=f,fill=fill)
def still(name):
    return Image.open(f'/home/user/Hochzeit/film/fotos_aus_videos/{name}.jpg').convert('RGB')

def front_A():   # Lichterbaum, Danke in weiß
    im=film(crop_ratio(load('P087'),W/H,0.5,0.55,1.0).resize((W,H),Image.LANCZOS),bright=1.05)
    f=font(GV,200); t='Danke'; b=ImageDraw.Draw(im).textbbox((0,0),t,font=f)
    shadow_text(im,(round(W*0.20)-(b[2]-b[0])//2-b[0],H-BL-(b[3]-b[1])-120),t,f)
    return im
def front_B():   # Lachen am Altar mit cremefarbenem Band
    im=Image.new('RGB',(W,H),CREAM); ph_h=round(H*0.74)
    ph=crop_ratio(still('04_Lachen_am_Altar'),W/ph_h,0.5,0.42,1.0).resize((W,ph_h),Image.LANCZOS)
    im.paste(ph,(0,0)); d=ImageDraw.Draw(im)
    ctext(d,ph_h+12,'Danke',font(GV,190),INK)
    return im
def front_C():   # Gästekreis von oben
    im=Image.new('RGB',(W,H),CREAM); ph_h=round(H*0.74)
    ph=crop_ratio(still('07_Gaestekreis_von_oben'),W/ph_h,0.45,0.55,1.0).resize((W,ph_h),Image.LANCZOS)
    im.paste(ph,(0,0)); ctext(ImageDraw.Draw(im),ph_h+30,'Danke, dass ihr da wart',font(GV,150),INK)
    return im
def back(qr=None):
    im=Image.new('RGB',(W,H),CREAM); d=ImageDraw.Draw(im)
    textw = W if qr is None else round(W*0.66)
    cx=textw//2 + (0 if qr is None else 40)
    ctext(d,BL+170,'Von Herzen danke',font(GV,150),INK,cx)
    body=['Danke, dass ihr unseren Tag mit uns gefeiert habt –',
          'mit uns gelacht, geweint, getanzt und angestoßen.',
          'Eure Liebe, eure Worte und eure Geschenke haben',
          'den 12. Dezember für uns unvergesslich gemacht.']
    f=font(CG,58,500); y=BL+420
    for l in body: ctext(d,y,l,f,(70,50,45),cx); y+=82
    ctext(d,y+40,'Celine & Josef',font(GV,120),INK,cx)
    if qr is not None:
        import qrcode
        q=qrcode.QRCode(border=1,box_size=10,error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(qr); q.make(fit=True)
        qi=q.make_image(fill_color=INK,back_color=CREAM).convert('RGB').resize((430,430),Image.NEAREST)
        qx=round(W*0.70)+60; qy=(H-430)//2-30
        im.paste(qi,(qx,qy)); ctext(d,qy+450,'Unser Hochzeitsfilm',font(CG,44,600),INK,qx+215)
        d.line([(round(W*0.69),BL+120),(round(W*0.69),H-BL-120)],fill=(200,185,175),width=3)
    return im
def save(im,name):
    im.save(f'{OUT}/{name}.jpg',quality=95,subsampling=0,dpi=(300,300)); return im
fr={'Motiv_A_Lichterbaum':front_A(),'Motiv_B_Lachen_am_Altar':front_B(),'Motiv_C_Gaestekreis':front_C()}
bk=back(QR_URL)
bname='Rueckseite_mit_QR' if QR_URL else 'Rueckseite'
save(bk,bname)
for n,im in fr.items():
    save(im,f'{n}_Vorderseite')
    im.save(f'{OUT}/{n}_Druck.pdf',save_all=True,append_images=[bk],resolution=300)
# Vorschau ohne Beschnitt
pv=Image.new('RGB',(2*900+60,2*640+60),(235,230,225))
for i,im in enumerate(list(fr.values())+[bk]):
    t=im.crop((BL,BL,W-BL,H-BL)).resize((900,640),Image.LANCZOS); pv.paste(t,(20+(i%2)*920,20+(i//2)*660))
pv.save(f'{OUT}/Vorschau_Karten.jpg',quality=88)
print(W,H)
