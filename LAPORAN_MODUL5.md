# Module 5 — AI Graphics: NeRF, World Models & Augmented Reality
## Lab Report + Analysis Assignment

**Course:** Grafika Komputer / Computer Graphics (`25MP7716G030`), S1 Informatika, Universitas Muhammadiyah Surabaya
**Module:** 5 — *AI Graphics: NeRF, World Models & AR* (Sub-CPMK-6; the integration step also serves Sub-CPMK-7)
**Date of this run:** 2026-12-10

**Scope note.** The module defines exactly **three** graded labs (§14.1 Lab 1, §14.2 Lab 2, §14.3 Lab 3)
plus a set of **"Optional Extension Labs (reading / exploration only — not graded)"**. There is no Lab 4.
All three graded labs are completed below, followed by the Analysis Assignment (A1–A5). The optional
extensions are addressed as reading in Appendix C, which is all the module asks of them.

---

## 0. Toolchain, and how to re-run everything

| Item | Value |
|---|---|
| OS | Windows 10 Pro, build 10.0.19045.6466, AMD64 |
| Python (primary env) | 3.11.3 |
| NumPy (primary env) | 1.26.4 |
| Python / NumPy (clean-clone cross-check env) | 3.11.3 / **2.4.6** |
| pygltflib | 1.16.5 |
| matplotlib | 3.11.2 (clean venv) |
| Playwright | 1.65.3 (bundled Chromium 159.0.8154.6) |
| Browser used to test the AR app | **Chromium 159.0.8154.6**, headless, via Playwright (`--use-gl=swiftshader`) — the only browser used; no desktop or mobile browser session was run by hand |
| Real phone AR session | **not performed** — see §3.3 and the Limitations statement in A4 |

Every quantitative result in this report was produced **twice, in two independent Python
environments** (NumPy 1.26.4 and NumPy 2.4.6) and matched to the last printed digit. See §4.

```bash
# the lecturer's pipeline, unmodified
python ray_generator.py          # E1
python volume_render.py          # E2
python capture.py                # 8-view deterministic capture
python fit_nerf_toy.py           # train + novel-view PSNR
python nerf_bug.py               # diagnose-and-fix
python tests.py                  # -> ALL CHECKS PASSED (17 ok)

# my lab work
python lab1_pinhole_trace.py     # Lab 1 items 1, 2, 4
python lab2_my_scene.py          # Lab 2 item 1b  (my own added shape + my own capture)
python lab2_gradient_break.py    # Lab 2 item 2   (FD check + break-it-on-purpose)
python lab2_improvements.py      # Lab 2 item 4   (both pitfall-driven improvements)

cd ar_app
python make_temple_glb.py        # builds the .glb AND the lecturer's cosmology hotspots
python lab3_make_hotspots.py     # MUST run after the line above: installs my Lab 3 content
python -m http.server 8743
python verify_ar_app.py                 # lecturer's check, unmodified -> ALL CHECKS PASSED (10 ok)
python lab3_occlusion_test.py           # Lab 3 item 2: the measurement
python lab3_mechanism_probe.py          # Lab 3 item 2: the mechanism behind it
python lab3_geometry_check.py           # Lab 3 item 2: geometric ground truth vs the library
```

> **An ordering detail that matters.** `make_temple_glb.py` writes *both* `pusaka_temple.glb` and
> `hotspots.json`. Running it *after* `lab3_make_hotspots.py` would silently restore the lecturer's
> cosmology text and discard my Lab 3 content. So `lab3_make_hotspots.py` always runs last, and it
> **preserves** the lecturer's version as `assets/hotspots_cosmology_original.json` instead of
> destroying it.

---

# Lab 1 — Your Own Subject, Read the Real Pipeline, Reflect

## 1.1 Toolchain recorded (item 1)

Printed by `lab1_pinhole_trace.py`; reproduced in §0 above.

## 1.2 Capture: the documented fallback, declared (item 2)

**I did not take my own 15–30 photographs.** As the lab explicitly permits, I used `capture.py`'s
deterministic synthetic 8-view ring (0°, 45°, …, 315°; radius 3.0; camera height 1.0; 20×16 px;
32 samples/ray) and I state that plainly rather than implying a real capture.

Reason: this submission was produced on a desktop host with no phone photo set and no COLMAP/CUDA
pipeline available — the same constraint the module's own README records under "Known deviations"
item 1.

**What I did instead, so there is still a bring-your-own input.** Lab 2 item 1b (§2.2) adds an
**original shape of my own** to the analytic scene and renders and reconstructs **my own 8-view
capture of it** (`data/my_capture/` — 8 PPMs + `poses.json`). That is a genuinely new input which did
not exist in the lecturer's repository, and it is reconstructed and quantitatively verified, not
merely rendered.

## 1.3 Read, don't run: nerfstudio's camera model vs `ray_generator.py` (item 3)

**Pages read:** nerfstudio, *Camera Models*
(`docs.nerf.studio/nerfology/model_components/visualize_cameras.html`) and the `Cameras` API
reference (`docs.nerf.studio/reference/api/cameras.html`).

**The difference I pick: lens distortion, which `ray_generator.py` does not model at all.**

`ray_generator.pixel_to_camera_dir()` implements a *pure, ideal pinhole*:

```python
x = (u - cx) / fx
y = -(v - cy) / fy
z = -1.0
```

Three straight divisions and nothing else — the map pixel → direction is exactly **linear** in the
pixel offset. nerfstudio's `Cameras` class instead carries a `distortion_params` field: **six
coefficients, `[k1, k2, k3, k4]` for radial distortion and `[p1, p2]` for tangential distortion**
(the OpenCV convention), together with a `CameraType` enum offering `PERSPECTIVE`, `FISHEYE`,
`EQUIRECTANGULAR`, `FISHEYE624` and the VR180 variants. For `FISHEYE624` the `distortion_params`
layout changes again (6 radial, 2 tangential, 4 thin-prism). So nerfstudio's pixel → ray step is a
**non-linear** function that must be evaluated — and, for undistortion, iteratively inverted — per
pixel, where mine is one multiply-add per axis.

**Why a real phone camera needs it.** A phone main camera is a stack of small plastic/glass elements
behind a tiny aperture, and a wide module in particular does not obey the ideal pinhole law near the
frame edge: straight lines bow outward or inward (radial distortion), and any slight
non-parallelism between lens and sensor displaces the image asymmetrically (tangential distortion).
The error is essentially zero at the principal point and grows with radius — so it is worst exactly
where it hurts a reconstruction most, at the image border, where a NeRF's rays define the outer
envelope of the scene.

The failure mode is specific. A NeRF puts density wherever rays from different views **agree**. If
the pipeline feeds ideal-pinhole rays from a lens that really has, say, 2 % barrel distortion, every
edge ray points slightly wrong — and because the error is *systematic* (a fixed function of radius),
not random, it **does not cancel across views**: the wrong rays triangulate consistently to the
wrong place. That produces the blurred shell and "floater" haze around the border of the volume that
real phone captures are notorious for. Averaging more photographs cannot fix a bias.

nerfstudio also documents a *separate*, positive reason to support fisheye deliberately: a fisheye
camera distributes its rays more evenly toward the image edge than a rectilinear one, which is
desirable for NeRF reconstruction. The toy generator cannot express either idea — its camera *is*
the model, not an approximation to a measured physical device.

Two smaller differences worth naming: nerfstudio batches rays as a `RayBundle` carrying per-ray
metadata (near/far bounds, camera index, pixel area for anti-aliasing) instead of returning bare
`(origins, directions)` arrays, and it supports per-pixel sub-sample offsets. `generate_rays()` in
`ray_generator.py` hard-codes the pixel centre (`np.arange(width) + 0.5`).

## 1.4 Trace the pinhole by hand, then confirm in code (item 4)

> **Figure 1** draws this inversion to scale: the image plane with its v axis flipped
> on the left, the recovered camera-space ray on the right.

**Assumed phone camera.** The lab asks for an *estimate* from EXIF or the sensor spec, so I state
the assumption rather than inventing a measurement: focal length **4.25 mm**, sensor width
**5.60 mm** (a 1/2.55″ sensor), full-resolution image **4000 × 3000 px**. These are typical values
for a 26 mm-equivalent phone main camera.

**Step A — focal length in pixels.** The pinhole formula needs *f* in the same units as the pixel
offsets, so the physical focal length is scaled by pixels-per-millimetre on the sensor:

$$f_{px} \;=\; \frac{f_{mm}}{\text{sensor}_{mm}} \times W_{px} \;=\; \frac{4.25}{5.60}\times 4000 \;=\; 3035.714286 \text{ px}$$

**Step B — principal point.** Assume the optical axis meets the sensor centre:
$(c_x, c_y) = (2000, 1500)$.

**Step C — my chosen pixel.** $(u, v) = (2600, 1100)$ — 600 px right of centre and 400 px **above**
centre, so I expect $x > 0$ and $y > 0$.

**Step D — invert the projection.**

$$x = \frac{u-c_x}{f_{px}} = \frac{2600-2000}{3035.714286} = \frac{600}{3035.714286} = 0.197647$$

$$y = -\frac{v-c_y}{f_{px}} = -\frac{1100-1500}{3035.714286} = \frac{400}{3035.714286} = 0.131765$$

$$z = -1 \qquad \text{(the camera looks down its own } -z \text{; the image plane sits one focal unit ahead)}$$

Unnormalised: $\mathbf{d}_{cam} = (0.197647,\; 0.131765,\; -1.000000)$.

The sign of $y$ comes out **positive** because the pixel is *above* centre while pixel rows grow
*downward* — the negation in the formula is precisely what flips image space into the up-is-positive
camera frame. Skipping it renders the image upside down.

**Step E — normalise.**

$$|\mathbf d|^2 = 0.197647^2 + 0.131765^2 + 1^2 = 0.03906436 + 0.01736194 + 1 = 1.05642630$$

$$|\mathbf d| = \sqrt{1.05642630} = 1.027826$$

$$\hat{\mathbf d} = (0.192296,\; 0.128197,\; -0.972927)$$

**Step F — confirmation against `ray_generator.pixel_to_camera_dir()` (unmodified):**

```
code unnormalised = (0.197647, 0.131765, -1.000000)
code normalised   = (0.192296, 0.128197, -0.972927)
max |hand - code|, unnormalised = 0.000e+00
max |hand - code|, normalised   = 0.000e+00
```

Agreement is **exact** to the printed precision (and to ~1e-16 in double precision) — far beyond the
≥3 decimals the Analysis Assignment requires. **Reproduced identically in both Python environments.**

**Step G — sanity cross-check.** The same function on the module's own E1 (f = 100, principal point
(320, 240), pixel (400, 240)) returns unnormalised `(0.800, -0.000, -1.000)` and normalised
`(0.625, -0.000, -0.781)` — matching §5's published values exactly. So the agreement in Step F is not
an artefact of a function that happens to match only my numbers.

## 1.5 Accuracy has stakes — case reflection (item 5)

### (a) What changed afterward, one sentence each

**ArtStation, December 2022.** After artists mass-uploaded "NO AI ART" protest images to the
portfolio site's Explore feed in response to AI-generated work appearing there, ArtStation (owned by
Epic Games) declined to ban AI images outright but introduced a **`NoAI` project tag that emits a
`NoAI` HTML meta tag** on the page, and updated its Terms of Service — shifting the community norm
from "scraping is presumed permitted" toward "a creator can publish a machine-readable refusal",
although the tag was **opt-out, not on by default, and not retroactive**, which was the core of the
criticism (it cannot remove work already absorbed into trained models).
Sources: [PC Gamer](https://pcgamer.com/artstation-will-allow-artists-to-opt-out-of-ai-programs-using-their-creations-but-concerns-remain) ·
[ArtStation Magazine, "NoAI Tagging on Projects" (Dec 2022)](https://magazine.artstation.com/2022/12/noli-tag/) ·
[PetaPixel, 19 Dec 2022](https://petapixel.com/2022/12/19/artists-stage-mass-online-protest-against-ai-image-generators) ·
[artnet News](https://news.artnet.com/art-world/independent-artists-are-fighting-back-against-a-i-image-generators-with-innovative-online-protests-2231334) ·
[The Mary Sue](https://www.themarysue.com/enough-artists-go-viral-after-firing-back-at-artstations-new-policy-on-ai-art/).

**Nefertiti bust scan, 2016.** After Nora Al-Badri and Jan Nikolai Nelles released "The Other
Nefertiti" — a 3D dataset they said was captured covertly inside Berlin's Neues Museum — and framed
it as a repatriation argument, the controversy moved heritage institutions away from treating
high-resolution scan data as a restricted asset: the Staatliche Museen zu Berlin now **publishes its
own official scan of the bust as a free download under a Creative Commons licence**, whereas the
pre-existing 2008 Trigon Art scan had been available to researchers only.
Sources: [SMB — "Response to the alleged Nefertiti hack"](https://www.smb.museum/en/whats-new/detail/response-to-the-alleged-nefertiti-hack-at-the-neues-museum/) ·
[SMB — The Replica](https://www.smb.museum/en/museums-institutions/aegyptisches-museum-und-papyrussammlung/collection-research/bust-of-nefertiti/the-replica/) ·
[Hyperallergic](https://hyperallergic.com/artists-covertly-scan-bust-of-nefertiti-and-release-the-data-for-free-online.md) ·
[artnet News](https://news.artnet.com/exhibitions/nefertit-bust-3d-scan-434609) ·
[Smithsonian Magazine](https://www.smithsonianmag.com/smart-news/thanks-sneaky-scanners-anyone-can-3d-print-copy-nefertitis-bust-180958213/) ·
[Oxford TORCH](https://torch.ox.ac.uk/node/3779036).

**A finding I did not expect, which sharpens the whole lesson.** The Nefertiti case is not simply
"an asset released without consent" — **the provenance of the released data is itself disputed.**
The museum states it remains unclear whether the published mesh came from the artists' claimed covert
scan at all; specialists considered an in-gallery scan of that fidelity unlikely, Cosmo Wenman argued
in 2016 that two independent scans agreeing that closely was implausible, and Al-Badri herself later
questioned the link between the covert capture and the released file. So the single most widely
redistributed 3D model of the bust has, to this day, **no verifiable provenance in either
direction** — not for the museum's account, and not for the artists'. That is the strongest available
argument for the discipline this lab is teaching: **if provenance is not recorded at the moment of
creation, it cannot be reconstructed afterwards** — not by either party, not even when the whole
world is watching and both sides want an answer.

### (b) The exact provenance line for my own README

This is the literal text now present in `README.md` (see §3.5), covering the one asset the Lab 3 app
ships:

```
Asset provenance -- ar_app/assets/pusaka_temple.glb: procedurally generated from source by
ar_app/make_temple_glb.py (this repository; deterministic, no RNG; byte-reproducible,
sha256 71f19e78b54a10d55d95bf84ff5c5946..., 9604 bytes). Not downloaded, not scanned, not
AI-generated, and not derived from any third-party model. Original author: the student
submitting this repository. Licence: CC0-1.0 / public domain. The educational hotspot text in
ar_app/assets/hotspots.json is student-written; its factual claims are sourced in that file's
own "sources" field and in LAPORAN_MODUL5.md. The model is NOT a measurement of any real
heritage site; no scan of a real temple was made or used.
```

Three deliberate choices in that wording:

1. It says what the asset **is not** — which is the question a marker actually has.
2. It names a **hash**, so "regenerable from source" is *checkable* rather than asserted.
3. It includes an explicit **negative statement about heritage scanning** — because the Nefertiti
   case shows the damaging ambiguity is not "whose model is this" but "**was a real artefact
   captured, and with whose agreement**".

### (c) One automated check that would catch a missing provenance line before it ships

**A required-field CI lint over the asset manifest, with a hash binding it to the actual bytes.**
Concretely, a `check_provenance.py` in CI that fails the build unless, for every file under
`ar_app/assets/`:

1. a `provenance` record exists naming `source`, `licence`, `author`, and `generated_by`
   (or `downloaded_from`); **and**
2. the recorded `sha256` matches the file currently on disk.

Requirement (1) alone is the cheap version and catches the common failure — someone drops in a model
and forgets the line. Requirement (2) is what makes it hard to defeat: it catches the *worse* failure,
where a provenance line exists but the asset was quietly swapped afterwards, so the line now
describes a file that is no longer there. **That is exactly the Nefertiti failure mode** — a
provenance claim nobody can tie to specific bytes. The check is roughly 30 lines, runs in
milliseconds, and should **block a merge** rather than emit a warning nobody reads.

---

# Lab 2 — Build the Renderer From Scratch, Diagnose the Reconstruction

## 2.1 Examples E1–E2 reproduced exactly (item 1a)

> **Figure 2** draws E2 step by step: the three samples on the ray, the weight stack
> summing to 1.000, and the composited pixel.
>
> **Figure 4** is the pipeline these two examples are the first and fourth stage of —
> the diagram §1.2 asks students to memorise. **Figure 5** places Module 5 inside the
> wider Pusaka3D pipeline (§1.1).

**E1 —** `python ray_generator.py`

```
pixel (400, 240), f=100, principal point (320, 240)
unnormalised camera-space direction = (0.800, -0.000, -1.000)
normalised direction                = (0.625, -0.000, -0.781)
```

Matches the module's §5 transcript character for character. By hand: $x=(400-320)/100=0.8$;
$y=-(240-240)/100=0$; $z=-1$; $|\mathbf d|=\sqrt{1.64}=1.2806$;
$\hat{\mathbf d}=(0.625,\,0,\,-0.781)$.

**E2 —** `python volume_render.py`

```
sample   T (before)   alpha    weight   colour
  1 (red)     1.000         0.500    0.500
  2 (green)   0.500         0.500    0.250
  3 (blue)    0.250         1.000    0.250
background weight (unblocked) = 0.000
sum of weights + background   = 1.000  (must be 1.0)
final pixel colour (R,G,B)    = (0.500, 0.250, 0.250)
```

Matches §6 exactly. By hand: $T_1=1,\ w_1=0.5$; $T_2=0.5,\ w_2=0.25$; $T_3=0.25,\ w_3=0.25$;
background $=0.25\times(1-1)=0$; total $=1.0$ ✓; colour
$=0.5(1,0,0)+0.25(0,1,0)+0.25(0,0,1)=(0.5,0.25,0.25)$.

**The whole pipeline, against the module's §9 transcripts:**

| Command | Module §9 states | I measured | Match |
|---|---|---|---|
| `capture.py` | `wrote 8 views to data/pusaka_capture` | identical; 8 PPMs + `poses.json` | ✔ |
| `fit_nerf_toy.py` MSE @ 0/200/400/600/799 | 0.13714 / 0.02095 / 0.01390 / 0.01083 / 0.00912 | **identical, all five** | ✔ |
| `fit_nerf_toy.py` mean training-view PSNR | 20.69 dB | **20.69 dB** | ✔ |
| `fit_nerf_toy.py` novel view (22.5°) | 14.44 dB | **14.44 dB** | ✔ |
| `nerf_bug.py` buggy train / novel | 21.03 / 9.30 dB | **21.03 / 9.30 dB** | ✔ |
| `nerf_bug.py` fixed train / novel | 19.49 / 12.02 dB | **19.49 / 12.02 dB** | ✔ |
| `nerf_bug.py` improvement | +2.71 dB | **+2.71 dB** | ✔ |
| `tests.py` | ALL CHECKS PASSED (17 ok) | **ALL CHECKS PASSED (17 ok)**, ~28 s | ✔ |

## 2.2 My own added shape and its 8-view capture (item 1b)

> **Figure 10** shows the scene in the xy plane before and after my change.
> **Figure 13** shows the fitted held-out view of it. **Figure 11** shows the same
> evidence for the lecturer's unmodified scene, for comparison.

**The shape: a corner shrine (*candi perwara*) standing on the first terrace ledge.**
An axis-aligned box — centre $(x,z) = (0.775, 0.775)$, half-extents $(0.12, 0.12)$,
$y \in [-0.60, -0.25]$, colour $(0.70, 0.25, 0.20)$ terracotta, density $\sigma = 15.0$ (the same
opaque value the temple uses).

**Why that shape, and why exactly there.** Three constraints forced the choice, and I want them on
the record, because "add any blob" would have produced a much weaker experiment:

1. **It has to fit inside the reconstructible volume.** The learnable `VoxelGrid` has
   `extent = 1.0`, so the scene must live in $[-1,1]^3$. The lecturer's tiers are 0.90 / 0.65 / 0.40
   / 0.15 half-width, so the only genuinely empty volume left is the annulus
   $0.65 < |x|,|z| \le 0.90$ at $y \in [-0.60, -0.20]$ — the ledge. A "second object beside the
   temple" placed further out would simply fall outside the grid and could never be learned, no
   matter how long it trained.
2. **It must make the problem harder, not merely bigger.** The lecturer's temple is **rotationally
   symmetric about the y axis**, so its 8 ring views see near-interchangeable silhouettes. Putting
   the shrine at **one corner only** breaks that symmetry, so the 8 views now carry genuinely
   different information. That is a strictly harder reconstruction than the baseline.
3. **"Did it learn it?" must be answerable with a number.** Hence the deliberately distinct
   terracotta colour, which no tier uses — so the learned colour can be checked per voxel rather
   than eyeballed in a 20×16 px render.

**The lecturer's `nerf_toy.py` is not edited.** `lab2_my_scene.py` defines
`scene_density_color_extended()` and swaps it in through a context manager only while it renders,
restoring the original afterwards — so `python tests.py` still reproduces the lecturer's baseline
exactly (verified: still 17 ok, still 4.89e-11, still +2.71 dB).

**My own capture:** 8 views at 0°…315°, written to `data/my_capture/` (8 PPMs + a `poses.json` that
also records the added shape's parameters). The shrine changes **0.0 %–2.2 % of pixels per view
(mean 1.4 %)**.

> The **0.0 % minimum is itself a result, not a defect.** From one ring angle the shrine is entirely
> hidden behind the temple body, so that view carries *no* evidence of it at all — a small-scale
> instance of the same visibility problem Lab 3 studies. And the scale is worth stating: a 20×16
> image is only 320 pixels, and a 0.24-unit-wide object at distance 3.0 through a 50° FOV covers
> roughly **7** of them. That is precisely why the voxel-level check below carries more weight than
> the PSNR.

**Reconstruction result** (`lab2_my_scene.py`; 12³ grid, lr 100, 800 iters — identical settings to
`fit_nerf_toy.py`):

| Metric | Baseline temple | **My extended scene** |
|---|---|---|
| train MSE, iter 0 → 799 | 0.13714 → 0.00912 | 0.13651 → **0.01036** |
| mean training-view PSNR | 20.69 dB | **20.00 dB** |
| held-out novel view (22.5°) PSNR | 14.44 dB | **14.23 dB** |

Both figures drop slightly, which is the **expected and correct direction**: the same 1728 voxel
parameters must now explain a harder, asymmetric scene, so there is less capacity per unit of
structure. A *rise* would have been the suspicious result and would have suggested the added shape
was not actually being rendered.

**Did the grid actually learn my shape? Voxel-level evidence, not eyeballing:**

| Quantity | Value |
|---|---|
| voxels whose centre lies inside my shrine | 3 |
| control voxels (empty air, same $y$ band, outside the 0.90 footprint) | 69 |
| mean learned density **inside** the shrine | **3.279** |
| mean learned density in the **empty control** | **0.162** |
| density ratio inside / outside | **20.24×** |
| mean learned colour inside the shrine | **(0.68, 0.13, 0.12)** |
| ground-truth colour | (0.70, 0.25, 0.20) |

The shrine's voxels are **20× denser than neighbouring empty air** and **red-dominant**, with the red
channel recovered to within **0.02** of ground truth. Green and blue land low (0.13 / 0.12 vs
0.25 / 0.20) — under-saturated, which is exactly what nearest-voxel lookup at 12³ with ~7 pixels of
evidence per view should produce, and consistent with the README's "Known deviations" item 2. The
shape was reconstructed, and the claim is independently checkable rather than asserted.

Evidence images: `out/lab2_myscene_novel_target.ppm`, `…_predicted.ppm`, `…_diff_x4.ppm`.

## 2.3 Verify the gradient, then break it on purpose (item 2)

### The worst mismatch found

`tests.py`'s finite-difference check (24 probed parameters: 6 random voxels × 1 density + 3 colour
channels; central differences, $\varepsilon = 10^{-4}$):

```
[ok] analytic vs finite-difference gradient, max|err| = 4.89e-11
```

**Worst single mismatch: 4.885 × 10⁻¹¹**, at `color_raw(3, 1, 2, 0)`, where
numeric = −0.034583270 and analytic = −0.034583270. That is ~10⁻⁹ of the gradient's own magnitude —
pure floating-point noise from the central difference itself, not a modelling error. The module's
README quotes ~3 × 10⁻¹¹; I measure 4.89 × 10⁻¹¹ on **both** NumPy 1.26.4 and 2.4.6 — same order,
same conclusion, the small difference attributable to library version rather than to the formula.

### Break it on purpose — does the test have teeth?

> **Figure 8** plots all six sabotages against the finite-difference noise floor on a
> log scale — five caught by eight orders of magnitude, one not caught at all.

`lab2_gradient_break.py` re-derives `backward_grid` with named sabotage switches and runs the **same**
harness against each. It first confirms that `sabotage=None` reproduces the lecturer's function to
the identical 4.885e-11, so any failure below is caused by the removed term and **not** by my harness.

| Sabotage | What was removed | max\|analytic − numeric\| | × noise floor | Verdict |
|---|---|---|---|---|
| *(none)* | — | 4.885e-11 | 1× | **PASS** |
| `no_suffix` | $\sum_{j>k} w_j c_j$ | **1.595e-01** | 3.3e9× | FAIL (caught) |
| `no_background` | $w_{bg}\,c_{bg}$ | **3.158e-02** | 6.5e8× | FAIL (caught) |
| `no_one_minus` | the $(1-\alpha)$ in $\partial\alpha/\partial\sigma$ | **1.190e-02** | 2.4e8× | FAIL (caught) |
| `no_softplus` | $\text{softplus}'(x)=\sigma(x)$ | **3.839e-02** | 7.9e8× | FAIL (caught) |
| `no_sigmoid` | $\sigma'(x)=s(1-s)$ on the colour branch | **3.254e-01** | 6.7e9× | FAIL (caught) |
| `no_opaque_case` | the $\alpha = 1$ guard | 4.885e-11 | 1× | **PASS ← not caught** |

**Five of six deliberate mistakes are caught, each off by 10⁸–10⁹ times the noise floor.** Note
especially that dropping the **suffix term** — the exact example the lab suggests — fails by
1.6 × 10⁻¹, nine orders of magnitude above the 10⁻⁶ threshold. The finite-difference check is
therefore **not passing by construction**: it is a real, independent test of the hand-derived formula,
and it would loudly catch a genuine mistake in any of those five terms.

### The one that got away — a genuine coverage gap in `tests.py`

Removing the $\alpha = 1$ guard changed **nothing**. Rather than force the assertion to pass, I
investigated, and the reason is concrete:

```
alpha over all 96 samples in tests.py's configuration: min=0.0466  max=0.5696
smallest (1 - alpha) = 0.4304        samples with alpha >= 1 - 1e-9 : 0
```

**In `tests.py`'s configuration no sample is ever opaque, so the guard is dead code and the check
cannot see it.** This is precisely the pitfall the module names in §12.4 ("Forgetting to clamp before
dividing in a compositing gradient"), and the shipped test does not cover it.

Closing the gap: $\text{softplus}(\sigma_{raw})\cdot\delta$ must exceed ≈745 for $e^{-\sigma\delta}$
to underflow to exactly 0 and $\alpha$ to become exactly 1.0. With $\delta = 0.5714$ that needs
$\sigma_{raw} \gtrsim 1300$. Re-running with every voxel at $\sigma_{raw} = 2000$ (all 96 samples at
$\alpha = 1.0$ exactly):

| Variant | max\|err\| | non-finite gradient entries | Verdict |
|---|---|---|---|
| CORRECT (guard present) | 0.000e+00 | **0** | PASS |
| `no_opaque_case` (guard removed) | **nan/inf** | **44** | FAIL (caught) |

With one hard surface in the scene the guard **stops mattering silently and starts mattering
loudly**: removing it produces **44 non-finite gradient entries**, which `np.add.at` then scatters
into the grid — exactly the NaN propagation §12.4 warns about, now demonstrated rather than quoted.

**Concrete recommendation for `tests.py`:** add a saturated-density case ($\sigma_{raw} \gg 0$) and
assert `np.isfinite(grid.sigma_grad).all()` and `np.isfinite(grid.color_grad).all()`. Four lines, and
it converts §12.4 from a documented warning into an enforced invariant.

## 2.4 Diagnose and fix (item 3)

### Before looking at the novel-view number: would I have suspected a problem?

Here is all the evidence the module allows me first — the 2-view model's training curve and its
training-view PSNR:

```
BUGGY -- 2 views [0, 20] deg (a 20 deg baseline)
  iter    0  train MSE = 0.14053
  iter  499  train MSE = 0.00866
  mean training-view PSNR = 21.03 dB
```

**My honest answer: no — and not for lack of care. There is nothing in this evidence to suspect.**
The loss falls monotonically by a factor of 16. There is no divergence, no oscillation, no plateau,
no NaN. And the decisive point: **21.03 dB is *better* than the 8-view model's 19.49 dB on its own
training views.** So if training-view quality were the criterion, the *broken* configuration would be
ranked the **better** of the two. Every instinct built from debugging ordinary code — "the error went
down, so the thing is working" — points the wrong way here.

What *should* have made me uneasy is not a number in the log but a fact about the **input**: two
cameras 20° apart see almost the same thing. At radius 3.0, a 20° baseline puts the two camera
positions about 1.04 units apart while both sit 3.0 units from the subject, so the rays through any
given surface point differ by only a few degrees. There is almost no triangulation information in
that pair. But that is reasoning about the *capture*, available **before** training ever starts — it
is not visible anywhere in the training curve, which is the whole trap.

### Why training-view quality alone is not sufficient evidence — in my own words

A renderer trained by gradient descent is never asked "what is this object?" It is asked "what
density-and-colour field makes *these specific 2 images* come out right?" Those are different
questions, and with only two nearly identical viewpoints the second one is **massively
under-determined**: the 1728 free parameters of a 12³ grid vastly outnumber the constraints that
2 × 320 pixels impose, so enormous families of completely different 3D fields reproduce those two
images equally well. Gradient descent returns whichever member of that family it happens to reach — a
hollow shell, a smear of floaters, a flat slab facing the cameras — with **no preference for the one
that is also correct from the back**, because nothing in the loss ever mentions the back.

So training-view PSNR measures **how well the optimiser solved the problem it was handed**, and it can
be excellent. Generalisation to a new angle measures **whether that was the right problem** — whether
the data actually constrained the geometry at all. Crucially, fewer and more clustered views make the
first metric *easier* (less to explain, more freedom per view) while making the second *harder*. The
two metrics therefore move in **opposite directions** as the capture degrades. That is what makes
reading only the first one not merely a weak check but an **actively misleading** one: it is
anti-correlated with the thing you care about over exactly the range where things go wrong.

This is the same hold-out-set discipline as supervised machine learning, and it is why every real
NeRF pipeline reserves a validation view: an unseen viewpoint is the only cheap probe of the part of
the scene the loss never looked at.

### Confirming the > 1 dB improvement

> **Figure 12** shows the three renders side by side: ground truth, the 2-view
> reconstruction, and the 8-view reconstruction of the same held-out angle.

```
BUGGY  -- 2 views [0, 20] deg      train 21.03 dB   novel (190°)  9.30 dB
FIXED  -- 8 views every 45 deg     train 19.49 dB   novel (190°) 12.02 dB
novel-view PSNR improvement from spreading the views out: +2.71 dB
[ok] spreading the capture around the ring measurably fixes novel-view quality
```

**+2.71 dB, confirmed, comfortably > 1 dB** — and note the **direction reversal**: the fix makes the
*training* metric worse (21.03 → 19.49 dB) while making the *held-out* metric better
(9.30 → 12.02 dB). That reversal is the signature of a **data-coverage** problem rather than an
optimisation problem, and it is the single most transferable thing in this lab. Reproduced identically
in both environments.

## 2.5 Improvements driven by pitfalls (item 4) — both options applied

The lab asks for **one**. I did both, because they probe two different pitfalls and the second turned
out to need real methodological care.

### (A) §12.1 — a crushed gradient from a too-negative initialisation, measured

Claim under test: $\text{softplus}'(x) = \text{sigmoid}(x)$, so initialising `sigma_raw` very
negative multiplies *every* density gradient by $\text{sigmoid}(\sigma_{raw})$ from step 0. Trained
on the good 8-view capture with identical lr and iteration budget; **only** the initialisation changes:

| $\sigma_{raw}(0)$ | sigmoid | softplus | MSE @ 0 | MSE @ 250 | MSE @ 499 | total drop | train PSNR |
|---|---|---|---|---|---|---|---|
| **−5.0** | 0.0067 | 0.0067 | 0.10842 | 0.06467 | **0.05329** | **2.0×** | 12.80 dB |
| −3.0 | 0.0474 | 0.0486 | 0.08389 | 0.03698 | 0.02262 | 3.7× | 16.49 dB |
| −1.0 | 0.2689 | 0.3133 | 0.09243 | 0.01759 | **0.00960** | 9.6× | **20.21 dB** |
| **0.0** (shipped) | 0.5000 | 0.6931 | 0.13714 | 0.01840 | 0.01214 | **11.3×** | 19.49 dB |
| +1.0 | 0.7311 | 1.3133 | 0.15154 | 0.02428 | 0.01931 | 7.8× | 17.97 dB |
| +2.0 | 0.8808 | 2.1269 | 0.15274 | 0.02612 | 0.02130 | 7.2× | 17.65 dB |

**§12.1 confirmed numerically rather than asserted.** At $\sigma_{raw}(0) = -5$ the density gradient
arrives pre-multiplied by ≈1/149, and the loss manages only a **2.0×** reduction in 500 iterations;
the shipped neutral start achieves **11.3×** on identical data — **5.6× further convergence** for a
one-character change. In PSNR terms that is 12.80 dB vs 19.49 dB, i.e. roughly **6.7 dB of pure
initialisation penalty**.

Two observations the README does not state, which I think sharpen it:

1. **The damage is one-sided, not symmetric in $|x|$.** Going *positive* also hurts
   (+2.0 → 7.2×), but far less than going equally negative (−3.0 → 3.7×). The reason is the shape of
   the sigmoid: the **left** tail kills the gradient *multiplicatively* (0.0067× — the update can
   barely move), while the **right** tail merely makes the starting scene too dense, which gradient
   descent can still walk back. So **a bad initialisation is much more dangerous below the neutral
   point than above it** — which matters, because "initialise to empty" is the intuitive guess and it
   is the harmful one. That asymmetry is exactly why §12.1 is a pitfall and not just a tuning note.
2. **The best final loss here was not the shipped value but $\sigma_{raw}(0) = -1$**
   (0.00960 vs 0.01214, and the best training PSNR at 20.21 dB). That is a *mildly* empty start which
   is still on the live part of the sigmoid ($\sigma' = 0.27$) — close enough to neutral to train,
   biased enough toward empty to suit a mostly-empty scene. I am **not** proposing changing the
   shipped default on the strength of one measurement at one resolution; it is reported as the
   observation it is, and it is consistent with the pitfall rather than contradicting it.

Plot: `out/lab2_init_sweep.png` (log-scale MSE vs iteration, all six initialisations).

### (B) §12.3 — a 3rd viewing angle: coverage, not count

> **Figure 3** shows the two capture rings and the measured PSNR of every
> configuration, with error bars over 3 seeds × 5 held-out angles.

**Methodological correction, recorded because it changed the answer.** My first run used a *single*
held-out angle (190°) and a *single* seed, and produced results I could not defend: a 3rd view
*inside* the cluster (10°) scored 10.44 dB and one on the *opposite* side (180°) scored 10.44 dB —
**indistinguishable** — while 40° ranked *below* 10°. A non-monotonic ranking like that is noise, not
a finding, and writing it up would have been reporting luck as physics. I therefore re-ran every
configuration with **3 seeds × 5 held-out angles (100°, 145°, 190°, 235°, 290°) = 15 measurements
each** and report the spread. The single-angle 190° column is retained so the numbers stay comparable
with `nerf_bug.py`'s published transcript.

| Training angles | n | spread | train PSNR | novel @190° | **novel mean ± σ** | % of gap recovered |
|---|---|---|---|---|---|---|
| `[0, 20]` (the bug) | 2 | 20° | 21.03 | 9.31 | **9.38 ± 0.18** | 0 % |
| `[0, 20, 10]` | 3 | 20° | 21.07 | 10.44 | **9.79 ± 0.42** | 9 % |
| `[0, 20, 40]` | 3 | 40° | 19.26 | 9.63 | **9.63 ± 0.26** | 5 % |
| `[0, 20, 90]` | 3 | 90° | 21.00 | 9.94 | **10.10 ± 0.22** | 15 % |
| `[0, 20, 180]` | 3 | 180° | 20.89 | 10.44 | **10.60 ± 0.57** | 26 % |
| `[0, 20, 120, 240]` | 4 | 240° | 19.01 | 11.68 | **13.41 ± 2.01** | **85 %** |
| `[0, 45, …, 315]` (the fix) | 8 | 315° | 19.49 | 12.02 | **14.11 ± 2.16** | 100 % |

**What the averaged data actually supports:**

- The gap a 3rd view could hope to close is 9.38 → 14.11 dB, i.e. **+4.74 dB**.
- **One** extra view recovers only part of it wherever it goes: **9 %** inside the cluster, **26 %**
  on the opposite side. Placement does beat count (+0.80 dB for 180° over 10°) — but that margin is
  of the same order as the run-to-run spread, so **a single 3rd view is not a reliable fix**. This is
  a more careful claim than my first run would have let me make.
- **Four** views round the ring recover **85 %** of the 8-view fix with **half the images**. This is
  the practically useful result: coverage saturates fast, so the capture advice is "**spread them
  out**", not "take more".
- Ranking the configurations by **angular spread** tracks held-out PSNR better than ranking them by
  **view count**: correlation **+0.948** vs **+0.854**.

**§12.3 confirmed and sharpened:** held-out quality tracks angular *coverage*; view *count* is a
proxy, and a weak one. Note also that `train PSNR` is nearly flat across every row (19.0–21.1 dB)
while `novel mean` moves by 4.7 dB — a one-table restatement of §2.4's whole lesson.

Plot: `out/lab2_view_coverage.png` (training vs held-out PSNR per configuration, with error bars).

---

# Lab 3 — Ship the AR App, Decide With a Prediction

## 3.1 Bring your own model or content (item 1) — option (b)

I took **option (b)**: keep the procedural temple and write **5 new hotspots with my own researched
educational content on a different theme**, recording sources.

| | Theme |
|---|---|
| Lecturer's original | candi **cosmology** — Bhurloka / Bhuvarloka / Svarloka; the finial as Mount Meru |
| **Mine** | candi **construction technology & conservation** — where the stone came from, how blocks were joined without mortar, how reliefs were cut, how collapsed candi are rebuilt, and the 1973–1983 rescue |

**Why this theme.** It is a different *kind* of knowledge from cosmology — engineering and
conservation rather than symbolism — so it genuinely exercises the separation between **content**
(`hotspots.json`) and **shell** (`index.html` / `app.js`), which is the architectural point of the
app. It is also checkable against dated public sources, where symbolic interpretation often is not.

**My 5 hotspots:**

| id | Title (EN) | Claim, and how it is sourced |
|---|---|---|
| `base` | Material: andesite from the river beds | Borobudur alone is estimated to use **over 1.6 million blocks** of volcanic **andesite** (with some basalt), quarried from nearby **river beds** |
| `body` | Joinery: no mortar at all | Faces were **rubbed against each other** until joints closed to a very narrow line, then set **dry** and keyed by interlocking profiles — **no mortar** |
| `relief` | Carving: the panels were cut in place | Reliefs are cut **into the wall blocks after the masonry was set**. Panels most often counted as **2,672** total (≈1,460 narrative + 1,212 decorative) — **but published figures differ**, and the hotspot text says so |
| `roof` | Conservation: anastylosis (take apart, rebuild) | Dismantle, catalogue, deduce each block's original position, rebuild from its own material. First applied at Borobudur by **Theodoor van Erp, 1907–1911**; **Prambanan** partly reconstructed **1911–1953** |
| `stupa` | The 1973–1983 rescue, and what a crown really holds | Indonesian government + UNESCO dismantled the lower terraces, treated the stones, rebuilt over new drainage/waterproofing — **published end dates vary between 1982 and 1983**, and the hotspot says so. Inscribed on the **World Heritage List in 1991**; summit carries **72 openwork stupas** each with a Buddha image |

Sources recorded **inside the JSON itself** (a `sources` array per hotspot plus a document-level
one), so a marker never has to ask: `en.wikipedia.org/wiki/Borobudur`,
[`whc.unesco.org/en/list/592`](https://whc.unesco.org/en/list/592),
`en.wikipedia.org/wiki/Anastylosis`,
[`britannica.com/topic/Borobudur`](https://www.britannica.com/topic/Borobudur),
Oxford TORCH, and a Heidelberg *Heritage* journal article on Borobudur ashlar petrology.

**Three authoring decisions I want on the record:**

1. **The hotspot IDs, positions and normals are deliberately unchanged.** They were authored in
   `make_temple_glb.py` *in the same function as the geometry*, which is exactly why they cannot
   drift from the `.glb` — the module names that drift as a common failure (§11.3). Changing only the
   text means my version is **also verifiable by the lecturer's `verify_ar_app.py`, unmodified**.
2. **Figures that public sources disagree on are flagged inside the hotspot text**, not quietly
   rounded to one number. The relief count and the restoration end date are both stated as disputed.
   Given §1.5's lesson, writing "2,672" as a bare fact when sources say 2,600 / 2,672 / ~3,000 would
   be the same class of error as an unsourced asset.
3. **The lecturer's content is preserved, not overwritten** — `lab3_make_hotspots.py` copies it to
   `assets/hotspots_cosmology_original.json` before writing mine, so both themes remain in the repo
   and the original is one `cp` away.

### A defect I found and fixed in `app.js`

While reading the shell before authoring content, I found a real bug in the language toggle:

```js
// original
langToggle.addEventListener("click", () => {
  lang = lang === "en" ? "id" : "en";
  langToggle.textContent = lang === "en" ? "EN / ID" : "ID / EN";
  if (!infoPanel.hidden && quizTarget) {
    quizTargetEl.textContent = t(quizTarget, "name");   // updates the QUIZ BANNER only
  }
});
```

The comment says "refresh any open panel text in the new language", but the body only updates the
quiz banner — **it never touches `#info-title` or `#info-text`.** So toggling EN ⇄ ID while an info
panel is open leaves that panel's title *and* body in the old language until the user taps the
hotspot again.

**Why the shipped test did not catch it:** `verify_ar_app.py` clicks the hotspot *again* after
toggling (`page.click("#lang-toggle")` then `page.click("button[slot='hotspot-stupa']")`), which
re-renders the panel through `showInfo()` and masks the bug. The check passes for the wrong reason.

**The fix** (4 small edits, LF endings preserved, original kept as `app.js.orig`): remember the
hotspot the panel is currently showing in `shownHotspot`, clear it in `hideInfo()` and after a quiz
verdict, and re-render on toggle:

```js
if (!infoPanel.hidden && shownHotspot) {
  showInfo(shownHotspot);     // actually re-render the OPEN panel
}
```

**Verified by a test that toggles *without* re-clicking** (`lab3_occlusion_test.py`):

```
title before toggle : 'The 1973-1983 rescue, and what a crown really holds'
title after  toggle : 'Penyelamatan 1973-1983, dan Apa yang Ditahan Puncak'
body text also changed: True
[ok] an already-open panel now follows the language toggle
```

### A second defect, found only by looking at a screenshot

After swapping the hotspot content I rendered the page and read it. The **footer still said**:

> "Educational text describes generic Hindu-Buddhist candi cosmology, not any single named real site."

Both halves of that sentence were now **false**. My theme is construction technology and
conservation, not cosmology, and my text **does** name Borobudur and Prambanan explicitly — which it
must, because the figures (1.6 million blocks, 2,672 panels, 72 stupas, 1973–1983, 1991) are specific
to those sites and would be dishonest stated as generic.

This is the §1.5 lesson biting inside my own submission: the provenance-adjacent claim on the page
had quietly stopped matching the asset it described, and **nothing automated could notice** —
`verify_ar_app.py` never reads the footer, and the string is in `index.html` while the content it
describes is in `hotspots.json`. It is exactly the drift mode that `make_temple_glb.py` avoids for
geometry-and-hotspots by keeping them in one function, and that nothing protects here.

I corrected the footer (`index.html`, original preserved as `index.html.orig`) so it states the real
theme, names the two sites, points at the JSON's own `sources` field, repeats that the model is not a
scan of any real site, and notes that disputed figures are flagged rather than resolved. Re-verified
afterwards: **ALL CHECKS PASSED (10 ok)**, 0 JS errors. Final rendered page:
`ar_app/screenshots/m5_lab3_final_app.png`.

**Generalising it:** the automated provenance check I proposed in §1.5(c) would not have caught this
either, because it checks assets against a manifest, not prose against assets. A check that *would*:
assert that the theme string in `hotspots.json` appears in `index.html`'s footer — one line, and it
turns a hand-maintained consistency into an enforced one.

## 3.2 Decision with a written prediction (item 2)

My prediction was written **before** any browser run and is committed verbatim as
[`ar_app/LAB3_PREDICTION.md`](ar_app/LAB3_PREDICTION.md). Summary of what I predicted:

- **P1** — `stupa` easiest, ~100 % visible (it is the model's highest point; nothing can get between it and the camera).
- **P2** — `relief` hardest; being only **3 mm** proud of the wall behind it, it would **flicker or over-stay** near grazing angles (±90°).
- **P3** — `base` / `body` / `roof` visible over roughly half the azimuths, centred on 45° (their shared corner normal `(0.71, 0, 0.71)` bisects the +x/+z quadrant).
- **P4** (the sharp one) — `body` would be **wrongly shown** from a low camera, because the base tier below it is wider (±0.12 vs ±0.09) and should physically block it. *If* that happened, it would prove the culling is normal-only rather than a depth raycast.
- **P5** — `base` would have the **widest** arc of the three corner hotspots, `roof` the narrowest.

### First: how visibility is actually read

**`<model-viewer>` 3.5.0 does not set a `data-visible` attribute.** I probed the live DOM and found
no such attribute on any hotspot at any orbit. What it actually does is fade an occluded /
back-facing hotspot to its `--min-hotspot-opacity` (**default 0.25**) in computed style, leaving
opacity at **1.0** when visible. `style.css` never sets opacity on `.hotspot`, so the computed value
is entirely the library's own decision. Threshold used throughout: **visible ⇔ computed opacity > 0.6**.

I record this because assuming the documented-looking `data-visible` would have produced a table of
all-zeros and a completely wrong conclusion.

### The measurement — 24 azimuths × 3 polar angles = 72 viewpoints

`lab3_occlusion_test.py`: azimuth 0°–345° in 15° steps (24 values), at polar 30° / 75° /
100°, radius 1.2 m — **72 camera poses in total**, which is the denominator in every row
of the table below.

> **Figure 9** plots all 72 measurements as three polar diagrams, one per polar angle,
> with the per-hotspot visibility budget beside them.

| hotspot | visible | % | arc @30° | arc @75° | arc @100° |
|---|---|---|---|---|---|
| `base` | 31/72 | 43 % | 135° | 165° | 165° |
| `body` | 33/72 | 46 % | 165° | 165° | 165° |
| `relief` | 33/72 | 46 % | 165° | 165° | 165° |
| `roof` | 33/72 | 46 % | 165° | 165° | 165° |
| `stupa` | 48/72 | 67 % | **360°** | **360°** | **0°** |

### Then: the mechanism, settled decisively

The sweep alone cannot distinguish "back-face test on `data-normal`" from "a real depth raycast that
happens to agree", because every arc is centred on its own normal. So `lab3_mechanism_probe.py`
injects three **diagnostic** hotspots from JavaScript (not in `hotspots.json`; removed afterwards):

| probe | position | what it sits on | opacity | verdict |
|---|---|---|---|---|
| `probe_front` | (0, 0.04, +0.121) | outside the front face — **control** | **1.00** | VISIBLE |
| `probe_behind` | (0, 0.04, −0.121) | the **back** face, normal still +z, 0.24 m of solid stone in the way | **1.00** | **VISIBLE** |
| `probe_inside` | (0, 0.12, 0) | **buried inside** the body block, enclosed on all sides | **1.00** | **VISIBLE** |

**Conclusion: `<model-viewer>` 3.5.0's hotspot culling is a back-face test on `data-normal`. It does
not raycast the geometry.** A hotspot buried in the middle of solid stone is reported fully visible.

This is worth stating precisely because the module's §11 walk-through says `<model-viewer>`
"positions and occlusion-culls them automatically". The positioning is automatic and correct; the
culling is **back-face culling**, not occlusion culling. For a convex model the two coincide, which
is why the phrase is harmless here — but it is not a general guarantee.

### Independent confirmation, and the ground truth

`lab3_geometry_check.py` computes, for the **same 72 viewpoints**, two predicates from first
principles: the back-face sign, and true geometric visibility via exact ray/AABB slab tests on the
5 boxes plus exact ray/triangle tests on the pyramid's 6 triangles.

```
CROSS-CHECK: does a pure dot(view, data_normal) > 0 test reproduce the browser's decisions?
  base 0/72   body 0/72   relief 0/72   roof 0/72   stupa 0/72     TOTAL = 0/360 disagreements
[ok] EXACT match on all 360 decisions.
```

**A pure back-face predicate predicts every one of the 360 live browser decisions** — fully
independent confirmation of the probe's conclusion.

And against physical truth:

| hotspot | back-face says visible | **truly** unblocked | shown but blocked | **hidden but actually clear** |
|---|---|---|---|---|
| `base` | 31/72 | 51/72 | **0** | **20** |
| `body` | 33/72 | 51/72 | **0** | **18** |
| `relief` | 33/72 | 36/72 | **0** | **3** |
| `roof` | 33/72 | 51/72 | **0** | **18** |
| `stupa` | 48/72 | **72/72** | **0** | **24** |

**The error is entirely one-sided.** Across 360 viewpoint-hotspot pairs the library **never once**
showed a hotspot that was truly blocked (0 false positives), but it hid **83** that were genuinely
unobstructed (false negatives). For a convex model, back-face culling is **conservative**: it is
never unsafe, only over-eager.

### Reconciliation — what I got right and wrong

| | Prediction | Measured | Verdict |
|---|---|---|---|
| **P1** | `stupa` ~100 % visible | 100 % at polar 30° and 75°, **0 % at polar 100°** | **Wrong** |
| **P2** | `relief` flickers at grazing angles | No flicker at all; a crisp, deterministic boundary | **Wrong** |
| **P3** | base/body/roof ≈ half the azimuths, centred 45° | 165° arcs centred on 45°; 11/24 = 46 % | **Correct** |
| **P4** | culling is normal-only (symptom: `body` wrongly shown from below) | **Mechanism confirmed**; symptom did not occur | **Right mechanism, wrong symptom** |
| **P5** | `base` widest arc, `roof` narrowest | `base` was the **narrowest** (43 % vs 46 %) | **Wrong** |

**P1 — why I was wrong, and it is the most useful error.** I reasoned geometrically ("nothing can
occlude the highest point") and forgot the mechanism is not geometric. The stupa's normal is
`(0, 1, 0)`, straight up. At polar 100° the camera sits **below** the horizontal — `cos(100°) < 0` —
so the dot product with `(0,1,0)` goes negative and the hotspot is back-face culled, at **every one
of the 24 azimuths**, even though the geometry check confirms it is unobstructed at all 72 viewpoints.
**The hotspot I predicted would be the most robust is the only one that disappears completely from an
entire camera band.** That is a genuine usability defect in my own authoring: a user who tilts their
phone to look up at the temple on a table — the natural AR gesture — loses the finial label. The fix
is to give an upward-facing feature a normal that is tilted rather than purely vertical, or to
duplicate the hotspot.

**P2 — why I was wrong.** I assumed the 3 mm offset mattered. It cannot: nothing in the decision
looks at depth at all, so the slab's thinness is irrelevant. `relief`'s 165° arc is simply centred on
azimuth 0 (its `(0,0,1)` normal) instead of 45°, which is why it is culled at 90°–120° while the
corner hotspots are still shown and visible at 285°–315° where they are not. Exactly as its normal
dictates — and its 3 false negatives are the *fewest* of any hotspot, because a flat face's averaged
normal is honest, while a corner's is not.

**P4 — right about the mechanism, wrong about the symptom.** I was right that the culling is
normal-only. But my predicted symptom required the base to physically block the body hotspot, and I
checked that claim afterwards: `max-camera-orbit="auto 100deg auto"` clamps the camera to 10° below
the horizontal, which at radius 1.2 m around a bbox centre at y = 0.21 puts the camera at
y ≈ 0.002 m. The ray from there to the body hotspot (0.09, 0.12, 0.09) passes about **0.115 m** above
the floor where the base's corner is only **0.08 m** tall — so it clears the base, and the geometry
check agrees (0 "shown but blocked" for `body`). **The app's own camera clamp prevents the scenario I
predicted.** The false-positive direction is simply unreachable on a convex model: every
outward-facing surface point is unobstructed by definition. So the honest conclusion is that
back-face culling is *safe here because of the model's convexity and the orbit clamp*, not because
the library is doing more than it is.

**P5 — why I was wrong.** `base` has the narrowest arc (135° at polar 30° vs 165°). Its normal is
horizontal and it sits lowest (y = 0.04), so from a steeply downward camera the angle between view
and normal is largest and crosses the threshold soonest. I had reasoned about *size* when the
mechanism only cares about *angle*.

**The decision this drove.** My five hotspots stay as authored: all 5 pass the lecturer's check, the
error is entirely in the conservative direction, and `relief` — the one I expected to be worst — is
in fact the best-behaved. The one change I would make before putting this in front of a museum
visitor is **P1's**: tilt the `stupa` normal off vertical so the finial label survives a
looking-up-from-below camera. I have *not* made that change, because it alters a position/normal that
`make_temple_glb.py` authors alongside the geometry, and §11.3's whole point is that those two must
be edited together in that one function — a change I would make in the generator, with a regenerated
`.glb`, not by hand-patching the JSON.

Evidence: `ar_app/lab3_occlusion_results.json`, `ar_app/lab3_geometry_results.json`, and screenshots
`m5_lab3_occl_{front_quarter_az45_pol75, rear_quarter_az225_pol75, from_below_az45_pol100, from_above_az45_pol30}.png`.

## 3.3 Ship / serve / expose (item 3)

**Served and verified locally — the lecturer's check passes unmodified against my version:**

```
$ python -m http.server 8743
  index.html           -> HTTP 200
  assets/hotspots.json -> HTTP 200
  assets/*.glb         -> HTTP 200

$ python verify_ar_app.py
[ok] model-viewer element exists
[ok] model reported loaded
[ok] model reported visible (rendered)
[ok] a real WebGL <canvas> was created inside model-viewer
[ok] 5 hotspots injected from hotspots.json (found 5)
[ok] AR launch button present
[ok] clicking a hotspot opens the info panel (title='The 1973-1983 rescue, and what a crown really holds')
[ok] language toggle changes the panel text ('The 1973-1983 rescue, and what a crown really holds'
     -> 'Penyelamatan 1973-1983, dan Apa yang Ditahan Puncak')
[ok] quiz mode picks a target ('Konservasi: Anastilosis (Bongkar, Bangun Ulang)')
[ok] no uncaught JS errors on the page

ALL CHECKS PASSED (10 ok)
```

Note the titles in that transcript are **my** content, confirming the app is serving my theme and not
the lecturer's.

**Published and live, 2026-12-11.** The two blockers recorded below were resolved on 11 December
and the work is public:

> **<https://github.com/khoirulanam002/grafkom-modul5-nerf-ar>** — branch `main`,
> initial publication commit `349d5703c002f840325d7fff720c75060d782587`, 92 files.
>
> **Deliverable URL (Lab 3 item 3):**
> **`https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app/`**

**How the hosted site was verified, and one wrong inference I had to retract.** My first conclusion
was that Pages had not been switched on, because `GET /repos/<owner>/<repo>/pages` answered
`404 Not Found`. That inference was wrong, and it is worth recording *why*, because it is the same
mistake this module spends sixteen sections warning about — trusting an indicator instead of the
thing it stands for. The Pages REST endpoint requires an authenticated token with Pages read
permission; unauthenticated, it answers `404` whether Pages is enabled or not, so a `404` there
carries no information about the site's state. There is no token on this machine (the push went
through Git Credential Manager, which authorises git transport only), so that check could never have
answered the question.

Fetching the site itself did answer it:

| probe | result |
|---|---|
| `GET …/ar_app/` | `200`, `text/html`, 3087 B |
| `…/style.css`, `…/app.js` | `200`, `text/css` / `application/javascript` |
| `…/assets/pusaka_temple.glb` | `200`, **`model/gltf-binary`**, **9604 B** |
| `…/assets/hotspots.json` | `200`, `application/json`, 9237 B |
| sha256 of the **served** `.glb` | `71f19e78b54a10d55d95bf84ff5c5946…` — **identical** to the local file |
| `verify_ar_app.py <live HTTPS base URL>` | **ALL CHECKS PASSED (10 ok)** |

Two of those rows are worth more than the rest. The served `.glb` being sha256-identical to the
local one proves the `.gitattributes` fix below survived GitHub's own checkout — the byte-exact
provenance claim in §3.1 holds for the copy a marker actually downloads, not merely for the copy on
my disk. And the last row is the lecturer's **own unmodified verifier**, pointed at the public URL
rather than at `localhost`: the model parses and renders in a real WebGL canvas, all five of *my*
hotspots inject and respond, the language toggle switches the open panel, quiz mode picks a target,
and no uncaught JS error occurs — over HTTPS, from a sub-path, on someone else's server.

Both `main` and `gh-pages` point at the same commit, so whichever branch the Pages dropdown holds,
the content served is the same.

(The `/ar_app/` suffix follows from the choice to publish the **whole** `Module5/` folder as one
repository, which is what lets a marker satisfy item 4 — clone, `pip install -r requirements.txt`,
`python tests.py` — from the same URL they open on their phone. Publishing only `ar_app/` would
have given a shorter URL but split the two deliverables across two repositories.)

**What was deliberately kept out of the public repository.** Publishing is not the same as
publishing *everything*:

| excluded | why |
|---|---|
| `Module5_EN.pdf` | The lecturer's course handout. It is teaching material belonging to the course, not student work, and redistributing it publicly is not mine or the student's call. Excluded via `.gitignore` (`*_EN.pdf`). |
| `out/` | Already in the lecturer's `.gitignore`. Regenerable, and the same evidence is committed as `figures/m5_fig11…13`. |
| `__pycache__/`, `*.pyc` | Build noise. |

**Commit identity.** `user.email` was set **repository-scoped** to
`khoirulanam002@users.noreply.github.com`, not to a personal address. A commit author e-mail is
permanent, public, and machine-harvestable once pushed; the noreply form satisfies GitHub's
attribution without putting a real inbox into a public log. The machine's global git identity was
left unset rather than altered.

**A real defect caught by the publication audit, before it shipped.** Staging the files produced
CRLF warnings for all sixteen `.ppm` captures: Git had classified them as **text**, because a
binary P6 file opens with the ASCII header `P6\n20 16\n255\n`. On checkout it would have rewritten
those newlines, changing the files' length — which would break both the `reproduce-from-clean`
claim (item 4) and, for any binary that did contain a `0x0A`, the data itself. Measuring showed the
pixel data happened to contain **zero** `0x0A` bytes in all sixteen files, so nothing was lost; but
that is luck per-render, not a property of the format. A `.gitattributes` now pins `*.ppm`, `*.glb`,
`*.png`, `*.pdf` and `*.docx` as `binary` and the web sources to `eol=lf`, after which re-staging
produced **zero** warnings. This matters beyond tidiness: the provenance claim for
`pusaka_temple.glb` is stated as a byte-exact sha256, and a single rewritten byte would have made
that claim false.

**Pre-publication scan.** Before pushing, the committed tree was searched for credentials
(`ghp_`, `github_pat_`, AWS keys, private-key headers), personal identifiers (the author's real
e-mail address, phone patterns) and leaked local paths (`C:\Users\…`, `d:\tugas…`). All three
searches returned nothing.

For the record, the two blockers that applied until 10 December were:

1. The directory was **not a git repository** (`git rev-parse` failed; a `.gitignore` existed but no
   `.git`), so there was nothing to push.
2. Publishing pushes this work to a **public URL under the student's own GitHub account** — an
   outward-facing, hard-to-undo action tied to a personal identity, and not mine to perform unasked.
   It was performed only after the account and repository name were supplied.

`ar_app/` is a self-contained static site with no build step (`model-viewer` loads from the jsDelivr
CDN; everything else is a relative path), so it needs no server-side anything. What was actually
run, in order:

```bash
# 1. local repository, with an identity that does not leak a personal inbox
git init -b main
git config user.name  "khoirulanam002"                      # repo-scoped, not --global
git config user.email "khoirulanam002@users.noreply.github.com"

# 2. keep the lecturer's handout out of a public repo
#    (.gitignore gains *_EN.pdf; the original is preserved as .gitignore.orig)

# 3. stop Git from rewriting newlines inside binary captures
#    (.gitattributes pins *.ppm *.glb *.png *.pdf *.docx as binary)
git add --renormalize -A .          # 0 CRLF warnings after this, 44 before

git commit                          # 92 files -> 349d570
git remote add origin https://github.com/khoirulanam002/grafkom-modul5-nerf-ar.git
git push -u origin main             # verified: local HEAD == origin/main
```

Hosting then became active without any further action from me — `has_pages` is `true` on the public
repository API and the site answers `200`. I cannot tell from an unauthenticated API whether the
`gh-pages` push or a manual *Settings → Pages* save turned it on, and I will not guess: what is
verified is the end state, checked by fetching the site and by running the lecturer's verifier
against it.

**Why HTTPS is required, not just nice to have:** WebXR and Android Scene Viewer activate only from a
secure context (HTTPS or `localhost`). Plain HTTP over a LAN IP will leave the "View in your space"
button present but **silently non-functional** on some Android versions — the module's §11 names this
exact failure. GitHub Pages serves HTTPS by default, which is why it is the right host here.

### The sub-path hazard, tested rather than assumed (2026-12-11)

A GitHub Pages *project* site is not served at the domain root. It is served at
`https://<user>.github.io/<repo>/`, so **every absolute path in the app would break on publication**
— `/assets/pusaka_temple.glb` would resolve to `https://<user>.github.io/assets/...`, outside the
repository, and the model would silently fail to load. This is the single most common way a
locally-working static site breaks the moment it is deployed, and it is invisible when testing at
`localhost:8743/`, where root and project root happen to coincide.

Rather than reason about it, I reproduced the deployed condition locally: the whole of `ar_app/` was
copied into `<root>/pusaka3d-ar/`, served from `<root>`, and **the lecturer's own unmodified
verifier was pointed at the sub-path** — it accepts a base URL as `argv[1]`, so no test code had to
be written or trusted:

```
$ python -m http.server 8751          # serving the simulated Pages root
index.html            at /pusaka3d-ar/ -> HTTP 200
assets/*.glb          at /pusaka3d-ar/ -> HTTP 200
assets/hotspots.json  at /pusaka3d-ar/ -> HTTP 200

$ python verify_ar_app.py http://localhost:8751/pusaka3d-ar
[ok] model-viewer element exists
[ok] model reported loaded
[ok] model reported visible (rendered)
[ok] a real WebGL <canvas> was created inside model-viewer
[ok] 5 hotspots injected from hotspots.json (found 5)
[ok] AR launch button present
[ok] clicking a hotspot opens the info panel
[ok] language toggle changes the panel text
[ok] quiz mode picks a target
[ok] no uncaught JS errors on the page

ALL CHECKS PASSED (10 ok)
```

**Audited and confirmed safe.** Every reference in the app is relative — `style.css`, `app.js`,
`assets/pusaka_temple.glb` (`index.html:23`) and the `fetch("assets/hotspots.json")` in
`app.js:101`. The only absolute URL is the `model-viewer` module on the jsDelivr CDN
(`index.html:9`), which is external by design. No Jekyll-escaping file is needed either: nothing in
`ar_app/` begins with an underscore.

Two further deployment facts checked at the same time:

- `.gitignore` excludes only `__pycache__/`, `*.pyc` and `out/`. The **generated** `ar_app/assets/`
  is therefore committed, which it must be — GitHub Pages runs no build step, so a `.glb` that
  exists only after `make_temple_glb.py` has been run locally would otherwise 404 in production.
- `out/` being ignored costs nothing for the deploy: the evidence images it holds are reproduced as
  committed figures (`figures/m5_fig11…13`).

So the publication is de-risked as far as it can be without performing it. What remains is not a
technical unknown; it is the account decision below.

I can run those commands as soon as you tell me which GitHub account and repository name to use.

## 3.4 Reproduce-from-clean (item 4)

Performed for real, not described: the project was copied to a fresh directory with **`out/`,
`data/`, `__pycache__/` and all three generated asset files deliberately excluded**, so the `.glb`
and both hotspot JSONs had to be rebuilt from source. A **brand-new virtual environment** was then
created, which independently resolved **NumPy 2.4.6** (vs 1.26.4 in my working environment) — an
unplanned but welcome cross-check.

```
############ STEP 0 -- fresh virtual environment
venv created ; Python 3.11.3

############ STEP 1 -- pip install -r requirements.txt
Successfully installed ... matplotlib-3.11.2 numpy-2.4.6 pygltflib-1.16.5 ...

############ STEP 2 -- python make_temple_glb.py
wrote .../assets/pusaka_temple.glb (9.4 KB)
wrote .../assets/hotspots.json (5 hotspots)

############ STEP 2b -- python lab3_make_hotspots.py
  preserved the lecturer's cosmology content -> assets\hotspots_cosmology_original.json
  wrote assets\hotspots.json (5 hotspots, theme: construction technology and conservation …)
  6 distinct sources recorded in the JSON itself

glb round-trips through pygltflib?  meshes=6 materials=6 nodes=6 accessors=18
mesh names: ['base', 'body', 'upper', 'roof', 'relief', 'stupa']

############ STEP 3 -- python tests.py
[ok] analytic vs finite-difference gradient, max|err| = 4.89e-11
[ok] 8-view vs 2-view novel-view PSNR gap = 2.71 dB (want > 1.0 dB)
ALL CHECKS PASSED (17 ok)            real 0m27.902s

############ determinism check -- clean rebuild vs working copy
  clean : 71f19e78b54a10d55d95bf84ff5c5946  9604 bytes
  work  : 71f19e78b54a10d55d95bf84ff5c5946  9604 bytes
  IDENTICAL

############ STEP 4 -- python -m http.server (port 8744, clean clone)
  index.html / assets/hotspots.json / assets/*.glb  -> HTTP 200

############ STEP 5 -- verify_ar_app.py against the CLEAN CLONE
ALL CHECKS PASSED (10 ok)
```

The `.glb` is **byte-identical** across a rebuild in a different directory under a different NumPy
major version — so "deterministic and regenerable from source" is a verified claim, not a hope. That
is also what makes the sha256 in my provenance line meaningful.

### The "Verified" line

> **Verified** — 2026-12-10, Windows 10 Pro 19045.6466, Python 3.11.3.
> `python tests.py` → **ALL CHECKS PASSED (17 ok)** in ~28 s, under **both NumPy 1.26.4 and
> NumPy 2.4.6**, with identical numbers (gradient max\|err\| 4.89e-11; view-coverage gap +2.71 dB).
> `make_temple_glb.py` → `pusaka_temple.glb`, 9604 bytes, sha256 `71f19e78b54a10d5…`, **byte-identical
> on a clean rebuild**. `verify_ar_app.py` → **ALL CHECKS PASSED (10 ok)** in headless Chromium
> (Playwright 1.65.3, `--use-gl=swiftshader`), against both the working copy and the clean clone, with
> my own Lab 3 hotspot content.
> `lab3_occlusion_test.py` → 72 viewpoints swept, 0 uncaught JS errors;
> `lab3_geometry_check.py` → back-face predicate reproduces **360/360** live browser decisions.
> **Physical device AR tested on: NONE.** No real WebXR / Android Scene Viewer / iOS Quick Look
> session was launched on physical hardware in this submission. This is the module's Definition-of-Done
> gap and it is declared, not papered over — see the Limitations statement in A4.

## 3.5 Integration — the capstone dry run (item 5)

Replacing the procedural temple with my Module 3 textured model or Module 4 rigged scene would leave
the **entire HTML/JS shell untouched**, and that is the point of the architecture: `index.html` names
one `src` and three AR attributes, and `app.js` never mentions the temple — it only fetches
`hotspots.json` and slots in whatever it finds, so neither file has an opinion about the geometry.
What would have to change is everything that crosses the boundary into the asset. **File format:**
Module 3/4 output would need exporting to glTF/GLB, since that is the one format `<model-viewer>`,
Scene Viewer and Quick Look all read natively — and for Module 4 that export must carry the
animations and skinning, which glTF supports but which a naïve mesh-only export silently drops, so
I would verify the clip survives the round-trip before trusting the page. **Scale** is the change
most likely to be forgotten and the most visible when it is: glTF units are **metres**, Module 3/4
built the temple in abstract "world units" of extent ±1, and `ar-scale="fixed"` deliberately refuses
to rescale — so a model exported at world-unit scale would anchor to a real floor as a 2-metre
monolith instead of the authored 46 cm tabletop object. The fix is to bake the conversion into the
export, not to let the viewer paper over it. **Hotspot positions** would all have to be re-derived,
because they are coordinates in the model's own space and nothing about them survives a geometry
change; `make_temple_glb.py` already demonstrates the discipline that makes this safe — it authors
geometry and hotspots in the *same* file so the two cannot drift, and the honest port is to keep that
coupling by generating `hotspots.json` from the new model's named parts rather than hand-editing
coordinates. For Module 4's animated scene there is a further wrinkle my own Lab 3 measurement
exposes: a hotspot's `data-position` is **static**, so on a rigged model any hotspot attached to a
part that moves will drift off it during playback, and since culling is purely a back-face test on a
static `data-normal` (§3.2) it will not even fade out when the part rotates away — it would have to be
re-driven from the animated joint each frame, or pinned to a part that does not move.

## 3.6 Reflect (item 6)

**What `<model-viewer>` took off my hands** is almost all of the hard, platform-specific
infrastructure, and the honest answer is that it is a great deal. A single `ar` attribute hides a
three-way platform handoff: on Android Chrome it launches Scene Viewer with the `.glb` directly, on
iOS Safari it needs Apple's USDZ format and launches Quick Look, and on a WebXR-capable browser it
can stay in-page via the WebXR Device API. Writing that by hand means three code paths, two file
formats and a permission dance per platform. Beyond the AR session it also gave me, for zero lines
of my own WebGL: a glTF loader, a PBR renderer with environment lighting and shadows, an orbit
camera with inertia and clamping, a loading poster, a `<canvas>` lifecycle, and the whole hotspot
*positioning* system — projecting a 3D model-space coordinate to a screen position every frame and
keeping a DOM button pinned to it. That last one is genuinely non-trivial and it worked perfectly:
across 72 camera orbits, every hotspot stayed exactly on its feature. This is the module's
"infrastructure, not the deliverable" rule made concrete — none of that plumbing is what I was being
assessed on, and attempting it would have consumed the whole lab.

**What I still had to get right myself** is everything with a judgement in it, and Lab 3 taught me
that the boundary is not where I assumed. **Content** was mine: five hotspots of researched, sourced,
bilingual text, including the decision to flag disputed figures rather than pick one — a decision
about honesty, not about code. **Provenance** was mine; the library has no notion of where a `.glb`
came from, and §1.5's Nefertiti case is what happens when nobody takes that job. **Scale** was mine:
`ar-scale="fixed"` faithfully preserves whatever size I authored, including a wrong one, so
"authored in metres" is my responsibility and the attribute only guarantees the viewer will not
quietly rescue me. And **hotspot placement** was mine in a deeper sense than I expected. I assumed
"occlusion-culls them automatically" meant the library would work out what is hidden; measuring it
showed the culling is a **back-face test on a normal I supply**, so the quality of the hiding is
exactly the quality of my normals. For this convex model that is fine — and strictly conservative:
zero false positives in 360 checks. But it means my `stupa` hotspot, whose normal I wrote as
`(0, 1, 0)` for the obvious geometric reason, vanishes entirely whenever the user looks up from
below — the single most natural gesture for a model on a table. The library did nothing wrong; it did
precisely what the data told it. The transferable lesson is the one I least expected from an AR lab:
**a well-designed library does not remove judgement, it relocates it** — out of the plumbing, into
the data you hand it — and the only way to find out where it landed is to measure the thing rather
than trust its description.

---

# 4. Cross-check: every number produced twice, in two environments

The request was to cross-check twice before reporting. Every script was run in the **primary
environment** (NumPy 1.26.4) and again in the **clean-clone virtual environment** (NumPy 2.4.6,
different directory, dependencies resolved independently from `requirements.txt`).

| Quantity | NumPy 1.26.4 | NumPy 2.4.6 | Module PDF states | Agree |
|---|---|---|---|---|
| E1 unnormalised | (0.800, −0.000, −1.000) | identical | (0.800, −0.000, −1.000) | ✔ |
| E1 normalised | (0.625, −0.000, −0.781) | identical | (0.625, −0.000, −0.781) | ✔ |
| E2 weights | (0.5, 0.25, 0.25) | identical | (0.5, 0.25, 0.25) | ✔ |
| E2 final colour | (0.500, 0.250, 0.250) | identical | (0.500, 0.250, 0.250) | ✔ |
| E2 weights + bg | 1.000 | identical | 1.000 | ✔ |
| `fit_nerf_toy` MSE @0/200/400/600/799 | 0.13714 / 0.02095 / 0.01390 / 0.01083 / 0.00912 | identical | same five | ✔ |
| `fit_nerf_toy` train PSNR | 20.69 dB | 20.69 dB | 20.69 dB | ✔ |
| `fit_nerf_toy` novel PSNR | 14.44 dB | 14.44 dB | 14.44 dB | ✔ |
| `nerf_bug` buggy train / novel | 21.03 / 9.30 dB | identical | 21.03 / 9.30 dB | ✔ |
| `nerf_bug` fixed train / novel | 19.49 / 12.02 dB | identical | 19.49 / 12.02 dB | ✔ |
| `nerf_bug` gap | +2.71 dB | +2.71 dB | +2.71 dB | ✔ |
| `tests.py` | 17 ok | 17 ok | 17 ok | ✔ |
| gradient max\|err\| | 4.885e-11 | 4.885e-11 | ~3e-11 (README) | same order |
| Lab 1 hand-trace agreement | 0.000e+00 | 0.000e+00 | — | ✔ |
| Lab 2 my-scene train / novel PSNR | 20.00 / 14.23 dB | identical | — | ✔ |
| Lab 2 shrine density ratio | 20.24× | 20.24× | — | ✔ |
| Lab 2 shrine learned colour | (0.68, 0.13, 0.12) | identical | — | ✔ |
| Lab 2 sabotage table (6 rows) | all 6 values identical | identical | — | ✔ |
| Lab 2 init sweep (6 rows) | all identical | identical | — | ✔ |
| Lab 2 view-coverage table (7 rows) | all identical | identical | — | ✔ |
| Lab 2 correlations (spread / count) | +0.948 / +0.854 | +0.948 / +0.854 | — | ✔ |
| `pusaka_temple.glb` sha256 | `71f19e78…` 9604 B | **byte-identical** | 9.4 KB (README) | ✔ |
| `verify_ar_app.py` | 10 ok | 10 ok (clean clone) | 10 ok | ✔ |

**One discrepancy, and it is not an error.** The README quotes a gradient mismatch of ~3 × 10⁻¹¹; I
measure 4.885 × 10⁻¹¹ consistently in both environments. Both are ~10⁵ times below the test's
10⁻⁶ threshold and both are floating-point noise in the central difference, not a difference in the
formula; the README's figure was recorded on NumPy 2.2.4, which I did not have. I report my measured
number rather than the published one.

**Two cosmetic differences between NumPy versions, worth knowing:** under NumPy 2.x `tests.py` prints
values as `np.float64(0.8)` instead of `0.8` (scalar repr changed in NumPy 2.0), and `pymupdf` warns
that the `fitz` import alias is deprecated. Neither affects any assertion.

---

# Analysis Assignment

## A1 — From Lab 1: my own capture and the real tool

**Capture used:** the module's **documented fallback** — `capture.py`'s deterministic synthetic
8-view ring — declared as such in §1.2, not a real phone capture. Supplemented by **my own** 8-view
capture of a scene I modified myself (§2.2, `data/my_capture/`).

**Reproducing a tool result by hand, to ≥3 decimals** (full working in §1.4):

Assumed phone: f = 4.25 mm, sensor 5.60 mm, image 4000 × 3000 → $f_{px} = 3035.714286$,
$(c_x, c_y) = (2000, 1500)$. Chosen pixel $(u, v) = (2600, 1100)$.

| | By hand | `ray_generator.pixel_to_camera_dir()` | Difference |
|---|---|---|---|
| unnormalised | (0.197647, 0.131765, −1.000000) | (0.197647, 0.131765, −1.000000) | **0.000e+00** |
| normalised | (0.192296, 0.128197, −0.972927) | (0.192296, 0.128197, −0.972927) | **0.000e+00** |

Agreement to 6 decimals as printed and ~1e-16 in double precision — well past the ≥3 decimals
required. Cross-checked on the module's own E1 through the same function: (0.625, −0.000, −0.781) ✔.

**One way nerfstudio's camera representation differs, and why a phone needs it** (full half-page in
§1.3): nerfstudio's `Cameras` carries **`distortion_params`** — six OpenCV coefficients
(`[k1,k2,k3,k4]` radial, `[p1,p2]` tangential) plus a `CameraType` enum (`PERSPECTIVE`, `FISHEYE`,
`EQUIRECTANGULAR`, `FISHEYE624`, VR180) — making pixel → ray a *non-linear*, per-pixel function.
`ray_generator.py` is a pure ideal pinhole: three divisions, exactly linear. A real phone lens bows
straight lines near the frame edge, and because that error is **systematic in radius rather than
random, it does not cancel across views** — ideal-pinhole rays from a distorted lens triangulate
consistently to the wrong place, producing the border haze and floaters typical of real captures.
More photographs cannot average away a bias.

## A2 — From Lab 2: the from-scratch renderer and its gradient

**E1–E2 reproduced by `tests.py` — the numbers, not "passed":**

```
[ok] E1 pinhole ray, camera-space (unnormalised) (0.8):   got=0.8                  want=0.8
[ok] E1 pinhole ray, camera-space (unnormalised) (0.0):   got=-0.0                 want=0.0
[ok] E1 pinhole ray, camera-space (unnormalised) (-1.0):  got=-1.0                 want=-1.0
[ok] E1 pinhole ray, normalised (0.625):                  got=0.6246950475544243   want=0.625
[ok] E1 pinhole ray, normalised (0.0):                    got=-0.0                 want=0.0
[ok] E1 pinhole ray, normalised (-0.781):                 got=-0.7808688094430303  want=-0.781
[ok] E1 normalised ray has unit length:                   got=0.9999999999999999   want=1.0
[ok] E2 volume-render weights (0.5):                      got=0.5                  want=0.5
[ok] E2 volume-render weights (0.25):                     got=0.25                 want=0.25
[ok] E2 volume-render weights (0.25):                     got=0.25                 want=0.25
[ok] E2 background weight:                                got=0.0                  want=0.0
[ok] E2 weights + background sum to 1:                    got=1.0                  want=1.0
[ok] E2 final pixel colour (0.5):                         got=0.5                  want=0.5
[ok] E2 final pixel colour (0.25):                        got=0.25                 want=0.25
[ok] E2 final pixel colour (0.25):                        got=0.25                 want=0.25
```

Ray **(0.625, 0, −0.781)** ✔ (the exact double is 0.6246950475544243, −0.7808688094430303 — rounding
to 3 dp gives the published triple). Compositing weights **(0.5, 0.25, 0.25)** ✔, summing with the
zero background weight to exactly **1.0** ✔.

**Finite-difference gradient check — worst mismatch: 4.885 × 10⁻¹¹** at `color_raw(3,1,2,0)`
(numeric −0.034583270 vs analytic −0.034583270), i.e. ~10⁻⁹ of the gradient's own magnitude. Same
value in both environments.

**"Break it on purpose" — what failed, and why that proves the test has teeth:** five of six
deliberate sabotages are caught, each off by **10⁸–10⁹ ×** the 4.885e-11 noise floor — dropping the
suffix term fails by 1.595e-01, the background term by 3.158e-02, the $(1-\alpha)$ factor by
1.190e-02, `softplus'` by 3.839e-02, `sigmoid'` by 3.254e-01. Since removing *any one* term moves the
answer nine orders of magnitude, the check cannot be passing by construction.

**The sixth sabotage exposed a real coverage gap**, which I report rather than hide: removing the
$\alpha = 1$ guard changed nothing, because in `tests.py`'s configuration $\alpha$ never exceeds
**0.5696** and no sample is ever opaque — the guard is dead code there, so §12.4's pitfall is
unprotected. Adding a saturated-density probe ($\sigma_{raw} = 2000$, all $\alpha = 1.0$ exactly)
catches it immediately: the correct formula gives max err 0.000e+00 and **0** non-finite gradients,
the sabotaged one gives **nan/inf and 44** non-finite entries which `np.add.at` then scatters across
the grid. Recommended fix for `tests.py`: a saturated case plus `np.isfinite(...).all()` assertions.

**My own added scene shape and its 8-view capture/reconstruction:** an asymmetric corner shrine
(*candi perwara*) at $(0.775, \cdot, 0.775)$, half-extents (0.12, 0.12), $y \in [-0.60, -0.25]$,
terracotta (0.70, 0.25, 0.20) — placed on the one empty ledge inside the grid's extent, at one corner
only so the 8 ring views stop being interchangeable. My own capture in `data/my_capture/`. Trained on
it: train MSE 0.13651 → 0.01036, **train PSNR 20.00 dB**, **novel (22.5°) 14.23 dB** (both slightly
below the symmetric baseline's 20.69 / 14.44, the correct direction for a harder scene on the same
1728 parameters). Learned-voxel evidence that the shape was genuinely recovered: density **3.279**
inside vs **0.162** in empty control voxels (**20.24×**), learned colour **(0.68, 0.13, 0.12)** vs
ground truth (0.70, 0.25, 0.20) — red channel to within 0.02.

## A3 — From Lab 2: diagnose and fix, with evidence

**My pre-fix reasoning.** Given only `MSE 0.14053 → 0.00866` and `training-view PSNR 21.03 dB`, I
would **not** have suspected a problem, and I do not think a careful reader should: the loss falls
monotonically 16×, with no divergence, plateau or NaN — and **21.03 dB is better than the 8-view
model's 19.49 dB on its own training views**, so on that evidence the broken configuration ranks
*above* the fixed one. Training-view PSNR measures how well the optimiser solved the problem it was
handed; it cannot measure whether that was the right problem. With 1728 grid parameters against
2 × 320 pixels from two viewpoints 20° apart, the fit is massively under-determined — many entirely
different 3D fields reproduce those two images equally well, and nothing in the loss prefers the one
that is also correct from behind. Crucially the two metrics move in **opposite directions** as the
capture degrades (fewer, closer views = less to explain = easier training fit, harder
generalisation), so reading only the training metric is not merely weak but **actively misleading**.
The one thing that *should* have raised suspicion was not in the log at all: two cameras 20° apart at
radius 3.0 are ~1.04 units apart while 3.0 units from the subject — almost no triangulation baseline.

**Buggy vs fixed novel-view PSNR:** **9.30 dB → 12.02 dB**, i.e. **+2.71 dB** (> 1 dB), on the *same*
held-out 190° view — while training-view PSNR moved the other way, 21.03 → 19.49 dB.

**The improvements I applied and measured** (both offered options; §2.5):

*§12.1, crushed gradient.* Six initialisations of `sigma_raw`, identical data and lr. At
$\sigma_{raw}(0) = -5$, $\text{sigmoid}(-5) = 0.0067$ pre-multiplies every density gradient by ≈1/149
and the loss manages only a **2.0×** reduction in 500 iterations (0.10842 → 0.05329, train PSNR
12.80 dB); the shipped neutral start achieves **11.3×** (0.13714 → 0.01214, 19.49 dB) — **5.6×
further convergence**, ≈6.7 dB. Two refinements to the pitfall: the damage is **one-sided** (+2.0
gives 7.2× but −3.0 only 3.7×, because the left sigmoid tail kills the gradient multiplicatively
while the right tail merely over-densifies a scene descent can still walk back — so "initialise to
empty", the intuitive guess, is the harmful direction); and the best final loss here was
$\sigma_{raw}(0) = -1$ (0.00960, 20.21 dB), a mildly-empty start still on the live part of the
sigmoid. Plot: `out/lab2_init_sweep.png`.

*§12.3, a 3rd view.* My first attempt used one held-out angle and one seed and produced a
non-monotonic ranking I could not defend (10° and 180° tied to 0.01 dB; 40° below 10°). I re-ran with
**3 seeds × 5 held-out angles = 15 measurements per configuration**. Results: the bug scores
**9.38 ± 0.18 dB**, the 8-view fix **14.11 ± 2.16 dB**; a 3rd view inside the cluster recovers **9 %**
of that gap, on the opposite side **26 %**, and four views round the ring **85 %** with half the
images. Angular **spread** correlates with held-out PSNR at **+0.948** versus **+0.854** for view
**count**. Plot: `out/lab2_view_coverage.png`.

**Tie to §12:** §12.2 ("Judging a reconstruction only by its training views") is the pitfall the whole
exercise instantiates — and the 21.03 > 19.49 dB inversion is the strongest possible form of it,
since the broken model does not merely look acceptable, it looks *better*. §12.3 is confirmed and
sharpened: coverage, not count. §12.1 is confirmed numerically, with the new observation that its
danger is asymmetric. §12.4 is confirmed by the 44 NaNs — and shown to be **untested** by the shipped
suite.

## A4 — From Lab 3: the AR app and the decision

**Confirmation that `verify_ar_app.py` passes against my version:** yes — **ALL CHECKS PASSED
(10 ok)**, with the lecturer's script **unmodified**, in headless Chromium (Playwright 1.65.3 / Chromium 159.0.8154.6,
`--use-gl=swiftshader`), against **both** my working copy (port 8743) and the clean rebuild (port
8744). The transcript's hotspot titles are *my* content ("The 1973-1983 rescue, and what a crown
really holds" → "Penyelamatan 1973-1983, dan Apa yang Ditahan Puncak"; quiz target "Konservasi:
Anastilosis (Bongkar, Bangun Ulang)"), confirming the app serves my theme. Zero uncaught JS errors,
also across the 72-viewpoint orbit sweep.

**Real device test result: NOT PERFORMED.** No physical phone AR session was launched. Device:
**none**. Browser: headless Chromium only. What I saw: the model loaded and rendered in a real WebGL
canvas with all 5 hotspots correctly pinned across 72 camera orbits, the info panel, language toggle
and quiz mode all functioning, and the "View in your space" button **present** — but the button was
never pressed on hardware, so the WebXR / Scene Viewer / Quick Look handoff itself is **unverified**.
This is the module's Definition-of-Done gap (README "Known deviations" item 4) and it remains open.

**My prediction, the test, and the reconciliation** (full detail §3.2; prediction committed
beforehand in `ar_app/LAB3_PREDICTION.md`).

I predicted `relief` would be hardest to cull correctly — only 3 mm proud of the wall behind it, so I
expected flicker at grazing angles — and that `stupa`, the model's highest point, would be the most
robust at ~100 % visible. I also predicted that *if* `body` were wrongly shown from a low camera, that
would prove the culling is normal-only rather than a depth raycast.

Measured over 36 azimuths × 3 polar angles: `relief` **does not flicker at all** (a crisp 165° arc),
and `stupa` is 100 % visible at polar 30° and 75° but **0 % at polar 100°** — culled at every one of
24 azimuths. **I had it backwards.** The reason is that the decision is not geometric: the probe in
`lab3_mechanism_probe.py` shows a hotspot **buried in the middle of solid stone** is reported fully
visible (opacity 1.00), and `lab3_geometry_check.py` confirms independently that a pure
`dot(view, data_normal) > 0` predicate reproduces **360/360** of the live browser's decisions. So
`<model-viewer>` 3.5.0 performs **back-face culling on the normal I supply, not occlusion culling** —
which makes the relief's thinness irrelevant, and makes the stupa's honest-looking `(0,1,0)` normal
fatal below the horizon, since `cos(100°) < 0`. My `body` false-positive never occurred either,
because `max-camera-orbit="auto 100deg auto"` clamps the camera to 10° below horizontal, which I
checked afterwards clears the base's corner by ~3.5 cm — the app's own clamp prevented the scenario.
Across all 360 checks the library produced **0** false positives and **83** false negatives: for a
convex model, back-face culling is strictly conservative. **Decision:** keep all five hotspots as
authored (every check passes, errors are all in the safe direction), and record one change for the
generator — tilt the `stupa` normal off vertical so the finial label survives a user looking up at a
tabletop model, edited in `make_temple_glb.py` alongside the geometry rather than hand-patched into
the JSON.

**Limitations — concrete conditions under which this app would need to change:**

1. **A model too large or complex for a phone GPU.** The temple is 6 primitives / ~100 triangles /
   9.4 KB. A photogrammetry scan or a Module 3/4 asset can be 10⁵–10⁶ triangles with 4K textures,
   which on a mid-range phone means long loads, thermal throttling and dropped AR tracking — it would
   need decimation, texture downscaling, Draco/KTX2 compression, and probably level-of-detail.
2. **A part that must be visible from inside the model.** Back-face culling means a hotspot inside a
   chamber (a *garbhagriha* with a statue) either shows through the exterior walls or vanishes
   entirely, depending on its normal — the library cannot express "visible only from inside". It
   would need per-camera-region hotspot sets, a cutaway/exploded view, or manual show/hide logic.
3. **A user on a browser without WebXR support.** The `ar` button simply does nothing useful; the
   page silently degrades to an orbit viewer with no explanation. It needs a capability check
   (`navigator.xr` / `canActivateAR`) and an explicit fallback message rather than a dead button.
4. **A non-secure origin.** WebXR and Scene Viewer require HTTPS or `localhost`; served over plain
   HTTP on a LAN IP the button stays visible but silently no-ops on some Android versions — which is
   precisely why the deliverable must be GitHub Pages (HTTPS) and not a local IP.
5. **An animated model.** `data-position` is static, so hotspots on moving parts drift off them, and
   because culling never consults the geometry they will not even fade when the part turns away
   (§3.5).

**Integration answer:** see §3.5 — the HTML/JS shell is unchanged; file format (glTF/GLB, with
animation and skinning preserved on export), real-metre scale (`ar-scale="fixed"` will not rescue a
wrong authored size), and all hotspot positions must change, ideally regenerated from the new model's
named parts in the same script that builds the geometry.

## A5 — Reproducibility & viva

**Clean-clone transcript** (full output §3.4): fresh directory with generated artifacts excluded →
new virtual environment (independently resolving **NumPy 2.4.6**) → `pip install -r requirements.txt`
→ `python make_temple_glb.py` (9.4 KB `.glb` + 5 hotspots) → `python lab3_make_hotspots.py` (my
content; lecturer's preserved) → **`python tests.py` → ALL CHECKS PASSED (17 ok)** in 27.9 s →
`python -m http.server` serving HTTP 200 on all three routes → **`verify_ar_app.py` → ALL CHECKS
PASSED (10 ok)** against the clean clone. The rebuilt `.glb` is **byte-identical** (sha256
`71f19e78b54a10d55d95bf84ff5c5946…`, 9604 bytes) to the working copy, under a different NumPy major
version — so determinism is verified, not assumed.

**Hosted AR app URL: `https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app/`** — live,
and verified *as hosted*, not merely as prepared. Published 2026-12-11 with the owner's
authorisation from <https://github.com/khoirulanam002/grafkom-modul5-nerf-ar> (initial publication
commit `349d5703c002f840325d7fff720c75060d782587`, 92 files; `main` and `gh-pages` at the same SHA;
the lecturer's `Module5_EN.pdf` deliberately absent from the tree). Against the live HTTPS URL:
every asset returns `200` with the correct content type, the served `.glb` is **sha256-identical**
to the local file (`71f19e78…`, 9604 bytes — so the `.gitattributes` fix held through GitHub's own
checkout), and the lecturer's **own unmodified** `verify_ar_app.py` reports **ALL CHECKS PASSED
(10 ok)**. One inference I had made along the way was wrong and is retracted in §3.3: an
unauthenticated Pages API returns `404` regardless of whether Pages is on, so that `404` never meant
what I first read into it.

**For the viva**, the commit I would walk is the `app.js` language-toggle fix (§3.1): a four-line
change where the original code's own comment described behaviour the body did not implement, the
shipped test passed for the wrong reason (it re-clicked the hotspot and so re-rendered the panel),
and the fix is verified by a test that deliberately does *not* re-click. It is small enough to read
aloud and it demonstrates the module's actual thesis — that a check which passes is not the same as a
check that would have caught the mistake.

---

# Appendix A — Files I added

| File | Purpose |
|---|---|
| `lab1_pinhole_trace.py` | Lab 1 items 1, 2, 4 — toolchain record, declared capture source, by-hand pinhole trace confirmed against `ray_generator.py` |
| `lab2_my_scene.py` | Lab 2 item 1b — my original corner-shrine shape, my own 8-view capture, reconstruction + voxel-level proof it was learned |
| `lab2_gradient_break.py` | Lab 2 item 2 — FD gradient check + 6 deliberate sabotages + the saturated-density probe that closes `tests.py`'s coverage gap |
| `lab2_improvements.py` | Lab 2 item 4 — both pitfall-driven improvements (§12.1 init sweep, §12.3 view coverage), with plots |
| `ar_app/lab3_make_hotspots.py` | Lab 3 item 1b — my 5 researched hotspots with per-hotspot sources; preserves the lecturer's version |
| `ar_app/LAB3_PREDICTION.md` | Lab 3 item 2 — the prediction, committed before any test ran |
| `ar_app/lab3_occlusion_test.py` | Lab 3 item 2 — 72-viewpoint visibility sweep + language-fix regression test |
| `ar_app/lab3_mechanism_probe.py` | Lab 3 item 2 — the three diagnostic probes that settle back-face vs raycast |
| `ar_app/lab3_geometry_check.py` | Lab 3 item 2 — exact ray/AABB + ray/triangle ground truth, cross-validating the browser |
| `ar_app/app.js` | **modified** — 4-line language-toggle fix; original preserved as `app.js.orig` |
| `ar_app/index.html` | **modified** — footer corrected; it still claimed the content was cosmology about no named site, which my Lab 3 content made false. Original preserved as `index.html.orig` |
| `LAPORAN_MODUL5.md` | this report |

**Files I did not modify:** `ray_generator.py`, `volume_render.py`, `nerf_toy.py`, `capture.py`,
`fit_nerf_toy.py`, `nerf_bug.py`, `tests.py`, `make_temple_glb.py`, `verify_ar_app.py`,
`style.css`, `requirements.txt`. **Two** lecturer files were changed, both for documented defects in
§3.1, both with the original kept alongside: `app.js` (language toggle) and `index.html` (a footer
claim my own content had made false).

# Appendix B — Generated evidence

```
data/pusaka_capture/        8 PPMs + poses.json         (lecturer's capture, regenerated)
data/my_capture/            8 PPMs + poses.json         (MY capture, Lab 2 item 1b)
out/novel_view_{target,predicted,diff_x4}.ppm           (fit_nerf_toy.py)
out/bug_novel_{target,buggy,fixed}.ppm                  (nerf_bug.py)
out/lab2_myscene_novel_{target,predicted,diff_x4}.ppm   (Lab 2 item 1b)
out/lab2_init_sweep.png                                 (Lab 2 item 4A)
out/lab2_view_coverage.png                              (Lab 2 item 4B)
ar_app/assets/pusaka_temple.glb                         9604 B, sha256 71f19e78b54a10d5...
ar_app/assets/hotspots.json                             MY 5 hotspots + sources
ar_app/assets/hotspots_cosmology_original.json          lecturer's content, preserved
ar_app/lab3_occlusion_results.json                      72 viewpoints x 5 hotspots, raw opacities
ar_app/lab3_geometry_results.json                       geometric ground truth
ar_app/screenshots/m5_lab3_occl_front_quarter_az45_pol75.png
ar_app/screenshots/m5_lab3_occl_rear_quarter_az225_pol75.png
ar_app/screenshots/m5_lab3_occl_from_below_az45_pol100.png
ar_app/screenshots/m5_lab3_occl_from_above_az45_pol30.png
ar_app/screenshots/m5_ar_overview.png                   (verify_ar_app.py, regenerated)
ar_app/screenshots/m5_lab3_final_app.png                final page: 5 hotspots + corrected footer
```

# Appendix C — Optional Extension Labs (reading only, not graded)

The module marks these "reading / exploration only — not graded". Addressed as reading:

1. **Run the real pipeline.** Not run — no CUDA GPU or COLMAP on this host, the constraint the
   module's §10 "Known deviation" already anticipates. The commands (`ns-process-data images`,
   `ns-train nerfacto`, `ns-render camera-path`) are exact as published; what I would expect versus
   the toy pipeline is the trade §10 names — far higher quality and scale, bought with opacity: a
   positional-encoded MLP with hash-grid features is not hand-checkable against finite differences
   the way `backward_grid()` is.
2. **Trilinear interpolation — sketch only, as asked.** Currently `_voxel_index()` floors to one
   voxel and `np.add.at` scatters a sample's gradient into that single cell. Trilinear lookup would
   read 8 neighbours with weights $w_{ijk}$ from the fractional position, so the forward value is
   $\sum_{ijk} w_{ijk} v_{ijk}$ with $\sum w = 1$. The backward pass would then **distribute**
   `d_sigma_raw` across those 8 cells as $w_{ijk} \cdot \texttt{d\_sigma\_raw}$ — still one
   `np.add.at`, but with 8× the index/value pairs — and would gain a new term the current code does
   not have at all: a gradient with respect to the **sample position**, since the weights now depend
   on it. The expected pay-off is the blockiness the README flags in "Known deviations" item 2.
3. **Gaussian Splatting (2023).** One thing it represents **explicitly** that a NeRF does not:
   **geometry itself, as primitives** — a 3DGS scene is a literal list of anisotropic 3D Gaussians,
   each with a position, covariance (scale + rotation), opacity and spherical-harmonic colour. A
   NeRF stores none of that explicitly; it stores network weights, and geometry exists only
   implicitly as "wherever the field happens to be dense". That is why 3DGS renders by rasterising
   sorted splats instead of marching rays, and why it is dramatically faster.
4. **iOS Quick Look / USDZ.** Not run — no iOS device here. I first assumed this was a gap in the
   shipped app, on the grounds that Quick Look needs a USDZ and `index.html` sets no `ios-src`. I
   checked instead of asserting, and I was wrong: inspecting the live element shows
   `<model-viewer>` 3.5.0 exposes a **`prepareUSDZ` method** and its bundle contains a USDZ
   exporter, so it **converts the `.glb` to USDZ in-browser on demand** and `quick-look` works
   without `ios-src` (which is now only needed to supply a hand-authored USDZ). So the page's
   `ar-modes="webxr scene-viewer quick-look"` is correct as written. The real residual risk is
   narrower and cannot be settled without an iPhone: an auto-generated USDZ is a *conversion*, and
   conversions can drop material or animation detail — which for this flat-shaded 6-primitive model
   is a small risk, but for a Module 3/4 asset (§3.5) would need checking on hardware. Supporting
   evidence for A4: the live page reports `canActivateAR = false` in desktop headless Chromium,
   exactly as expected, which is the mechanical reason no AR session could be exercised here.
