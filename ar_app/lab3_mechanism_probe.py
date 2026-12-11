"""Lab 3, item 2 (follow-up) -- settle the mechanism question decisively.

The azimuth sweep showed every hotspot's visible arc is centred exactly on
its own data-normal, which is consistent with BOTH possible implementations:
  (a) a back-face test on data-normal alone, or
  (b) a real depth raycast that happens to agree.

This probe discriminates them. Three DIAGNOSTIC hotspots are injected from
JavaScript (they are not part of hotspots.json and are removed afterwards):

  probe_front  (0, 0.04,  0.121), normal (0,0,+1)
       just OUTSIDE the base's front face. Nothing between it and a camera at
       azimuth 0. Both implementations must call this VISIBLE -> the control.

  probe_behind (0, 0.04, -0.121), normal (0,0,+1)
       on the base's BACK face, but with its normal still pointing forward.
       From azimuth 0 the normal faces the camera, yet 0.24 m of solid stone
       (the whole base box) lies in between.
       normal-only  -> VISIBLE  |  depth raycast -> culled

  probe_inside (0, 0.12,  0.000), normal (0,0,+1)
       buried in the middle of the body block: enclosed by stone on all sides.
       normal-only  -> VISIBLE  |  depth raycast -> culled

Run (app must be served): python lab3_mechanism_probe.py [base_url]
"""
from __future__ import annotations

import os
import sys

from playwright.sync_api import sync_playwright

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8743"
THRESH = 0.6

PROBES = [
    ("probe_front",  "0 0.04 0.121",  "0 0 1", "outside the front face -- control, must be visible"),
    ("probe_behind", "0 0.04 -0.121", "0 0 1", "on the BACK face, normal still forward"),
    ("probe_inside", "0 0.12 0",      "0 0 1", "buried inside the body block"),
]


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl",
                                     "--ignore-gpu-blocklist"])
        page = br.new_page(viewport={"width": 480, "height": 820})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(f"{BASE_URL}/index.html", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(2500)

        page.evaluate("""(probes) => {
            const mv = document.querySelector('model-viewer');
            probes.forEach(([id, pos, nrm]) => {
                const b = document.createElement('button');
                b.slot = 'hotspot-' + id;
                b.className = 'hotspot probe';
                b.dataset.position = pos;
                b.dataset.normal = nrm;
                b.textContent = '?';
                mv.appendChild(b);
            });
            mv.cameraOrbit = '0deg 75deg 1.2m';
            mv.jumpCameraToGoal();
        }""", [[a, b, c] for a, b, c, _ in PROBES])
        page.wait_for_timeout(900)

        res = page.evaluate("""() => {
            const out = {};
            document.querySelectorAll('.hotspot').forEach(h => {
                out[h.slot.replace('hotspot-','')] = parseFloat(getComputedStyle(h).opacity);
            });
            return out;
        }""")

        print("=" * 78)
        print("LAB 3, ITEM 2 (follow-up) -- IS THE CULLING A NORMAL TEST OR A RAYCAST?")
        print("=" * 78)
        print(f"  camera: azimuth 0 deg, polar 75 deg, radius 1.2 m")
        print(f"  'visible' means computed opacity > {THRESH}")
        print()
        print(f"  {'probe':<14} {'opacity':>8}  {'verdict':<9}  what it sits on")
        print(f"  {'-'*14} {'-'*8}  {'-'*9}  {'-'*46}")
        verdicts = {}
        for pid, pos, nrm, desc in PROBES:
            op = res.get(pid)
            vis = op is not None and op > THRESH
            verdicts[pid] = vis
            print(f"  {pid:<14} {op:>8.2f}  {'VISIBLE' if vis else 'culled':<9}  {desc}")
        print()

        control = verdicts["probe_front"]
        behind = verdicts["probe_behind"]
        inside = verdicts["probe_inside"]
        print("  INTERPRETATION")
        if not control:
            print("    INCONCLUSIVE -- even the control probe was culled, so the probe")
            print("    injection itself did not work. Do not draw a conclusion.")
            concl = "inconclusive"
        elif behind or inside:
            print("    The control is visible, AND a hotspot with 0.24 m of solid stone in")
            print("    front of it " + ("(probe_behind) " if behind else "") +
                  ("(probe_inside) " if inside else "") + "is ALSO reported visible.")
            print("    => <model-viewer> 3.5.0's hotspot culling is a BACK-FACE TEST ON")
            print("       data-normal. It does NOT raycast the geometry. 'Occlusion")
            print("       culling' here means 'the surface I claim to sit on faces you',")
            print("       not 'nothing is in the way'.")
            concl = "normal-only"
        else:
            print("    The control is visible while both buried probes are culled.")
            print("    => <model-viewer> performs a genuine DEPTH/RAYCAST occlusion test.")
            concl = "raycast"
        print()
        print("  CONSEQUENCE FOR THIS APP")
        if concl == "normal-only":
            print("    Any hotspot whose data-normal is a convenient approximation rather")
            print("    than the true outward normal of an unobstructed surface will be")
            print("    shown through the model. My five hotspots happen to be safe --")
            print("    each sits on a genuinely outward-facing corner or face -- but this")
            print("    is a property of MY authoring, not a guarantee the library gives.")
            print("    A concave model (a hotspot inside a chamber, a part behind a wall)")
            print("    would need the hotspots split per-view or hidden manually.")
        print()
        print(f"  uncaught JS errors: {len(errs)}")

        page.evaluate("""() => document.querySelectorAll('.probe').forEach(e => e.remove())""")
        n_left = page.evaluate("document.querySelectorAll('.hotspot').length")
        print(f"  diagnostic probes removed; hotspots remaining = {n_left} (expect 5)")
        br.close()
    assert n_left == 5, "probe cleanup failed"
    assert not errs
    return concl


if __name__ == "__main__":
    main()
