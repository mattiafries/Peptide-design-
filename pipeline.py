"""Offline PCSK9 illustration and independent PDB structure comparison."""

import argparse
import csv
import hashlib
import json
import platform
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from src.mechanism import write_simulation


ROOT = Path(__file__).resolve().parent


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8")


def compare_files(path, folder):
    import numpy as np
    from src.compare import compare
    from src.project import load_project

    project = load_project(path)
    results = compare(project)
    save_json(folder / "config.json", project.config)
    with (folder / "models.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id", "rank", "rmsd_angstrom", "confidence", "changes",
                         "representative", "exclusions"])
        for row in results:
            writer.writerow([row.model.id, row.rank, row.rmsd, row.model.confidence,
                             len(row.changes), row.representative, " | ".join(row.exclusions)])
    with (folder / "positions.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id", "position", "distance_angstrom", "changed"])
        for row in results:
            changed = set(row.changes)
            for position, distance in zip(project.reference.positions, row.distances):
                writer.writerow([row.model.id, position, distance, position in changed])
    passed = sum(row.rank is not None for row in results)
    reps = [row.model.id for row in results if row.model.id == row.representative]
    print(f"{passed} von {len(results)} Modellen erfüllen die Regeln.")
    print("Gruppenvertreter nach RMSD:", ", ".join(reps) or "keine")
    return {
        "numpy": np.__version__,
        "config_path": str(path.resolve()),
        "reference_sha256": project.reference.digest,
        "models_sha256": {m.id: m.structure.digest for m in project.models},
    }


def run(mode, config, output):
    now = datetime.now(timezone.utc)
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"mode": mode, "utc": now.isoformat(), "python": platform.python_version()}
    files = [Path(__file__), *sorted((ROOT / "src").glob("*.py")), ROOT / "src/pcsk9.html"]
    manifest["code_sha256"] = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files
    }
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        folder = Path(tmp)
        if mode == "pcsk9":
            write_simulation(folder)
            main_file = "report.html"
        else:
            manifest.update(compare_files(config, folder))
            main_file = "models.csv"
        save_json(folder / "manifest.json", manifest)
        destination = output / (mode + now.strftime("-%Y%m%dT%H%M%S%fZ"))
        if destination.exists():
            raise FileExistsError(destination)
        folder.rename(destination)
    return destination / main_file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    simulation = sub.add_parser("pcsk9", help="Interaktives PCSK9-Lehrmodell erzeugen")
    comparison = sub.add_parser("compare", help="Vorhandene PDB-Modelle vergleichen")
    comparison.add_argument("config", type=Path, help="JSON-Projektdatei")
    for command in (simulation, comparison):
        command.add_argument("--output", type=Path, default=ROOT / "results",
                             help="Basisordner für neue Läufe")
    args = parser.parse_args()
    try:
        report = run(args.mode, getattr(args, "config", None), args.output)
    except ModuleNotFoundError as exc:
        parser.error(f"{exc}. Abhängigkeiten mit python3 -m pip install -r requirements.txt installieren.")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(report.resolve())


if __name__ == "__main__":
    main()
