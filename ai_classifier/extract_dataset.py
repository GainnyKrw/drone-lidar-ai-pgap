"""Parallel extraction of denoised physics-informed features across all 99,400 frames.

Reads Drone_Dataset_71 read-only, runs `adaptive_denoise` + `extract_features`
on every frame using 4 worker processes, computes exact denoiser TP/FP/FN and
raw-vs-cleaned bbox diagonal diagnostics (for evaluation only, NEVER as model input),
and saves:
  - data/cleaned_features_99400.csv.gz
  - data/denoiser_metrics.json
"""

from __future__ import annotations

import csv
import glob
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from denoiser import adaptive_denoise
from features import FEATURE_COLS, extract_features

DATASET_ROOT = os.environ.get(
    "DRONE_DATASET_ROOT",
    "/home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71",
)
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)


def _fast_read_frame(path: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Fast-parse x_m, y_m, z_m, intensity, and ground-truth is_target from frame CSV."""
    if not os.path.exists(path):
        return (
            np.zeros((0, 3), dtype=np.float64),
            np.zeros((0,), dtype=np.float64),
            np.zeros((0,), dtype=bool),
        )
    xs: List[float] = []
    ys: List[float] = []
    zs: List[float] = []
    ints: List[float] = []
    tgts: List[bool] = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if not header:
            return (
                np.zeros((0, 3), dtype=np.float64),
                np.zeros((0,), dtype=np.float64),
                np.zeros((0,), dtype=bool),
            )
        # Resolve column indices once per frame file
        ix = header.index("x_m")
        iy = header.index("y_m")
        iz = header.index("z_m")
        ii = header.index("intensity")
        il = header.index("label")
        for row in reader:
            if not row:
                continue
            xs.append(float(row[ix]))
            ys.append(float(row[iy]))
            zs.append(float(row[iz]))
            ints.append(float(row[ii]))
            tgts.append(row[il] == "target")
    if not xs:
        return (
            np.zeros((0, 3), dtype=np.float64),
            np.zeros((0,), dtype=np.float64),
            np.zeros((0,), dtype=bool),
        )
    xyz = np.column_stack((xs, ys, zs))
    return xyz, np.asarray(ints, dtype=np.float64), np.asarray(tgts, dtype=bool)


def _process_drone_folder(folder_path: str) -> List[Dict]:
    """Process all 1,400 frames for one drone folder."""
    spec_path = os.path.join(folder_path, "drone_specification.csv")
    spec_df = pd.read_csv(spec_path)
    sd = dict(zip(spec_df["field"], spec_df["value"]))
    basis = str(sd.get("geometry_basis", "UNKNOWN"))
    calib = str(sd.get("calibration_source", "UNKNOWN"))
    if basis in ("ANCHOR_GAZEBO_MESH", "ANCHOR_UNITY_SURROGATE"):
        tier = 1
    elif basis == "PUBLIC_SPEC_APPROX":
        tier = 2
    else:
        tier = 3

    idx_path = os.path.join(folder_path, "frame_index_features.csv")
    idx_df = pd.read_csv(
        idx_path,
        usecols=[
            "catalog_no",
            "drone_id",
            "model",
            "airframe_category",
            "class_group",
            "yaw_deg",
            "distance_m",
            "environment",
            "repeat",
            "frame_id",
            "file",
            "n_points",
            "n_target",
            "n_clutter",
            "n_strict",
        ],
    )

    records: List[Dict] = []
    for row in idx_df.itertuples(index=False):
        rel_file = str(row.file)
        fpath = os.path.join(folder_path, rel_file)
        xyz, inten, y_true = _fast_read_frame(fpath)
        n_raw = xyz.shape[0]

        if n_raw > 0:
            keep = adaptive_denoise(xyz, inten)
            feats = extract_features(xyz, inten, mask=keep)
            tp = int((y_true & keep).sum())
            fp = int((~y_true & keep).sum())
            fn = int((y_true & ~keep).sum())

            # Diagnostics: raw vs cleaned vs true bbox diagonal (meters)
            raw_diag = float(np.linalg.norm(xyz.max(axis=0) - xyz.min(axis=0)))
            if keep.any():
                c_xyz = xyz[keep]
                cln_diag = float(np.linalg.norm(c_xyz.max(axis=0) - c_xyz.min(axis=0)))
            else:
                cln_diag = 0.0
            if y_true.any():
                t_xyz = xyz[y_true]
                tru_diag = float(np.linalg.norm(t_xyz.max(axis=0) - t_xyz.min(axis=0)))
            else:
                tru_diag = 0.0
        else:
            feats = extract_features(xyz, inten, mask=np.zeros(0, dtype=bool))
            tp = fp = fn = 0
            raw_diag = cln_diag = tru_diag = 0.0

        rec = {
            "catalog_no": int(row.catalog_no),
            "drone_id": str(row.drone_id),
            "model": str(row.model),
            "airframe_category": str(row.airframe_category),
            "class_group": str(row.class_group),
            "tier": tier,
            "geometry_basis": basis,
            "calibration_source": calib,
            "yaw_deg": int(row.yaw_deg),
            "distance_m": int(row.distance_m),
            "environment": str(row.environment),
            "repeat": int(row.repeat),
            "frame_id": int(row.frame_id),
            "rel_file": f"{os.path.basename(folder_path)}/{rel_file}",
            "orig_n_points": int(row.n_points),
            "orig_n_target": int(row.n_target),
            "orig_n_clutter": int(row.n_clutter),
            "orig_n_strict": int(row.n_strict),
            "den_tp": tp,
            "den_fp": fp,
            "den_fn": fn,
            "raw_diag_m": raw_diag,
            "cln_diag_m": cln_diag,
            "tru_diag_m": tru_diag,
        }
        rec.update(feats)
        records.append(rec)

    return records


def main() -> None:
    t0 = time.time()
    folders = sorted(
        p for p in glob.glob(os.path.join(DATASET_ROOT, "[0-9][0-9]_*")) if os.path.isdir(p)
    )
    print(f"Found {len(folders)} drone folders. Extracting with 4 workers...", flush=True)

    all_records: List[Dict] = []
    with ProcessPoolExecutor(max_workers=4) as ex:
        for i, recs in enumerate(ex.map(_process_drone_folder, folders), 1):
            all_records.extend(recs)
            if i % 10 == 0 or i == len(folders):
                elapsed = time.time() - t0
                print(
                    f"  [{i:2d}/{len(folders)}] {len(all_records):6d} frames done ({elapsed:.1f}s)",
                    flush=True,
                )

    df = pd.DataFrame(all_records)
    # Sanity checks
    assert len(df) == 99400, f"Expected 99400 rows, got {len(df)}"
    nan_count = int(df[FEATURE_COLS].isna().sum().sum())
    assert nan_count == 0, f"Found {nan_count} NaNs in FEATURE_COLS"
    inf_count = int(np.isinf(df[FEATURE_COLS].to_numpy(dtype=np.float64)).sum())
    assert inf_count == 0, f"Found {inf_count} Infs in FEATURE_COLS"

    out_csv = os.path.join(DATA_DIR, "cleaned_features_99400.csv.gz")
    df.to_csv(out_csv, index=False, compression="gzip")
    print(f"Saved {out_csv} ({os.path.getsize(out_csv)/1e6:.1f} MB) in {time.time()-t0:.1f}s")

    # Compute denoiser metrics (overall & per-weather) on frames with at least 1 target point
    def summarize(sub: pd.DataFrame) -> dict:
        tp = float(sub["den_tp"].sum())
        fp = float(sub["den_fp"].sum())
        fn = float(sub["den_fn"].sum())
        prec = tp / max(1.0, tp + fp)
        rec = tp / max(1.0, tp + fn)
        f1 = 2.0 * prec * rec / max(1e-9, prec + rec)

        # Frame-level mean bbox diagonal error vs true target diagonal (only frames with tru_diag > 0.05)
        valid_b = sub[sub["tru_diag_m"] > 0.05]
        raw_err = float(np.median(np.abs(valid_b["raw_diag_m"] - valid_b["tru_diag_m"]) / valid_b["tru_diag_m"]))
        cln_err = float(np.median(np.abs(valid_b["cln_diag_m"] - valid_b["tru_diag_m"]) / valid_b["tru_diag_m"]))
        raw_mean_ratio = float(np.mean(valid_b["raw_diag_m"] / valid_b["tru_diag_m"]))
        cln_mean_ratio = float(np.mean(valid_b["cln_diag_m"] / valid_b["tru_diag_m"]))
        # Macro frame-level F1 on frames with >= 1 clutter point
        clut_sub = sub[(sub["orig_n_clutter"] > 0) & (sub["orig_n_target"] > 0)]
        if len(clut_sub):
            fp_v = clut_sub["den_fp"].to_numpy(dtype=np.float64)
            tp_v = clut_sub["den_tp"].to_numpy(dtype=np.float64)
            fn_v = clut_sub["den_fn"].to_numpy(dtype=np.float64)
            p_v = tp_v / np.maximum(1.0, tp_v + fp_v)
            r_v = tp_v / np.maximum(1.0, tp_v + fn_v)
            f1_macro = float(np.mean(2.0 * p_v * r_v / np.maximum(1e-9, p_v + r_v)))
            clutter_removed_pct = float(
                100.0 * (1.0 - fp_v.sum() / np.maximum(1.0, clut_sub["orig_n_clutter"].sum()))
            )
        else:
            f1_macro = f1
            clutter_removed_pct = 0.0

        return {
            "n_frames": int(len(sub)),
            "tp": int(tp),
            "fp": int(fp),
            "fn": int(fn),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_micro": round(f1, 4),
            "f1_macro_cluttered": round(f1_macro, 4),
            "clutter_removed_pct": round(clutter_removed_pct, 2),
            "raw_bbox_median_rel_err": round(raw_err, 4),
            "cln_bbox_median_rel_err": round(cln_err, 4),
            "raw_bbox_mean_scale_ratio": round(raw_mean_ratio, 3),
            "cln_bbox_mean_scale_ratio": round(cln_mean_ratio, 3),
        }

    metrics = {
        "overall": summarize(df),
        "by_weather": {
            env: summarize(sub) for env, sub in df.groupby("environment", sort=True)
        },
        "adverse_weather_combined": summarize(
            df[df["environment"].isin(["heavy_rain", "fog", "snow"])]
        ),
        "feature_cols": FEATURE_COLS,
    }
    out_json = os.path.join(DATA_DIR, "denoiser_metrics.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print("\n=== DENOISER SUMMARY ===")
    print("OVERALL:", metrics["overall"])
    print("ADVERSE (rain/fog/snow):", metrics["adverse_weather_combined"])
    for env, m in metrics["by_weather"].items():
        print(
            f"  {env:12s} | P={m['precision']:.3f} R={m['recall']:.3f} F1={m['f1_micro']:.3f} "
            f"| clutter_rm={m['clutter_removed_pct']:5.1f}% "
            f"| bbox_scale raw={m['raw_bbox_mean_scale_ratio']:.2f}x -> cln={m['cln_bbox_mean_scale_ratio']:.2f}x"
        )


if __name__ == "__main__":
    main()
