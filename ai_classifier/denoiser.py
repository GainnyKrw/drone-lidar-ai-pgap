"""Scale-free adaptive DBSCAN + intensity-aware SOR clutter denoiser.

Uses ONLY sensor-observable 3D coordinates (xyz) and return intensity.
Never reads simulation ground-truth columns (label, strict_roi, part).
"""

from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree
from sklearn.cluster import DBSCAN


def adaptive_denoise(xyz: np.ndarray, intensity: np.ndarray) -> np.ndarray:
    """Return boolean mask of points predicted to belong to the drone target.

    Parameters
    ----------
    xyz : np.ndarray, shape (N, 3)
        Raw point coordinates (x_m, y_m, z_m) in sensor frame (meters).
    intensity : np.ndarray, shape (N,)
        Raw LiDAR return intensity values.

    Returns
    -------
    keep : np.ndarray, shape (N,), dtype=bool
        True for points kept as target drone, False for removed clutter/noise.
    """
    xyz = np.asarray(xyz, dtype=np.float64)
    intensity = np.asarray(intensity, dtype=np.float64)
    n = xyz.shape[0]
    if n == 0:
        return np.zeros(0, dtype=bool)
    if n < 3:
        return np.ones(n, dtype=bool)

    # 1. Estimate local target-core spacing from k-NN distances (scale-free + angular floor)
    r_med = float(np.median(np.linalg.norm(xyz, axis=1)))
    ang_floor = max(0.22, 0.011 * r_med)

    k = min(5, n - 1)
    tree = cKDTree(xyz)
    dists, _ = tree.query(xyz, k=k + 1)
    dk = dists[:, -1]

    # Estimate core spacing on high-confidence returns so clutter does not inflate eps
    hi_int = intensity >= 12.0
    dk_ref = dk[hi_int] if int(hi_int.sum()) >= 5 else dk
    core_spacing = float(np.percentile(dk_ref, 50))
    eps = float(np.clip(max(3.0 * core_spacing, ang_floor), 0.22, 6.5))
    min_samples = 2 if n < 40 else 3

    labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(xyz)
    uniq = [int(c) for c in np.unique(labels) if c != -1]

    if not uniq:
        # Sparse-cloud fallback: radial MAD filter around coordinate-wise median
        med = np.median(xyz, axis=0)
        r = np.linalg.norm(xyz - med, axis=1)
        med_r = float(np.median(r))
        mad_r = float(np.median(np.abs(r - med_r))) + 1e-6
        keep = r <= (med_r + 2.5 * mad_r)
        return keep if keep.any() else np.ones(n, dtype=bool)

    # 2. Select primary cluster maximizing size * (1 + 0.06 * mean_intensity)
    def cluster_score(c: int) -> float:
        m = labels == c
        return float(m.sum()) * (1.0 + 0.06 * float(np.mean(intensity[m])))

    main_c = max(uniq, key=cluster_score)
    keep = (labels == main_c).copy()

    # 3. Iterative chaining wingtip/tail + shadowed solid-airframe merge
    remaining = [c for c in uniq if c != main_c]
    changed = True
    while changed and remaining:
        changed = False
        kept_pts = xyz[keep]
        kept_tree = cKDTree(kept_pts)
        kept_span = float(np.linalg.norm(kept_pts.max(axis=0) - kept_pts.min(axis=0)))
        kept_int_med = float(np.median(intensity[keep]))
        merge_dist_thr = max(eps * 2.5, 0.55 * kept_span, ang_floor * 2.5)
        next_rem = []
        for c in remaining:
            m = labels == c
            c_size = int(m.sum())
            c_int_mean = float(np.mean(intensity[m]))
            c_int_p75 = float(np.percentile(intensity[m], 75))
            d_to_kept = float(kept_tree.query(xyz[m], k=1)[0].min())
            is_solid_part = (
                c_size >= 3
                and c_int_mean >= 14.5
                and c_int_p75 >= 15.0
                and d_to_kept <= 25.0
            )
            int_ok = c_int_mean >= max(12.0, 0.50 * kept_int_med)
            is_near_part = d_to_kept < merge_dist_thr and (
                int_ok
                or (c_size >= max(5, int(0.10 * keep.sum())) and c_int_mean >= 9.0)
            )
            if is_solid_part or is_near_part:
                keep |= m
                changed = True
            else:
                next_rem.append(c)
        remaining = next_rem

    # 3b. Rescue high-intensity border/wingtip points labeled -1 near kept cloud
    noise_idx = np.where(~keep)[0]
    if len(noise_idx) > 0:
        kept_pts = xyz[keep]
        kept_tree = cKDTree(kept_pts)
        kept_int_p25 = float(np.percentile(intensity[keep], 25))
        d_noise = kept_tree.query(xyz[noise_idx], k=1)[0]
        rescue_dist = max(eps * 2.0, ang_floor * 2.0)
        rescue = (d_noise <= rescue_dist) & (
            intensity[noise_idx] >= max(13.0, 0.65 * kept_int_p25)
        )
        if rescue.any():
            keep[noise_idx[rescue]] = True

    # 4. Gentle intensity-aware SOR (only drops boundary clutter with intensity < 12.0)
    if int(keep.sum()) >= 10:
        sub_idx = np.where(keep)[0]
        sub_xyz = xyz[sub_idx]
        sk = min(4, len(sub_xyz) - 1)
        sd = cKDTree(sub_xyz).query(sub_xyz, k=sk + 1)[0][:, 1:].mean(axis=1)
        q25, q75 = np.percentile(sd, [25, 75])
        thr = float(q75 + 2.2 * (q75 - q25 + 1e-6))
        drop_mask = (sd > thr) & (intensity[sub_idx] < 12.0)
        if int((~drop_mask).sum()) >= 1:
            keep[sub_idx[drop_mask]] = False

    return keep
