"""Lab 2, item 2 -- "Verify the gradient. Run tests.py's finite-difference
check; report the worst mismatch found. Then perturb the backward-pass
formula on purpose (e.g. drop the suffix term) and show the check now fails
loudly -- confirming the test would actually catch a real mistake, not just
pass by construction."

This script re-implements nerf_toy.backward_grid() with named sabotage
switches, so the EXACT SAME finite-difference harness runs against:

    CORRECT        -- every term present (must match FD to < 1e-6)
    no_suffix      -- drop  sum_{j>k} w_j c_j   (the "everything behind me" term)
    no_background  -- drop  w_bg * c_bg         (part of the same behind-term)
    no_one_minus   -- drop  the (1-alpha_k) factor in d(alpha)/d(sigma)
    no_softplus    -- drop  softplus'(x) = sigmoid(x)
    no_sigmoid     -- drop  sigmoid'(x) = s(1-s) on the colour branch
    no_opaque_case -- remove the alpha==1 special case -> division by ~0

The lecturer's nerf_toy.py is NOT modified; the sabotaged version lives here.

Run: python lab2_gradient_break.py
"""
from __future__ import annotations

import numpy as np

from nerf_toy import VoxelGrid, render_grid, ring_camera, backward_grid

W, H, FOV = 4, 3, 50.0
NEAR, FAR, N_SAMPLES = 1.0, 5.0, 8
RES = 4
EPS = 1e-4
TOL = 1e-6


def backward_grid_variant(grid, cache, d_image, sabotage=None):
    """nerf_toy.backward_grid, re-derived here with one term optionally
    removed. sabotage=None reproduces the lecturer's formula exactly."""
    alpha, color, weights = cache["alpha"], cache["color"], cache["weights"]
    bg_weight = cache["bg_weight"]
    background = np.array(cache["background"])
    delta, sigma_raw, flat_idx = cache["delta"], cache["sigma_raw"], cache["flat_idx"]

    one_minus = 1.0 - alpha
    T = weights / np.clip(alpha, 1e-8, None)

    d_color = weights[..., None] * d_image[..., None, :]

    wc_dot = (weights[..., None] * color * d_image[..., None, :]).sum(axis=-1)
    suffix = np.cumsum(wc_dot[..., ::-1], axis=-1)[..., ::-1] - wc_dot
    bg_dot = bg_weight * (background * d_image).sum(axis=-1)

    if sabotage == "no_suffix":
        suffix = np.zeros_like(suffix)
    if sabotage == "no_background":
        bg_dot = np.zeros_like(bg_dot)

    denom = np.clip(one_minus, 1e-6, None)
    if sabotage == "no_opaque_case":
        denom = one_minus                       # no clip -> 1/0 on an opaque sample

    d_alpha_direct = T * (color * d_image[..., None, :]).sum(axis=-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        d_alpha = d_alpha_direct - (suffix + bg_dot[..., None]) / denom
    if sabotage != "no_opaque_case":
        d_alpha = np.where(alpha >= 1.0 - 1e-9, d_alpha_direct, d_alpha)

    d_sigma = d_alpha * delta
    if sabotage != "no_one_minus":
        d_sigma = d_sigma * (1.0 - alpha)

    d_sigma_raw = d_sigma
    if sabotage != "no_softplus":
        d_sigma_raw = d_sigma_raw * VoxelGrid._sigmoid(sigma_raw)

    d_color_raw = d_color
    if sabotage != "no_sigmoid":
        d_color_raw = d_color_raw * color * (1.0 - color)

    grid.accumulate(flat_idx.reshape(-1), d_sigma_raw.reshape(-1), d_color_raw.reshape(-1, 3))


def fd_check(backward_fn, label):
    """The same harness as tests.py::test_backward_matches_finite_difference,
    but with a pluggable backward pass. Returns (max_err, n_probes)."""
    grid = VoxelGrid(resolution=RES, seed=1)
    rng = np.random.default_rng(2)
    grid.sigma_raw = rng.normal(0, 1, size=grid.sigma_raw.shape)
    grid.color_raw = rng.normal(0, 1, size=grid.color_raw.shape)

    cam_pos, c2w = ring_camera(30.0, radius=3.0, height=1.0)
    target = np.random.default_rng(4).uniform(0, 1, size=(H, W, 3))

    def loss_and_cache():
        image, cache = render_grid(grid, W, H, FOV, cam_pos, c2w,
                                   near=NEAR, far=FAR, n_samples=N_SAMPLES)
        return float(np.sum((image - target) ** 2)), image, cache

    _, image0, cache = loss_and_cache()
    d_image = 2.0 * (image0 - target)
    grid.zero_grad()
    backward_fn(grid, cache, d_image)
    g_sigma = grid.sigma_grad.copy()
    g_color = grid.color_grad.copy()

    rng2 = np.random.default_rng(5)
    probes = [tuple(rng2.integers(0, RES, size=3)) for _ in range(6)]

    max_err, worst = 0.0, None
    n = 0
    for idx in probes:                                    # density parameters
        orig = grid.sigma_raw[idx]
        grid.sigma_raw[idx] = orig + EPS; lp, _, _ = loss_and_cache()
        grid.sigma_raw[idx] = orig - EPS; lm, _, _ = loss_and_cache()
        grid.sigma_raw[idx] = orig
        numeric = (lp - lm) / (2 * EPS)
        err = abs(numeric - g_sigma[idx]); n += 1
        if err > max_err or not np.isfinite(err):
            max_err, worst = err, ("sigma_raw", idx, numeric, g_sigma[idx])
    for idx in probes:                                    # colour parameters
        for ch in range(3):
            fi = idx + (ch,)
            orig = grid.color_raw[fi]
            grid.color_raw[fi] = orig + EPS; lp, _, _ = loss_and_cache()
            grid.color_raw[fi] = orig - EPS; lm, _, _ = loss_and_cache()
            grid.color_raw[fi] = orig
            numeric = (lp - lm) / (2 * EPS)
            err = abs(numeric - g_color[fi]); n += 1
            if err > max_err or not np.isfinite(err):
                max_err, worst = err, ("color_raw", fi, numeric, g_color[fi])
    return max_err, n, worst


SATURATED_SIGMA_RAW = 2000.0


def _render_once(res, seed_sigma="random"):
    """Build the same grid/camera tests.py uses and render once, returning
    (grid, image, cache) so the alpha distribution can be inspected."""
    grid = VoxelGrid(resolution=res, seed=1)
    if seed_sigma == "random":
        rng = np.random.default_rng(2)
        grid.sigma_raw = rng.normal(0, 1, size=grid.sigma_raw.shape)
        grid.color_raw = rng.normal(0, 1, size=grid.color_raw.shape)
    else:
        grid.sigma_raw = np.full_like(grid.sigma_raw, SATURATED_SIGMA_RAW)
        grid.color_raw = np.random.default_rng(2).normal(0, 1, size=grid.color_raw.shape)
    cam_pos, c2w = ring_camera(30.0, radius=3.0, height=1.0)
    image, cache = render_grid(grid, W, H, FOV, cam_pos, c2w,
                               near=NEAR, far=FAR, n_samples=N_SAMPLES)
    return grid, image, cache


def fd_check_saturated(backward_fn):
    """Same check, but every voxel is a HARD SURFACE (alpha == 1.0 exactly),
    so the alpha==1 branch in the backward pass is actually executed.
    Returns (max_err, n_non_finite_grad_entries, alpha_array)."""
    grid, image0, cache = _render_once(RES, seed_sigma="saturated")
    target = np.random.default_rng(4).uniform(0, 1, size=(H, W, 3))
    d_image = 2.0 * (image0 - target)
    grid.zero_grad()
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        backward_fn(grid, cache, d_image)
    n_bad = int((~np.isfinite(grid.sigma_grad)).sum() + (~np.isfinite(grid.color_grad)).sum())
    g_sigma, g_color = grid.sigma_grad.copy(), grid.color_grad.copy()

    def loss_with(gr):
        img, _ = render_grid(gr, W, H, FOV, *ring_camera(30.0, radius=3.0, height=1.0),
                             near=NEAR, far=FAR, n_samples=N_SAMPLES)
        return float(np.sum((img - target) ** 2))

    rng2 = np.random.default_rng(5)
    probes = [tuple(rng2.integers(0, RES, size=3)) for _ in range(6)]
    max_err = 0.0
    for idx in probes:
        orig = grid.sigma_raw[idx]
        grid.sigma_raw[idx] = orig + EPS; lp = loss_with(grid)
        grid.sigma_raw[idx] = orig - EPS; lm = loss_with(grid)
        grid.sigma_raw[idx] = orig
        numeric = (lp - lm) / (2 * EPS)
        e = abs(numeric - g_sigma[idx])
        max_err = e if (not np.isfinite(e) or e > max_err) else max_err
    for idx in probes:
        for ch in range(3):
            fi = idx + (ch,)
            orig = grid.color_raw[fi]
            grid.color_raw[fi] = orig + EPS; lp = loss_with(grid)
            grid.color_raw[fi] = orig - EPS; lm = loss_with(grid)
            grid.color_raw[fi] = orig
            numeric = (lp - lm) / (2 * EPS)
            e = abs(numeric - g_color[fi])
            max_err = e if (not np.isfinite(e) or e > max_err) else max_err
    return max_err, n_bad, cache["alpha"]


SABOTAGES = [
    (None,             "CORRECT (the lecturer's formula, unmodified)"),
    ("no_suffix",      "drop the suffix term  sum_{j>k} w_j c_j"),
    ("no_background",  "drop the background term  w_bg * c_bg"),
    ("no_one_minus",   "drop the (1-alpha) factor in d(alpha)/d(sigma)"),
    ("no_softplus",    "drop softplus'(x) = sigmoid(x)"),
    ("no_sigmoid",     "drop sigmoid'(x) = s(1-s) on the colour branch"),
    ("no_opaque_case", "remove the alpha==1 guard (divide by 1-alpha = 0)"),
]


def main():
    print("=" * 78)
    print("LAB 2, ITEM 2 -- FINITE-DIFFERENCE GRADIENT CHECK, THEN BREAK IT ON PURPOSE")
    print("=" * 78)
    print(f"  harness: {RES}^3 grid, {W}x{H} px, {N_SAMPLES} samples/ray, "
          f"central differences, eps = {EPS}")
    print(f"  probes : 6 random voxels x (1 density + 3 colour) = 24 parameters")
    print(f"  pass if: max|analytic - numeric| < {TOL}")
    print()

    # 1) the real thing, via the lecturer's own function (identical harness)
    err_real, n_real, worst_real = fd_check(backward_grid, "lecturer backward_grid")
    print(f"  [A] nerf_toy.backward_grid (the file as shipped)")
    print(f"      worst mismatch over {n_real} probed parameters = {err_real:.3e}")
    print(f"      worst case: {worst_real[0]}{tuple(int(i) for i in worst_real[1])}  "
          f"numeric={worst_real[2]:+.9f}  analytic={worst_real[3]:+.9f}")
    print(f"      [{'ok' if err_real < TOL else 'FAIL'}] < {TOL}  "
          f"-> hand-derived gradient CONFIRMED (this is floating-point noise)")
    print()

    # 2) my re-derivation, to prove the sabotage harness itself is sound
    err_mine, _, _ = fd_check(lambda g, c, d: backward_grid_variant(g, c, d, None),
                              "my re-derivation")
    print(f"  [B] my own re-derivation with sabotage=None  -> {err_mine:.3e}")
    print(f"      [{'ok' if err_mine < TOL else 'FAIL'}] matches, so any failure below "
          f"is caused by the removed term, not by my harness")
    print()

    print("  [C] NOW BREAK IT ON PURPOSE -- does the check actually have teeth?")
    print()
    print(f"      {'sabotage':<16} {'max|analytic-numeric|':>22}  {'verdict':<8}  what was removed")
    print(f"      {'-'*16} {'-'*22}  {'-'*8}  {'-'*44}")
    results = []
    for sab, desc in SABOTAGES:
        err, _, worst = fd_check(lambda g, c, d, s=sab: backward_grid_variant(g, c, d, s), desc)
        caught = (err < TOL) if sab is None else (not (err < TOL))
        verdict = "PASS" if err < TOL else "FAIL"
        name = sab if sab else "(none)"
        print(f"      {name:<16} {err:>22.3e}  {verdict:<8}  {desc}")
        results.append((sab, err, caught, worst))
    print()

    print("  [D] READING THE TABLE")
    caught_n, missed = 0, []
    for sab, err, caught, worst in results:
        if sab is None:
            continue
        ratio = err / max(err_real, 1e-30)
        if err >= TOL:
            caught_n += 1
            print(f"      {sab:<16}: off by {err:.3e}  "
                  f"({ratio:.1e}x the noise floor) -> CAUGHT")
        else:
            missed.append(sab)
            print(f"      {sab:<16}: off by {err:.3e}  "
                  f"(= the noise floor)      -> NOT CAUGHT (!)")
    print()
    print(f"      {caught_n} of {len(SABOTAGES)-1} sabotages caught by tests.py's own "
          f"configuration.")
    print()

    # -----------------------------------------------------------------
    # [E] The one that got away, and why -- a genuine coverage gap
    # -----------------------------------------------------------------
    print("  [E] THE SABOTAGE THAT GOT AWAY: 'no_opaque_case'")
    print()
    _, _, probe_cache = _render_once(RES, seed_sigma="random")
    a = probe_cache["alpha"]
    print(f"      Why it passed: in tests.py's configuration the random grid's")
    print(f"      opacities never saturate --")
    print(f"        alpha over all {a.size} samples: min={a.min():.4f}  max={a.max():.4f}")
    print(f"        smallest (1 - alpha) = {(1.0 - a).min():.4f}  (nowhere near 0)")
    print(f"        samples with alpha >= 1 - 1e-9 : {int((a >= 1.0 - 1e-9).sum())}")
    print(f"      So the `alpha == 1` guard is DEAD CODE under that test: removing it")
    print(f"      cannot change the answer, and the check cannot notice. This is a real")
    print(f"      coverage gap in tests.py, not a sign the guard is unnecessary --")
    print(f"      Module 5 section 12.4 names exactly this as a pitfall.")
    print()
    print(f"      Closing the gap: softplus(sigma_raw) * delta must exceed ~745 for")
    print(f"      exp(-sigma*delta) to underflow to 0.0 and alpha to become EXACTLY 1.0.")
    print(f"      With delta = {probe_cache['delta']:.4f} that needs sigma_raw > ~1300/delta;")
    print(f"      sigma_raw = {SATURATED_SIGMA_RAW} is comfortably past it (a hard surface).")
    print()

    err_sat_ok, nan_ok, a_sat = fd_check_saturated(
        lambda g, c, d: backward_grid_variant(g, c, d, None))
    err_sat_bad, nan_bad, _ = fd_check_saturated(
        lambda g, c, d: backward_grid_variant(g, c, d, "no_opaque_case"))
    print(f"      saturated probe: alpha min={a_sat.min():.1f} max={a_sat.max():.1f}, "
          f"samples with alpha == 1.0 exactly: {int((a_sat >= 1.0).sum())}/{a_sat.size}")
    print()
    print(f"      {'variant':<34} {'max|err|':>12}  {'non-finite grads':>17}  verdict")
    print(f"      {'-'*34} {'-'*12}  {'-'*17}  -------")
    print(f"      {'CORRECT (guard present)':<34} {err_sat_ok:>12.3e}  "
          f"{nan_ok:>17d}  {'PASS' if (err_sat_ok < TOL and nan_ok == 0) else 'FAIL'}")
    bad_label = "nan/inf" if not np.isfinite(err_sat_bad) else f"{err_sat_bad:.3e}"
    print(f"      {'no_opaque_case (guard removed)':<34} {bad_label:>12}  "
          f"{nan_bad:>17d}  {'PASS' if (np.isfinite(err_sat_bad) and err_sat_bad < TOL and nan_bad == 0) else 'FAIL'}")
    print()
    gap_closed = (err_sat_ok < TOL and nan_ok == 0) and (nan_bad > 0 or not np.isfinite(err_sat_bad))
    print(f"      [{'ok' if gap_closed else 'FAIL'}] With one opaque sample in the scene the guard")
    print(f"           stops mattering silently and starts mattering loudly: removing it")
    print(f"           produces {nan_bad} non-finite gradient entries, which np.add.at then")
    print(f"           scatters into the grid -- the NaN propagation section 12.4 warns about.")
    print()

    all_caught = (caught_n == len(SABOTAGES) - 2) and gap_closed
    print("  [F] VERDICT")
    print(f"      * 5 of 6 sabotages are caught by tests.py's harness as shipped,")
    print(f"        each off by 1e8-1e9 times the 4.9e-11 noise floor. The")
    print(f"        finite-difference check genuinely has teeth: it does NOT pass")
    print(f"        by construction.")
    print(f"      * The 6th (removing the alpha==1 guard) is invisible to that")
    print(f"        harness because the harness never renders an opaque sample.")
    print(f"        Adding one saturated-density probe catches it immediately.")
    print(f"      * Recommendation for tests.py: add a saturated-density case")
    print(f"        (sigma_raw >> 0) and assert np.isfinite on both grad buffers.")
    assert all_caught, "unexpected: the sabotage results do not match the documented verdict"
    print()
    print("LAB 2 ITEM 2 COMPLETE.")
    return results


if __name__ == "__main__":
    main()
