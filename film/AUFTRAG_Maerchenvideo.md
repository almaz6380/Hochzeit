# Auftrag: animiertes Märchen-Hochzeitsvideo (für eine neue Sitzung in der Umgebung „Fal-kie“)

Bitte erstelle für Celine & Josef ein kurzes animiertes Hochzeitsvideo (ca. 30–45 Sekunden) aus ihren eigenen Hochzeitsfotos.
Die Hochzeit war am 12.12.2026: Kapelle im Schnee, danach Fotos am zugefrorenen See unter einem leuchtenden Christbaum, dann die Feier im Hotel.
Das Brautpaar ist einverstanden, dass die unten genannten Fotos an kie.ai hochgeladen werden.

## Stil
- Märchenhafter, handgemalter 2D-Zeichentrickfilm-Look im Stil klassischer Prinzessinnenfilme: große ausdrucksstarke Augen, Glitzer, magische Schneeflocken, warmes, weiches Licht, verträumte Pastelltöne.
- KEINE echten Disney-Figuren, keine Logos, kein Text im Bild. Das Wort „Disney“ nicht in Prompts verwenden, sondern den Stil beschreiben.
- Die Personen müssen erkennbar bleiben: Gesichter, Frisuren, Brautkleid, beiger Anzug von Josef, Pose und Bildaufbau beibehalten.

Bewährter Prompt (für die Bildbearbeitung):
> Transform this photo into a hand-painted classic 2D fairy-tale animated movie still: storybook princess style, big expressive eyes, soft glowing warm light, sparkling glitter and magical snowflakes, dreamy pastel colors, elegant flowing lines. Keep the same people, faces, hairstyles, outfits, wedding dress, pose and composition so they stay recognizable. No text, no logos.

## Quellmaterial
Google-Drive-Ordner (freigegeben, mit `gdown` herunterladbar):
https://drive.google.com/drive/folders/1IWaDpJJUTpA63U93N1f2d3EMykfUtNIl?usp=sharing
Lade nur die folgenden Dateien, nicht den ganzen Ordner (ca. 46 GB). Dafür zuerst `gdown --folder --json` für die Liste verwenden und dann die einzelnen Dateien per ID laden.

| # | Szene | Datei im Drive-Ordner |
|---|-------|------------------------|
| 1 | Kapelle im Schnee (Eröffnung, ohne Personen) | `Handy/IMG_20261212_141738.jpg` |
| 2 | Brautpaar am Altar, Nahaufnahme | `Handy/IMG_20261212_153859.jpg` |
| 3 | Hände mit Ringen | `Handy/IMG_20261212_154820.jpg` |
| 4 | Paar (mit Schwester links) unter dem leuchtenden Baum am See, blaue Stunde | `Handy/IMG_20261212_165638.jpg` |
| 5 | Eröffnungstanz zwischen Leuchtstäben | Standbild aus `Hochzeitsfeier J&C/DJI_20261212213032_0050_D.MP4` bei ca. 96,5 s |
| 6 | Torte, Braut jubelt mit erhobenen Armen | `Nikon/DSC_7922.JPG` |

Die Bilder vor dem Hochladen per EXIF drehen und auf etwa 1600 px verkleinern.

## Ablauf
1. Prüfe, dass `KIE_API_KEY` gesetzt ist (in dieser Umgebung schon vorhanden). Lies die Doku auf docs.kie.ai: Datei-Upload, Bildbearbeitung (z. B. Nano Banana Edit oder Flux Kontext), Bild-zu-Video (z. B. Kling, Veo 3 Fast, Hailuo). Prüfe dann das Guthaben über die API.
2. Nenne mir **vor** dem Start die geschätzten Kosten in Credits. Erst danach loslegen.
3. Teste den Stil zuerst an Foto 2 (Altar), schau dir das Ergebnis an und schicke es mir. Sind die Personen erkennbar? Wirkt es märchenhaft? Erst dann die anderen 5 Bilder stylen.
4. Animiere jedes gestylte Bild als Clip von ca. 5 s, 16:9, mit sanfter Bewegung. Beispiele:
   - Schneeflocken fallen, Kamera fährt langsam heran
   - das Paar lächelt sich an
   - der Ring glitzert
   - die Lichter am Baum funkeln
   - das Paar dreht sich im Tanz
   - die Braut jubelt, Glitzer regnet
   Keine Verformungen, keine zusätzlichen Personen.
5. Schneide alles mit ffmpeg zu einem Film:
   - 1080p30, weiche Überblendungen (0,8 s)
   - Titel am Anfang „Celine & Josef“ und am Ende „12. 12. 2026“ (Schreibschrift, z. B. Great Vibes aus dem Repo google/fonts)
   - Musik: Die Songs liegen in dieser Sitzung nicht vor. Bitte mich, „The Climb“ oder „Bless the Broken Road“ hochzuladen, oder frag, welcher Ausschnitt gewünscht ist. Am Ende Fade-out.
6. Prüfe Standbilder aus dem fertigen Film, bevor du ihn mir schickst.

## Ablage
- Repository `almaz6380/hochzeit`, Branch `claude/focused-curie-dnje6d` (darauf liegen auch der fertige Hochzeitsfilm und die Schnittskripte unter `film/`).
- Ergebnis als `film/Maerchenvideo_Celine_Josef.mp4` committen und pushen (unter 100 MB). Zusätzlich die gestylten Einzelbilder unter `film/maerchen/`.
- Das Video zum Ansehen schicken. Auf dem Handy klappen Dateien unter ca. 50 MB am besten.

Bitte antworte auf Deutsch.
