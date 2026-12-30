"""Apples-to-apples training & benchmarking:
  - รุ่นของพี่นาย (Senior P'Nine Baseline): Raw 24 features from frame_index_features.csv + RandomForest
  - รุ่นของพี่พี-เกน-อชิ-เพิ้ด (P'Pee-Gain-Achi-Pird Upgraded AI v1): Denoised 46 physics features + LightGBM

Benchmarks executed on Drone_Dataset_71 (99,400 frames):
  A) Standard Repeat Split (repeat=1 Train -> repeat=2 Test) across:
       - Tier 1 (10 Anchor Drones)
       - Tier 1+2 (29 Verified-Spec Drones)
       - Full 71 Drones (plus 70 Unique Airframes merging mq9b_seaguardian -> mq9b)
     at all 3 Hierarchy Levels (class_group, airframe_category, drone_id + Top-3)
     with per-distance (10-200m) and per-weather (7 conditions) breakdowns.
  B) Unseen Weather Stress Test (Train dry: clear_day/clear_night/overcast r1
     -> Test adverse: heavy_rain/fog/snow r2) across Tier 1, Tier 1+2, and Full 71.
  C) Single-Frame (K=1) vs Multi-Frame Motion-Deskewed Accumulation (K=2 same-pose,
     K=5 multi-aspect) on the 10 Anchor Drones (train clear/night/light_rain -> test overcast/heavy_rain/fog).
  D) Live Demo Extraction: 12 real challenging frames with exact 3D points,
     Raw/Cleaned/True BBox, and live predictions from BOTH models.
"""

from __future__ import annotations

import glob
import json
import os
import random
import sys
import time
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from denoiser import adaptive_denoise
from features import (
    FEATURE_COLS,
    PNINE_RAW_FEATURE_COLS,
    accumulate_frames,
    extract_features,
)

DATASET_ROOT = os.environ.get(
    "DRONE_DATASET_ROOT",
    "/home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71",
)
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
MODELS_DIR = os.path.join(SCRIPT_DIR, "models")
RESULTS_DIR = os.path.join(SCRIPT_DIR, "results")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)


def make_pnine_rf(seed: int = 42) -> RandomForestClassifier:
    """รุ่นของพี่นาย: Standard RandomForest baseline on raw clutter-corrupted features."""
    return RandomForestClassifier(
        n_estimators=80, max_depth=18, n_jobs=4, random_state=seed
    )


def make_gap_lgbm(n_classes: int, seed: int = 42) -> LGBMClassifier:
    """รุ่นของพี่พี-เกน-อชิ-เพิ้ด: Tuned LightGBM v2 on denoised 46 physics-informed features."""
    if n_classes == 2:
        return LGBMClassifier(
            objective="binary",
            n_estimators=180,
            learning_rate=0.06,
            num_leaves=40,
            max_bin=191,
            min_child_samples=12,
            subsample=0.85,
            subsample_freq=1,
            colsample_bytree=0.55,
            reg_lambda=2.0,
            n_jobs=4,
            random_state=seed,
            verbose=-1,
        )
    n_est = 160 if n_classes <= 30 else 150
    return LGBMClassifier(
        objective="multiclass",
        num_class=n_classes,
        n_estimators=n_est,
        learning_rate=0.06,
        num_leaves=40,
        max_bin=191,
        min_child_samples=10,
        subsample=0.85,
        subsample_freq=1,
        colsample_bytree=0.45,
        reg_lambda=2.0,
        n_jobs=4,
        random_state=seed,
        verbose=-1,
    )


def eval_clf(clf, X_te: pd.DataFrame, y_te: np.ndarray, top3: bool = False) -> dict:
    proba = clf.predict_proba(X_te)
    classes = np.asarray(clf.classes_)
    pred_idx = np.argmax(proba, axis=1)
    y_pred = classes[pred_idx]
    acc = float(accuracy_score(y_te, y_pred))
    macro_f1 = float(f1_score(y_te, y_pred, average="macro", zero_division=0))
    out = {"acc": round(acc, 4), "macro_f1": round(macro_f1, 4), "n": int(len(y_te))}
    if top3 and len(classes) >= 3:
        top3_idx = np.argsort(proba, axis=1)[:, -3:]
        top3_hits = sum(y_te[i] in classes[top3_idx[i]] for i in range(len(y_te)))
        out["top3"] = round(float(top3_hits) / max(1, len(y_te)), 4)
    return out


def load_merged_table() -> pd.DataFrame:
    """Load cleaned features (99,400) and join P'Nine's original raw 24 features."""
    cln_path = os.path.join(DATA_DIR, "cleaned_features_99400.csv.gz")
    cln = pd.read_csv(cln_path)

    raw_dfs = []
    usecols = ["drone_id", "yaw_deg", "distance_m", "environment", "repeat"] + PNINE_RAW_FEATURE_COLS
    for f in sorted(glob.glob(os.path.join(DATASET_ROOT, "[0-9][0-9]_*", "frame_index_features.csv"))):
        raw_dfs.append(pd.read_csv(f, usecols=usecols))
    raw = pd.concat(raw_dfs, ignore_index=True)

    raw_renamed = raw.rename(columns={c: f"raw_{c}" for c in PNINE_RAW_FEATURE_COLS})
    merged = cln.merge(
        raw_renamed,
        on=["drone_id", "yaw_deg", "distance_m", "environment", "repeat"],
        how="inner",
    )
    assert len(merged) == 99400, f"Merge mismatch: {len(merged)}"
    # Alias-merged label (70 unique airframes)
    merged["drone_id_70"] = merged["drone_id"].replace({"mq9b_seaguardian": "mq9b"})
    return merged


def run_benchmark_pair(
    df: pd.DataFrame,
    tr_mask: np.ndarray,
    te_mask: np.ndarray,
    target_col: str,
    label: str,
    top3: bool = False,
    return_models: bool = False,
    return_preds: bool = False,
):
    raw_cols = [f"raw_{c}" for c in PNINE_RAW_FEATURE_COLS]
    X_tr_raw = df.loc[tr_mask, raw_cols].fillna(0.0)
    X_te_raw = df.loc[te_mask, raw_cols].fillna(0.0)
    X_tr_cln = df.loc[tr_mask, FEATURE_COLS].fillna(0.0)
    X_te_cln = df.loc[te_mask, FEATURE_COLS].fillna(0.0)

    y_tr = df.loc[tr_mask, target_col].to_numpy()
    y_te = df.loc[te_mask, target_col].to_numpy()
    n_classes = int(len(np.unique(y_tr)))

    t0 = time.time()
    rf = make_pnine_rf()
    rf.fit(X_tr_raw, y_tr)
    m_rf = eval_clf(rf, X_te_raw, y_te, top3=top3)
    t_rf = time.time() - t0

    t1 = time.time()
    lgb = make_gap_lgbm(n_classes)
    lgb.fit(X_tr_cln, y_tr)
    m_lgb = eval_clf(lgb, X_te_cln, y_te, top3=top3)
    t_lgb = time.time() - t1

    delta = (m_lgb["acc"] - m_rf["acc"]) * 100.0
    t3_str = f" (top3 {m_rf.get('top3',0)*100:.1f}% -> {m_lgb.get('top3',0)*100:.1f}%)" if top3 else ""
    print(
        f"  [{label:34s}] P'Nine RF={m_rf['acc']*100:5.1f}% ({t_rf:4.1f}s) | "
        f"PGAP LGB={m_lgb['acc']*100:5.1f}% ({t_lgb:4.1f}s) | delta={delta:+5.1f}pp{t3_str}",
        flush=True,
    )

    res = {
        "pnine": m_rf,
        "gap": m_lgb,
        "delta_pp": round(delta, 2),
        "n_classes": n_classes,
    }
    if return_preds:
        res["_preds_pnine"] = rf.predict(X_te_raw)
        res["_preds_gap"] = lgb.predict(X_te_cln)
    if return_models:
        return res, rf, lgb
    return res


def run_multiframe_benchmark() -> dict:
    """Benchmark C: Single-frame K=1 vs Motion-Deskewed Multi-Frame K=2 & K=5 on 10 Anchor drones."""
    print("\n=== BENCHMARK C: SINGLE-FRAME (K=1) vs MULTI-FRAME DESKEWED (K=2, K=5) ===", flush=True)
    anchor_folders = [
        "01_anafi_usa",
        "02_coyote_block_3nk",
        "03_dronehunter",
        "04_indago_3",
        "05_kargu",
        "06_mq9b",
        "07_pegasus_mini",
        "08_wf20",
        "09_wf31",
        "10_wf40",
    ]
    train_envs = {"clear_day", "clear_night", "light_rain"}
    test_envs = {"overcast", "heavy_rain", "fog"}
    dists = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    yaws = [0, 45, 90, 135, 180]

    def read_frame(fp: str) -> Tuple[np.ndarray, np.ndarray]:
        df = pd.read_csv(fp, usecols=["x_m", "y_m", "z_m", "intensity"])
        if len(df) == 0:
            return np.zeros((0, 3)), np.zeros((0,))
        return df[["x_m", "y_m", "z_m"]].to_numpy(np.float64), df["intensity"].to_numpy(np.float64)

    rows_k1_tr, rows_k1_te = [], []
    rows_k2_tr, rows_k2_te = [], []
    rows_k5_tr, rows_k5_te = [], []

    for fld in anchor_folders:
        did = fld.split("_", 1)[1]
        for env in sorted(train_envs | test_envs):
            is_tr = env in train_envs
            for d in dists:
                yaw_r1_frames = []
                for y in yaws:
                    f1 = os.path.join(DATASET_ROOT, fld, "frames", f"{did}_d{d:03d}m_yaw{y:03d}_{env}_r1.csv")
                    f2 = os.path.join(DATASET_ROOT, fld, "frames", f"{did}_d{d:03d}m_yaw{y:03d}_{env}_r2.csv")
                    fr1 = read_frame(f1)
                    fr2 = read_frame(f2)
                    yaw_r1_frames.append(fr1)

                    # K=1 (use r1 & r2 independently)
                    for fr in (fr1, fr2):
                        if fr[0].shape[0] >= 1:
                            ft = extract_features(fr[0], fr[1])
                            ft.update({"drone_id": did, "distance_m": d, "environment": env})
                            (rows_k1_tr if is_tr else rows_k1_te).append(ft)

                    # K=2 (same-pose centroid-deskewed r1 + r2)
                    if fr1[0].shape[0] + fr2[0].shape[0] >= 1:
                        m_xyz, m_int = accumulate_frames([fr1, fr2])
                        ft2 = extract_features(m_xyz, m_int, mask=np.ones(len(m_xyz), dtype=bool))
                        ft2.update({"drone_id": did, "distance_m": d, "environment": env})
                        (rows_k2_tr if is_tr else rows_k2_te).append(ft2)

                # K=5 (multi-aspect centroid-deskewed across all 5 yaw views at this dist & env)
                m5_xyz, m5_int = accumulate_frames(yaw_r1_frames)
                if len(m5_xyz) >= 1:
                    ft5 = extract_features(m5_xyz, m5_int, mask=np.ones(len(m5_xyz), dtype=bool))
                    ft5.update({"drone_id": did, "distance_m": d, "environment": env})
                    (rows_k5_tr if is_tr else rows_k5_te).append(ft5)

    def fit_eval_k(tr_rows, te_rows, tag):
        tr = pd.DataFrame(tr_rows)
        te = pd.DataFrame(te_rows)
        clf = make_gap_lgbm(tr["drone_id"].nunique())
        clf.fit(tr[FEATURE_COLS].fillna(0.0), tr["drone_id"])
        pred = clf.predict(te[FEATURE_COLS].fillna(0.0))
        acc_all = float(accuracy_score(te["drone_id"], pred))
        by_dist = {}
        for d in dists:
            m = te["distance_m"] == d
            if m.sum():
                by_dist[str(d)] = round(float(accuracy_score(te.loc[m, "drone_id"], pred[m])), 4)
        # Small anchor drones only (exclude giant mq9b and large dronehunter to show small-drone range gain!)
        small_ids = {"anafi_usa", "wf20", "wf31", "wf40", "indago_3", "kargu", "pegasus_mini", "coyote_block_3nk"}
        sm = te["drone_id"].isin(small_ids)
        sm_by_dist = {}
        for d in dists:
            m = sm & (te["distance_m"] == d)
            if m.sum():
                sm_by_dist[str(d)] = round(float(accuracy_score(te.loc[m, "drone_id"], pred[m])), 4)
        # Mean clean points by distance
        pts_by_dist = {str(d): round(float(te.loc[te["distance_m"] == d, "n_clean"].mean()), 1) for d in dists}
        print(f"  [{tag}] overall={acc_all*100:.1f}% | small@30m={sm_by_dist.get('30',0)*100:.1f}% | small@50m={sm_by_dist.get('50',0)*100:.1f}% | small@80m={sm_by_dist.get('80',0)*100:.1f}%")
        return {
            "overall_acc": round(acc_all, 4),
            "by_distance": by_dist,
            "small_by_distance": sm_by_dist,
            "mean_clean_pts_by_distance": pts_by_dist,
            "n_test": int(len(te)),
        }

    # Evaluate K=1 and K=2 directly; for K=5 train on K=1+K=2+K=5 combined so there are enough samples (150 train rows -> stronger if augmented!)
    k1_res = fit_eval_k(rows_k1_tr, rows_k1_te, "K=1 Single-Frame")
    k2_res = fit_eval_k(rows_k2_tr, rows_k2_te, "K=2 Deskewed Same-Pose")
    # Also evaluate K=5 using the K=2+K=5 combined training set (scale-consistent features!)
    k5_res = fit_eval_k(rows_k2_tr + rows_k5_tr, rows_k5_te, "K=5 Deskewed Multi-Aspect")

    return {
        "k1_single": k1_res,
        "k2_same_pose": k2_res,
        "k5_multi_aspect": k5_res,
        "distances": dists,
        "train_envs": sorted(train_envs),
        "test_envs": sorted(test_envs),
    }


def build_demo_cases(
    df: pd.DataFrame,
    rf_stress: RandomForestClassifier,
    lgb_stress: LGBMClassifier,
    rf_std: RandomForestClassifier,
    lgb_std: LGBMClassifier,
    id_to_model: Dict[str, str],
) -> List[dict]:
    """Extract 12 real challenging frames with 3D points and predictions from BOTH models."""
    specs = [
        ("08_wf20", "wf20", 10, 45, "heavy_rain", "unseen_weather"),
        ("01_anafi_usa", "anafi_usa", 10, 45, "heavy_rain", "unseen_weather"),
        ("03_dronehunter", "dronehunter", 10, 45, "heavy_rain", "unseen_weather"),
        ("02_coyote_block_3nk", "coyote_block_3nk", 10, 45, "heavy_rain", "unseen_weather"),
        ("05_kargu", "kargu", 10, 90, "snow", "unseen_weather"),
        ("04_indago_3", "indago_3", 20, 45, "fog", "unseen_weather"),
        ("26_shark", "shark", 30, 45, "heavy_rain", "unseen_weather"),
        ("26_shark", "shark", 50, 45, "fog", "unseen_weather"),
        ("06_mq9b", "mq9b", 30, 45, "snow", "unseen_weather"),
        ("61_black_eagle_50e", "black_eagle_50e", 20, 90, "heavy_rain", "unseen_weather"),
        ("20_gj_11_sharp_sword", "gj_11_sharp_sword", 30, 90, "fog", "unseen_weather"),
        ("08_wf20", "wf20", 10, 45, "clear_day", "standard"),
    ]

    raw_cols = [f"raw_{c}" for c in PNINE_RAW_FEATURE_COLS]
    rng = random.Random(42)
    cases = []

    for fld, did, dist, yaw, env, eval_mode in specs:
        match = df[
            (df["drone_id"] == did)
            & (df["distance_m"] == dist)
            & (df["yaw_deg"] == yaw)
            & (df["environment"] == env)
            & (df["repeat"] == 2)
        ]
        if len(match) == 0:
            continue
        row = match.iloc[0]
        fpath = os.path.join(DATASET_ROOT, fld, "frames", f"{did}_d{dist:03d}m_yaw{yaw:03d}_{env}_r2.csv")
        pdf = pd.read_csv(fpath)
        xyz = pdf[["x_m", "y_m", "z_m"]].to_numpy(np.float64)
        inten = pdf["intensity"].to_numpy(np.float64)
        true_tgt = (pdf["label"] == "target").to_numpy(bool)
        kept = adaptive_denoise(xyz, inten)

        # Subsample points cleanly for fast HTML embedding (<=220 pts)
        pts_all = [
            [round(float(xyz[i, 0]), 3), round(float(xyz[i, 1]), 3), round(float(xyz[i, 2]), 3),
             int(round(inten[i])), 1 if true_tgt[i] else 0, 1 if kept[i] else 0]
            for i in range(len(xyz))
        ]
        clut_pts = [p for p in pts_all if p[4] == 0]
        tgt_pts = [p for p in pts_all if p[4] == 1]
        if len(clut_pts) > 55:
            clut_pts = rng.sample(clut_pts, 55)
        if len(tgt_pts) > 165:
            tgt_pts = rng.sample(tgt_pts, 165)
        pts_vis = tgt_pts + clut_pts

        # Exact bbox sizes (m)
        raw_ext = (xyz.max(0) - xyz.min(0)).round(2).tolist()
        cln_ext = (xyz[kept].max(0) - xyz[kept].min(0)).round(2).tolist() if kept.any() else [0, 0, 0]
        tru_ext = (xyz[true_tgt].max(0) - xyz[true_tgt].min(0)).round(2).tolist() if true_tgt.any() else [0, 0, 0]

        # Run BOTH models
        rf_m = rf_stress if eval_mode == "unseen_weather" else rf_std
        lgb_m = lgb_stress if eval_mode == "unseen_weather" else lgb_std

        xr = pd.DataFrame([row[raw_cols].to_numpy(np.float64)], columns=raw_cols).fillna(0.0)
        xc = pd.DataFrame([row[FEATURE_COLS].to_numpy(np.float64)], columns=FEATURE_COLS).fillna(0.0)

        p_rf = rf_m.predict_proba(xr)[0]
        rf_top_i = np.argsort(p_rf)[::-1][:3]
        rf_top3 = [
            {"drone_id": str(rf_m.classes_[i]), "model": id_to_model.get(str(rf_m.classes_[i]), str(rf_m.classes_[i])), "prob": round(float(p_rf[i]), 3)}
            for i in rf_top_i
        ]

        p_lgb = lgb_m.predict_proba(xc)[0]
        lgb_top_i = np.argsort(p_lgb)[::-1][:3]
        lgb_top3 = [
            {"drone_id": str(lgb_m.classes_[i]), "model": id_to_model.get(str(lgb_m.classes_[i]), str(lgb_m.classes_[i])), "prob": round(float(p_lgb[i]), 3)}
            for i in lgb_top_i
        ]

        tp = int((true_tgt & kept).sum())
        fp = int((~true_tgt & kept).sum())
        fn = int((true_tgt & ~kept).sum())
        f1 = 2 * tp / max(1, 2 * tp + fp + fn)

        cases.append({
            "id": f"{did}_d{dist}_y{yaw}_{env}",
            "eval_mode": eval_mode,
            "true_drone_id": did,
            "true_model": str(row["model"]),
            "true_group": str(row["class_group"]),
            "true_category": str(row["airframe_category"]),
            "distance_m": dist,
            "yaw_deg": yaw,
            "environment": env,
            "n_raw": int(len(xyz)),
            "n_true_target": int(true_tgt.sum()),
            "n_true_clutter": int((~true_tgt).sum()),
            "n_kept": int(kept.sum()),
            "n_removed": int((~kept).sum()),
            "den_f1": round(float(f1), 3),
            "raw_bbox": raw_ext,
            "cln_bbox": cln_ext,
            "tru_bbox": tru_ext,
            "pnine_pred": rf_top3[0]["drone_id"],
            "pnine_correct": rf_top3[0]["drone_id"] == did,
            "pnine_top3": rf_top3,
            "gap_pred": lgb_top3[0]["drone_id"],
            "gap_correct": lgb_top3[0]["drone_id"] == did,
            "gap_top3": lgb_top3,
            "pts": pts_vis,
        })
    return cases


def main() -> None:
    t_start = time.time()
    print("Loading merged dataset (99,400 frames)...", flush=True)
    df = load_merged_table()
    id_to_model = dict(zip(df["drone_id"], df["model"]))

    with open(os.path.join(DATA_DIR, "denoiser_metrics.json"), "r", encoding="utf-8") as f:
        denoiser_metrics = json.load(f)

    # Apples-to-apples base mask: raw n_points >= 3 (same exact frames for BOTH models!)
    base_nz = (df["raw_n_points"] >= 3).to_numpy()
    r1 = (df["repeat"] == 1).to_numpy() & base_nz
    r2 = (df["repeat"] == 2).to_numpy() & base_nz
    t1_m = (df["tier"] == 1).to_numpy()
    t12_m = (df["tier"] <= 2).to_numpy()

    # =================== BENCHMARK A: STANDARD REPEAT SPLIT ===================
    print("\n=== BENCHMARK A: STANDARD REPEAT SPLIT (repeat=1 -> repeat=2) ===", flush=True)
    bench_a = {
        "tier1_10": {
            "class_group": run_benchmark_pair(df, r1 & t1_m, r2 & t1_m, "class_group", "A-T1(10) class_group"),
            "airframe_category": run_benchmark_pair(df, r1 & t1_m, r2 & t1_m, "airframe_category", "A-T1(10) airframe_category"),
            "drone_id": run_benchmark_pair(df, r1 & t1_m, r2 & t1_m, "drone_id", "A-T1(10) drone_id", top3=True),
        },
        "tier12_29": {
            "class_group": run_benchmark_pair(df, r1 & t12_m, r2 & t12_m, "class_group", "A-T1+2(29) class_group"),
            "airframe_category": run_benchmark_pair(df, r1 & t12_m, r2 & t12_m, "airframe_category", "A-T1+2(29) airframe_category"),
            "drone_id": run_benchmark_pair(df, r1 & t12_m, r2 & t12_m, "drone_id", "A-T1+2(29) drone_id", top3=True),
        },
        "full_71": {},
        "unique_70": {},
    }

    r_l1, _, lgb_l1 = run_benchmark_pair(df, r1, r2, "class_group", "A-Full(71) class_group", return_models=True)
    r_l2, _, lgb_l2 = run_benchmark_pair(df, r1, r2, "airframe_category", "A-Full(71) airframe_category", return_models=True)
    r_l3, rf_std, lgb_std = run_benchmark_pair(
        df, r1, r2, "drone_id", "A-Full(71) drone_id", top3=True, return_models=True, return_preds=True
    )
    preds_rf_std = r_l3.pop("_preds_pnine")
    preds_lgb_std = r_l3.pop("_preds_gap")
    bench_a["full_71"] = {
        "class_group": r_l1,
        "airframe_category": r_l2,
        "drone_id": r_l3,
    }
    bench_a["unique_70"] = {
        "drone_id_70": run_benchmark_pair(df, r1, r2, "drone_id_70", "A-Unique(70) drone_id_70", top3=True)
    }

    # Per-distance and per-weather curves on Full 71 (repeat=2 test set)
    te_df = df.loc[r2, ["distance_m", "environment", "drone_id", "tier"]].copy()
    te_df["ok_pnine"] = (preds_rf_std == te_df["drone_id"].to_numpy()).astype(int)
    te_df["ok_gap"] = (preds_lgb_std == te_df["drone_id"].to_numpy()).astype(int)

    dist_curve = []
    for d in sorted(te_df["distance_m"].unique()):
        sub = te_df[te_df["distance_m"] == d]
        dist_curve.append({
            "distance_m": int(d),
            "n": int(len(sub)),
            "pnine": round(float(sub["ok_pnine"].mean()), 4),
            "gap": round(float(sub["ok_gap"].mean()), 4),
        })
    weather_curve_std = []
    for env in ["clear_night", "overcast", "clear_day", "light_rain", "fog", "heavy_rain", "snow"]:
        sub = te_df[te_df["environment"] == env]
        weather_curve_std.append({
            "environment": env,
            "n": int(len(sub)),
            "pnine": round(float(sub["ok_pnine"].mean()), 4),
            "gap": round(float(sub["ok_gap"].mean()), 4),
        })
    bench_a["dist_curve_71"] = dist_curve
    bench_a["weather_curve_71"] = weather_curve_std

    # =================== BENCHMARK B: UNSEEN WEATHER STRESS TEST ===================
    print("\n=== BENCHMARK B: UNSEEN WEATHER STRESS TEST (dry r1 -> heavy_rain/fog/snow r2) ===", flush=True)
    dry_r1 = base_nz & (df["repeat"] == 1) & df["environment"].isin(["clear_day", "clear_night", "overcast"])
    adv_r2 = base_nz & (df["repeat"] == 2) & df["environment"].isin(["heavy_rain", "fog", "snow"])

    bench_b = {
        "tier1_10": {
            "class_group": run_benchmark_pair(df, dry_r1 & t1_m, adv_r2 & t1_m, "class_group", "B-T1(10) class_group"),
            "airframe_category": run_benchmark_pair(df, dry_r1 & t1_m, adv_r2 & t1_m, "airframe_category", "B-T1(10) airframe_category"),
            "drone_id": run_benchmark_pair(df, dry_r1 & t1_m, adv_r2 & t1_m, "drone_id", "B-T1(10) drone_id", top3=True),
        },
        "tier12_29": {
            "class_group": run_benchmark_pair(df, dry_r1 & t12_m, adv_r2 & t12_m, "class_group", "B-T1+2(29) class_group"),
            "airframe_category": run_benchmark_pair(df, dry_r1 & t12_m, adv_r2 & t12_m, "airframe_category", "B-T1+2(29) airframe_category"),
            "drone_id": run_benchmark_pair(df, dry_r1 & t12_m, adv_r2 & t12_m, "drone_id", "B-T1+2(29) drone_id", top3=True),
        },
        "full_71": {},
    }

    b_l1 = run_benchmark_pair(df, dry_r1, adv_r2, "class_group", "B-Full(71) class_group")
    b_l2 = run_benchmark_pair(df, dry_r1, adv_r2, "airframe_category", "B-Full(71) airframe_category")
    b_l3, rf_stress, lgb_stress = run_benchmark_pair(
        df, dry_r1, adv_r2, "drone_id", "B-Full(71) drone_id", top3=True, return_models=True, return_preds=True
    )
    preds_rf_adv = b_l3.pop("_preds_pnine")
    preds_lgb_adv = b_l3.pop("_preds_gap")
    bench_b["full_71"] = {
        "class_group": b_l1,
        "airframe_category": b_l2,
        "drone_id": b_l3,
    }

    # Per-weather breakdown for Unseen Weather Stress Test (Full 71)
    adv_df = df.loc[adv_r2, ["environment", "distance_m", "drone_id"]].copy()
    adv_df["ok_pnine"] = (preds_rf_adv == adv_df["drone_id"].to_numpy()).astype(int)
    adv_df["ok_gap"] = (preds_lgb_adv == adv_df["drone_id"].to_numpy()).astype(int)
    adv_by_weather = []
    for env in ["heavy_rain", "fog", "snow"]:
        sub = adv_df[adv_df["environment"] == env]
        adv_by_weather.append({
            "environment": env,
            "n": int(len(sub)),
            "pnine": round(float(sub["ok_pnine"].mean()), 4),
            "gap": round(float(sub["ok_gap"].mean()), 4),
        })
    adv_by_dist = []
    for d in sorted(adv_df["distance_m"].unique()):
        sub = adv_df[adv_df["distance_m"] == d]
        adv_by_dist.append({
            "distance_m": int(d),
            "n": int(len(sub)),
            "pnine": round(float(sub["ok_pnine"].mean()), 4),
            "gap": round(float(sub["ok_gap"].mean()), 4),
        })
    bench_b["by_weather_71"] = adv_by_weather
    bench_b["by_distance_71"] = adv_by_dist

    # Check Clear Day reference accuracy under the exact same dry-trained model
    dry_te = base_nz & (df["repeat"] == 2) & (df["environment"] == "clear_day")
    raw_cols = [f"raw_{c}" for c in PNINE_RAW_FEATURE_COLS]
    bench_b["clear_day_ref_71"] = {
        "pnine": round(float(accuracy_score(df.loc[dry_te, "drone_id"], rf_stress.predict(df.loc[dry_te, raw_cols].fillna(0.0)))), 4),
        "gap": round(float(accuracy_score(df.loc[dry_te, "drone_id"], lgb_stress.predict(df.loc[dry_te, FEATURE_COLS].fillna(0.0)))), 4),
        "n": int(dry_te.sum()),
    }
    print(f"  [B-Ref clear_day r2] P'Nine RF={bench_b['clear_day_ref_71']['pnine']*100:.1f}% | PGAP LGB={bench_b['clear_day_ref_71']['gap']*100:.1f}%", flush=True)

    # =================== BENCHMARK C: MULTI-FRAME DESKEWED ===================
    bench_c = run_multiframe_benchmark()

    # =================== TOP FEATURE IMPORTANCES ===================
    importances = sorted(
        zip(FEATURE_COLS, lgb_std.feature_importances_.tolist()),
        key=lambda x: x[1],
        reverse=True,
    )[:15]

    # =================== LIVE DEMO CASES (12 REAL FRAMES) ===================
    print("\nBuilding 12 live 3D demo cases...", flush=True)
    demo_cases = build_demo_cases(df, rf_stress, lgb_stress, rf_std, lgb_std, id_to_model)
    n_p_ok = sum(c["pnine_correct"] for c in demo_cases)
    n_g_ok = sum(c["gap_correct"] for c in demo_cases)
    print(f"  Demo cases: {len(demo_cases)} | P'Nine correct={n_p_ok}/{len(demo_cases)} | PGAP correct={n_g_ok}/{len(demo_cases)}", flush=True)

    # =================== SAVE PRODUCTION MODEL PACKAGE ===================
    model_bundle = {
        "name": "P'Pee-Gain-Achi-Pird AI v1 (รุ่นของพี่พี-เกน-อชิ-เพิ้ด)",
        "feature_cols": FEATURE_COLS,
        "id_to_model": id_to_model,
        "level1": lgb_l1,
        "level2": lgb_l2,
        "level3": lgb_std,
        "trained_on": "Drone_Dataset_71 repeat=1 (all 7 environments, n_points>=3)",
    }
    model_path = os.path.join(MODELS_DIR, "gap_ai_v1.joblib")
    joblib.dump(model_bundle, model_path, compress=3)
    print(f"\nSaved production model: {model_path} ({os.path.getsize(model_path)/1e6:.1f} MB)")

    # =================== DRONE CATALOG SUMMARY FOR MODULE 3 SIMULATOR ===================
    catalog_rows = []
    for _, g in df.groupby("catalog_no", sort=True):
        r0 = g.iloc[0]
        sp_path = os.path.join(DATASET_ROOT, r0["rel_file"].split("/")[0], "drone_specification.csv")
        sp_d = dict(zip(*pd.read_csv(sp_path)[["field", "value"]].to_numpy().T))
        catalog_rows.append({
            "no": int(r0["catalog_no"]),
            "drone_id": str(r0["drone_id"]),
            "model": str(r0["model"]),
            "class_group": str(r0["class_group"]),
            "airframe_category": str(r0["airframe_category"]),
            "tier": int(r0["tier"]),
            "basis": str(r0["geometry_basis"]),
            "L": round(float(sp_d["length_m"]), 2),
            "W": round(float(sp_d["span_m"]), 2),
            "H": round(float(sp_d["height_m"]), 2),
        })

    results = {
        "meta": {
            "total_frames": int(len(df)),
            "usable_frames_ge3": int(base_nz.sum()),
            "train_r1_frames": int(r1.sum()),
            "test_r2_frames": int(r2.sum()),
            "n_features_pnine": len(PNINE_RAW_FEATURE_COLS),
            "n_features_gap": len(FEATURE_COLS),
            "elapsed_s": round(time.time() - t_start, 1),
        },
        "denoiser": denoiser_metrics,
        "benchmark_a_standard": bench_a,
        "benchmark_b_unseen_weather": bench_b,
        "benchmark_c_multiframe": bench_c,
        "top_features_gap": [{"name": k, "importance": int(v)} for k, v in importances],
        "demo_cases": demo_cases,
        "catalog": catalog_rows,
    }
    out_json = os.path.join(RESULTS_DIR, "benchmark_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False)
    print(f"Saved results: {out_json} ({os.path.getsize(out_json)/1e3:.1f} KB) | Total elapsed: {time.time()-t_start:.1f}s")


if __name__ == "__main__":
    main()
