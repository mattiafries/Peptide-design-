# Peptide- und Proteindesign

Dieses Repository enthält den Entwurf für eine reproduzierbare Design-Pipeline. Als erster Anwendungsfall bietet sich ein kleines Modellpeptid mit einer definierten Zielstruktur an. Die Pipeline soll zeigen, welche Kandidaten unter den gewählten Kriterien am besten zur Zielstruktur passen.

## Möglicher Ablauf

| Schritt | Aufgabe | Ergebnis |
| --- | --- | --- |
| 1. Designziel festlegen | Zielstruktur, Sequenzlänge, erlaubte Änderungen und Bewertungskriterien vorgeben. | Laufkonfiguration und Referenz |
| 2. Eingaben prüfen | Pflichtfelder, Dateiformate und Konsistenz der Designvorgaben prüfen. | Validierte Eingaben und Prüfprotokoll |
| 3. Kandidaten erzeugen | Für denselben Ausgangspunkt mehrere Sequenzkandidaten erzeugen und ihnen eindeutige IDs zuweisen. | Kandidatenliste mit Herkunft und Lauf-ID |
| 4. Kandidaten bewerten | Die vorhergesagte Struktur mit der Zielstruktur vergleichen. Strukturähnlichkeit und Modellkonfidenz getrennt erfassen. | Tabelle mit Einzelmetriken pro Kandidat |
| 5. Kandidaten auswählen | Feste Ausschlusskriterien anwenden, die übrigen Kandidaten nach den vereinbarten Kriterien sortieren und ähnliche Sequenzen gruppieren. | Rangliste und begründete Auswahl |
| 6. Lauf dokumentieren | Konfiguration, Eingabereferenzen, Werkzeugversionen, Zufallsstartwerte und Ergebnisse zusammen ablegen. | Laufordner mit Bericht und Metadaten |

Für einen ersten Probelauf genügen eine Referenz, wenige Kandidaten und eine Auswertungstabelle. Die Referenzsequenz kann unter denselben Bedingungen als Vergleichswert dienen. Für jeden Schritt lässt sich so prüfen, ob seine Ausgabe als Eingabe für den nächsten Schritt genügt.

## Ordnerstruktur

```text
.
├── README.md          Projektübersicht und geplanter Ablauf
├── .gitignore         Regeln für lokale Dateien und Laufartefakte
├── configs/           Versionierte Designvorgaben und Beispielkonfigurationen
├── data/
│   ├── examples/      Kleine, zur Weitergabe geeignete Beispieldaten
│   └── local/         Lokale Eingabedaten, von Git ignoriert
├── docs/              Details zu Dateiformaten, Metriken und Designentscheidungen
├── src/               Platz für die spätere Pipeline-Implementierung
├── tests/             Platz für Tests der Verarbeitungsschritte
└── results/           Laufordner und Berichte, von Git ignoriert
```

Lokale Eingabedaten kommen bei Bedarf in `data/local/`. Jeder Lauf soll seine Ergebnisse in `results/<lauf-id>/` ablegen. Die leeren, versionierten Ordner enthalten je eine `.gitkeep`-Datei.
