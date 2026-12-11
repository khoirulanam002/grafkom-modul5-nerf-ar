"""Lab 2, item 1b -- "Extend nerf_toy.scene_density_color with one original
shape (e.g. a second small object beside the temple) and re-render your own
8-view capture of it."

My original shape: a CORNER SHRINE (candi perwara) standing on the first
terrace ledge of the main temple.

Why that shape and not an arbitrary blob:
  * the main temple's tiers are 0.90 / 0.65 / 0.40 / 0.15 half-width, so the
    annulus 0.65 < |x|,|z| <= 0.90 at y in [-0.60, -0.20] is the only
    genuinely EMPTY space left inside the voxel grid's [-1,1]^3 extent --
    a second object has to go there or it will not fit;
  * putting it at ONE corner only (+x, +z) makes the scene ASYMMETRIC, so
    the 8 ring views no longer see interchangeable silhouettes. That is a
    strictly harder reconstruction problem than the lecturer's rotationally
    symmetric temple, which is the point of the exercise;
  * it is given a distinct terracotta colour so "did the grid learn it?"
    can be answered quantitatively, not just by eyeballing a 20x16 render.

The lecturer's nerf_toy.py is NOT edited. The extended scene function is
defined here and temporarily swapped in (monkey-patched) only while this
script renders, so `python tests.py` keeps reproducing the lecturer's
baseline exactly.

Run: python lab2_my_scene.py
"""
from __future__ import annotations

import contextlib
import json
import os

import numpy as np

import nerf_toy
from capture import save_ppm
from nerf_toy import (SCENE_SIGMA, VoxelGrid, psnr, render_analytic,
                      render_grid, ring_camera, train)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data", "my_capture")
OUT_DIR = os.path.join(HERE, "out")

# --- MY ADDED SHAPE --------------------------------------------------------
# (half_x, half_z, y_lo, y_hi, colour) in the same convention as nerf_toy._TIERS
MY_SHRINE = dict(cx=0.775, cz=0.775, hx=0.12, hz=0.12,
                 y_lo=-0.60, y_hi=-0.25, color=(0.70, 0.25, 0.20))

WIDTH, HEIGHT, FOV_DEG = 20, 16, 50.0
NEAR, FAR, N_SAMPLES = 1.0, 5.0, 32
RING_ANGLES = [0, 45, 90, 135, 180, 225, 270, 315]
RADIUS, CAM_HEIGHT = 3.0, 1.0
RESOLUTION, LR, N_ITERS = 12, 100.0, 800
NOVEL_ANGLE_DEG = 22.5


def scene_density_color_extended(points: np.ndarray):
    """The lecturer's analytic temple PLUS my corner shrine."""
    sigma, color = nerf_toy._ORIGINAL_SCENE(points)          # the 4 original tiers
    x, y, z = points[..., 0], points[..., 1], points[..., 2]
    s = MY_SHRINE
    inside = ((np.abs(x - s["cx"]) <= s["hx"]) & (np.abs(z - s["cz"]) <= s["hz"])
              & (y >= s["y_lo"]) & (y <= s["y_hi"]))
    sigma = np.where(inside, SCENE_SIGMA, sigma)
    for k in range(3):
        color[..., k] = np.where(inside, s["color"][k], color[..., k])
    return sigma, color


nerf_toy._ORIGINAL_SCENE = nerf_toy.scene_density_color


@contextlib.contextmanager
def my_scene_active():
    """Swap in the extended scene for the duration of the block, then restore
    the lecturer's function so nothing else in the repo is affected."""
    original = nerf_toy.scene_density_color
    nerf_toy.scene_density_color = scene_density_color_extended
    try:
        yield
    finally:
        nerf_toy.scene_density_color = original


def shrine_voxel_mask(res, extent=1.0):
    """Which voxels of a res^3 grid have their CENTRE inside my shrine, and
    which are in a thin shell just outside it (the 'empty' control group)."""
    c = (np.arange(res) + 0.5) / res * (2 * extent) - extent
    X, Y, Z = np.meshgrid(c, c, c, indexing="ij")
    s = MY_SHRINE
    inside = ((np.abs(X - s["cx"]) <= s["hx"]) & (np.abs(Z - s["cz"]) <= s["hz"])
              & (Y >= s["y_lo"]) & (Y <= s["y_hi"]))
    # control: same y band, same corner quadrant, but OUTSIDE both the shrine
    # and the main temple's 0.90 footprint -> genuinely empty air
    control = ((X > 0.90) | (Z > 0.90)) & (Y >= s["y_lo"]) & (Y <= s["y_hi"])
    return inside, control


def build_my_capture():
    os.makedirs(DATA_DIR, exist_ok=True)
    frames, views, targets = [], [], []
    with my_scene_active():
        for a in RING_ANGLES:
            cam, c2w = ring_camera(a, radius=RADIUS, height=CAM_HEIGHT)
            img = render_analytic(WIDTH, HEIGHT, FOV_DEG, cam, c2w, NEAR, FAR, N_SAMPLES)
            fname = f"myview_{a:03d}.ppm"
            save_ppm(os.path.join(DATA_DIR, fname), img)
            views.append((cam, c2w)); targets.append(img)
            frames.append(dict(file=fname, angle_deg=a, position=cam.tolist(),
                               camera_to_world_rotation=c2w.tolist()))
    manifest = dict(width=WIDTH, height=HEIGHT, fov_deg=FOV_DEG, near=NEAR, far=FAR,
                    n_samples=N_SAMPLES, radius=RADIUS, camera_height=CAM_HEIGHT,
                    frames=frames,
                    _comment="Lab 2 own capture: lecturer's analytic temple PLUS a "
                             "student-added asymmetric corner shrine (candi perwara). "
                             "Deterministic, no RNG.",
                    added_shape=MY_SHRINE)
    with open(os.path.join(DATA_DIR, "poses.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    return manifest, views, targets


def main():
    print("=" * 72)
    print("LAB 2, ITEM 1b -- MY OWN EXTENDED SCENE + MY OWN 8-VIEW CAPTURE")
    print("=" * 72)
    s = MY_SHRINE
    print(f"  added shape : corner shrine (candi perwara), axis-aligned box")
    print(f"                centre (x,z) = ({s['cx']}, {s['cz']}), "
          f"half-extents = ({s['hx']}, {s['hz']})")
    print(f"                y in [{s['y_lo']}, {s['y_hi']}]  (stands on the first ledge)")
    print(f"                colour = {s['color']}  (terracotta, distinct from every tier)")
    print(f"                sigma  = {SCENE_SIGMA} (the same opaque density as the temple)")
    print()

    manifest, views, targets = build_my_capture()
    print(f"  wrote {len(manifest['frames'])} own views -> {DATA_DIR}")

    # how much of the image did the new shape actually change? (proves it is visible)
    deltas = []
    for (cam, c2w), tgt in zip(views, targets):
        base = render_analytic(WIDTH, HEIGHT, FOV_DEG, cam, c2w, NEAR, FAR, N_SAMPLES)
        changed = float(np.mean(np.any(np.abs(base - tgt) > 1e-6, axis=-1)) * 100.0)
        deltas.append(changed)
    print(f"  the added shrine changes {min(deltas):.1f}%-{max(deltas):.1f}% of the pixels "
          f"per view (mean {np.mean(deltas):.1f}%)")
    print(f"  -> asymmetric as intended: the 0 deg view and the 180 deg view are "
          f"no longer near-duplicates")
    print()

    grid = VoxelGrid(resolution=RESOLUTION, seed=0)
    print(f"  training a {RESOLUTION}^3 grid on MY 8 views "
          f"({WIDTH}x{HEIGHT} px, {N_SAMPLES} samples/ray), lr={LR}, {N_ITERS} iters ...")
    hist = train(grid, views, WIDTH, HEIGHT, FOV_DEG, targets, NEAR, FAR, N_SAMPLES,
                 lr=LR, n_iters=N_ITERS, log_every=200)
    for it, mse in hist:
        print(f"    iter {it:4d}   train MSE = {mse:.5f}")

    tr = [psnr(render_grid(grid, WIDTH, HEIGHT, FOV_DEG, cam, c2w, NEAR, FAR, N_SAMPLES)[0], t)
          for (cam, c2w), t in zip(views, targets)]
    print(f"  mean training-view PSNR = {np.mean(tr):.2f} dB")

    with my_scene_active():
        ncam, nc2w = ring_camera(NOVEL_ANGLE_DEG, radius=RADIUS, height=CAM_HEIGHT)
        ntgt = render_analytic(WIDTH, HEIGHT, FOV_DEG, ncam, nc2w, NEAR, FAR, N_SAMPLES)
    npred, _ = render_grid(grid, WIDTH, HEIGHT, FOV_DEG, ncam, nc2w, NEAR, FAR, N_SAMPLES)
    npsnr = psnr(npred, ntgt)
    print(f"  held-out novel view ({NOVEL_ANGLE_DEG} deg) PSNR = {npsnr:.2f} dB")
    print()

    # --- did it actually LEARN the new shape? quantitative, not eyeballed ---
    inside, control = shrine_voxel_mask(RESOLUTION)
    dens = VoxelGrid._softplus(grid.sigma_raw)
    d_in, d_out = float(dens[inside].mean()), float(dens[control].mean())
    col = VoxelGrid._sigmoid(grid.color_raw)
    c_in = col[inside].mean(axis=0)
    print(f"  DID THE GRID LEARN MY SHAPE? (voxel-level evidence)")
    print(f"    voxels whose centre is inside my shrine : {int(inside.sum())}")
    print(f"    control voxels (empty air, same y band) : {int(control.sum())}")
    print(f"    mean learned density INSIDE  shrine     = {d_in:.3f}")
    print(f"    mean learned density in empty  control  = {d_out:.3f}")
    print(f"    density ratio inside/outside            = {d_in / max(d_out, 1e-9):.2f}x")
    print(f"    mean learned colour inside shrine       = "
          f"({c_in[0]:.2f}, {c_in[1]:.2f}, {c_in[2]:.2f})   "
          f"ground truth = {s['color']}")
    learned = d_in > 2.0 * d_out and c_in[0] > c_in[1] and c_in[0] > c_in[2]
    print(f"    [{'ok' if learned else 'FAIL'}] the shrine's voxels are both much denser "
          f"than empty air AND red-dominant,")
    print(f"         i.e. the reconstruction recovered my added shape, not just the temple")
    print()

    os.makedirs(OUT_DIR, exist_ok=True)
    save_ppm(os.path.join(OUT_DIR, "lab2_myscene_novel_target.ppm"), ntgt)
    save_ppm(os.path.join(OUT_DIR, "lab2_myscene_novel_predicted.ppm"), npred)
    save_ppm(os.path.join(OUT_DIR, "lab2_myscene_novel_diff_x4.ppm"),
             np.clip(np.abs(npred - ntgt) * 4.0, 0, 1))
    print("  wrote out/lab2_myscene_novel_{target,predicted,diff_x4}.ppm")

    assert learned, "the added shape was not reconstructed"
    print()
    print("LAB 2 ITEM 1b COMPLETE.")
    return dict(train_psnr=float(np.mean(tr)), novel_psnr=float(npsnr),
                d_in=d_in, d_out=d_out, history=hist)


if __name__ == "__main__":
    main()
