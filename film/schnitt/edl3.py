# Version 2: Bless the Broken Road (gekürzt) -> Rede der Schwester (O-Ton) -> The Climb (komplett)
IN, OUT = (1.0, 1.10, .5, .5, .5, .5), (1.10, 1.0, .5, .5, .5, .5)
L2R, R2L = (1.08, 1.08, .2, .5, .8, .5), (1.08, 1.08, .8, .5, .2, .5)
INU = (1.0, 1.10, .5, .35, .5, .3)

# Teil A: Bless the Broken Road, Beat-Raster (~0.93 s)
PART_A = [
    ('V103', 0.5, 6, dict(spd=0.85)),
    ('V009', 7.0, 6, dict(x=1.0)),
    ('P005', None, 4, dict(x=0.8, kb=IN)),
    ('P015', None, 3, dict(x=0.6, kb=OUT)),
    ('V001', 4.0, 3, {}),
    ('P017', None, 3, dict(kb=L2R)),
    ('V103', 24.0, 5, {}),
    ('V010', 51.0, 5, {}),
    ('V005', 5.0, 3, {}),
    ('P011', None, 3, dict(kb=INU)),
    ('V097', 40.0, 6, {}),
    ('V012', 112.0, 3, {}),
    ('V101', 10.0, 3, {}),
    ('V015', 10.0, 3, {}),
    ('P075', None, 3, dict(kb=IN)),
    ('P057', None, 3, dict(kb=OUT)),
    ('V017', 1.0, 5, {}),
    ('P032', None, 3, dict(kb=IN)),
    ('P059', None, 3, dict(kb=OUT)),
    ('V018', 0.0, 5, {}),
    ('P051', None, 2, dict(kb=IN)),
    ('V019', 2.0, 3, {}),
    ('V099', 60.0, 3, {}),
    ('P036', None, 3, dict(kb=R2L)),
    ('P038', None, 3, dict(kb=IN)),
    ('V023', 3.0, 5, {}),
    ('V021', 1.0, 3, {}),
    ('V109', 15.0, 3, {}),
    ('V022', 28.0, 6, {}),
    ('V121', 5.0, 5, {}),
    ('P068', None, 4, dict(kb=OUT)),
    ('V022', 60.0, 6, dict(spd=0.85)),
    ('V027', 3.0, 3, dict(x=1.0)),
    ('V032', 14.0, 4, {}),
    ('V030', 25.0, 3, {}),
    ('V102', 2.0, 6, {}),
    ('P094', None, 3, dict(kb=IN)),
    ('V033', 4.0, 4, {}),
    ('V037', 10.0, 4, {}),
    ('V040', 40.0, 3, {}),
    ('P104', None, 3, dict(kb=OUT)),
    ('V102', 30.0, 5, {}),
    ('V038', 4.0, 6, dict(spd=0.85)),
    # Reden als Bild-Montage unter der Musik (Quelle V060; crop=(cx, cy, z0, z1))
    ('V060', 168.0, 5, dict(x=1.0, crop=(0.45, 0.55, 1.00, 1.12))),   # Trauzeuge spricht
    ('V060', 204.0, 4, dict(crop=(0.50, 0.55, 1.08, 1.18))),          # Trauzeuge lacht, Paar hört zu
    ('V060', 281.0, 4, dict(crop=(0.45, 0.0, 1.0, 1.06))),          # Trauzeuge erhebt das Glas
    ('V060', 930.0, 4, dict(crop=(0.40, 0.45, 1.00, 1.10))),          # Papa spricht
    ('V060', 1002.0, 5, dict(crop=(0.58, 0.55, 1.10, 1.25))),         # Papa, Celine hört zu
    ('V060', 1138.0, 4, dict(crop=(0.55, 0.55, 1.10, 1.20))),         # Papa zeigt auf Celine
    ('V060', 1338.0, 4, dict(crop=(0.60, 0.52, 1.15, 1.25))),
    ('V060', 740.0, 5, dict(crop=(0.68, 0.52, 1.55, 1.75))),          # Schwester spricht
    ('V060', 749.0, 0, dict(crop=(0.58, 0.55, 1.25, 1.40))),          # Celine steht auf, Umarmung
]

# Teil B: nur der Satz der Schwester mit O-Ton
SPEECH_PIECES = [(888.1, 900.5)]
PART_B = [
    (888.1, 894.3, (0.50, 0.52, 1.40, 1.60)),   # "Ich durfte mit Celine aufwachsen ..."
    (894.3, 900.5, (0.55, 0.55, 1.30, 1.30)),   # Umarmung, Applaus
]

# Teil C: The Climb komplett, Beat-Raster (~0.77 s); beginnt bei Beat 4 (unter dem Applaus)
PART_C = [
    # Intro: Dinner
    ('P123', None, 4, dict(x=1.2, kb=L2R)),
    ('V046', 2.0, 4, {}),
    ('P128', None, 3, dict(kb=IN)),
    ('P130', None, 3, dict(kb=OUT)),
    ('V064', 21.0, 3, {}),
    # Strophe 1: Eröffnungstanz mit Josef
    ('V068', 40.0, 5, {}),
    ('V069', 7.0, 5, {}),
    ('V069', 22.0, 4, {}),
    ('V068', 95.0, 4, {}),
    ('V069', 51.0, 4, {}),
    ('P237', None, 3, dict(kb=IN)),
    ('V069', 84.0, 5, {}),
    ('V069', 100.0, 5, {}),
    ('V123', 110.0, 4, {}),
    ('V068', 200.0, 4, {}),
    ('V069', 165.0, 4, {}),
    # Refrain 1 + Strophe 2: Tanz mit Papa
    ('V075', 2.0, 5, {}),
    ('V075', 25.0, 4, dict(rot=1)),
    ('V074', 8.0, 3, {}),
    ('V075', 40.0, 4, dict(rot=1)),
    ('V075', 80.0, 3, {}),
    ('V075', 96.0, 5, dict(rot=1)),
    ('V074', 76.0, 4, {}),
    ('V075', 110.0, 5, dict(rot=1)),
    ('V114', 50.0, 4, {}),
    ('V075', 125.0, 4, dict(rot=1)),
    ('V075', 146.0, 4, {}),
    ('V075', 170.0, 4, dict(rot=1)),
    ('V074', 112.0, 4, {}),
    ('V075', 190.0, 4, dict(rot=1)),
    # Torte & Party beginnt
    ('V083', 66.0, 5, {}),
    ('P146', None, 3, dict(kb=IN)),
    ('P149', None, 3, dict(kb=OUT)),
    ('P151', None, 3, dict(kb=IN)),
    ('P255', None, 4, dict(kb=IN)),
    ('P264', None, 3, dict(kb=OUT)),
    ('P147', None, 3, dict(kb=IN)),
    ('V067', 1.0, 4, {}),
    ('V070', 3.0, 3, {}),
    ('P139', None, 3, dict(kb=IN)),
    ('P140', None, 3, dict(kb=OUT)),
    ('V079', 9.0, 5, {}),
    ('P142', None, 3, dict(kb=IN)),
    ('V080', 31.0, 4, {}),
    ('P143', None, 3, dict(kb=OUT)),
    ('V073', 5.0, 3, {}),
    ('P144', None, 3, dict(kb=IN)),
    ('V072', 34.0, 4, {}),
    ('P145', None, 3, dict(kb=OUT)),
    ('V078', 3.0, 5, {}),
    # Lauter Refrain: schnelle Party-Schnitte
    ('P153', None, 2, dict(kb=IN)),
    ('V074', 124.0, 2, {}),
    ('P154', None, 2, dict(kb=IN)),
    ('V087', 14.0, 2, {}),
    ('P156', None, 2, dict(kb=OUT)),
    ('V071', 303.0, 2, {}),
    ('P157', None, 2, dict(kb=IN)),
    ('V078', 9.0, 2, {}),
    ('P160', None, 2, dict(kb=OUT)),
    ('V080', 45.0, 2, {}),
    ('P161', None, 2, dict(kb=IN)),
    ('V070', 9.0, 2, {}),
    ('P163', None, 2, dict(kb=OUT)),
    ('V073', 8.0, 2, {}),
    ('P164', None, 2, dict(kb=IN)),
    ('V076', 23.0, 2, {}),
    ('P165', None, 2, dict(kb=OUT)),
    ('V072', 54.0, 2, {}),
    ('P166', None, 2, dict(kb=IN)),
    ('V079', 32.0, 2, {}),
    ('P176', None, 2, dict(kb=OUT)),
    ('V071', 180.0, 2, {}),
    ('P177', None, 3, dict(kb=IN)),
    # Bridge: ruhig, die schönsten Momente
    ('V069', 136.0, 5, {}),
    ('V075', 150.0, 5, {}),
    ('V040', 48.0, 5, {}),
    ('V034', 1.0, 5, {}),
    ('P099', None, 6, dict(kb=OUT)),
    # Letzter Refrain
    ('V079', 26.0, 4, {}),
    ('V074', 140.0, 3, {}),
    ('P158', None, 3, dict(kb=IN)),
    ('V075', 205.0, 3, dict(rot=1)),
    ('P159', None, 3, dict(kb=OUT)),
    ('V069', 168.0, 3, {}),
    ('P167', None, 3, dict(kb=IN)),
    ('V068', 175.0, 3, {}),
    ('P168', None, 3, dict(kb=OUT)),
    ('V078', 18.0, 3, {}),
    ('P170', None, 3, dict(kb=IN)),
    ('V087', 17.0, 3, {}),
    ('P178', None, 3, dict(kb=OUT)),
    ('V079', 40.0, 2, {}),
    # Ende
    ('V038', 10.0, 0, dict(x=1.2, spd=0.8)),
]
