# Schnittliste Hochzeitsfilm Celine & Josef
# (id, in_sekunde | None für Foto, beats, opts)
# opts: x = Überblendung in diese Einstellung (s), spd = Tempo (0.8 = Zeitlupe), kb = Ken-Burns (z0,z1,px0,py0,px1,py1)

IN, OUT = (1.0, 1.10, .5, .5, .5, .5), (1.10, 1.0, .5, .5, .5, .5)
L2R, R2L = (1.08, 1.08, .2, .5, .8, .5), (1.08, 1.08, .8, .5, .2, .5)
INU, IND = (1.0, 1.10, .5, .35, .5, .3), (1.0, 1.10, .5, .6, .5, .65)

SHOTS = [
    # ---------- Bless the Broken Road ----------
    # Intro: Schnee, Kirche, Kleid
    ('V103', 0.5, 8, dict(spd=0.85)),            # Drohne Kirche im Schnee (Titel)
    ('V009', 7.0, 8, dict(x=1.0)),               # Drohne Kapelle steigt auf
    ('P005', None, 4, dict(x=0.8, kb=IN)),       # Kleid am Fenster
    ('P015', None, 4, dict(x=0.6, kb=OUT)),      # Brautstrauß
    # Getting ready & Ankunft
    ('V001', 4.0, 4, {}),                        # Mädels stoßen an
    ('P017', None, 4, dict(kb=L2R)),             # Mädels Küche
    ('V103', 24.0, 6, {}),                       # Auto fährt vor (Drohne)
    ('V010', 52.0, 6, {}),                       # Braut steigt aus
    ('V005', 5.0, 4, {}),                        # Gäste gehen in die Kirche
    ('P011', None, 4, dict(kb=INU)),             # Kirche innen
    ('V097', 40.0, 8, {}),                       # Einzug Braut mit Vater
    # Trauung
    ('V012', 112.0, 4, {}),                      # Braut am Altar, Schleier
    ('V101', 10.0, 4, {}),                       # Brautpaar von hinten
    ('V015', 10.0, 4, {}),                       # Priester
    ('P075', None, 4, dict(kb=IN)),              # Braut Nahaufnahme
    ('P057', None, 4, dict(kb=OUT)),             # Brautpaar Gesichter
    ('V017', 1.0, 6, {}),                        # Eheversprechen
    ('P032', None, 4, dict(kb=IN)),              # Ringtausch
    ('P059', None, 4, dict(kb=OUT)),             # Hände mit Ringen
    ('V018', 0.0, 6, {}),                        # Brautpaar lacht
    ('P051', None, 3, dict(kb=IN)),              # Sänger
    ('V019', 2.0, 3, {}),                        # Sänger Video
    ('V099', 60.0, 4, {}),                       # Schleier
    ('P036', None, 4, dict(kb=R2L)),             # Unterschrift
    ('P038', None, 4, dict(kb=IN)),              # Unterschrift Bräutigam
    # Auszug & Gratulation
    ('V023', 3.0, 6, {}),                        # Paar kommt raus
    ('V021', 1.0, 4, {}),                        # Gäste jubeln
    ('V109', 15.0, 4, {}),                       # Auszug (hochkant)
    ('V022', 28.0, 8, {}),                       # Drohne Gratulation von oben
    ('V121', 5.0, 6, {}),                        # Brautpaar im Schnee (hochkant)
    ('P068', None, 6, dict(kb=OUT)),             # Gruppenfoto Drohne
    ('V022', 60.0, 15, dict(spd=0.85)),          # Drohne steigt hoch
    # ---------- The Climb ----------
    ('V027', 3.0, 6, dict(x=1.5)),               # Ankunft Location
    ('V032', 14.0, 8, {}),                       # Steg im Sonnenuntergang
    ('V028', 23.0, 4, {}),                       # Terrasse
    ('V030', 25.0, 4, {}),                       # Feuer & Gäste
    ('P084', None, 4, dict(kb=L2R)),             # See blaue Stunde
    ('V102', 2.0, 8, {}),                        # Drohne: Paar unterm Lichterbaum
    ('P094', None, 4, dict(kb=IN)),              # Paar am Baum (Foto)
    ('V033', 4.0, 6, {}),                        # Drohne Paar am Baum
    ('P096', None, 4, dict(kb=OUT)),             # Paar mit Familie am Baum
    ('V037', 10.0, 6, {}),                       # Drohne kreist
    ('V040', 40.0, 4, {}),                       # Paar am Baum, See
    ('P104', None, 4, dict(kb=OUT)),             # Großes Gruppenfoto
    ('P107', None, 4, dict(kb=IN)),              # Christbaumkugeln
    ('V102', 30.0, 8, {}),                       # Drohne zieht weg -> Hotel
    ('V038', 4.0, 6, {}),                        # Hotel beleuchtet
    ('V039', 14.0, 4, {}),                       # Feuerschalen von oben
    ('P122', None, 3, dict(kb=IN)),              # Rentiere
    ('P123', None, 3, dict(kb=L2R)),             # Tafel Kerzen
    ('V046', 2.0, 5, {}),                        # Lange Tafel
    # Dinner
    ('V045', 6.0, 4, {}),                        # Empfang
    ('P128', None, 3, dict(kb=IN)),
    ('P130', None, 3, dict(kb=OUT)),
    ('V064', 21.0, 4, {}),                       # Tisch lacht
    ('V055', 0.0, 3, {}),                        # Essen
    ('V051', 0.5, 3, {}),                        # Fotostreifen Celine & Josef
    ('P131', None, 3, dict(kb=IN)),
    ('V060', 1000.0, 4, {}),                     # Rede
    ('P133', None, 3, dict(kb=OUT)),
    ('V058', 104.0, 4, {}),
    ('P136', None, 4, dict(kb=R2L)),             # Saal
    # Eröffnungstanz & Torte
    ('V069', 7.0, 6, {}),
    ('V074', 163.0, 4, {}),
    ('V069', 81.0, 6, {}),
    ('V069', 95.0, 4, {}),
    ('V083', 66.0, 5, {}),                       # Torte
    ('P146', None, 3, dict(kb=IN)),
    ('P151', None, 3, dict(kb=OUT)),
    ('P255', None, 4, dict(kb=IN)),              # Wunderkerzen-Torte
    # Party (Finale, schnelle Schnitte)
    ('V079', 9.0, 4, {}),
    ('V067', 1.0, 2, {}),
    ('P153', None, 2, dict(kb=IN)),
    ('V070', 3.0, 2, {}),
    ('P154', None, 2, dict(kb=IN)),
    ('V073', 5.0, 2, {}),
    ('P156', None, 2, dict(kb=OUT)),
    ('V080', 31.0, 2, {}),
    ('P157', None, 2, dict(kb=IN)),
    ('V074', 124.0, 2, {}),
    ('P160', None, 2, dict(kb=OUT)),
    ('V087', 14.0, 2, {}),
    ('P166', None, 2, dict(kb=IN)),
    ('V072', 34.0, 2, {}),
    ('P176', None, 2, dict(kb=OUT)),
    ('V079', 26.0, 3, {}),
    # Ende
    ('V038', 10.0, 0, dict(x=1.2, spd=0.8)),     # Drohne Hotel Abschied (bis Ende)
]
