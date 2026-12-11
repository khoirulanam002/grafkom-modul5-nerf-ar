"""Lab 3, item 2 -- test the written prediction in LAB3_PREDICTION.md.

Measures, in a real Chromium engine, which hotspots <model-viewer> considers
occluded, over a full azimuth sweep at three polar angles.

HOW VISIBILITY IS READ (established empirically first, not assumed):
<model-viewer> 3.5.0 does NOT set a `data-visible` attribute on slotted
hotspots -- probing the live DOM showed no such attribute on any hotspot at
any orbit. What it actually does is fade an occluded / back-facing hotspot to
its `--min-hotspot-opacity` (default 0.25) via computed style, leaving
opacity at 1.0 when the hotspot is visible. style.css never sets opacity on
.hotspot, so the computed value is entirely model-viewer's own occlusion
decision. Threshold used: visible <=> computed opacity > 0.6.

Also re-tests the app.js language-toggle fix WITHOUT re-clicking the hotspot
(the lecturer's verify_ar_app.py re-clicks, which masked the original bug).

Requires the app served at http://127.0.0.1:8743 (python -m http.server 8743).
Run: python lab3_occlusion_test.py [base_url]
"""
from __future__ import annotations

import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8743"
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "screenshots")

AZIMUTHS = list(range(0, 360, 15))
POLARS = [30, 75, 100]          # the page clamps polar to 20..100 deg
RADIUS = "1.2m"
VISIBLE_THRESHOLD = 0.6
IDS = ["base", "body", "relief", "roof", "stupa"]


def main():
    os.makedirs(SHOTS, exist_ok=True)
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        page = browser.new_page(viewport={"width": 480, "height": 820})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(f"{BASE_URL}/index.html", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(2500)

        min_op = page.evaluate("""() => {
            const mv = document.querySelector('model-viewer');
            return getComputedStyle(mv).getPropertyValue('--min-hotspot-opacity').trim() || '(unset -> default 0.25)';
        }""")
        n_hot = page.evaluate("document.querySelectorAll('.hotspot').length")
        print("=" * 78)
        print("LAB 3, ITEM 2 -- OCCLUSION-CULLING MEASUREMENT")
        print("=" * 78)
        print(f"  hotspots injected          : {n_hot}")
        print(f"  --min-hotspot-opacity      : {min_op}")
        print(f"  'visible' means computed opacity > {VISIBLE_THRESHOLD}")
        print(f"  sweep                      : azimuth {AZIMUTHS[0]}..{AZIMUTHS[-1]} "
              f"step 15 deg, at polar {POLARS} deg, radius {RADIUS}")
        print()

        def read_at(az, pol):
            page.evaluate(f"""() => {{
                const mv = document.querySelector('model-viewer');
                mv.cameraOrbit = '{az}deg {pol}deg {RADIUS}';
                mv.jumpCameraToGoal();
            }}""")
            page.wait_for_timeout(260)
            return page.evaluate("""() => {
                const out = {};
                document.querySelectorAll('.hotspot').forEach(h => {
                    out[h.slot.replace('hotspot-','')] =
                        parseFloat(getComputedStyle(h).opacity);
                });
                return out;
            }""")

        table = {}
        for pol in POLARS:
            print(f"  --- polar = {pol} deg "
                  f"({'high, looking down' if pol < 60 else 'eye level' if pol < 90 else 'LOW, looking slightly up'})")
            header = "  azimuth " + "".join(f"{i:>9}" for i in IDS)
            print(header)
            print("  " + "-" * (len(header) - 2))
            rows = {}
            for az in AZIMUTHS:
                op = read_at(az, pol)
                rows[az] = op
                cells = "".join(
                    f"{('  VIS   ' if op[i] > VISIBLE_THRESHOLD else ' culled '):>9}" for i in IDS)
                print(f"  {az:>6}  {cells}")
            table[pol] = rows
            vis_counts = {i: sum(1 for az in AZIMUTHS if rows[az][i] > VISIBLE_THRESHOLD)
                          for i in IDS}
            print("  visible at: " + "  ".join(
                f"{i}={vis_counts[i]}/{len(AZIMUTHS)} ({vis_counts[i]/len(AZIMUTHS)*100:.0f}%)"
                for i in IDS))
            print()

        # ---------------- summary over the whole sweep ----------------
        print("  SUMMARY -- fraction of the 36 sampled viewpoints each hotspot is visible at")
        n_total = len(AZIMUTHS) * len(POLARS)
        summary = {}
        for i in IDS:
            n = sum(1 for pol in POLARS for az in AZIMUTHS
                    if table[pol][az][i] > VISIBLE_THRESHOLD)
            arcs = {}
            for pol in POLARS:
                vis_az = [az for az in AZIMUTHS if table[pol][az][i] > VISIBLE_THRESHOLD]
                arcs[pol] = (min(vis_az), max(vis_az), len(vis_az) * 15) if vis_az else None
            summary[i] = dict(visible=n, total=n_total, arcs=arcs)
            print(f"    {i:<7} {n:>2}/{n_total}  ({n/n_total*100:>3.0f}%)   "
                  f"per-polar visible arc width: " +
                  ", ".join(f"{pol}deg={arcs[pol][2] if arcs[pol] else 0}deg" for pol in POLARS))
        print()

        # ---------------- the P4 test: is `body` culled from below? ----------------
        print("  P4 TEST -- does <model-viewer> raycast, or only test the normal?")
        low = table[100]
        # azimuths where body's normal faces the camera (centred on 45 deg)
        facing = [az for az in AZIMUTHS if min(abs(az - 45), 360 - abs(az - 45)) <= 60]
        body_vis_facing = [az for az in facing if low[az]["body"] > VISIBLE_THRESHOLD]
        base_vis_facing = [az for az in facing if low[az]["base"] > VISIBLE_THRESHOLD]
        print(f"    at polar 100 deg (camera below the model, looking up), over the")
        print(f"    azimuths where the (0.71,0,0.71) normal still faces the camera {facing}:")
        print(f"      base visible at {len(base_vis_facing)}/{len(facing)} of them")
        print(f"      body visible at {len(body_vis_facing)}/{len(facing)} of them")
        print()

        # ---------------- language-toggle fix, without re-clicking ----------------
        print("  BONUS -- app.js language-toggle fix, tested WITHOUT re-clicking")
        page.evaluate("""() => { const mv=document.querySelector('model-viewer');
            mv.cameraOrbit='45deg 75deg 1.2m'; mv.jumpCameraToGoal(); }""")
        page.wait_for_timeout(300)
        page.click("button[slot='hotspot-stupa']")
        page.wait_for_timeout(200)
        t_en = page.inner_text("#info-title"); b_en = page.inner_text("#info-text")
        page.click("#lang-toggle")               # toggle ONLY -- no second click on the hotspot
        page.wait_for_timeout(200)
        t_id = page.inner_text("#info-title"); b_id = page.inner_text("#info-text")
        fixed = (t_en != t_id) and (b_en != b_id)
        print(f"    title before toggle : {t_en!r}")
        print(f"    title after  toggle : {t_id!r}")
        print(f"    body text also changed: {b_en != b_id}")
        print(f"    [{'ok' if fixed else 'FAIL'}] an already-open panel now follows the "
              f"language toggle")
        print()

        # ---------------- evidence screenshots ----------------
        shots = []
        for az, pol, tag in [(45, 75, "front_quarter"), (225, 75, "rear_quarter"),
                             (45, 100, "from_below"), (45, 30, "from_above")]:
            page.evaluate(f"""() => {{ const mv=document.querySelector('model-viewer');
                mv.cameraOrbit='{az}deg {pol}deg {RADIUS}'; mv.jumpCameraToGoal(); }}""")
            page.wait_for_timeout(500)
            path = os.path.join(SHOTS, f"m5_lab3_occl_{tag}_az{az}_pol{pol}.png")
            page.screenshot(path=path); shots.append(path)
        print("  wrote evidence screenshots:")
        for s in shots:
            print(f"    screenshots/{os.path.basename(s)}")
        print()
        print(f"  uncaught JS errors during the whole sweep: {len(errors)}")
        if errors:
            for e in errors:
                print(f"    {e}")
        browser.close()

    with open(os.path.join(HERE, "lab3_occlusion_results.json"), "w") as f:
        json.dump(dict(azimuths=AZIMUTHS, polars=POLARS, threshold=VISIBLE_THRESHOLD,
                       opacity=table, summary=summary, lang_fix_ok=fixed,
                       js_errors=errors), f, indent=2)
    print("  wrote lab3_occlusion_results.json")
    assert not errors, "uncaught JS errors during the sweep"
    assert fixed, "language toggle still does not refresh an open panel"
    return table, summary


if __name__ == "__main__":
    main()
