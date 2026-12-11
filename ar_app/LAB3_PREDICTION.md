# Lab 3, item 2 — Written prediction, recorded BEFORE any test was run

Timestamp of writing: 2026-12-10, before `lab3_occlusion_test.py` was executed.
Basis: the geometry in `make_temple_glb.PARTS` and the hotspot
positions/normals in `assets/hotspots.json`, read on paper. No browser run yet.

## The geometry each hotspot is attached to (metres, model space)

| id | hotspot position | normal | the solid it sits on | where on that solid |
|---|---|---|---|---|
| `base`   | (0.12, 0.04, 0.12) | (0.71, 0, 0.71) | box, ±0.12 x/z, y 0.00–0.08 | exactly on the **+x/+z vertical corner edge**, mid-height |
| `body`   | (0.09, 0.12, 0.09) | (0.71, 0, 0.71) | box, ±0.09 x/z, y 0.08–0.16 | exactly on the **+x/+z corner edge** |
| `relief` | (0.05, 0.12, 0.094) | (0, 0, +1) | slab, x ±0.05, y 0.095–0.145, z 0.088–0.094 | on the **right edge of the front face**, only **3 mm** proud of the body wall behind it |
| `roof`   | (0.045, 0.27, 0.045) | (0.71, 0, 0.71) | box, ±0.045 x/z, y 0.24–0.30 | **+x/+z corner edge** |
| `stupa`  | (0.00, 0.42, 0.00) | (0, +1, 0) | pyramid, base y 0.30, height 0.12 | exactly at the **apex vertex** |

## Predictions

**P1 — `stupa` will be the easiest; near-100 % visible.**
It is the single highest point of the whole model and its normal points
straight up. Nothing in the model can ever be between it and the camera for
any orbit the page allows (`min/max-camera-orbit` clamp polar to 20°–100°).
Expected: visible at every tested azimuth and polar angle.

**P2 — `relief` will be the hardest to cull *cleanly*, and will misbehave at
grazing angles.**
Its normal is the only one that faces a single axis (+z), so it must be
visible across the front and hidden across the whole rear hemisphere. But the
slab it sits on stands only **3 mm** in front of the body wall. At azimuths
near ±90° the surface is edge-on, and a 3 mm offset is a very small margin for
an occlusion raycast. I predict the `relief` hotspot **flickers or stays
visible slightly past the angle at which it is physically hidden**, giving a
visible arc that is noticeably wider than a clean 180°.

**P3 — `base`, `body`, `roof` will each be visible over roughly half the
azimuths, centred on 45°.**
All three share the averaged corner normal (0.71, 0, 0.71), which bisects the
+x/+z quadrant. A normal-facing test therefore flips sign at azimuth 45°±90°,
i.e. visible roughly from −45° to +135°.

**P4 — the sharpest prediction: `body` will be the one `<model-viewer>` gets
*wrong*, at low camera angles.**
The base tier below the body is **wider** (±0.12 vs ±0.09). From a low camera
(polar near 100°, i.e. looking slightly upward from near floor level) the
base's corner physically stands between the camera and the body hotspot — yet
the body hotspot's own normal still faces the camera, so a normal-only test
would keep it visible. **If `<model-viewer>` only tests the normal, `body`
will be wrongly shown at polar ≈100°. If it genuinely raycasts the depth
buffer, `body` will be culled there and `relief` (P2) will be the only
anomaly.** This test therefore also tells me *which kind* of occlusion test
`<model-viewer>` performs — that is the real thing I want to learn.

**P5 — `base` will have the widest visible arc of the three corner hotspots**
(it is the widest, lowest, least-occludable solid), and `roof` the narrowest
(it is small and sits between the wider body below and the stupa above).

## How I will judge it

Orbit the camera over azimuth 0°–345° in 15° steps at three polar angles
(30°, 75°, 100°), read each hotspot's `data-visible` state from the live DOM,
and tabulate. Reconciliation is written after the numbers, not before.
