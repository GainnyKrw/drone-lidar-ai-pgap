"""CLI & importable inference API for รุ่นของพี่พี-เกน-อชิ-เพิ้ด (Upgraded AI v1).

Exposes `predict_drone(source, model_path=...)` returning the standardized JSON
contract designed for Module 3 App UI integration.

Usage:
  python3 predict_cli.py /path/to/frame.csv
  python3 predict_cli.py frame_r1.csv frame_r2.csv   # multi-frame deskewed mode!
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List, Sequence, Union

import joblib
import numpy as np
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from denoiser import adaptive_denoise
from features import FEATURE_COLS, accumulate_frames, extract_features

DEFAULT_MODEL_PATH = os.path.join(SCRIPT_DIR, "models", "gap_ai_v1.joblib")


def _load_xyz_intensity(source: Union[str, pd.DataFrame]) -> tuple[np.ndarray, np.ndarray]:
    if isinstance(source, pd.DataFrame):
        df = source
    elif isinstance(source, str):
        if source.lower().endswith(".xyz"):
            arr = np.loadtxt(source, dtype=np.float64)
            if arr.size == 0:
                return np.zeros((0, 3), dtype=np.float64), np.zeros((0,), dtype=np.float64)
            arr = np.atleast_2d(arr)
            xyz = arr[:, :3]
            inten = arr[:, 3] if arr.shape[1] >= 4 else np.full(len(arr), 15.0)
            return xyz, inten
        df = pd.read_csv(source)
    else:
        raise TypeError(f"Unsupported input type: {type(source)}")

    if len(df) == 0:
        return np.zeros((0, 3), dtype=np.float64), np.zeros((0,), dtype=np.float64)

    # Support standard Dataset_71 columns (x_m, y_m, z_m) or generic (x, y, z)
    if {"x_m", "y_m", "z_m"}.issubset(df.columns):
        xyz = df[["x_m", "y_m", "z_m"]].to_numpy(dtype=np.float64)
    elif {"x", "y", "z"}.issubset(df.columns):
        xyz = df[["x", "y", "z"]].to_numpy(dtype=np.float64)
    else:
        raise ValueError(f"Missing XYZ columns in input: {list(df.columns)}")

    if "intensity" in df.columns:
        inten = df["intensity"].to_numpy(dtype=np.float64)
    else:
        inten = np.full(len(df), 15.0, dtype=np.float64)
    return xyz, inten


def _readiness_status(n_clean: int) -> str:
    if n_clean < 3:
        return "NOT_DETECTED"
    if n_clean < 8:
        return "DETECTION_ONLY"
    if n_clean < 32:
        return "PARTIAL_FEATURES"
    return "CLASSIFICATION_READY"


def predict_drone(
    sources: Union[str, pd.DataFrame, Sequence[Union[str, pd.DataFrame]]],
    model_path: str = DEFAULT_MODEL_PATH,
    bundle: dict | None = None,
) -> Dict:
    """Predict 3-level drone class from 1 frame (or multiple deskewed frames)."""
    if bundle is None:
        bundle = joblib.load(model_path)

    if isinstance(sources, (str, pd.DataFrame)):
        src_list = [sources]
    else:
        src_list = list(sources)

    frames = [_load_xyz_intensity(s) for s in src_list]
    n_raw_total = int(sum(x[0].shape[0] for x in frames))

    if len(frames) == 1:
        xyz_raw, int_raw = frames[0]
        keep = adaptive_denoise(xyz_raw, int_raw)
        n_clean = int(keep.sum())
        n_removed = int(xyz_raw.shape[0] - n_clean)
        feats = extract_features(xyz_raw, int_raw, mask=keep)
        mode = "single_frame"
    else:
        merged_xyz, merged_int = accumulate_frames(frames)
        n_clean = int(merged_xyz.shape[0])
        n_removed = int(n_raw_total - n_clean)
        feats = extract_features(
            merged_xyz, merged_int, mask=np.ones(n_clean, dtype=bool)
        )
        feats["n_raw"] = float(n_raw_total)
        feats["clean_ratio"] = float(n_clean / max(1, n_raw_total))
        mode = f"multi_frame_deskewed_k{len(frames)}"

    status = _readiness_status(n_clean)
    if n_clean < 3:
        return {
            "model_name": "P'Pee-Gain-Achi-Pird AI v1 (รุ่นของพี่พี-เกน-อชิ-เพิ้ด)",
            "mode": mode,
            "n_frames": len(frames),
            "status": status,
            "raw_points": n_raw_total,
            "clean_target_points": n_clean,
            "removed_clutter_points": n_removed,
            "estimated_range_m": round(float(feats["range_m"]), 2),
            "estimated_bbox_m": [
                round(float(feats["dx"]), 3),
                round(float(feats["dy"]), 3),
                round(float(feats["dz"]), 3),
            ],
            "level1_group": None,
            "level2_category": None,
            "level3_model": None,
            "top3_candidates": [],
            "note": "Insufficient cleaned target points (< 3) for classification.",
        }

    X_row = pd.DataFrame([[feats[c] for c in FEATURE_COLS]], columns=FEATURE_COLS)
    id_to_model = bundle.get("id_to_model", {})

    # Level 1: class_group
    m1 = bundle["level1"]
    p1 = m1.predict_proba(X_row)[0]
    i1 = int(np.argmax(p1))
    l1_label = str(m1.classes_[i1])
    l1_conf = float(p1[i1])

    # Level 2: airframe_category
    m2 = bundle["level2"]
    p2 = m2.predict_proba(X_row)[0]
    i2 = int(np.argmax(p2))
    l2_label = str(m2.classes_[i2])
    l2_conf = float(p2[i2])

    # Level 3: drone_id
    m3 = bundle["level3"]
    p3 = m3.predict_proba(X_row)[0]
    top_idx = np.argsort(p3)[::-1][:3]
    top3 = [
        {
            "drone_id": str(m3.classes_[idx]),
            "model_name": str(id_to_model.get(str(m3.classes_[idx]), str(m3.classes_[idx]))),
            "prob": round(float(p3[idx]), 4),
        }
        for idx in top_idx
    ]
    l3_best = top3[0]

    # Hierarchical confidence-aware reporting note
    abstained = status != "CLASSIFICATION_READY" and l3_best["prob"] < 0.65
    return {
        "model_name": "P'Pee-Gain-Achi-Pird AI v1 (รุ่นของพี่พี-เกน-อชิ-เพิ้ด)",
        "mode": mode,
        "n_frames": len(frames),
        "status": status,
        "raw_points": n_raw_total,
        "clean_target_points": n_clean,
        "removed_clutter_points": n_removed,
        "estimated_range_m": round(float(feats["range_m"]), 2),
        "estimated_bbox_m": [
            round(float(feats["dx"]), 3),
            round(float(feats["dy"]), 3),
            round(float(feats["dz"]), 3),
        ],
        "level1_group": {"label": l1_label, "confidence": round(l1_conf, 4)},
        "level2_category": {"label": l2_label, "confidence": round(l2_conf, 4)},
        "level3_model": {
            "drone_id": l3_best["drone_id"],
            "model_name": l3_best["model_name"],
            "confidence": l3_best["prob"],
            "decision": "LOW_CONFIDENCE_CANDIDATE" if abstained else "CONFIDENT",
        },
        "top3_candidates": top3,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Predict drone type from LiDAR Point Cloud CSV/XYZ (single or multi-frame)."
    )
    parser.add_argument("files", nargs="+", help="One or more frame CSV/XYZ files.")
    parser.add_argument("--model", default=DEFAULT_MODEL_PATH, help="Path to gap_ai_v1.joblib")
    args = parser.parse_args()

    result = predict_drone(args.files, model_path=args.model)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
