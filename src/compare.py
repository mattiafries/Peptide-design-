"""Geometry and deterministic grouping for supplied structural models."""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from .project import Model, Project
from .structure import Structure


@dataclass
class Result:
    model: Model
    rmsd: float
    distances: np.ndarray
    changes: Tuple[str, ...]
    exclusions: Tuple[str, ...]
    rank: Optional[int] = None
    representative: Optional[str] = None


def superpose(reference: np.ndarray, mobile: np.ndarray):
    """Kabsch alignment for paired row vectors, with reflections excluded."""
    target = reference - reference.mean(axis=0)
    moving = mobile - mobile.mean(axis=0)
    left, _, right_t = np.linalg.svd(moving.T @ target)
    if np.linalg.det(left @ right_t) < 0:
        left[:, -1] *= -1
    distances = np.linalg.norm(moving @ left @ right_t - target, axis=1)
    distances[distances < 1e-12] = 0
    return float(np.sqrt(np.mean(distances ** 2))), distances


def _evaluate(project: Project, model: Model) -> Result:
    ref = project.reference
    rules = project.rules
    rmsd, distances = superpose(ref.coordinates, model.structure.coordinates)
    changes = tuple(p for p, a, b in zip(ref.positions, ref.sequence, model.structure.sequence) if a != b)
    reasons = []
    if rules.max_rmsd is not None and rmsd > rules.max_rmsd:
        reasons.append("RMSD über Grenzwert")
    if rules.min_confidence is not None:
        if model.confidence is None:
            reasons.append("Konfidenz fehlt")
        elif model.confidence < rules.min_confidence:
            reasons.append("Konfidenz unter Grenzwert")
    if rules.max_changes is not None and len(changes) > rules.max_changes:
        reasons.append("zu viele Änderungen")
    if set(changes).intersection(rules.fixed_positions):
        reasons.append("fixierte Position verändert")
    return Result(model, rmsd, distances, changes, tuple(reasons))


def _identity(a: Structure, b: Structure) -> float:
    return sum(x == y for x, y in zip(a.sequence, b.sequence)) / len(a.sequence)


def compare(project: Project):
    results = [_evaluate(project, model) for model in project.models]
    results.sort(key=lambda r: (bool(r.exclusions), r.rmsd, r.model.id))
    representatives = []
    for rank, result in enumerate(results, 1):
        if result.exclusions:
            continue
        result.rank = rank
        for previous in representatives:
            if _identity(previous.structure, result.model.structure) >= project.rules.group_identity:
                result.representative = previous.id
                break
        else:
            representatives.append(result.model)
            result.representative = result.model.id
    return results
