# Module 5 -- AI Graphics: NeRF, World Models & AR (reference repo)

Course: *Grafika Komputer / Computer Graphics* (`25MP7716G030`), S1 Informatika
semester 5. Companion to `../../Module5_EN.tex`. **Integrates Modules 1-4 and
is the capstone dry run.**

**Rule:** the pinhole ray generator, the volume-rendering compositing
formula, and a full differentiable-rendering training loop are **NumPy
only** (no PyTorch/JAX/autograd -- the backward pass is hand-derived and
checked against finite differences in `tests.py`). The **AR app**
(`ar_app/`) is a real, deployable static web page (`<model-viewer>` +
vanilla JS) -- open it in a browser and it works; on a phone, "View in your
space" launches a real AR session.

## Quick start

Jalankan **berurutan** dari folder root project ini (`Module5/`).

### 0. Berapa terminal yang perlu dibuka?

**Cukup SATU terminal untuk seluruh pipeline, dipakai ulang terus** -- tidak perlu
membuka terminal baru per langkah. Aturannya cuma satu:

- Kalau setelah perintah jalan **prompt kembali** (`PS D:\...\Module5>`), skripnya
  sudah selesai, jadi langsung ketik perintah berikutnya di terminal yang sama.
- Kalau kursor **menggantung dan prompt tidak kembali**, prosesnya masih hidup
  (blocking). Terminal itu terkunci sampai ditekan `Ctrl + C`.

Semua skrip Python di modul ini berhenti sendiri: `ray_generator.py`,
`volume_render.py`, `capture.py`, `fit_nerf_toy.py`, `nerf_bug.py`, `tests.py`,
`make_temple_glb.py`, `lab3_make_hotspots.py`, `lab1_*`, `lab2_*`,
`make_figures_m5.py`, `make_docx_m5.py`. **Satu-satunya pengecualian** adalah
`python -m http.server 8743` di Langkah 3: server itu tidak pernah selesai.

| Sub-langkah | Terminal | Catatan |
|---|---|---|
| 1. `pip install -r requirements.txt` | T1 | selesai sendiri |
| 2. `ray_generator.py` sampai `tests.py` | T1 | selesai sendiri; `capture.py` harus sebelum `fit_nerf_toy.py` |
| 3. `cd ar_app` lalu `make_temple_glb.py` | T1 | selesai sendiri |
| 3. `lab3_make_hotspots.py` | T1 | WAJIB setelah `make_temple_glb.py`, karena menimpa `hotspots.json` |
| 3. `python -m http.server 8743` | T1 (biarkan hidup) | blocking, jangan ditutup |
| 3. buka `http://localhost:8743/index.html` | browser | browser bukan terminal |
| 3. `verify_ar_app.py`, `lab3_occlusion_test.py`, `lab3_mechanism_probe.py` | T2 | butuh server di T1 tetap hidup |
| 4. `lab1_*`, `lab2_*` dari root | T1 | selesai sendiri |
| 5. `make_figures_m5.py`, `make_docx_m5.py` | T1 | selesai sendiri |

Jadi totalnya **2 terminal** untuk seluruh modul: T1 untuk semua skrip, T2 hanya
selama memeriksa aplikasi AR saat server menyala. Setelah selesai, matikan server
dengan `Ctrl + C` di T1, lalu T1 bisa dipakai lagi untuk Langkah 5.

Jangan membuka terminal baru untuk tiap langkah: `cd ar_app` dan aktivasi venv
hanya berlaku di terminal tempat perintah itu dijalankan. Terminal baru mulai lagi
dari home dan tanpa venv, sehingga muncul `file not found` atau
`ModuleNotFoundError: No module named 'numpy'`.

### 1. Instalasi dependensi

```powershell
python -m pip install -r requirements.txt
```

### 2. Jalankan pipeline baseline Modul 5

```powershell
python ray_generator.py             # E1: pinhole ray through pixel (400,240)
python volume_render.py             # E2: composite 3 samples -> 1 pixel
python capture.py                   # menulis data/pusaka_capture/ (8 synthetic views)
python fit_nerf_toy.py              # melatih voxel grid pada capture; novel-view PSNR
python nerf_bug.py                  # diagnose-and-fix: 2 clustered views vs 8 spread views
python tests.py                     # -> ALL CHECKS PASSED (17 ok), ~10 s
```

Urutan penting: `capture.py` harus dijalankan sebelum `fit_nerf_toy.py`.

Output/hasil yang diharapkan:
- `ray_generator.py`: direction normalised `(0.625, -0.000, -0.781)`
- `volume_render.py`: final pixel colour `(0.5, 0.25, 0.25)`, bobot+background = `1.0`
- `fit_nerf_toy.py`: mean training-view PSNR ~`20.69 dB`, novel view ~`14.44 dB`
- `nerf_bug.py`: perbaikan novel-view ~`+2.71 dB` (8 view tersebar mengalahkan 2 view berdekatan)
- `tests.py`: `ALL CHECKS PASSED (17 ok)`

### 3. Jalankan AR app (Lab 3)

```powershell
cd ar_app
python make_temple_glb.py           # menulis assets/pusaka_temple.glb + hotspots.json
python -m http.server 8743          # serve app (dibutuhkan untuk fetch hotspots.json)
```

Buka di browser:
- http://localhost:8743/index.html

Dari HP (jaringan Wi-Fi yang sama), buka `http://<IP-komputer-anda>:8743/index.html` lalu tap **"View in your space"** untuk AR.
Hentikan server dengan `Ctrl + C`.

Verifikasi otomatis AR app (opsional, butuh Playwright). **Jalankan di terminal kedua (T2)**, karena T1 sedang dipakai server di atas:

```powershell
pip install playwright
python -m playwright install chromium
python verify_ar_app.py             # -> ALL CHECKS PASSED (10 ok)
```

Setelah semua pemeriksaan selesai, kembali ke T1 dan tekan `Ctrl + C` untuk
mematikan server. Tidak perlu menutup T2 -- terminal itu bisa dipakai lagi
untuk Langkah 4 dan 5.

### 4. Jalankan script Lab 1-3 (pengerjaan mahasiswa)

Dari root project (`Module5/`):

```powershell
python lab1_pinhole_trace.py        # Lab 1
python lab2_my_scene.py             # Lab 2
python lab2_gradient_break.py       # Lab 2
python lab2_improvements.py         # Lab 2
```

Dari folder `ar_app/`:

```powershell
python lab3_make_hotspots.py        # Lab 3 (jalankan SETELAH make_temple_glb.py)
python lab3_occlusion_test.py       # Lab 3
python lab3_mechanism_probe.py      # Lab 3
python lab3_geometry_check.py       # Lab 3
```

`lab3_make_hotspots.py` boleh di T1 (selesai sendiri). Tiga skrip `lab3_*` yang
lain menghubungi browser di `http://127.0.0.1:8743`, jadi jalankan di **T2**
selama server Langkah 3 masih hidup.

### 5. Build ulang gambar/laporan (opsional)

```powershell
python make_figures_m5.py           # membangun ulang figures/ (PNG + PDF)
python make_docx_m5.py              # membangun ulang LAPORAN_MODUL5.docx
```

## Unit table

| File | Job | Reproduces |
|---|---|---|
| `ray_generator.py` | pinhole camera: pixel -> camera-space ray direction, and a batched `generate_rays()` | Running example E1 |
| `volume_render.py` | density -> alpha, front-to-back compositing along a ray | Running example E2 |
| `nerf_toy.py` | the toy differentiable renderer: an analytic ground-truth scene, a look-at camera, a learnable `VoxelGrid` (nearest-voxel lookup, softplus/sigmoid activations), its **hand-derived analytic backward pass**, and a training loop | Case Study's from-scratch "mini-NeRF" |
| `capture.py` | deterministic 8-view ring capture of the toy scene (COLMAP-style `poses.json` + PPM images) | Case Study input |
| `fit_nerf_toy.py` | trains the grid on the capture; reports train/novel-view PSNR; writes comparison PPMs | Case Study evidence |
| `nerf_bug.py` | diagnose-and-fix: 2 clustered views vs 8 spread views, same novel view, PSNR gap | Lab 2 diagnose-and-fix |
| `tests.py` | E1-E2 + an analytic-vs-finite-difference gradient check + the view-coverage regression | MASTER Sec 11.2 |
| `ar_app/make_temple_glb.py` | procedurally builds `pusaka_temple.glb` (6 primitives, flat-shaded, no texture) + `hotspots.json` (5 bilingual educational hotspots) | AR app model + content |
| `ar_app/index.html`, `app.js`, `style.css` | the **Pusaka3D AR Explainer**: `<model-viewer>` + AR button + tap-to-learn hotspots + a quiz mode + EN/ID toggle | Lab 3 "ship" deliverable |
| `ar_app/verify_ar_app.py` | headless-Chromium (Playwright) end-to-end check of the app, screenshots included | automated AR-app verification |

## What `python tests.py` asserts

- **E1** -- pixel `(400,240)`, `f=100`, principal point `(320,240)` ->
  unnormalised camera-space direction `(0.8, 0, -1)`, normalised
  `(0.625, 0, -0.781)`.
- **E2** -- 3 samples (`alpha=0.5, 0.5, 1.0`; colours red/green/blue) composite
  to weights `(0.5, 0.25, 0.25)` and final pixel colour `(0.5, 0.25, 0.25)`;
  weights + background sum to exactly `1.0`.
- **Analytic vs finite-difference gradient** -- `backward_grid()`'s hand-derived
  gradient w.r.t. every probed voxel (density and colour) matches a
  central-difference numerical gradient to `< 1e-6` (typically `~1e-11`).
  This is the from-scratch code's *own* "match a reference" check, standing
  in for matching an external autodiff library.
- **View-coverage diagnose-and-fix** -- training a voxel grid on 8 views
  spread around the full ring beats training on 2 views clustered `20 deg`
  apart by `> 1 dB` PSNR on the *same* held-out novel view (typically
  `+2.7 dB`), even though the 2-view grid fits its own (fewer) training
  views about as well.

## Notes on fixes applied while verifying

- **`sigma_raw` initialised at `-5.0` (an "empty" starting scene) silently
  stalled training.** `softplus'(x) = sigmoid(x)`, and `sigmoid(-5) ~ 0.0067`
  -- the density gradient was crushed by that factor from the very first
  step, so 300 iterations barely moved the loss (`0.1107 -> 0.1100`).
  Re-initialising at `sigma_raw = 0` (density `ln 2`, a neutral "half-there"
  start) fixed it immediately (loss `0.137 -> 0.009` over 800 iterations).
  Kept as a named pitfall in `Module5_EN.tex` -- exactly the kind of "the
  gradient exists in principle but is numerically dead" bug this course's
  diagnose-and-fix doctrine is meant to catch.
- **The first view-coverage comparison used the same novel angle
  (`22.5 deg`) for both the 2-view and 8-view models** and found the
  *2-view* model generalised *better* -- the opposite of the intended
  lesson. Root cause: `22.5 deg` is only `2.5 deg` from the 2-view cluster's
  second view (`20 deg`) -- an easy near-interpolation for that model -- while
  it is a harder `22.5 deg` from the nearest of the 8 spread views. Fixed by
  evaluating both models on a novel angle (`190 deg`) chosen to be far from
  the clustered pair; the intended effect (spread views generalise better)
  then appears consistently across several tested novel angles.
- The analytic backward pass (`backward_grid`) was derived by hand from the
  compositing formula and got the **suffix-sum term** right on the first
  full implementation, confirmed immediately by the finite-difference check
  in `tests.py` (`max err ~3e-11`) -- included here as the honest exception
  to "here is what broke," since MASTER Sec 9.6 asks for this section either
  way.

## Known deviations from the course plan

1. **No real phone capture / nerfstudio / COLMAP / GPU training on this
   authoring host.** `data/pusaka_capture/` is a **deterministic synthetic
   ring capture** (`capture.py`) of an analytic toy scene
   (`nerf_toy.scene_density_color`), not real photographs, and the model
   that reconstructs it is a **hand-rolled NumPy voxel grid** trained by
   plain gradient descent with an **analytically hand-derived backward
   pass**, not `nerfstudio`'s `nerfacto`/Instant-NGP (which need a CUDA GPU,
   COLMAP, and real multi-view photographs). The real pipeline's commands
   are given and explained in `Module5_EN.tex`'s Software section; the
   toy pipeline here is the actually-run, actually-verified stand-in, in
   the same spirit as Module 1/3's deterministic-generator substitutions.
   A student's own phone capture through the real nerfstudio pipeline is
   the graded, bring-your-own-input version.
2. **Nearest-voxel lookup, not trilinear interpolation.** This keeps the
   backward pass a simple scatter-add (`np.add.at`) into one voxel per
   sample instead of a weighted scatter into 8 -- simple enough to
   hand-derive and unit-test exactly, at the cost of a blockier
   reconstruction than a real NeRF's positional-encoded MLP or a trilinear
   voxel grid would give. Absolute PSNRs here (training views ~20 dB, novel
   views ~10-14 dB) are toy-scale; the point is the *relative* comparison
   in the diagnose-and-fix task, not photorealism.
3. **The AR app's 3D model is procedurally generated** (`make_temple_glb.py`,
   6 flat-coloured primitives), not downloaded from a marketplace or scanned
   from a real building -- avoids any asset-licence ambiguity and keeps the
   whole pipeline reproducible from source with no binary asset committed
   beyond the small (~9 KB) generated `.glb`. A student's own free/CC0
   asset or their own Module 3/4 model is a straightforward drop-in
   (swap `assets/pusaka_temple.glb` and regenerate `hotspots.json` for the
   new geometry).
4. **The AR session itself (WebXR / Android Scene Viewer / iOS Quick Look)
   was not tested on physical hardware** in this authoring session --
   `verify_ar_app.py` (headless Chromium via Playwright) verifies everything
   up to that handoff: the page loads, `<model-viewer>` parses and renders
   the `.glb` in a real WebGL canvas, all 5 hotspots inject and respond to
   taps with the correct bilingual text, and the "View in your space" button
   is present. Before this module fully meets the MASTER Definition of Done,
   open <https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app/> GÇö
   now live over HTTPS, so Scene Viewer and Quick Look will actually
   activate GÇö on an actual Android phone (Chrome, triggers Scene
   Viewer) and an iPhone (Safari, triggers Quick Look via a generated
   `.usdz` -- see the note in `Module5_EN.tex`) and confirm the model
   anchors to a real surface at a plausible scale. Record the device +
   browser here.
5. **Educational content is generic, not site-specific.** `hotspots.json`'s
   text describes widely-documented Hindu-Buddhist candi cosmology (the
   three-tier Bhurloka/Bhuvarloka/Svarloka structure; the finial as Mount
   Meru) rather than claiming to describe any single named real temple --
   deliberate, so the app cannot misrepresent a specific heritage site it
   has never actually captured.

## Verified

| Item | Status | Date | Toolchain |
|---|---|---|---|
| `Module5_EN.tex` compiles | **yes** -- Tectonic 0.17.0, no overfull hbox > 2 pt, 27 pp | 2026-09-06 | Windows 11 |
| `python tests.py` | **ALL CHECKS PASSED (17 ok)**, ~10 s | 2026-09-06 | Python 3.11.9, NumPy 2.2.4 |
| `ray_generator.py` / `volume_render.py` / `capture.py` / `fit_nerf_toy.py` / `nerf_bug.py` | **run green**, transcripts in `Module5_EN.tex` are the actual output | 2026-09-06 | same |
| Analytic vs finite-difference gradient | **max err ~3e-11** (well under the `1e-6` test threshold) | 2026-09-06 | same |
| View-coverage diagnose-and-fix | **buggy (2 views) 9.30 dB vs fixed (8 views) 12.02 dB** on the same held-out novel view (`+2.71 dB`) | 2026-09-06 | same |
| `ar_app/make_temple_glb.py` | **run green** -- `pusaka_temple.glb` (9.4 KB, 6 meshes/materials, round-trips through `pygltflib.load_binary`) + `hotspots.json` (5 hotspots) | 2026-09-06 | pygltflib 1.16.5 |
| `ar_app/verify_ar_app.py` | **ALL CHECKS PASSED (10 ok)** in headless Chromium (Playwright): model loads and renders to a real WebGL canvas, 5 hotspots inject, tap opens the info panel, language toggle changes the text, quiz mode picks a target, zero JS errors | 2026-09-06 | Playwright 1.62.0, Chromium (headless shell), `--use-gl=swiftshader` |
| `ar_app/` screenshots | `screenshots/m5_ar_overview.png`, `m5_ar_infopanel_en.png`, `m5_ar_infopanel_id.png`, `m5_ar_quizmode.png` -- real renders from the check above | 2026-09-06 | same |
| `../../figures/make_figures_m5.py` | **run green** -- writes `m5_fig1_pinhole_ray.pdf`, `m5_fig2_volume_compositing.pdf`, `m5_fig3_view_coverage.pdf` (re-runs `nerf_bug.py`, ~10 s) | 2026-09-06 | same |
| Real device AR session (WebXR/Scene Viewer/Quick Look) | **not yet tested on physical hardware** -- see "Known deviations" item 4 | -- | -- |

---

# Student submission GÇö Module 5 labs (added 2026-12-10)

Everything below this line was added by the student; nothing above it was edited.

## Where to start

| document | what it is |
|---|---|
| **[`PANDUAN_PROJECT_MODUL5.md`](PANDUAN_PROJECT_MODUL5.md)** | **Read this first.** The outline (*garis besar*) of every instruction in `Module5_EN.pdf`, mapped to where it is answered GÇö including -º1.3's industry table and -º10.2's one-command-per-task table. Written in Indonesian. |
| **[`PRELIMINARY_STUDY_MODULE5.md`](PRELIMINARY_STUDY_MODULE5.md)** | The Pre-Module assignment (-º4), Q1GÇôQ5, with the by-hand ray (Q1b) and compositing (Q2c) worked digit by digit. |
| **[`LAPORAN_MODUL5.md`](LAPORAN_MODUL5.md)** | Lab 1, Lab 2, Lab 3 and the Analysis Assignment (A1GÇôA5), with every transcript. |
| **`LAPORAN_MODUL5.docx`** | The Word report: the two documents above plus a 13-figure appendix. **73 pages**, rendered from the Markdown by `make_docx_m5.py`, so the two can never disagree. |
| **`figures/`** | 13 figures, each as `.png` *and* vector `.pdf`. Rebuild them all with `python make_figures_m5.py`. |

> **Note on the lab count.** The module contains **three** graded labs (-º14.1, -º14.2, -º14.3).
> There is no Lab 4: the section following Lab 3 is *Optional Extension Labs*, which the module
> itself marks "reading / exploration only GÇö not graded". It is answered as reading in
> `LAPORAN_MODUL5.md` Appendix C.

**Extra dependency, not in the lecturer's `requirements.txt`:** `make_docx_m5.py` needs
`python-docx` (`pip install python-docx`). Nothing in the lecturer's pipeline needs it, and
`requirements.txt` was left unedited; the `.docx` is a convenience, the Markdown is the source.

**Lab 3 item 3 is live:** <https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app/> GÇö
served from <https://github.com/khoirulanam002/grafkom-modul5-nerf-ar>, and verified against the
live HTTPS URL by the lecturer's own `verify_ar_app.py` (**ALL CHECKS PASSED, 10 ok**).

**One thing is still not done**, and is declared rather than quietly skipped: the
**physical-device AR test**. Headless Chromium reports `canActivateAR = false`, so the final
WebXR / Scene Viewer / Quick Look handoff has been verified up to GÇö but not through GÇö the point
where a real phone takes over. The host is now HTTPS, which is the prerequisite that was missing,
so the test is a phone away rather than blocked (see "Known deviations" item 4).

## Asset provenance

> **Asset provenance GÇö `ar_app/assets/pusaka_temple.glb`:** procedurally generated from source by
> `ar_app/make_temple_glb.py` (this repository; deterministic, no RNG; byte-reproducible GÇö
> sha256 `71f19e78b54a10d55d95bf84ff5c5946GÇª`, 9604 bytes). **Not** downloaded, **not** scanned,
> **not** AI-generated, and **not** derived from any third-party model. Original author: the student
> submitting this repository. Licence: **CC0-1.0 / public domain**. The educational hotspot text in
> `ar_app/assets/hotspots.json` is student-written; its factual claims are sourced in that file's own
> `sources` field and in `LAPORAN_MODUL5.md` -º3.1. The model is **NOT** a measurement of any real
> heritage site; no scan of a real temple was made or used.

## Run order (one addition to the Quick start above)

`make_temple_glb.py` writes **both** the `.glb` and `hotspots.json`, so the student's Lab 3 content
must be installed **after** it, or it is silently overwritten:

```bash
cd ar_app
python make_temple_glb.py      # .glb + the lecturer's cosmology hotspots
python lab3_make_hotspots.py   # <-- MUST be last: installs the student's Lab 3 content
                               #     (preserves the lecturer's as hotspots_cosmology_original.json)
```

## Verified (student run)

> **Verified** GÇö 2026-12-10, Windows 10 Pro 19045.6466, Python 3.11.3.
> `python tests.py` GåÆ **ALL CHECKS PASSED (17 ok)** in ~28 s, under **both NumPy 1.26.4 and
> NumPy 2.4.6**, with identical numbers (gradient max\|err\| **4.89e-11**; view-coverage gap
> **+2.71 dB**). All of `ray_generator.py` / `volume_render.py` / `capture.py` / `fit_nerf_toy.py` /
> `nerf_bug.py` reproduce the transcripts in `Module5_EN.pdf` **exactly**.
> `make_temple_glb.py` GåÆ `pusaka_temple.glb`, 9604 bytes, **byte-identical on a clean rebuild in a
> fresh venv under a different NumPy major version**.
> `verify_ar_app.py` GåÆ **ALL CHECKS PASSED (10 ok)** in headless Chromium (Playwright 1.65.3 /
> Chromium 159.0.8154.6, `--use-gl=swiftshader`), against both the working copy and the clean clone, serving the student's
> own Lab 3 hotspot content.
> `lab3_occlusion_test.py` GåÆ 72 viewpoints swept, 0 uncaught JS errors.
> `lab3_geometry_check.py` GåÆ an independent back-face predicate reproduces **360/360** live browser
> hotspot decisions.
> **Physical device AR tested on: NONE.** No real WebXR / Android Scene Viewer / iOS Quick Look
> session was launched on hardware; the live page reports `canActivateAR = false` in desktop headless
> Chromium. "Known deviations" item 4 above therefore **remains open**.
> **Published and live** GÇö 2026-12-11, pushed with the owner's authorisation to
> <https://github.com/khoirulanam002/grafkom-modul5-nerf-ar> (initial publication commit
> `349d5703c002f840325d7fff720c75060d782587`, 92 files; local `HEAD` == `origin/main` ==
> `origin/gh-pages`; `Module5_EN.pdf` deliberately absent from the tree).
> **Hosted AR app URL:** <https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app/>
> Verified against that live URL, not just locally: every asset returns HTTP 200 with the right
> content type (`index.html`, `style.css`, `app.js`, `assets/pusaka_temple.glb` as
> `model/gltf-binary`, `assets/hotspots.json`), the served `.glb` is **sha256-identical** to the
> local file (`71f19e78b54a10d55d95bf84ff5c5946GÇª`, 9604 bytes GÇö so `.gitattributes` held through
> GitHub's own checkout), and the **lecturer's own unmodified** `verify_ar_app.py`, pointed at the
> live HTTPS base URL, reports **ALL CHECKS PASSED (10 ok)** against the student's own Lab 3
> hotspot content. The sub-path hazard had been rehearsed beforehand on `localhost:8751` under
> `.../pusaka3d-ar/` (also 10 ok). See `LAPORAN_MODUL5.md` -º3.3.

## Changes to the lecturer's files

Two, both for defects, both with the original preserved alongside:

1. **`ar_app/app.js`** GÇö a 4-line fix to the language toggle, which did not re-render an
   already-open info panel (its own comment claimed it did; `verify_ar_app.py` missed it because the
   script re-clicks the hotspot after toggling). Original: `ar_app/app.js.orig`.
2. **`ar_app/index.html`** GÇö the footer still read "Educational text describes generic
   Hindu-Buddhist candi cosmology, not any single named real site", which the student's Lab 3
   content made false on both counts (the theme is construction/conservation, and it names Borobudur
   and Prambanan). Corrected to state the real theme and point at the JSON's own `sources` field.
   Original: `ar_app/index.html.orig`.

Diffs, reasoning and regression tests: `LAPORAN_MODUL5.md` -º3.1.

Two findings about the lecturer's code are reported but **not** patched, since they are the
lecturer's calls to make:

1. **`tests.py` does not exercise the `alpha == 1` guard** in `nerf_toy.backward_grid()` GÇö in that
   test's configuration `alpha` never exceeds 0.5696, so the guard is dead code there and deleting it
   does not fail the suite. With one opaque sample it produces 44 non-finite gradients. Suggested
   fix: a saturated-density case plus `np.isfinite(...).all()` assertions (`LAPORAN_MODUL5.md` -º2.3).
2. **`<model-viewer>` back-face-culls hotspots; it does not occlusion-cull them.** -º11's
   walk-through says "positions and occlusion-culls them automatically" GÇö the positioning is exact,
   but a hotspot buried inside solid geometry is reported fully visible. Harmless for this convex
   model, measured in `LAPORAN_MODUL5.md` -º3.2.
