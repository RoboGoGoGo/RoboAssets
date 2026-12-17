"""Fit a specific model and evaluate reserved measurements in SI units."""

import hashlib
import json
from dataclasses import replace
from math import isfinite

import numpy as np

from .materials import Material, Reading, apply_material, fit_slip


def _digest(asset):
    return hashlib.sha256(asset.dumps().encode()).hexdigest()


def _trials(rows, fields, reference):
    if not isinstance(reference, str) or not reference.strip():
        raise ValueError("Expected a measurement reference")
    split = {"fit": [], "check": []}
    records = {}
    for row in rows:
        ident = row["trial"].strip()
        group = row["split"]
        if not ident or ident in records or group not in split:
            raise ValueError("Expected unique trials marked fit or check")
        values = tuple(float(row[key]) for key in fields)
        if not all(map(isfinite, values)):
            raise ValueError("Expected finite measurements")
        records[ident] = [group, *values]
        split[group].append(values)
    if len(split["fit"]) < 2 or not split["check"]:
        raise ValueError("Supply two or more fit trials and an independent check")
    return split, {
        "reference": reference,
        "fit": len(split["fit"]),
        "check": len(split["check"]),
        "trials_sha256": hashlib.sha256(json.dumps(records).encode()).hexdigest(),
    }


def calibrate(asset, rows, *, support_friction, reference):
    if not asset.movable:
        raise ValueError("Choose a free asset")
    split, audit = _trials(rows, ("mass_kg", "slip_deg"), reference)
    for mass, angle in (*split["fit"], *split["check"]):
        if not 0 < mass or not 0 <= angle < 90:
            raise ValueError("Invalid mass or slip angle")
    masses, angles = np.array(split["fit"]).T
    mass = Reading(
        float(masses.mean()),
        "measured",
        reference,
        float(masses.std(ddof=1) / np.sqrt(len(masses))),
    )
    friction = fit_slip(np.deg2rad(angles), support_friction=support_friction, reference=reference)
    old = next(p.material for p in asset.parts if p.collision)
    material = Material("sample", friction) if old is None else replace(old, friction=friction)
    adjusted = apply_material(asset, material, mass=mass)
    predicted = np.rad2deg(np.arctan(np.sqrt(support_friction * friction.value)))
    residuals = np.array(split["check"]) - [mass.value, predicted]
    rmse = np.sqrt((residuals**2).mean(axis=0))
    return adjusted, {
        **audit,
        "model_sha256": _digest(adjusted),
        "mass_rmse_kg": float(rmse[0]),
        "slip_rmse_deg": float(rmse[1]),
        "support_friction": support_friction,
    }


def calibrate_joint(asset, joint, rows, *, reference):
    """Fit passive drag from signed, steady, compensated speed and effort pairs."""
    old = next((j for j in asset.joints if j.name == joint), None)
    if old is None:
        raise ValueError("Unknown joint")
    split, audit = _trials(rows, ("velocity", "effort"), reference)
    for velocity, effort in (*split["fit"], *split["check"]):
        if not velocity or velocity * effort < 0:
            raise ValueError("Use nonzero speeds with supporting effort in the same direction")
    v, f = np.array(split["fit"]).T
    design = np.column_stack((v, np.sign(v)))
    params, _, rank, _ = np.linalg.lstsq(design, f, rcond=None)
    if rank < 2:
        raise ValueError("Use at least two distinct speed magnitudes")
    # With two nonnegative coefficients, the optimum is interior or on an axis.
    if min(params) < 0:
        candidates = np.diag((design.T @ f) / np.sum(design**2, axis=0))
        params = min(candidates, key=lambda x: np.linalg.norm(design @ x - f))
    updated = replace(old, damping=float(params[0]), resistance=float(params[1]))
    adjusted = replace(asset, joints=tuple(updated if j is old else j for j in asset.joints))
    speed, effort = np.array(split["check"]).T
    residual = effort - (updated.damping * speed + updated.resistance * np.sign(speed))
    return adjusted, {
        **audit,
        "model_sha256": _digest(adjusted),
        "joint": joint,
        "effort_unit": "N" if old.pivot is None else "N m",
        "effort_rmse": float(np.sqrt(np.mean(residual**2))),
    }


def verify_calibration(asset, rows, report, **limits):
    """Replay a report against its data and require explicit maximum errors for every metric."""
    if _digest(asset) != report["model_sha256"]:
        raise ValueError("Model changed since calibration")
    if "joint" in report:
        _, actual = calibrate_joint(asset, report["joint"], rows, reference=report["reference"])
        metrics = {"effort_rmse"}
    else:
        _, actual = calibrate(
            asset, rows, support_friction=report["support_friction"], reference=report["reference"]
        )
        metrics = {"mass_rmse_kg", "slip_rmse_deg"}
    if actual != report:
        raise ValueError("Trial data or calibration report changed")
    if metrics != set(limits) or any(not isfinite(v) or v < 0 for v in limits.values()):
        raise ValueError(f"Supply finite nonnegative tolerances for {sorted(metrics)}")
    return all(actual[key] <= value for key, value in limits.items())
