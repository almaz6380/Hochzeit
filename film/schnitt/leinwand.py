import json, os
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageDraw, ImageFont

S = '/tmp/claude-0/s/367810150951/scratchpad'
OUT = '/home/user/Hochzeit/film/leinwand'
os.makedirs(OUT, exist_ok=True)
cat = {x['id']: x for x in json.load(open(f'{S}/review/catalog.json'))}
GV, CG = f'{S}/fonts/GreatVibes-Regular.ttf', f'{S}/fonts/CormorantGaramond%5Bwght%5D.ttf'

def load(pid):
    im = Image.open(f"{S}/drive/{cat[pid]['path']}")
    icc = im.info.get('icc_profile')
    return ImageOps.exif_transpose(im).convert('RGB'), icc

def enhance(im, bright=1.0, contrast=1.04, color=1.05, sharp=45):
    if bright != 1.0: im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=sharp, threshold=3))

def crop_ratio(im, ratio, cx=0.5, cy=0.5):
    w, h = im.size
    if w / h > ratio: nw, nh = round(h * ratio), h
    else: nw, nh = w, round(w / ratio)
    x = min(max(0, round(cx * w - nw / 2)), w - nw); y = min(max(0, round(cy * h - nh / 2)), h - nh)
    return im.crop((x, y, x + nw, y + nh))

def save(im, name, icc=None):
    kw = dict(quality=95, subsampling=0, dpi=(300, 300))
    if icc: kw['icc_profile'] = icc
    im.save(f'{OUT}/{name}.jpg', **kw)
    w, h = im.size
    return name, w, h, round(w / 150 * 2.54), round(h / 150 * 2.54)

# (Datei-Name, Foto, Seitenverhältnis, cx, cy, Bearbeitung)
MOTIVE = [
    ('01_Lichterbaum_am_See_Drohne', 'P087', 3/2, 0.50, 0.50, dict(bright=1.06)),
    ('02_Braut_Portraet_hochkant',   'P075', 2/3, 0.36, 0.50, {}),
    ('03_Haende_mit_Ringen',         'P059', 3/2, 0.50, 0.50, {}),
    ('04_Brautpaar_am_Altar',        'P063', 3/2, 0.58, 0.50, {}),
    ('05_Brautpaar_nah_Kirche_Panorama', 'P052', 16/9, 0.50, 0.50, {}),
    ('06_Kapelle_im_Schnee',         'P009', 3/2, 0.45, 0.50, {}),
    ('07_Torte_Jubel',               'P150', 3/2, 0.40, 0.50, {}),
    ('08_Torte_Lachen',              'P151', 3/2, 0.40, 0.50, {}),
    ('09_Brautstrauss',              'P015', 3/2, 0.55, 0.50, {}),
    ('10_Brautkleid_am_Fenster',     'P005', 3/2, 0.33, 0.50, {}),
    ('11_Hotel_bei_Nacht_Drohne',    'P090', 3/2, 0.60, 0.50, {}),
    ('12_Gruppenfoto_Lichterbaum_Panorama', 'P104', 16/9, 0.50, 0.50, {}),
]
info = []
for name, pid, r, cx, cy, e in MOTIVE:
    im, icc = load(pid)
    im = enhance(crop_ratio(im, r, cx, cy), **e)
    info.append(save(im, name, icc) + (pid,))

def title_layer(size, big, small, y, fb_px, fs_px, band=True):
    W, H = size
    fb = ImageFont.truetype(GV, fb_px); fs = ImageFont.truetype(CG, fs_px)
    try: fs.set_variation_by_name('SemiBold')
    except Exception: pass
    lay = Image.new('RGBA', size, (0, 0, 0, 0))
    if band:
        m = Image.new('L', size, 0)
        ImageDraw.Draw(m).ellipse((W * 0.16, y - fb_px * 0.3, W * 0.84, y + fb_px * 1.95), fill=110)
        lay.paste((0, 0, 0, 255), (0, 0), m.filter(ImageFilter.GaussianBlur(fb_px * 0.45)))
    d = ImageDraw.Draw(lay); bw = d.textlength(big, font=fb); sw = d.textlength(small, font=fs)
    sh = Image.new('RGBA', size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text(((W - bw) / 2, y), big, font=fb, fill=(0, 0, 0, 200)); ds.text(((W - sw) / 2, y + fb_px * 1.25), small, font=fs, fill=(0, 0, 0, 220))
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(fb_px * 0.03)))
    d = ImageDraw.Draw(lay)
    d.text(((W - bw) / 2, y), big, font=fb, fill=(255, 251, 242, 255)); d.text(((W - sw) / 2, y + fb_px * 1.25), small, font=fs, fill=(255, 251, 242, 255))
    return lay

# Gestaltet 1: Lichterbaum (blaue Stunde) mit Schriftzug
im, icc = load('P095')
im = enhance(crop_ratio(im, 3/2, 0.5, 0.5))
W, H = im.size
lay = title_layer((W, H), 'Celine & Josef', '12. DEZEMBER 2026', int(H * 0.66), int(H * 0.11), int(H * 0.035))
im = Image.alpha_composite(im.convert('RGBA'), lay).convert('RGB')
info.append(save(im, '13_Lichterbaum_mit_Namen', icc) + ('P095',))

# Gestaltet 2: Collage 3:2 (90x60 cm bei ~170 dpi)
CW, CH, M, G = 6000, 4000, 150, 50
bg = (248, 243, 235)
col = Image.new('RGB', (CW, CH), bg)
def place(pid, box, cx=0.5, cy=0.5, **e):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    im, _ = load(pid); im = enhance(crop_ratio(im, w / h, cx, cy), **e).resize((w, h), Image.LANCZOS)
    col.paste(im, (x0, y0))
L = round((CH - 2 * M) * 2 / 3)                      # linke Spalte hochkant 2:3
place('P075', (M, M, M + L, CH - M), cx=0.36)
rx0, rx1 = M + L + G, CW - M
top_h = 1800
place('P087', (rx0, M, rx1, M + top_h), bright=1.06)
mid_y0, mid_y1 = M + top_h + G, M + top_h + G + 1280
half = (rx1 - rx0 - G) // 2
place('P059', (rx0, mid_y0, rx0 + half, mid_y1))
place('P150', (rx0 + half + G, mid_y0, rx1, mid_y1), cx=0.40)
d = ImageDraw.Draw(col)
fb = ImageFont.truetype(GV, 330); fs = ImageFont.truetype(CG, 105)
try: fs.set_variation_by_name('Medium')
except Exception: pass
band_y0, band_y1 = mid_y1, CH - M
txt, sub = 'Celine & Josef', '12. DEZEMBER 2026'
bw = d.textlength(txt, font=fb); sw = d.textlength(sub, font=fs)
cxm = (rx0 + rx1) / 2
by = band_y0 + (band_y1 - band_y0 - 330 - 150) / 2 - 20
d.text((cxm - bw / 2, by), txt, font=fb, fill=(120, 30, 40))
d.text((cxm - sw / 2, by + 380), sub, font=fs, fill=(90, 80, 70))
info.append(save(col, '14_Collage_mit_Namen') + ('Collage',))

with open(f'{OUT}/LIES_MICH.txt', 'w') as f:
    f.write('Leinwand-Motive Celine & Josef – druckfertig (JPEG, sRGB, beste Qualität)\n\n')
    f.write('Größte empfohlene Druckgröße bei 150 dpi (für Leinwand mehr als genug; aus Betrachtungsabstand auch größer möglich):\n\n')
    for n, w, h, cw, chh, pid in info:
        f.write(f'{n}.jpg  –  {w} x {h} px  –  bis ca. {cw} x {chh} cm\n')
for n, w, h, cw, chh, pid in info: print(n, w, h, f'{cw}x{chh}cm', pid)
