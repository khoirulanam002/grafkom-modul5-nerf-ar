"""Lab 3, item 2 (reconciliation) -- the ground truth the browser is compared to.

lab3_occlusion_test.py measured what <model-viewer> DECIDES.
lab3_mechanism_probe.py showed HOW it decides (a back-face test on data-normal).
This script computes what is ACTUALLY true: for the same 72 viewpoints, is each
hotspot geometrically unobstructed?

Two independent predicates are computed per viewpoint:
  backface : dot(normalize(cam - hotspot), data_normal) > 0     <- what the library does
  unblocked: the segment cam->hotspot hits no part of the model  <- physical truth
             (exact ray/AABB slab test for the 5 boxes, exact ray/triangle test
              for the 4-sided pyramid; a hit only counts if it is strictly
              between the camera and the hotspot)

Where the two disagree, the library is either hiding a hotspot that is really
visible, or showing one that is really hidden.

Camera model: <model-viewer>'s orbit convention --
    cam = target + r * (sin(phi)sin(theta), cos(phi), sin(phi)cos(theta))
with theta = azimuth, phi = polar, and target = the model's bounding-box centre
(cameraTarget defaults to "auto"). Verified below against the bbox of the parts.

Run: python lab3_geometry_check.py
"""
from __future__ import annotations

import json
import os

import numpy as np

from make_temple_glb import PARTS, HOTSPOTS

AZIMUTHS = list(range(0, 360, 15))
POLARS = [30, 75, 100]
RADIUS = 1.2
EPS = 1e-5
HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------
# collect the model's solids
# --------------------------------------------------------------------------

def boxes_and_pyramids():
    boxes, pyrs = [], []
    for name, spec in PARTS.items():
        if spec["kind"] == "box":
            c = np.array(spec["center"], float)
            h = np.array(spec["half"], float)
            boxes.append((name, c - h, c + h))
        else:
            c = np.array(spec["center"], float)
            pyrs.append((name, c, float(spec["base_half"]), float(spec["height"]),
                         int(spec["sides"])))
    return boxes, pyrs


def model_bbox(boxes, pyrs):
    los, his = [], []
    for _, lo, hi in boxes:
        los.append(lo); his.append(hi)
    for _, c, bh, ht, _ in pyrs:
        los.append(np.array([c[0] - bh, c[1], c[2] - bh]))
        his.append(np.array([c[0] + bh, c[1] + ht, c[2] + bh]))
    return np.min(los, axis=0), np.max(his, axis=0)


def ray_aabb(o, d, lo, hi):
    """Smallest t>EPS at which ray o+t*d enters the AABB, or None."""
    t0, t1 = EPS, np.inf
    for k in range(3):
        if abs(d[k]) < 1e-12:
            if o[k] < lo[k] - EPS or o[k] > hi[k] + EPS:
                return None
            continue
        ta = (lo[k] - o[k]) / d[k]
        tb = (hi[k] - o[k]) / d[k]
        if ta > tb:
            ta, tb = tb, ta
        t0 = max(t0, ta); t1 = min(t1, tb)
        if t0 > t1:
            return None
    return t0 if t1 >= t0 else None


def ray_tri(o, d, a, b, c):
    """Moller-Trumbore. Returns t>EPS or None."""
    e1, e2 = b - a, c - a
    p = np.cross(d, e2)
    det = np.dot(e1, p)
    if abs(det) < 1e-14:
        return None
    inv = 1.0 / det
    tv = o - a
    u = np.dot(tv, p) * inv
    if u < -1e-9 or u > 1 + 1e-9:
        return None
    q = np.cross(tv, e1)
    v = np.dot(d, q) * inv
    if v < -1e-9 or u + v > 1 + 1e-9:
        return None
    t = np.dot(e2, q) * inv
    return t if t > EPS else None


def pyramid_tris(c, base_half, height, sides):
    cx, cy, cz = c
    apex = np.array([cx, cy + height, cz])
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False) + np.pi / sides
    pts = [np.array([cx + base_half * np.cos(a), cy, cz + base_half * np.sin(a)])
           for a in ang]
    tris = [(pts[i], pts[(i + 1) % sides], apex) for i in range(sides)]
    for i in range(1, sides - 1):
        tris.append((pts[0], pts[i], pts[i + 1]))
    return tris


def unblocked(cam, hot, boxes, pyrs):
    seg = hot - cam
    dist = np.linalg.norm(seg)
    d = seg / dist
    limit = dist - 1e-3            # 1 mm tolerance: do not count the host surface
    for _, lo, hi in boxes:
        t = ray_aabb(cam, d, lo, hi)
        if t is not None and t < limit:
            return False
    for _, c, bh, ht, sd in pyrs:
        for (a, b, cc) in pyramid_tris(c, bh, ht, sd):
            t = ray_tri(cam, d, a, b, cc)
            if t is not None and t < limit:
                return False
    return True


def main():
    boxes, pyrs = boxes_and_pyramids()
    lo, hi = model_bbox(boxes, pyrs)
    target = (lo + hi) / 2.0

    print("=" * 78)
    print("LAB 3, ITEM 2 (reconciliation) -- GEOMETRIC GROUND TRUTH vs THE LIBRARY")
    print("=" * 78)
    print(f"  model bounding box : lo={np.round(lo,4).tolist()}  hi={np.round(hi,4).tolist()}")
    print(f"  orbit target (bbox centre) = {np.round(target,4).tolist()}, radius {RADIUS} m")
    print(f"  solids tested: {len(boxes)} boxes + {len(pyrs)} pyramid "
          f"({len(pyramid_tris(*(pyrs[0][1:])))} triangles)")
    print()

    measured = None
    mpath = os.path.join(HERE, "lab3_occlusion_results.json")
    if os.path.exists(mpath):
        with open(mpath) as f:
            measured = json.load(f)
        print(f"  comparing against measured browser results in "
              f"{os.path.basename(mpath)}")
    else:
        print("  (no measured browser results found -- run lab3_occlusion_test.py first)")
    print()

    rows = []
    for h in HOTSPOTS:
        hp = np.array(h["position"], float)
        hn = np.array(h["normal"], float)
        hn = hn / np.linalg.norm(hn)
        bf_count = ub_count = 0
        shown_but_blocked = []
        hidden_but_clear = []
        lib_mismatch = []
        total = 0
        for pol in POLARS:
            for az in AZIMUTHS:
                th, ph = np.radians(az), np.radians(pol)
                cam = target + RADIUS * np.array(
                    [np.sin(ph) * np.sin(th), np.cos(ph), np.sin(ph) * np.cos(th)])
                v = cam - hp
                bf = float(np.dot(v / np.linalg.norm(v), hn)) > 0.0
                ub = unblocked(cam, hp, boxes, pyrs)
                bf_count += bf; ub_count += ub; total += 1
                if bf and not ub:
                    shown_but_blocked.append((pol, az))
                if ub and not bf:
                    hidden_but_clear.append((pol, az))
                if measured:
                    lib = measured["opacity"][str(pol)][str(az)][h["id"]] > \
                          measured["threshold"]
                    if lib != bf:
                        lib_mismatch.append((pol, az, lib, bf))
        rows.append(dict(id=h["id"], bf=bf_count, ub=ub_count, total=total,
                         shown_blocked=shown_but_blocked,
                         hidden_clear=hidden_but_clear,
                         lib_mismatch=lib_mismatch))

    print(f"  {'hotspot':<8} {'back-face says':>14} {'truly unblocked':>16} "
          f"{'shown but blocked':>18} {'hidden but clear':>17}")
    print(f"  {'-'*8} {'-'*14} {'-'*16} {'-'*18} {'-'*17}")
    for r in rows:
        print(f"  {r['id']:<8} {r['bf']:>10}/{r['total']:<3} "
              f"{r['ub']:>12}/{r['total']:<3} "
              f"{len(r['shown_blocked']):>18} {len(r['hidden_clear']):>17}")
    print()

    if measured:
        total_mm = sum(len(r["lib_mismatch"]) for r in rows)
        print(f"  CROSS-CHECK: does the back-face predicate reproduce what the browser")
        print(f"  actually did, viewpoint by viewpoint?")
        for r in rows:
            print(f"    {r['id']:<8} disagreements with the live browser: "
                  f"{len(r['lib_mismatch'])}/{r['total']}")
        print(f"    TOTAL = {total_mm}/{sum(r['total'] for r in rows)}")
        if total_mm == 0:
            print(f"    [ok] EXACT match. A pure dot(view, data_normal) > 0 test predicts")
            print(f"         every single one of the {sum(r['total'] for r in rows)} browser decisions. This")
            print(f"         independently confirms lab3_mechanism_probe.py's conclusion.")
        print()

    print("  WHERE THE LIBRARY IS WRONG ABOUT REALITY")
    any_err = False
    for r in rows:
        if r["shown_blocked"]:
            any_err = True
            print(f"    {r['id']}: shown though truly blocked at "
                  f"{len(r['shown_blocked'])} viewpoints, e.g. "
                  f"{r['shown_blocked'][:4]}")
        if r["hidden_clear"]:
            any_err = True
            print(f"    {r['id']}: hidden though truly unobstructed at "
                  f"{len(r['hidden_clear'])} viewpoints, e.g. "
                  f"{r['hidden_clear'][:6]}")
    if not any_err:
        print("    none at these 72 viewpoints.")
    print()

    with open(os.path.join(HERE, "lab3_geometry_results.json"), "w") as f:
        json.dump(dict(target=target.tolist(), radius=RADIUS,
                       azimuths=AZIMUTHS, polars=POLARS,
                       rows=[{k: (v if not isinstance(v, list) else
                                  [list(map(int, x)) if isinstance(x, tuple) else x for x in v])
                              for k, v in r.items()} for r in rows]), f, indent=2)
    print("  wrote lab3_geometry_results.json")
    return rows


if __name__ == "__main__":
    main()
