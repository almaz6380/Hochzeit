import json, os, glob
import numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw, ImageFont

S = '/tmp/claude-0/s/367810150951/scratchpad'
OUT = '/home/user/Hochzeit/film/leinwand'
os.makedirs(OUT, exist_ok=True)
cat = {x['id']: x for x in json.load(open(f'{S}/review/catalog.json'))}
GV, CG = f'{S}/fonts/GreatVibes-Regular.ttf', f'{S}/fonts/CormorantGaramond%5Bwght%5D.ttf'
rng = np.random.default_rng(1212)

def load(pid):
    return ImageOps.exif_transpose(Image.open(f"{S}/drive/{cat[pid]['path']}")).convert('RGB')

def crop_ratio(im, ratio, cx=0.5, cy=0.5, hfrac=1.0):
    w, h = im.size; h2 = h * hfrac
    if w / h2 > ratio: nw, nh = round(h2 * ratio), round(h2)
    else: nw, nh = w, round(w / ratio)
    x = min(max(0, round(cx * w - nw / 2)), w - nw); y = min(max(0, round(cy * h - nh / 2)), h - nh)
    return im.crop((x, y, x + nw, y + nh))

def film(im, bright=1.0, grain=0.016, vignette=0.14):
    a = np.asarray(im).astype(np.float32) / 255.0
    a = np.clip(a * bright, 0, 1)
    a = a + 0.35 * (a - a ** 2) * (2 * a - 1)                 # weiche S-Kurve (Mitten etwas Kontrast, Enden weich)
    a = 0.055 + 0.89 * a                                        # matte Schwarz- und Weißpunkte
    lum = a.mean(axis=2, keepdims=True)
    a = lum + (a - lum) * 0.84                                  # leicht entsättigt
    a[..., 0] *= 1.035; a[..., 2] *= 0.935                       # warm
    a[..., 1] *= 1.0 + 0.01 * (1 - lum[..., 0])                  # Schatten minimal oliv/braun
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
    a *= (1 - vignette * np.clip(r - 0.35, 0, 1) ** 1.6 / 0.65 ** 1.6)[..., None]
    g = rng.normal(0, 1, (h // 2 + 1, w // 2 + 1)).astype(np.float32)   # Korn ~2 px groß
    g = np.asarray(Image.fromarray(g).resize((w, h), Image.BILINEAR))
    a += (grain * g * (0.6 + 0.8 * lum[..., 0] * (1 - lum[..., 0]) * 4) / 1.4)[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))

def save(im, name):
    im.save(f'{OUT}/{name}.jpg', quality=95, subsampling=0, dpi=(300, 300))
    w, h = im.size
    return name, w, h, round(w / 150 * 2.54), round(h / 150 * 2.54)

# alte Version entfernen (bleibt in der Git-Historie)
for f in glob.glob(f'{OUT}/*.jpg'):
    if not os.path.basename(f).startswith('Vorschau'): os.remove(f)

# (Name, Foto, Verhältnis, cx, cy, Höhenanteil, Helligkeit)
MOTIVE = [
    ('01_Braut_Portraet_2x3',          'P075', 2/3, 0.36, 0.50, 1.00, 1.00),
    ('02_Brautpaar_am_Altar_2x3',      'P063', 2/3, 0.50, 0.46, 0.92, 1.03),
    ('03_Brautkleid_am_Fenster_2x3',   'P005', 2/3, 0.30, 0.50, 1.00, 1.00),
    ('04_Braut_lacht_4x5',             'P151', 4/5, 0.23, 0.42, 0.82, 1.04),
    ('05_Haende_mit_Ringen_3x2',       'P059', 3/2, 0.50, 0.50, 1.00, 1.00),
    ('06_Lichterbaum_am_See_3x2',      'P087', 3/2, 0.50, 0.50, 1.00, 1.08),
    ('07_Lichterbaum_blaue_Stunde_3x2','P095', 3/2, 0.50, 0.50, 1.00, 1.04),
    ('08_Kapelle_im_Schnee_3x2',       'P009', 3/2, 0.45, 0.50, 1.00, 1.00),
    ('09_Brautstrauss_3x2',            'P015', 3/2, 0.55, 0.50, 1.00, 1.00),
    ('10_Hotel_bei_Nacht_3x2',         'P090', 3/2, 0.60, 0.50, 1.00, 1.05),
]
info = []
for name, pid, r, cx, cy, hf, b in MOTIVE:
    im = film(crop_ratio(load(pid), r, cx, cy, hf), bright=b)
    info.append(save(im, name)); print(info[-1], flush=True)

# 11: Lichterbaum blaue Stunde mit Namen
im = film(crop_ratio(load('P095'), 3/2), bright=1.04)
W, H = im.size
fb = ImageFont.truetype(GV, int(H * 0.11)); fs = ImageFont.truetype(CG, int(H * 0.034))
try: fs.set_variation_by_name('SemiBold')
except Exception: pass
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
m = Image.new('L', (W, H), 0); y = int(H * 0.66)
ImageDraw.Draw(m).ellipse((W * 0.18, y - H * 0.03, W * 0.82, y + H * 0.22), fill=100)
lay.paste((20, 10, 5, 255), (0, 0), m.filter(ImageFilter.GaussianBlur(H * 0.05)))
d = ImageDraw.Draw(lay)
big, small = 'Celine & Josef', '12. DEZEMBER 2026'
bw, sw = d.textlength(big, font=fb), d.textlength(small, font=fs)
d.text(((W - bw) / 2, y), big, font=fb, fill=(255, 246, 232, 255))
d.text(((W - sw) / 2, y + H * 0.14), small, font=fs, fill=(255, 246, 232, 235))
info.append(save(Image.alpha_composite(im.convert('RGBA'), lay).convert('RGB'), '11_Lichterbaum_mit_Namen_3x2')); print(info[-1])

# 12: Collage 3:2 im Film-Look
CW, CH, M, G = 6000, 4000, 150, 50
col = Image.new('RGB', (CW, CH), (246, 240, 230))
def place(pid, box, cx=0.5, cy=0.5, b=1.0, hf=1.0):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    im = crop_ratio(load(pid), w / h, cx, cy, hf).resize((w, h), Image.LANCZOS)
    col.paste(film(im, bright=b, vignette=0.08), (x0, y0))
L = round((CH - 2 * M) * 2 / 3)
place('P075', (M, M, M + L, CH - M), cx=0.36)
rx0, rx1 = M + L + G, CW - M
place('P087', (rx0, M, rx1, M + 1800), b=1.08)
my0, my1 = M + 1800 + G, M + 1800 + G + 1280
half = (rx1 - rx0 - G) // 2
place('P059', (rx0, my0, rx0 + half, my1))
place('P151', (rx0 + half + G, my0, rx1, my1), cx=0.24, cy=0.33, b=1.04, hf=0.72)
d = ImageDraw.Draw(col)
fb = ImageFont.truetype(GV, 330); fs = ImageFont.truetype(CG, 105)
try: fs.set_variation_by_name('Medium')
except Exception: pass
bw, sw = d.textlength(big, font=fb), d.textlength(small, font=fs)
cxm = (rx0 + rx1) / 2; by = my1 + (CH - M - my1 - 480) / 2 - 20
d.text((cxm - bw / 2, by), big, font=fb, fill=(110, 45, 40))
d.text((cxm - sw / 2, by + 380), small, font=fs, fill=(100, 88, 75))
info.append(save(col, '12_Collage_mit_Namen_3x2')); print(info[-1])

with open(f'{OUT}/LIES_MICH.txt', 'w') as f:
    f.write('Leinwand-Motive Celine & Josef – warmer Film-Look, druckfertig (JPEG, sRGB)\n\n')
    f.write('Formate: 2x3 = Hochformat (z. B. 40x60), 4x5 = Hochformat (z. B. 40x50), 3x2 = Querformat (z. B. 60x40, 90x60)\n')
    f.write('Dreier-Set nebeneinander: 01 + 02 + 03 (alle 2x3 hochkant)\n\n')
    f.write('Größte empfohlene Druckgröße bei 150 dpi (Leinwand verträgt aus Betrachtungsabstand auch etwas mehr):\n\n')
    for n, w, h, cw, chh in info:
        f.write(f'{n}.jpg  –  {w} x {h} px  –  bis ca. {cw} x {chh} cm\n')
