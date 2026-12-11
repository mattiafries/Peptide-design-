"""Read one explicitly selected C-alpha trace from a single-model PDB file."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Tuple

import numpy as np


AMINO_ACIDS = dict(zip(
    "ALA ARG ASN ASP CYS GLN GLU GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL".split(),
    "ARNDCQEGHILKMFPSTWYV",
))


@dataclass(frozen=True)
class Structure:
    positions: Tuple[str, ...]
    sequence: str
    coordinates: np.ndarray
    digest: str


def read_structure(path: Path, chain: str) -> Structure:
    data = path.read_bytes()
    names = {}
    points = {}
    model_seen = False
    ended = False
    for number, line in enumerate(data.decode("utf-8").splitlines(), 1):
        tag = line[:6].strip()
        if tag == "MODEL":
            if model_seen or names:
                raise ValueError(f"{path}: mehrere Modelle. Bitte ein Modell auswählen.")
            model_seen = True
        if tag == "ENDMDL":
            ended = True
        if tag != "ATOM" or line[21:22] != chain:
            continue
        where = f"{path}, Zeile {number}"
        if ended or len(line) < 27:
            raise ValueError(f"{where}: ungültiger ATOM-Eintrag")
        try:
            position = str(int(line[22:26])) + line[26].strip()
            residue = AMINO_ACIDS[line[17:20]]
        except (ValueError, KeyError) as exc:
            raise ValueError(f"{where}: ungültige Position oder unbekannter Rest") from exc
        if names.setdefault(position, residue) != residue:
            raise ValueError(f"{where}: widersprüchliche Reste an Position {position}")
        if line[12:16].strip() != "CA":
            continue
        if position in points or line[16] != " ":
            raise ValueError(f"{where}: mehrdeutiges Cα an Position {position}")
        try:
            point = tuple(float(line[start:start+8]) for start in (30, 38, 46))
        except ValueError as exc:
            raise ValueError(f"{where}: ungültige Cα-Koordinaten") from exc
        if len(line) < 54 or not np.isfinite(point).all() or max(map(abs, point)) >= 10000:
            raise ValueError(f"{where}: ungültige Cα-Koordinaten")
        points[position] = point

    for position in names:
        if position not in points:
            raise ValueError(f"{path}: Cα fehlt an Position {position}")
    if len(points) < 3:
        raise ValueError(f"{path}: weniger als drei Cα-Atome in Kette {chain!r}")
    coordinates = np.array([points[p] for p in names])
    if np.linalg.matrix_rank(coordinates - coordinates.mean(axis=0)) < 2:
        raise ValueError(f"{path}: alle Cα-Atome liegen auf einer Geraden")
    return Structure(tuple(names), "".join(names.values()), coordinates, sha256(data).hexdigest())
