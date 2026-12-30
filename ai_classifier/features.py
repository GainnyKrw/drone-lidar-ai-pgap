"""Physics-informed feature extraction and motion-deskewed multi-frame accumulation.

All 36+ extracted features use ONLY sensor-observable xyz & intensity after
clutter denoising. Never reads ground-truth simulation metadata.
"""

from __future__ import annotations

import math
from typing import Iterable, List, Optional, Tuple

import numpy as np

from denoiser import adaptive_denoise

# Canonical ordered feature list for model training and inference
FEATURE_COLS: List[str] = [
    # Counts (4)
    "n_clean",
    "n_raw",
    "clean_ratio",
    "log_n_clean",
    # Range & physics normalization (8)
    "range_m",
    "log_range_m",
    "norm_return_r2",
    "log_norm_return_r2",
    "az_span_deg",
    "el_span_deg",
    "ang_area_deg2",
    "pts_per_deg2",
    # True-scale 3D physical extents (14) — NO unit-sphere normalization!
    "dx",
    "dy",
    "dz",
    "dim_max",
    "dim_mid",
    "dim_min",
    "diag_m",
    "horiz_span_m",
    "bbox_vol_m3",
    "aspect_max_mid",
    "aspect_max_min",
    "aspect_mid_min",
    "vol_density",
    "iqr_x",
    "iqr_y",
    "iqr_z",
    # 3D PCA shape descriptors (11)
    "eig1",
    "eig2",
    "eig3",
    "linearity",
    "planarity",
    "scattering",
    "omnivariance",
    "anisotropy",
    "eigenentropy",
    "std_r",
    "std_z",
    # Intensity / material profile (7)
    "int_mean",
    "int_std",
    "int_p25",
    "int_p50",
    "int_p75",
    "int_p90",
    "int_max",
]

# Exact list of raw baseline feature columns from P'Nine's frame_index_features.csv
PNINE_RAW_FEATURE_COLS: List[str] = [
    "n_points",
    "extent_x_m",
    "extent_y_m",
    "extent_z_m",
    "max_extent_m",
    "horizontal_extent_m",
    "eig1",
    "eig2",
    "eig3",
    "linearity",
    "planarity",
    "scattering",
    "omnivariance",
    "anisotropy",
    "eigenentropy",
    "z_std_m",
    "range_std_m",
    "intensity_mean",
    "intensity_std",
    "intensity_max",
    "angular_width_deg",
    "angular_height_deg",
    "points_per_deg2",
    "centroid_range_m",
]


def _empty_features(n_raw: int = 0) -> dict:
    out = {c: 0.0 for c in FEATURE_COLS}
    out["n_raw"] = float(n_raw)
    return out


def extract_features(
    xyz_raw: np.ndarray,
    intensity_raw: np.ndarray,
    mask: Optional[np.ndarray] = None,
) -> dict:
    """Extract physics-informed geometric, PCA, and intensity features.

    If `mask` is None, runs `adaptive_denoise(xyz_raw, intensity_raw)` first.
    """
    xyz_raw = np.asarray(xyz_raw, dtype=np.float64)
    intensity_raw = np.asarray(intensity_raw, dtype=np.float64)
    n_raw = int(xyz_raw.shape[0])
    if n_raw == 0:
        return _empty_features(0)

    if mask is None:
        mask = adaptive_denoise(xyz_raw, intensity_raw)
    else:
        mask = np.asarray(mask, dtype=bool)

    xyz_c = xyz_raw[mask]
    int_c = intensity_raw[mask]
    n_clean = int(xyz_c.shape[0])
    if n_clean == 0:
        return _empty_features(n_raw)

    # Counts
    clean_ratio = n_clean / float(n_raw)
    log_n_clean = math.log1p(n_clean)

    # Range & physics normalization
    r_vals = np.linalg.norm(xyz_c, axis=1)
    range_m = float(np.median(r_vals))
    log_range_m = math.log1p(max(0.0, range_m))
    norm_return_r2 = n_clean * ((range_m / 10.0) ** 2)
    log_norm_return_r2 = math.log1p(max(0.0, norm_return_r2))

    # Angular span (degrees)
    az = np.degrees(np.arctan2(xyz_c[:, 1], xyz_c[:, 0]))
    el = np.degrees(np.arcsin(np.clip(xyz_c[:, 2] / np.maximum(r_vals, 1e-9), -1.0, 1.0)))
    az_span_deg = float(az.max() - az.min())
    el_span_deg = float(el.max() - el.min())
    ang_area_deg2 = az_span_deg * el_span_deg
    pts_per_deg2 = n_clean / max(ang_area_deg2, 1e-4)

    # True-scale 3D physical extents (meters)
    mins = xyz_c.min(axis=0)
    maxs = xyz_c.max(axis=0)
    ext = maxs - mins
    dx, dy, dz = float(ext[0]), float(ext[1]), float(ext[2])
    s_dims = sorted([dx, dy, dz], reverse=True)
    dim_max, dim_mid, dim_min = s_dims[0], s_dims[1], s_dims[2]
    diag_m = float(math.sqrt(dx * dx + dy * dy + dz * dz))
    horiz_span_m = float(math.sqrt(dx * dx + dy * dy))
    bbox_vol_m3 = dx * dy * dz

    eps = 1e-4
    aspect_max_mid = dim_max / (dim_mid + eps)
    aspect_max_min = dim_max / (dim_min + eps)
    aspect_mid_min = dim_mid / (dim_min + eps)
    vol_density = n_clean / max(bbox_vol_m3, 1e-5)
    # Clip extreme density spikes on degenerate collinear/planar clouds
    if vol_density > 1e6:
        vol_density = 1e6
    if aspect_max_mid > 1e3:
        aspect_max_mid = 1e3
    if aspect_max_min > 1e3:
        aspect_max_min = 1e3
    if aspect_mid_min > 1e3:
        aspect_mid_min = 1e3

    q25_xyz, q75_xyz = np.percentile(xyz_c, [25, 75], axis=0)
    iqr_x = float(q75_xyz[0] - q25_xyz[0])
    iqr_y = float(q75_xyz[1] - q25_xyz[1])
    iqr_z = float(q75_xyz[2] - q25_xyz[2])

    # 3D PCA shape descriptors
    std_r = float(np.std(r_vals))
    std_z = float(np.std(xyz_c[:, 2]))
    eig1 = eig2 = eig3 = 0.0
    linearity = planarity = scattering = omnivariance = anisotropy = eigenentropy = 0.0
    if n_clean >= 3:
        centered = xyz_c - xyz_c.mean(axis=0)
        cov = np.cov(centered, rowvar=False)
        raw_eig = np.maximum(np.linalg.eigvalsh(cov)[::-1], 0.0)
        esum = float(raw_eig.sum())
        if esum > 1e-12:
            p = raw_eig / esum
            eig1, eig2, eig3 = float(p[0]), float(p[1]), float(p[2])
            if eig1 > 1e-12:
                linearity = (eig1 - eig2) / eig1
                planarity = (eig2 - eig3) / eig1
                scattering = eig3 / eig1
                anisotropy = (eig1 - eig3) / eig1
            prod = eig1 * eig2 * eig3
            if prod > 0.0:
                omnivariance = prod ** (1.0 / 3.0)
            eigenentropy = -float(sum(pi * math.log(pi + 1e-15) for pi in p))

    # Intensity / material profile
    int_mean = float(np.mean(int_c))
    int_std = float(np.std(int_c))
    int_p25, int_p50, int_p75, int_p90 = (
        float(v) for v in np.percentile(int_c, [25, 50, 75, 90])
    )
    int_max = float(np.max(int_c))

    return {
        "n_clean": float(n_clean),
        "n_raw": float(n_raw),
        "clean_ratio": clean_ratio,
        "log_n_clean": log_n_clean,
        "range_m": range_m,
        "log_range_m": log_range_m,
        "norm_return_r2": norm_return_r2,
        "log_norm_return_r2": log_norm_return_r2,
        "az_span_deg": az_span_deg,
        "el_span_deg": el_span_deg,
        "ang_area_deg2": ang_area_deg2,
        "pts_per_deg2": pts_per_deg2,
        "dx": dx,
        "dy": dy,
        "dz": dz,
        "dim_max": dim_max,
        "dim_mid": dim_mid,
        "dim_min": dim_min,
        "diag_m": diag_m,
        "horiz_span_m": horiz_span_m,
        "bbox_vol_m3": bbox_vol_m3,
        "aspect_max_mid": aspect_max_mid,
        "aspect_max_min": aspect_max_min,
        "aspect_mid_min": aspect_mid_min,
        "vol_density": vol_density,
        "iqr_x": iqr_x,
        "iqr_y": iqr_y,
        "iqr_z": iqr_z,
        "eig1": eig1,
        "eig2": eig2,
        "eig3": eig3,
        "linearity": linearity,
        "planarity": planarity,
        "scattering": scattering,
        "omnivariance": omnivariance,
        "anisotropy": anisotropy,
        "eigenentropy": eigenentropy,
        "std_r": std_r,
        "std_z": std_z,
        "int_mean": int_mean,
        "int_std": int_std,
        "int_p25": int_p25,
        "int_p50": int_p50,
        "int_p75": int_p75,
        "int_p90": int_p90,
        "int_max": int_max,
    }


def accumulate_frames(
    frames_xyz_int: Iterable[Tuple[np.ndarray, np.ndarray]]
) -> Tuple[np.ndarray, np.ndarray]:
    """Denoise each frame individually, centroid-deskew to (0,0,0), and merge.

    Restores the mean target range along +X so range-normalized physics features
    (`norm_return_r2`, angular span) remain valid when passed into `extract_features`.
    """
    centered_clouds: List[np.ndarray] = []
    intensities: List[np.ndarray] = []
    ranges: List[float] = []

    for xyz, inten in frames_xyz_int:
        xyz = np.asarray(xyz, dtype=np.float64)
        inten = np.asarray(inten, dtype=np.float64)
        if xyz.shape[0] == 0:
            continue
        keep = adaptive_denoise(xyz, inten)
        if not keep.any():
            continue
        xc = xyz[keep]
        ic = inten[keep]
        centroid = xc.mean(axis=0)
        ranges.append(float(np.median(np.linalg.norm(xc, axis=1))))
        centered_clouds.append(xc - centroid)
        intensities.append(ic)

    if not centered_clouds:
        return np.zeros((0, 3), dtype=np.float64), np.zeros((0,), dtype=np.float64)

    mean_r = float(np.mean(ranges))
    merged_xyz = np.vstack(centered_clouds) + np.array([mean_r, 0.0, 0.0])
    merged_int = np.concatenate(intensities)
    return merged_xyz, merged_int
