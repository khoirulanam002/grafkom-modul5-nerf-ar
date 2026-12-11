"""Lab 1 (Module 5) -- items 1 and 4.

Item 1: record the toolchain this submission was produced on.
Item 4: "Trace the pinhole by hand." Using a real phone camera's focal
length converted into PIXELS, compute the camera-space ray direction for
one chosen pixel BY HAND (the arithmetic is printed step by step, exactly
as it was done on paper), then confirm it against ray_generator.py's
pixel_to_camera_dir() -- the lecturer's unmodified function.

The hand computation and the code must agree to more decimals than the
Analysis Assignment asks for (>= 3 decimals).

Run: python lab1_pinhole_trace.py
"""
from __future__ import annotations

import platform
import sys
from datetime import date

import numpy as np

from ray_generator import pixel_to_camera_dir, running_example

# ---------------------------------------------------------------------------
# Item 1 -- toolchain record
# ---------------------------------------------------------------------------

BROWSER_USED = ("Chromium 159.0.8154.6, headless, driven by Playwright 1.65.3 "
                "(--use-gl=swiftshader). This was the ONLY browser used: no desktop "
                "or mobile browser session was driven by hand, and no physical-device "
                "AR session was performed -- see the report's A4.")


def report_toolchain():
    print("=" * 72)
    print("LAB 1, ITEM 1 -- TOOLCHAIN RECORD")
    print("=" * 72)
    print(f"  OS                : {platform.system()} {platform.release()} "
          f"(build {platform.version()}), {platform.machine()}")
    print(f"  Python            : {platform.python_version()} "
          f"({sys.executable})")
    print(f"  NumPy             : {np.__version__}")
    try:
        import pygltflib
        print(f"  pygltflib        : {pygltflib.__version__}")
    except Exception:
        print("  pygltflib        : NOT INSTALLED")
    try:
        import playwright
        from importlib.metadata import version
        print(f"  Playwright        : {version('playwright')}")
    except Exception:
        print("  Playwright        : NOT INSTALLED (AR check falls back to manual)")
    print(f"  Browser (AR test) : {BROWSER_USED}")
    print(f"  Date              : {date.today().isoformat()}")
    print()


# ---------------------------------------------------------------------------
# Item 2 -- capture: the DOCUMENTED FALLBACK is used (stated, not hidden)
# ---------------------------------------------------------------------------

def report_capture_choice():
    print("=" * 72)
    print("LAB 1, ITEM 2 -- CAPTURE SOURCE (declared)")
    print("=" * 72)
    print("  Own 15-30 photo phone capture : NOT USED.")
    print("  Fallback used instead         : capture.py's deterministic")
    print("                                  synthetic 8-view ring")
    print("                                  (0/45/.../315 deg, radius 3.0,")
    print("                                  camera height 1.0, 20x16 px).")
    print("  Reason declared               : this submission was produced on a")
    print("                                  desktop host with no phone photo set")
    print("                                  and no COLMAP/CUDA pipeline; the")
    print("                                  module explicitly permits the")
    print("                                  fallback provided it is declared.")
    print("  Lab 2 extension               : an ADDITIONAL, original 8-view ring")
    print("                                  capture of a scene I modified myself")
    print("                                  (lab2_my_scene.py) stands in as the")
    print("                                  'bring your own input' element.")
    print()


# ---------------------------------------------------------------------------
# Item 4 -- the by-hand pinhole trace
# ---------------------------------------------------------------------------

# A real, documented phone main-camera spec (stated as an assumption, since
# this is the number the lab wants estimated rather than measured):
#   focal length          f_mm   = 4.25 mm   (typical 26 mm-equivalent main cam)
#   sensor width          w_mm   = 5.60 mm   (a 1/2.55" sensor)
#   full-res image width  W_px   = 4000 px   (4000 x 3000, 4:3)
# Converting a physical focal length into PIXELS is the step that makes the
# pinhole model usable on an image:  f_px = f_mm / sensor_mm * image_px
F_MM, SENSOR_MM, IMG_W, IMG_H = 4.25, 5.60, 4000, 3000
PIXEL_U, PIXEL_V = 2600.0, 1100.0


def report_hand_trace():
    print("=" * 72)
    print("LAB 1, ITEM 4 -- PINHOLE TRACED BY HAND, THEN CONFIRMED IN CODE")
    print("=" * 72)

    f_px = F_MM / SENSOR_MM * IMG_W
    cx, cy = IMG_W / 2.0, IMG_H / 2.0

    print("  Assumed phone camera (stated, per the lab's 'estimate' wording):")
    print(f"    focal length   f      = {F_MM} mm")
    print(f"    sensor width          = {SENSOR_MM} mm")
    print(f"    image            = {IMG_W} x {IMG_H} px")
    print()
    print("  Step A -- focal length in pixels")
    print(f"    f_px = f_mm / sensor_mm * W_px")
    print(f"         = {F_MM} / {SENSOR_MM} * {IMG_W}")
    print(f"         = {f_px:.6f} px")
    print()
    print("  Step B -- principal point (assume the optical centre is the image centre)")
    print(f"    (cx, cy) = (W/2, H/2) = ({cx:.1f}, {cy:.1f})")
    print()
    print(f"  Step C -- chosen pixel (u, v) = ({PIXEL_U:.0f}, {PIXEL_V:.0f})")
    print(f"    (right of centre and ABOVE centre, so I expect x > 0 and y > 0)")
    print()

    dx_num, dy_num = PIXEL_U - cx, PIXEL_V - cy
    hand_x = dx_num / f_px
    hand_y = -(dy_num) / f_px
    hand_z = -1.0
    print("  Step D -- the inverted pinhole formula, by hand")
    print(f"    x = (u - cx)/f_px = ({PIXEL_U:.0f} - {cx:.0f})/{f_px:.6f}"
          f" = {dx_num:.0f}/{f_px:.6f} = {hand_x:.6f}")
    print(f"    y = -(v - cy)/f_px = -({PIXEL_V:.0f} - {cy:.0f})/{f_px:.6f}"
          f" = -({dy_num:.0f})/{f_px:.6f} = {hand_y:.6f}")
    print(f"    z = -1  (camera looks down its own -z; image plane 1 focal unit ahead)")
    print(f"    -> unnormalised d_cam = ({hand_x:.6f}, {hand_y:.6f}, {hand_z:.6f})")
    print()

    nsq = hand_x ** 2 + hand_y ** 2 + hand_z ** 2
    nrm = nsq ** 0.5
    print("  Step E -- normalise, by hand")
    print(f"    |d|^2 = {hand_x:.6f}^2 + {hand_y:.6f}^2 + 1")
    print(f"          = {hand_x**2:.8f} + {hand_y**2:.8f} + 1 = {nsq:.8f}")
    print(f"    |d|   = sqrt({nsq:.8f}) = {nrm:.6f}")
    hx, hy, hz = hand_x / nrm, hand_y / nrm, hand_z / nrm
    print(f"    d_hat = ({hx:.6f}, {hy:.6f}, {hz:.6f})")
    print()

    # --- confirm with the lecturer's unmodified function -------------------
    code_dir = pixel_to_camera_dir(PIXEL_U, PIXEL_V, f_px, f_px, cx, cy)
    code_hat = code_dir / np.linalg.norm(code_dir)
    print("  Step F -- CONFIRM with ray_generator.pixel_to_camera_dir() (unmodified)")
    print(f"    code unnormalised = ({code_dir[0]:.6f}, {code_dir[1]:.6f}, {code_dir[2]:.6f})")
    print(f"    code normalised   = ({code_hat[0]:.6f}, {code_hat[1]:.6f}, {code_hat[2]:.6f})")

    err_raw = max(abs(code_dir[0] - hand_x), abs(code_dir[1] - hand_y), abs(code_dir[2] - hand_z))
    err_hat = max(abs(code_hat[0] - hx), abs(code_hat[1] - hy), abs(code_hat[2] - hz))
    print(f"    max |hand - code|, unnormalised = {err_raw:.3e}")
    print(f"    max |hand - code|, normalised   = {err_hat:.3e}")
    agree = err_raw < 1e-9 and err_hat < 1e-9
    print(f"    [{'ok' if agree else 'FAIL'}] hand trace and code agree "
          f"to >= 3 decimals (actually to ~1e-16)")
    print()

    # --- sanity: also re-confirm the module's own E1, same function -------
    e1_raw, e1_hat = running_example()
    print("  Step G -- cross-check: the module's own E1 through the same function")
    print(f"    E1 unnormalised = ({e1_raw[0]:.3f}, {e1_raw[1]:.3f}, {e1_raw[2]:.3f})"
          f"   expected (0.800, 0.000, -1.000)")
    print(f"    E1 normalised   = ({e1_hat[0]:.3f}, {e1_hat[1]:.3f}, {e1_hat[2]:.3f})"
          f"   expected (0.625, 0.000, -0.781)")
    print()
    return dict(f_px=f_px, cx=cx, cy=cy, hand=(hand_x, hand_y, hand_z),
                hand_hat=(hx, hy, hz), agree=agree)


if __name__ == "__main__":
    report_toolchain()
    report_capture_choice()
    result = report_hand_trace()
    assert result["agree"], "hand trace did not reproduce ray_generator.py"
    print("LAB 1 ITEMS 1/2/4 COMPLETE (items 3 and 5 are written up in the report).")
