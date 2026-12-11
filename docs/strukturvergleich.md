# Vorhandene Strukturen vergleichen

Der Vergleich beantwortet eine geometrische Frage. Wie weit weichen die Cα-Positionen eines bereits vorliegenden Modells nach gemeinsamer Ausrichtung von denen einer Referenz ab?

## Eigenes Projekt anlegen

Lege eine Referenz, die Modelle und eine Datei `projekt.json` in `data/local/` ab. Dieses Minimalbeispiel vergleicht Kette B in `modell.pdb` mit Kette A in `referenz.pdb`. Beide Ketten müssen hier dieselbe Sequenz haben, um die Auswahlregel zu erfüllen.

```json
{
  "reference": {"file": "referenz.pdb", "chain": "A"},
  "models": [
    {"id": "Modell-1", "file": "modell.pdb", "chain": "B"}
  ],
  "rules": {"max_changes": 0}
}
```

```bash
python3 pipeline.py compare data/local/projekt.json
```

Die Dateipfade beziehen sich auf den Ordner der JSON-Datei. Jedes Modell benötigt eine eindeutige ID, die mit einem ASCII-Buchstaben oder einer Ziffer beginnt. Danach sind auch Punkt, Unterstrich und Bindestrich zulässig. Weitere Modelle kommen als eigene Objekte in die Liste `models`. Ein vollständiges Beispiel steht in [demo.json](../configs/demo.json).

## Welche PDB-Dateien funktionieren?

- Eine Struktur pro Datei, eine ausgewählte Kette pro Eintrag. Für eine leere Kettenkennung verwende ein einzelnes Leerzeichen.
- Der Import nutzt `ATOM`-Zeilen der 20 Standardaminosäuren im [PDB-Spaltenformat der wwPDB](https://www.wwpdb.org/documentation/file-format-content/format33/sect9.html). Er ignoriert `HETATM`, darunter Liganden. mmCIF wird nicht unterstützt.
- Pro erfasstem Rest muss genau ein eindeutiges Cα-Atom ohne alternative Lage vorliegen. Mindestens drei Cα-Punkte müssen vorhanden sein und dürfen nicht alle auf einer Geraden liegen.
- Positionsnummern einschliesslich Insertionscodes und ihre Reihenfolge müssen übereinstimmen. Es gibt kein automatisches Sequenzalignment. Eine in allen Dateien gleichermassen fehlende Position erkennt der Vergleich nicht.
- Bei ungültigen Eingaben bricht der gesamte Lauf ab. Ein gültiges Modell ausserhalb der Auswahlregeln bleibt mit allen Ausschlussgründen in der Tabelle sichtbar.

## Auswahlregeln

Das Objekt `rules` ist optional. Ohne Grenzwerte werden alle gültigen Modelle berücksichtigt. Alle Grenzen sind einschliesslich. Die Werte der Demo dienen ausschliesslich zum Testen der Software.

| Feld | Bedeutung |
| --- | --- |
| `max_rmsd` | Obergrenze für die Cα-RMSD in Å nach Ausrichtung |
| `min_confidence` | Untergrenze für das optionale Feld `confidence` des Modells auf einer Skala von 0 bis 100. Bei aktiver Regel schliesst ein fehlender Wert das Modell aus. |
| `max_changes` | Höchstzahl von Positionen, deren Aminosäure sich von der Referenz unterscheidet |
| `fixed_positions` | Liste unveränderlicher Positionskennungen als Zeichenketten, etwa `["5", "12A"]` |
| `group_identity` | Mindestanteil identischer Reste relativ zum Gruppenvertreter, von 0 bis 1. Standard ist 1 für identische Sequenzen. |

Konfidenzwerte müssen extern vorliegen und untereinander vergleichbar sein. Der Import deutet B-Faktoren nicht als Konfidenz.

## Ergebnisse lesen

Der Kabsch-Algorithmus richtet die gepaarten Cα-Koordinaten mit Translation und Drehung aus. Spiegelungen sind ausgeschlossen. Die RMSD ist die Quadratwurzel aus dem Mittel der quadrierten Abstände nach dieser Ausrichtung. Jede Position erhält dasselbe Gewicht.

1. `models.csv` enthält RMSD, Konfidenz, Änderungszahl und Ausschlussgründe. Gültige Modelle erhalten ihren Rang nach aufsteigender RMSD, bei Gleichstand entscheidet die ID.
2. In Rangfolge wird jedes berücksichtigte Modell der ersten passenden Gruppe zugeordnet. Verglichen wird jeweils mit dem Gruppenvertreter. Bei fehlender Übereinstimmung beginnt eine neue Gruppe. Die Spalte `representative` nennt deren erstes Modell.
3. `positions.csv` zeigt die Abstände nach derselben globalen Ausrichtung und markiert abweichende Aminosäuren.
4. `config.json` dokumentiert die Vorgaben. Relative Verweise gelten am ursprünglichen Speicherort. `manifest.json` enthält diesen Ort, die NumPy-Version und die Prüfsummen der PDB-Dateien. Für eine Wiederholung die Originaldateien aufbewahren.

Im Beispiel erreichen Modell-1 und Modell-2 rund 0,102 Å und 0,255 Å RMSD. Beide gehören zur selben Sequenzgruppe. Modell-3 überschreitet die geometrische Grenze und unterschreitet die geforderte Konfidenz.
