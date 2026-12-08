"""Cathedral HD-2D V8 Gate E1.1 — Authentic Native Pixel-Grid Detector & Reconstructor.

Domain module (Clean Architecture):
  - Stage 1 (Global Square Periodicity Detection):
      Estimates continuous subpixel authored pixel pitch (px, py) and grid origin (ox, oy)
      via FFT-guided symmetric harmonic-immune comb filtering with joint square-grid consistency.
  - Stage 2 (Pitch-Bounded Viterbi Seam Tracking & Native Reconstruction):
      Starting strictly from the detected (px, py, ox, oy), tracks actual pixel cell boundaries
      sequentially within +/- min(2px, 0.20*pitch) to cleanly handle subtle diffusion spatial drift
      (~0.2-0.3% across 1254px) WITHOUT hallucinating grids on smooth or photographic surfaces.
  - Strict Honesty Gate:
      Reconstructs and accepts `RECOVERED_STABLE_GRID` ONLY when global periodicity, square aspect
      ratio, tracked seam-to-interior contrast, intra-cell color flatness, and pitch-normalized
      step flatness ALL pass. Otherwise explicitly reports `UNSUITABLE_NO_STABLE_AUTHORED_GRID`
      and returns None (NEVER silently substituting a fixed-size resize!).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
import math
import numpy as np
from PIL import Image


@dataclass(frozen=True)
class AxisGridEstimate:
    pitch: float
    origin: float
    cell_count: int
    fft_snr: float
    rigid_contrast: float       # Global rigid comb contrast
    viterbi_contrast: float     # Pitch-bounded tracked seam contrast
    boundary_energy: float
    interior_mean_energy: float
    bicr: float                 # Tracked Boundary-to-Interior Contrast Ratio


@dataclass(frozen=True)
class GridRecoveryReport:
    raw_width: int
    raw_height: int
    axis_x: AxisGridEstimate
    axis_y: AxisGridEstimate
    flat_interior_fraction: float
    pitch_normalized_flatness: float
    confidence: float
    intra_cell_rgb_std: float
    suitable: bool
    status: str                 # "RECOVERED_STABLE_GRID" | "UNSUITABLE_NO_STABLE_AUTHORED_GRID"
    reason: str
    recovered_width: int
    recovered_height: int

    def to_dict(self) -> dict:
        return asdict(self)


def _axis_gradient_profile(arr: np.ndarray, axis: int, mask: np.ndarray | None = None) -> np.ndarray:
    if axis == 1:
        diff = np.abs(arr[:, 1:, :] - arr[:, :-1, :]).mean(axis=2)
        if mask is not None:
            m = mask[:, 1:] | mask[:, :-1]
            return (diff * m).sum(axis=0) / np.maximum(m.sum(axis=0), 1)
        return diff.mean(axis=0)
    else:
        diff = np.abs(arr[1:, :, :] - arr[:-1, :, :]).mean(axis=2)
        if mask is not None:
            m = mask[1:, :] | mask[:-1, :]
            return (diff * m).sum(axis=1) / np.maximum(m.sum(axis=1), 1)
        return diff.mean(axis=1)


def _window_max(g: np.ndarray, idx: np.ndarray, rad: int) -> np.ndarray:
    if rad <= 0:
        return g[idx]
    n_g = len(g)
    return np.maximum(np.maximum(g[np.clip(idx - 1, 0, n_g - 1)], g[idx]), g[np.clip(idx + 1, 0, n_g - 1)])


def _eval_comb(g: np.ndarray, length: int, pitch: float, origin: float) -> tuple[float, float]:
    n_g = len(g)
    k_start = 1 if origin < 1.5 else 0
    k_end = int(math.floor((length - 2.0 - origin) / pitch))
    if k_end - k_start < 12:
        return -1.0, 0.0
    ks = np.arange(k_start, k_end + 1, dtype=np.float64)
    rad = 1 if pitch >= 5.0 else 0
    b_idx = np.clip(np.round(origin + ks * pitch - 1.0).astype(np.int32), 0, n_g - 1)
    e_bnd = float(_window_max(g, b_idx, rad).mean())

    fracs = (0.50, 1.0 / 3.0, 2.0 / 3.0) if pitch >= 8.5 else (0.50,)
    e_int_max = max(
        float(_window_max(g, np.clip(np.round(origin + (ks + fr) * pitch - 1.0).astype(np.int32), 0, n_g - 1), rad).mean())
        for fr in fracs
    )
    c_raw = np.clip(np.round(origin + (ks + 0.50) * pitch - 1.0).astype(np.int32), 0, n_g - 1)
    bicr = e_bnd / (float(g[c_raw].mean()) + 0.15)
    contrast = (e_bnd - e_int_max) / (e_bnd + e_int_max + 1e-4)
    return contrast, bicr


def _fft_seed_pitches(g: np.ndarray, length: int, min_pitch: float, max_pitch: float) -> tuple[list[float], np.ndarray, int, int, float]:
    spec = np.abs(np.fft.rfft(g - g.mean()))
    k_lo = max(16, int(math.floor(length / max_pitch)))
    k_hi = min(len(spec) - 1, int(math.ceil(length / min_pitch)))
    band = spec[k_lo : k_hi + 1]
    med_band = float(np.median(band)) + 1e-6
    top_rel = np.argsort(band)[::-1][:14]
    seeds = []
    for idx in top_rel:
        k = int(idx) + k_lo
        pf = length / float(k)
        if min_pitch <= pf <= max_pitch:
            seeds.append(pf)
            for mult in (0.5, 2.0):
                pm = pf * mult
                if min_pitch <= pm <= max_pitch:
                    seeds.append(pm)
    return seeds, spec, k_lo, k_hi, med_band


def _refine_axis_pitch_origin(
    g: np.ndarray,
    length: int,
    spec: np.ndarray,
    k_lo: int,
    k_hi: int,
    med_band: float,
    p_center: float,
    half_win: float,
    min_pitch: float,
    max_pitch: float,
) -> tuple[float, float, float, float]:
    p_lo = max(min_pitch, p_center - half_win)
    p_hi = min(max_pitch, p_center + half_win)
    n_p = max(17, int(round((p_hi - p_lo) / 0.025)) + 1)
    best = (-2.0, p_center, 0.0, 0.0)
    for p in np.linspace(p_lo, p_hi, n_p):
        o_step = min(0.25, p / 16.0)
        for o in np.arange(0.0, p, o_step):
            c, bicr = _eval_comb(g, length, float(p), float(o))
            rank = c + 0.015 * min(bicr, 12.0) / 12.0
            if rank > best[0]:
                best = (rank, float(p), float(o), c)

    _, p0, o0, _ = best
    final = best
    for p in np.linspace(max(min_pitch, p0 - 0.03), min(max_pitch, p0 + 0.03), 25):
        for do in np.linspace(-0.4, 0.4, 17):
            o = (o0 + do) % p
            c, bicr = _eval_comb(g, length, float(p), float(o))
            rank = c + 0.015 * min(bicr, 12.0) / 12.0
            if rank > final[0]:
                final = (rank, float(p), float(o), c)

    _, p_win, o_win, c_win = final
    k_win = max(k_lo, min(k_hi, int(round(length / p_win))))
    fft_snr = float(spec[max(k_lo, k_win - 1) : min(k_hi + 1, k_win + 2)].max()) / med_band
    o_adj = o_win if o_win <= 0.5 * p_win else (o_win - p_win)
    return p_win, o_adj, c_win, fft_snr


def _viterbi_track_seams(g: np.ndarray, length: int, pitch: float, origin: float, rigid_c: float) -> tuple[np.ndarray, float, float, float, float]:
    """Track cell boundaries [e_0, ..., e_N] anchored strictly to detected (pitch, origin).

    - For ultra-crisp analytic grids (pitch < 4.8 or rigid_c >= 0.90), uses exact analytic origin + k*pitch.
    - For larger-pitch AI pixel grids, uses pitch-bounded DP seam tracking (+/- min(2px, 0.20*pitch))
      anchored at the detected initial origin so subtle spatial drift is cleanly tracked without
      inventing irregular cells.
    """
    n_g = len(g)
    if pitch < 4.8 or rigid_c >= 0.90:
        n_cells = int(round((length - origin) / pitch))
        while n_cells > 1 and (origin + (n_cells - 0.5) * pitch) > length:
            n_cells -= 1
        edges = np.clip(np.array([origin + k * pitch for k in range(n_cells + 1)], dtype=np.float64), 0.0, float(length))
        seams = np.clip(np.round(edges[1:-1] - 1.0).astype(np.int32), 0, n_g - 1)
    else:
        max_dev = min(2.0, 0.20 * pitch)
        step_min = max(2, int(math.floor(pitch - max_dev)))
        step_max = max(step_min + 1, int(math.ceil(pitch + max_dev)))
        dp = np.full(n_g, -1e9, dtype=np.float64)
        prev = np.full(n_g, -1, dtype=np.int32)
        lam = 0.22 * float(np.mean(g) + 0.1)

        # Anchor first seam cleanly near origin + pitch - 1 (or origin - 1 if origin >= 2)
        first_target = (origin + pitch - 1.0) if origin < 2.0 else (origin - 1.0)
        init_lo = max(1, int(math.floor(first_target - max_dev)))
        init_hi = min(n_g - 1, int(math.ceil(first_target + max_dev)))
        for x in range(init_lo, init_hi + 1):
            dp[x] = g[x] - lam * ((x - first_target) ** 2)

        for x in range(init_lo + step_min, n_g):
            lo = max(init_lo, x - step_max)
            hi = x - step_min
            if hi < lo:
                continue
            cxs = np.arange(lo, hi + 1)
            valid = dp[cxs] > -1e8
            if not np.any(valid):
                continue
            cxs = cxs[valid]
            scores = dp[cxs] + g[x] - lam * ((x - cxs - pitch) ** 2)
            bi = int(np.argmax(scores))
            dp[x] = scores[bi]
            prev[x] = cxs[bi]

        tail_lo = max(init_lo, n_g - int(math.ceil(pitch * 1.35)))
        end_x = tail_lo + int(np.argmax(dp[tail_lo:]))
        seams_list = []
        cur = end_x
        while cur >= 0:
            seams_list.append(cur)
            cur = int(prev[cur])
        seams_list.reverse()
        seams = np.array(seams_list, dtype=np.int32)

        # Convert seam transition indices (between pixel s and s+1) into cell edge coordinates [0, s0+1, s1+1, ..., length]
        e_list = [0.0] if (seams[0] + 1) >= 0.45 * pitch else []
        for s in seams:
            e_list.append(float(s + 1))
        if (length - (seams[-1] + 1)) >= 0.45 * pitch:
            e_list.append(float(length))
        edges = np.array(e_list, dtype=np.float64)

    if len(seams) < 6:
        return edges, 0.0, 1.0, 0.0, 0.0
    e_bnd = float(g[seams].mean())
    mids = np.clip((seams[:-1] + seams[1:]) // 2, 0, n_g - 1)
    e_mid = float(g[mids].mean())
    vit_c = (e_bnd - e_mid) / (e_bnd + e_mid + 1e-4)
    bicr = e_bnd / (e_mid + 0.15)
    return edges, e_bnd, e_mid, vit_c, bicr


def analyze_and_recover_native_grid(
    img: Image.Image,
    min_pitch: float = 3.0,
    max_pitch: float = 18.0,
) -> tuple[GridRecoveryReport, Image.Image | None]:
    """Detect native authored pixel grid and reconstruct it ONLY if strict P0 grid criteria pass."""
    rgba = img.convert("RGBA")
    arr_rgba = np.asarray(rgba, dtype=np.float32)
    alpha_mask = (arr_rgba[..., 3] > 128)
    use_mask = alpha_mask if (alpha_mask.mean() < 0.98 and alpha_mask.sum() > 200) else None
    arr_rgb = arr_rgba[..., :3]
    h, w, _ = arr_rgb.shape

    gx = _axis_gradient_profile(arr_rgb, axis=1, mask=use_mask)
    gy = _axis_gradient_profile(arr_rgb, axis=0, mask=use_mask)

    dx_all = np.abs(arr_rgb[:, 1:, :] - arr_rgb[:, :-1, :]).mean(axis=2)
    dy_all = np.abs(arr_rgb[1:, :, :] - arr_rgb[:-1, :, :]).mean(axis=2)
    if use_mask is not None:
        dx_v = dx_all[use_mask[:, 1:] & use_mask[:, :-1]]
        dy_v = dy_all[use_mask[1:, :] & use_mask[:-1, :]]
    else:
        dx_v, dy_v = dx_all.ravel(), dy_all.ravel()
    flat_frac = float(0.5 * ((dx_v < 1.5).mean() + (dy_v < 1.5).mean()))

    # Stage 1: Joint square pitch & origin estimation
    sx, spec_x, kx_lo, kx_hi, med_x = _fft_seed_pitches(gx, w, min_pitch, max_pitch)
    sy, spec_y, ky_lo, ky_hi, med_y = _fft_seed_pitches(gy, h, min_pitch, max_pitch)
    coarse = list(np.arange(min_pitch, max_pitch + 1e-6, 0.25))
    all_p = sorted(set(round(float(x), 3) for x in (sx + sy + coarse)))

    sc_x, sc_y = {}, {}
    for p in all_p:
        n_o = max(10, int(round(p * 2.0)))
        os_arr = np.linspace(0.0, p, n_o, endpoint=False)
        bx, by = -2.0, -2.0
        for o in os_arr:
            cx, bicrx = _eval_comb(gx, w, p, float(o))
            rx = cx + 0.015 * min(bicrx, 12.0) / 12.0
            if rx > bx:
                bx = rx
            cy, bicry = _eval_comb(gy, h, p, float(o))
            ry = cy + 0.015 * min(bicry, 12.0) / 12.0
            if ry > by:
                by = ry
        sc_x[p] = bx
        sc_y[p] = by

    p_arr = np.array(all_p, dtype=np.float64)
    sx_arr = np.array([sc_x[p] for p in all_p], dtype=np.float64)
    sy_arr = np.array([sc_y[p] for p in all_p], dtype=np.float64)

    best_joint = (-9.0, 8.0, 8.0)
    for i, px in enumerate(p_arr):
        mask = (p_arr >= px * 0.90) & (p_arr <= px * 1.10)
        if not np.any(mask):
            continue
        idxs = np.where(mask)[0]
        j = idxs[int(np.argmax(sy_arr[idxs]))]
        py = float(p_arr[j])
        joint = 0.5 * (float(sx_arr[i]) + float(sy_arr[j])) + 0.25 * min(float(sx_arr[i]), float(sy_arr[j]))
        if joint > best_joint[0]:
            best_joint = (joint, float(px), py)

    cand_pairs = [(best_joint[1], best_joint[2])]
    for mult in (0.5, 2.0):
        pxm, pym = best_joint[1] * mult, best_joint[2] * mult
        if min_pitch <= pxm <= max_pitch and min_pitch <= pym <= max_pitch:
            cand_pairs.append((pxm, pym))

    win_res = None
    win_score = -9.0
    for px0, py0 in cand_pairs:
        px, ox, rcx, snrx = _refine_axis_pitch_origin(gx, w, spec_x, kx_lo, kx_hi, med_x, px0, 0.25, min_pitch, max_pitch)
        py, oy, rcy, snry = _refine_axis_pitch_origin(gy, h, spec_y, ky_lo, ky_hi, med_y, py0, 0.25, min_pitch, max_pitch)
        sc = 0.5 * (rcx + rcy) + 0.25 * min(rcx, rcy)
        if sc > win_score:
            win_score = sc
            win_res = (px, ox, rcx, snrx, py, oy, rcy, snry)

    px, ox, rcx, snrx, py, oy, rcy, snry = win_res

    # Stage 2: Pitch-bounded Viterbi seam tracking & inner-core reconstruction
    ex, ebx, emx, vcx, bicrx = _viterbi_track_seams(gx, w, px, ox, rcx)
    ey, eby, emy, vcy, bicry = _viterbi_track_seams(gy, h, py, oy, rcy)

    dx = ex[1:] - ex[:-1]
    dy = ey[1:] - ey[:-1]
    samples = []
    for fy in (0.32, 0.50, 0.68):
        yi = np.clip(np.round(ey[:-1] + dy * fy - 0.5).astype(np.int32), 0, h - 1)
        for fx in (0.32, 0.50, 0.68):
            xi = np.clip(np.round(ex[:-1] + dx * fx - 0.5).astype(np.int32), 0, w - 1)
            samples.append(arr_rgb[np.ix_(yi, xi)])
    stack = np.stack(samples, axis=0)
    med = np.median(stack, axis=0)
    recovered_img = Image.fromarray(np.clip(np.round(med), 0, 255).astype(np.uint8), mode="RGB")
    intra_std = float(stack.std(axis=0).mean())

    nx = max(1, len(ex) - 1)
    ny = max(1, len(ey) - 1)

    ax_x = AxisGridEstimate(
        pitch=round(px, 4), origin=round(ox, 4), cell_count=nx, fft_snr=round(snrx, 2),
        rigid_contrast=round(rcx, 4), viterbi_contrast=round(vcx, 4),
        boundary_energy=round(ebx, 4), interior_mean_energy=round(emx, 4), bicr=round(bicrx, 4),
    )
    ax_y = AxisGridEstimate(
        pitch=round(py, 4), origin=round(oy, 4), cell_count=ny, fft_snr=round(snry, 2),
        rigid_contrast=round(rcy, 4), viterbi_contrast=round(vcy, 4),
        boundary_energy=round(eby, 4), interior_mean_energy=round(emy, 4), bicr=round(bicry, 4),
    )

    mean_p = 0.5 * (px + py)
    max_possible_flat = max(0.5, (mean_p - 1.0) / mean_p)
    norm_flat = min(1.0, flat_frac / max_possible_flat)
    pitch_ratio = min(px, py) / max(px, py, 1e-4)
    min_rc = min(rcx, rcy)
    mean_rc = 0.5 * (rcx + rcy)
    min_vc = min(vcx, vcy)
    mean_vc = 0.5 * (vcx + vcy)
    flat_cell_score = max(0.0, min(1.0, 1.0 - (intra_std / 8.0)))

    confidence = max(
        0.0,
        min(
            1.0,
            0.30 * max(0.0, mean_rc)
            + 0.35 * max(0.0, mean_vc)
            + 0.20 * flat_cell_score
            + 0.15 * norm_flat,
        ),
    )
    if pitch_ratio < 0.88:
        confidence *= 0.65

    # Strict multi-criteria P0 grid recovery acceptance gate:
    # Requires real global square periodicity + strong tracked seam contrast + genuinely flat pixel cell cores!
    reasons = []
    if mean_rc < 0.20 or min_rc < 0.14:
        reasons.append(f"weak_global_periodicity(rigid={rcx:.3f},{rcy:.3f})")
    if min_vc < 0.45:
        reasons.append(f"weak_tracked_seams(vit={vcx:.3f},{vcy:.3f}<0.45)")
    if intra_std > 4.2:
        reasons.append(f"non_flat_cell_cores(std={intra_std:.2f}>4.2)")
    if norm_flat < 0.74:
        reasons.append(f"insufficient_step_flatness(norm_flat={norm_flat:.3f}<0.74)")
    if pitch_ratio < 0.88:
        reasons.append(f"non_square_pitch(ratio={pitch_ratio:.3f}<0.88)")
    if confidence < 0.58:
        reasons.append(f"low_confidence({confidence:.3f}<0.58)")

    suitable = (len(reasons) == 0)
    status = "RECOVERED_STABLE_GRID" if suitable else "UNSUITABLE_NO_STABLE_AUTHORED_GRID"
    reason = "Stable square authored pixel grid verified (global periodicity + pitch-bounded seam lock)" if suitable else "; ".join(reasons)

    report = GridRecoveryReport(
        raw_width=w,
        raw_height=h,
        axis_x=ax_x,
        axis_y=ax_y,
        flat_interior_fraction=round(flat_frac, 4),
        pitch_normalized_flatness=round(norm_flat, 4),
        confidence=round(confidence, 4),
        intra_cell_rgb_std=round(intra_std, 4),
        suitable=suitable,
        status=status,
        reason=reason,
        recovered_width=nx if suitable else 0,
        recovered_height=ny if suitable else 0,
    )
    return report, (recovered_img if suitable else None)


def mechanically_resample_density(img: Image.Image, target_px: int) -> Image.Image:
    """Explicitly labeled mechanical density resampling (16/24/32/48/64/96 px/m experiment)."""
    if img.width == target_px and img.height == target_px:
        return img.copy()
    if target_px >= img.width and target_px >= img.height:
        return img.resize((target_px, target_px), Image.Resampling.NEAREST)
    arr = np.asarray(img.convert("RGB"), dtype=np.uint8)
    h, w, _ = arr.shape
    xs = np.linspace(0.0, float(w), target_px + 1)
    ys = np.linspace(0.0, float(h), target_px + 1)
    dx = xs[1:] - xs[:-1]
    dy = ys[1:] - ys[:-1]
    samples = []
    for fy in (0.32, 0.50, 0.68):
        yi = np.clip(np.round(ys[:-1] + dy * fy - 0.5).astype(np.int32), 0, h - 1)
        for fx in (0.32, 0.50, 0.68):
            xi = np.clip(np.round(xs[:-1] + dx * fx - 0.5).astype(np.int32), 0, w - 1)
            samples.append(arr[np.ix_(yi, xi)])
    out = np.median(np.stack(samples, axis=0), axis=0).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")
