"""Load a design review and validate all inputs before writing results."""

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

from .structure import Structure, read_structure


@dataclass(frozen=True)
class Rules:
    max_rmsd: Optional[float] = None
    min_confidence: Optional[float] = None
    max_changes: Optional[int] = None
    fixed_positions: Tuple[str, ...] = ()
    group_identity: float = 1.0


@dataclass(frozen=True)
class Model:
    id: str
    structure: Structure
    confidence: Optional[float] = None


@dataclass(frozen=True)
class Project:
    config: dict
    reference: Structure
    models: Tuple[Model, ...]
    rules: Rules


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Doppeltes JSON-Feld: {key}")
        result[key] = value
    return result


def _fields(obj, required, optional, context):
    if not isinstance(obj, dict):
        raise ValueError(f"{context}: JSON-Objekt erwartet")
    missing = required - obj.keys()
    unknown = obj.keys() - required - optional
    if missing:
        raise ValueError(f"{context}: fehlende Felder: {sorted(missing)}")
    if unknown:
        raise ValueError(f"{context}: unbekannte Felder: {sorted(unknown)}")


def _number(value, key, maximum=math.inf):
    if type(value) not in (int, float) or not 0 <= value <= maximum or value == math.inf:
        raise ValueError(f"{key}: endliche Zahl von 0 bis {maximum} erwartet")
    return value


def _rules(obj, reference):
    _fields(obj, set(), set(Rules.__annotations__), "rules")
    values = dict(obj)
    for key, maximum in (("max_rmsd", math.inf), ("min_confidence", 100), ("group_identity", 1)):
        if key in obj:
            _number(obj[key], key, maximum)
    if "max_changes" in obj:
        limit = obj["max_changes"]
        if type(limit) is not int or not 0 <= limit <= len(reference.positions):
            raise ValueError("max_changes: ganze Zahl zwischen 0 und Kettenlänge erwartet")
    positions = obj.get("fixed_positions", [])
    if not isinstance(positions, list) or not all(p in reference.positions for p in positions):
        raise ValueError("fixed_positions: Liste von Positions-IDs der Referenz erwartet")
    if len(positions) != len(set(positions)):
        raise ValueError("fixed_positions: doppelte Position")
    values["fixed_positions"] = tuple(positions)
    return Rules(**values)


def load_project(path: Path) -> Project:
    config = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    _fields(config, {"reference", "models"}, {"rules"}, "Projekt")

    def load(entry, label):
        name = entry["file"]
        chain = entry["chain"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{label}: Dateipfad erwartet")
        if not isinstance(chain, str) or not re.fullmatch("[a-zA-Z0-9 ]", chain):
            raise ValueError(f"{label}: ungültige Kette")
        return read_structure(path.parent / name, chain)

    _fields(config["reference"], {"file", "chain"}, set(), "reference")
    reference = load(config["reference"], "reference")
    rules = _rules(config.get("rules", {}), reference)
    if not isinstance(config["models"], list) or not config["models"]:
        raise ValueError("models: mindestens ein Modell angeben")
    models = []
    seen = set()
    for index, entry in enumerate(config["models"]):
        _fields(entry, {"id", "file", "chain"}, {"confidence"}, f"models[{index}]")
        label = entry["id"]
        if not isinstance(label, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", label):
            raise ValueError(f"models[{index}]: ungültige Modell-ID")
        if label in seen:
            raise ValueError(f"Doppelte Modell-ID: {label}")
        seen.add(label)
        structure = load(entry, label)
        if structure.positions != reference.positions:
            raise ValueError(f"{label}: Positionen oder Reihenfolge weichen von der Referenz ab")
        confidence = None
        if "confidence" in entry:
            confidence = _number(entry["confidence"], f"{label}.confidence", 100)
        models.append(Model(label, structure, confidence))
    return Project(config, reference, tuple(models), rules)
