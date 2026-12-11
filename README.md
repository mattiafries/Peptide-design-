# PCSK9 und die Blockade des LDL-Rezeptor-Kontakts

**Wie viel PCSK9 kann noch an den LDL-Rezeptor binden, wenn bereits ein Antikörper gebunden ist?** Ein interaktives Lehrmodell zeigt, warum der gebundene Anteil allein diese Frage offenlässt. Ein zweiter, unabhängiger Befehl vergleicht vorhandene PDB-Strukturen mit einer frei wählbaren Referenz.

Die Software erzeugt keine neuen Moleküle oder Proteinsequenzen. Sie sagt weder Bindung noch Hemmwirkung vorher.

## Bericht starten

Im Projektordner mit Python ab 3.9 ausführen.

```bash
python3 pipeline.py pcsk9
```

Öffne die ausgegebene Datei `report.html` im Browser. Der Bericht läuft offline und braucht für die Regler JavaScript. Die Datei `scenarios.csv` im selben Ordner enthält alle 2.121 Kombinationen. Für diesen Befehl genügt die Python-Standardbibliothek.

**Probiere den Unterschied aus.** Lass den gebundenen Anteil bei 60 % und klicke abwechselnd auf „Keine Blockade“ und „Volle Blockade“. Im ersten Fall bleiben alle 100 Einheiten für den Rezeptor verfügbar, im zweiten nur 40. Beide Fälle beruhen auf frei gewählten Annahmen.

## Warum PCSK9?

PCSK9 fördert den Abbau von LDL-Rezeptoren. Der zugelassene Antikörper Evolocumab verhindert die Wechselwirkung von PCSK9 mit diesen Rezeptoren. Dadurch stehen auf Leberzellen mehr Rezeptoren zur Aufnahme von LDL zur Verfügung. Die [EMA beschreibt den Mechanismus in Abschnitt 5.1](https://www.ema.europa.eu/en/documents/product-information/repatha-epar-product-information_en.pdf#page=7).

Die [Leitlinie zur Behandlung von Fettstoffwechselstörungen von 2026](https://newsroom.heart.org/news/accaha-issue-updated-guideline-for-managing-lipids-cholesterol) führt PCSK9-Antikörper als Therapieoption auf. Die [Studie VESALIUS-CV](https://www.nejm.org/doi/abs/10.1056/NEJMoa2514428) untersuchte Evolocumab bei Menschen mit Atherosklerose oder Diabetes ohne früheren Herzinfarkt oder Schlaganfall. Der Bericht zeigt veröffentlichte Gruppenergebnisse getrennt von der Simulation.

### Was die Regler bedeuten

- `b` ist der Anteil aller PCSK9-Einheiten, an die ein Antikörper gebunden ist.
- `p` ist der Anteil **unter den gebundenen Einheiten**, für den die Interaktion mit dem LDL-Rezeptor blockiert ist.
- Mit Anteilen zwischen 0 und 1 ergibt sich der verfügbare Anteil aus `(1 − b) + b × (1 − p) = 1 − b × p`.

Alle freien Einheiten gelten im Modell als verfügbar. Die Simulation enthält keine Zeitachse, Konzentrationen oder geschätzten Parameter für Evolocumab. Der verfügbare Anteil ist weder die Zahl tatsächlicher Rezeptorkontakte noch ein Mass für die LDL-Senkung oder das persönliche Erkrankungsrisiko.

## Eigene Strukturen vergleichen

Der optionale PDB-Vergleich benötigt NumPy. Die Demo verwendet künstliche Koordinaten und erfundene Konfidenzwerte ohne Bezug zu PCSK9.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 pipeline.py compare configs/demo.json
python3 -m unittest discover -s tests -v
```

Die [Anleitung für eigene Daten](docs/strukturvergleich.md) erklärt Kettenauswahl, Eingabegrenzen, Filter und Berichte. Der Strukturvergleich hat keinen Einfluss auf die PCSK9-Simulation. Eine ähnliche Geometrie belegt keine Bindung oder Hemmung.

## Laufordner und Git

Jeder erfolgreiche Lauf erzeugt einen eigenen Unterordner in `results/`. Mit `--output PFAD` kannst du einen anderen Basisordner wählen. Das Manifest enthält die UTC-Zeit, die Python-Version und SHA-256-Prüfsummen des Codes.

Eigene Daten und Konfigurationen unter `data/local/` sowie Berichte unter `results/` bleiben lokal. Prüfe vor einer Weitergabe auch die Metadaten auf lokale Pfade und Modellnamen.
