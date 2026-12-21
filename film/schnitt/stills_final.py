# Video-Standbilder: Zuschnitt -> KI-Hochrechnung (Real-ESRGAN) + Lanczos-Mischung -> warmer Film-Look
import os, sys, glob, subprocess, runpy
from PIL import Image
S='/tmp/claude-0/s/367810150951/scratchpad'
OUT='/home/user/Hochzeit/film/fotos_aus_videos'; os.makedirs(OUT,exist_ok=True)
os.makedirs(f'{S}/stills/crop',exist_ok=True); os.makedirs(f'{S}/stills/up',exist_ok=True)
g=runpy.run_path(f'{S}/scripts/leinwand2.py',run_name='lib') if False else None
# film() / crop_ratio() aus leinwand2.py übernehmen, ohne dessen Hauptteil auszuführen
src=open(f'{S}/scripts/leinwand2.py').read().split('def save(')[0]
src=src.replace("os.makedirs(OUT, exist_ok=True)","")
ns={}; exec(src,ns); film, crop_ratio = ns['film'], ns['crop_ratio']
# (Name, Kandidat, Verhältnis, cx, cy, hfrac, Helligkeit, Zielskalierung)
M=[
 ('01_Ankunft_an_der_Kapelle',       'D11',3/2,0.42,0.5,1.0,1.03,2),
 ('02_Kapelle_und_Berge',            'D09',3/2,0.45,0.5,1.0,1.02,2),
 ('03_Kerze_am_Altar',               'G01',3/2,0.62,0.5,1.0,1.02,3),
 ('04_Lachen_am_Altar',              'G02',3/2,0.50,0.5,1.0,1.02,3),
 ('05_Auszug_aus_der_Kapelle',       'G04',3/2,0.50,0.5,1.0,1.00,3),
 ('06_Jubel_vor_der_Kapelle',        'D08',3/2,0.50,0.5,1.0,1.00,2),
 ('07_Gaestekreis_von_oben',         'D07',3/2,0.50,0.5,1.0,1.00,2),
 ('08_Blaue_Stunde_am_See',          'G03',3/2,0.45,0.5,1.0,1.05,3),
 ('09_Brautpaar_vor_dem_Lichterbaum','D03',3/2,0.50,0.5,1.0,1.04,2),
 ('10_Kuss_unterm_Lichterbaum_4x5',  'D01',4/5,0.48,0.5,1.0,1.04,2),
 ('11_Kuss_am_See',                  'D04',3/2,0.50,0.5,1.0,1.04,2),
 ('12_Umarmung_am_Lichterbaum',      'D05',3/2,0.45,0.5,1.0,1.06,2),
 ('13_Brautpaar_vor_dem_Hotel',      'D06',3/2,0.55,0.5,1.0,1.04,2),
 ('14_Hotel_bei_Nacht',              'D10',3/2,0.50,0.5,1.0,1.04,2),
 ('15_Erster_Tanz',                  'G08',3/2,0.55,0.5,1.0,1.00,3),
 ('16_Erster_Tanz_Lachen',           'G10',3/2,0.40,0.5,1.0,1.00,3),
 ('17_Einzug_mit_Papa_2x3',          'E04',2/3,0.50,0.47,1.0,1.00,5),
 ('18_Einzug_mit_Papa_Tuer_2x3',     'E06',2/3,0.50,0.47,1.0,1.00,5),
 ('19_Einzug_mit_Papa_Gang_2x3',     'E02',2/3,0.50,0.47,1.0,1.00,5),
]
only=sys.argv[1:]
rows=[]
for name,c,ratio,cx,cy,hf,br,sc in M:
    if only and c not in only and name not in only: continue
    im=Image.open(f'{S}/stills/cand/{c}.png').convert('RGB')
    cr=crop_ratio(im,ratio,cx,cy,hf); cp=f'{S}/stills/crop/{c}.png'; cr.save(cp)
    up=f'{S}/stills/up/{c}_x4.png'
    if not os.path.exists(up) or os.path.getmtime(up)<os.path.getmtime(cp):
        subprocess.run(['python3','-I',f'{S}/scripts/upscale.py',cp,up],check=True)
    tw,th=cr.width*sc,cr.height*sc
    E=Image.open(up).resize((tw,th),Image.LANCZOS); L=cr.resize((tw,th),Image.LANCZOS)
    B=Image.blend(E,L,0.45)
    f=film(B,bright=br,grain=0.020)
    for old in glob.glob(f'{OUT}/{name[:3]}*.jpg'): os.remove(old)
    f.save(f'{OUT}/{name}.jpg',quality=94,subsampling=0,dpi=(300,300))
    rows.append((name,tw,th)); print(name,tw,th,flush=True)
