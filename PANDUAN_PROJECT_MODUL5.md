# Panduan & Garis Besar Project — Modul 5

**Modul 5: AI Graphics — NeRF, World Models & AR**
Praktikum Grafika Komputer

Dokumen ini adalah **peta** dari seluruh perintah yang ada di `Module5_EN.pdf`: apa yang
diminta, di mana jawabannya, dan perintah apa yang harus dijalankan. Dokumen ini **bukan**
laporan — laporan lengkap beserta buktinya ada di [`LAPORAN_MODUL5.md`](LAPORAN_MODUL5.md).

---

## 0. Ringkasan satu layar

| Deliverable modul | Status | Berkas |
|---|---|---|
| Preliminary Study (Pre-Module), Q1–Q5 | **selesai** | [`PRELIMINARY_STUDY_MODULE5.md`](PRELIMINARY_STUDY_MODULE5.md) |
| Lab 1 (5 butir) | **selesai** | `lab1_pinhole_trace.py` + Laporan §Lab 1 |
| Lab 2 (4 butir) | **selesai** | `lab2_my_scene.py`, `lab2_gradient_break.py`, `lab2_improvements.py` + Laporan §Lab 2 |
| Lab 3 (6 butir) | **selesai**; butir 3 **sudah live** di GitHub Pages | `ar_app/lab3_*.py` + Laporan §Lab 3 |
| Analysis Assignment A1–A5 | **selesai** | Laporan §Analysis Assignment |
| Optional Extension Labs | tidak dinilai (reading only) | Laporan Lampiran C |
| Diagram, tabel, perhitungan | **selesai, 13 gambar** | `make_figures_m5.py` → `figures/` |
| Laporan Word + lampiran gambar | **selesai** | `LAPORAN_MODUL5.docx` |

> **Catatan penting:** di modul ini **hanya ada 3 Lab** (§14.1, §14.2, §14.3). **Tidak ada
> Lab 4.** Yang muncul setelah Lab 3 adalah *Optional Extension Labs*, dan modul menyatakan
> sendiri bahwa bagian itu **"reading / exploration only — not graded"**.

**Deliverable Lab 3 butir 3 — URL-nya sudah hidup:**

> **<https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app/>**
>
> Sumbernya: <https://github.com/khoirulanam002/grafkom-modul5-nerf-ar> (commit publikasi
> awal `349d570`, 92 berkas, `main` dan `gh-pages` di SHA yang sama).

Yang dicek **ke URL hidupnya**, bukan cuma di lokal: semua berkas balas `200` dengan
content-type benar, `.glb` yang disajikan **sha256-nya identik** dengan berkas lokal
(`71f19e78…`, 9604 byte — artinya `.gitattributes` bertahan melewati checkout GitHub
sendiri), dan **`verify_ar_app.py` milik dosen** (tanpa diubah) diarahkan ke URL HTTPS itu
→ **ALL CHECKS PASSED (10 ok)**.

**Satu hal yang masih belum bisa saya kerjakan:** **uji AR di perangkat fisik** — Chromium
headless melaporkan `canActivateAR = false`. Bedanya sekarang: host-nya sudah HTTPS (syarat
wajib WebXR/Scene Viewer), jadi Anda tinggal membuka URL di atas pakai HP — Android (Chrome
→ Scene Viewer) atau iPhone (Safari → Quick Look). Ini tetap dinyatakan terbuka di laporan,
bukan disembunyikan.

---

## 1. Struktur modul (§1–§16) dan di mana jawabannya

| § | Judul di PDF | Sifat | Di mana dijawab |
|---|---|---|---|
| 1.1 | The Pusaka3D Pipeline (and where Module 5 sits) | bacaan | **Gambar 5** |
| 1.2 | The Volume-Rendering Pipeline (*the diagram to memorise*) | bacaan + diagram wajib hafal | **Gambar 4** |
| 1.3 | Where Each Module 5 Concept Shows Up in Industry | tabel | §2 di bawah |
| 1.4 | Flagship Applications, Concept by Concept | bacaan | — |
| 2 | Learning Outcomes | bacaan | — |
| 3 | Motivation | bacaan | — |
| **4** | **Preliminary Study Assignment (Pre-Module)** | **tugas** | [`PRELIMINARY_STUDY_MODULE5.md`](PRELIMINARY_STUDY_MODULE5.md) |
| 5 | The Pinhole Camera, Inverted: Ray Generation | teori + Contoh **E1** | Laporan §Lab 1; **Gambar 1** |
| 6 | Volume Rendering: Compositing Samples Along a Ray | teori + Contoh **E2** | Laporan §Lab 2; **Gambar 2, 7** |
| 7 | A From-Scratch Differentiable Renderer | teori | Laporan §Lab 2; **Gambar 6** |
| 8 | Augmented Reality: Anchoring a Model in the Real World | teori | Laporan §Lab 3; Studi Pendahuluan Q5 |
| 9 | Fully Worked Example: Ray, Composite, Learn, View in AR | transkrip wajib direproduksi | Laporan §Verifikasi baseline |
| 10.1 | Recommended project structure | tabel | §3 di bawah |
| 10.2 | One command per task | tabel | §4 di bawah |
| 10.3 | The real tool: nerfstudio & Instant-NGP | bacaan (**tidak dijalankan**) | Laporan §Lab 1 butir 3 |
| 10.4 | The core listing: the hand-derived backward pass | listing | Laporan §Lab 2 butir 2; **Gambar 8** |
| 11 | Case Study: The Pusaka3D AR Explainer | studi kasus | Laporan §Lab 3 |
| 12.1–12.6 | Six Common Pitfalls | wajib ditanggapi | Laporan §Lab 2 butir 4, §Lab 3 |
| 13.1–13.4 | Connections to other courses | bacaan | Studi Pendahuluan Q1, Q3 |
| **14.1** | **Lab 1** | **tugas** | §5 di bawah |
| **14.2** | **Lab 2** | **tugas** | §6 di bawah |
| **14.3** | **Lab 3** | **tugas** | §7 di bawah |
| 14.x | Optional Extension Labs | **tidak dinilai** | Laporan Lampiran C |
| **15** | **Analysis Assignment (A1–A5)** | **tugas** | §8 di bawah |
| 16 | Closing Notes | bacaan | — |

---

## 2. Tabel §1.3 — konsep Modul 5 di industri

Disalin apa adanya dari modul, karena sering keluar di viva:

| Konsep Modul 5 | Pemakaian nyata | Software / API khas |
|---|---|---|
| Pinhole ray generation | Semua ray tracer, semua NeRF, kalibrasi kamera | OpenCV camera intrinsics; kode "camera model" NeRF |
| Volume rendering / compositing | Pencitraan medis (CT/MRI), VFX asap & api, NeRF | VTK, OpenVDB, renderer nerfstudio |
| Differentiable rendering & gradient descent | Merekonstruksi 3D dari foto 2D; inverse graphics | PyTorch3D, nerfstudio, Instant-NGP, Gaussian Splatting |
| Neural Radiance Fields (NeRF) | Perekaman warisan budaya digital, previz VFX, virtual production | nerfstudio, Instant-NGP, Luma AI, Polycam |
| AI 3D-asset generation | Pipeline aset game/film, prototipe cepat | Meshy, Luma Genie, Kaedim (dengan catatan lisensi/provenance) |
| Augmented Reality (WebXR / `<model-viewer>`) | Coba-sebelum-beli di ritel, pemandu museum, layanan lapangan | Android Scene Viewer, iOS Quick Look (USDZ), WebXR Device API |

---

## 3. Struktur project (§10.1) — berkas dosen vs berkas saya

### Berkas dari dosen (**tidak diubah**)

```
Module5/
├── requirements.txt          numpy, pygltflib, matplotlib — dipin
├── README.md                 toolchain + baris "Verified" + known deviations
├── ray_generator.py          pixel pinhole -> arah ray; generate_rays() batch
├── volume_render.py          alpha dari densitas; compositing depan-ke-belakang
├── nerf_toy.py               scene analitik; VoxelGrid; backward_grid(); train()
├── capture.py                capture ring 8-view deterministik -> data/pusaka_capture/
├── fit_nerf_toy.py           melatih grid; melaporkan PSNR train/novel
├── nerf_bug.py               diagnose-and-fix: 2 view berdekatan vs 8 view menyebar
├── tests.py                  E1-E2 + gradient check + regresi view-coverage
├── data/pusaka_capture/      hasil generate: 8 PPM + poses.json
├── out/                      render novel-view, PPM bukti diagnose-and-fix
└── ar_app/
    ├── index.html            Pusaka3D AR Explainer — deliverable GitHub Pages
    ├── app.js                injeksi hotspot, panel info, toggle bahasa, mode kuis
    ├── style.css
    ├── make_temple_glb.py    mesh candi prosedural + hotspots.json (deterministik)
    ├── verify_ar_app.py      pemeriksaan end-to-end Chromium headless (Playwright)
    ├── assets/               hasil generate: pusaka_temple.glb, hotspots.json
    └── screenshots/          PNG bukti nyata dari verify_ar_app.py
```

### Berkas yang saya tambahkan

| Berkas | Untuk butir mana |
|---|---|
| `lab1_pinhole_trace.py` | Lab 1 butir 1, 2, 4 |
| `lab2_my_scene.py` | Lab 2 butir 1 (bentuk tambahan) |
| `lab2_gradient_break.py` | Lab 2 butir 2 (FD check + 6 sabotase + probe saturasi) |
| `lab2_improvements.py` | Lab 2 butir 4 (sweep inisialisasi + view coverage) |
| `ar_app/lab3_make_hotspots.py` | Lab 3 butir 1 (5 hotspot baru) |
| `ar_app/LAB3_PREDICTION.md` | Lab 3 butir 2 — **ditulis sebelum browser dijalankan** |
| `ar_app/lab3_occlusion_test.py` | Lab 3 butir 2 (24 azimut × 3 polar = 72 pose) |
| `ar_app/lab3_mechanism_probe.py` | Lab 3 butir 2 (menemukan mekanismenya) |
| `ar_app/lab3_geometry_check.py` | Lab 3 butir 2 (ray–AABB + Möller–Trumbore) |
| `make_figures_m5.py` | semua diagram, tabel grafis, dan bukti gambar |
| `PRELIMINARY_STUDY_MODULE5.md` | §4 Preliminary Study Q1–Q5 |
| `LAPORAN_MODUL5.md` / `.docx` | §15 Analysis Assignment + seluruh laporan |
| `PANDUAN_PROJECT_MODUL5.md` | dokumen ini |

### Dua berkas dosen yang **diubah**, beserta alasannya

| Berkas | Perubahan | Berkas asli disimpan sebagai |
|---|---|---|
| `ar_app/app.js` | menambah state `shownHotspot` agar panel info ikut berganti bahasa saat toggle ditekan (sebelumnya teks panel tetap pada bahasa lama) | `ar_app/app.js.orig` |
| `ar_app/index.html` | memperbaiki footer yang menjadi tidak benar setelah isi hotspot saya ganti | `ar_app/index.html.orig` |

---

## 4. Tabel §10.2 — satu perintah per tugas

Jalankan **berurutan** dari atas ke bawah pada clone yang bersih; `capture.py` harus lebih
dulu daripada `fit_nerf_toy.py`, dan `make_temple_glb.py` harus lebih dulu daripada
`verify_ar_app.py`.

| Tujuan | Perintah |
|---|---|
| Contoh berjalan: ray (E1) | `python ray_generator.py` |
| Contoh berjalan: compositing (E2) | `python volume_render.py` |
| Membangun capture deterministik | `python capture.py` |
| Melatih toy NeRF, melaporkan PSNR | `python fit_nerf_toy.py` |
| Diagnose-and-fix (view coverage) | `python nerf_bug.py` |
| Menjalankan seluruh pemeriksaan | `python tests.py` |
| Membangun model & konten AR | `python make_temple_glb.py` |
| Menyajikan aplikasi AR (dari `ar_app/`) | `python -m http.server 8743` |
| Pemeriksaan otomatis aplikasi AR | `python verify_ar_app.py` |

### Perintah tambahan milik saya

| Tujuan | Perintah |
|---|---|
| Jejak pinhole Lab 1 | `python lab1_pinhole_trace.py` |
| Scene saya + capture-nya (Lab 2 butir 1) | `python lab2_my_scene.py` |
| Gradient check + 6 sabotase (Lab 2 butir 2) | `python lab2_gradient_break.py` |
| Dua perbaikan Lab 2 butir 4 | `python lab2_improvements.py` |
| Menulis 5 hotspot saya (Lab 3 butir 1) | `python ar_app/lab3_make_hotspots.py` |
| Uji oklusi 72 pose (Lab 3 butir 2) | `python ar_app/lab3_occlusion_test.py` |
| Probe mekanisme visibilitas | `python ar_app/lab3_mechanism_probe.py` |
| Verifikasi geometri analitis | `python ar_app/lab3_geometry_check.py` |
| Membangun ulang **seluruh** gambar | `python make_figures_m5.py` |
| Membangun laporan Word | `python make_docx_m5.py` |

---

## 5. Lab 1 — *Bring Your Own Capture + Read nerfstudio + Incident Reflection*

| # | Perintah modul (ringkas) | Dikerjakan | Letak jawaban |
|---|---|---|---|
| 1 | Catat toolchain: OS, versi Python, **browser** yang dipakai menguji AR, tanggal | ✔ | Laporan §Lab 1.1 — Windows 10 Pro 19045, Python 3.11, Chromium 159.0.8154.6 headless via Playwright 1.65.3 |
| 2 | Bawa capture sendiri 15–30 foto; **kalau tidak bisa, pakai `capture.py` dan nyatakan** | ✔ (fallback, dinyatakan) | Laporan §Lab 1.2 — tidak ada foto fisik; memakai ring sintetik 8-view, dinyatakan terbuka |
| 3 | **Baca, jangan jalankan** dokumentasi nerfstudio; ½ halaman: satu perbedaan model kameranya dari `ray_generator.py` | ✔ | Laporan §Lab 1.3 — `Cameras.distortion_params`: radial OpenCV `[k1,k2,k3,k4]` + tangensial `[p1,p2]`, dan enum `CameraType` |
| 4 | Jejak pinhole **dengan tangan** pakai focal length HP sendiri, lalu konfirmasi dengan `ray_generator.py` | ✔ | Laporan §Lab 1.4 + `lab1_pinhole_trace.py` |
| 5 | Refleksi kasus ≈½ halaman: (a) apa yang berubah setelah ArtStation & Nefertiti; (b) baris provenance persis untuk README; (c) **satu pemeriksaan otomatis** yang bisa menangkap provenance hilang | ✔ | Laporan §Lab 1.5 + Studi Pendahuluan Q4 |

---

## 6. Lab 2 — *Build the Renderer From Scratch, Diagnose the Reconstruction*

| # | Perintah modul (ringkas) | Dikerjakan | Letak jawaban |
|---|---|---|---|
| 1 | Reproduksi **E1–E2 persis**; lalu tambah **satu bentuk orisinal** ke `scene_density_color` dan render ulang capture 8-view-nya | ✔ | `lab2_my_scene.py`; **Gambar 10** (denah scene) dan **Gambar 13** (hasil render) |
| 2 | Jalankan FD check `tests.py`, laporkan mismatch terburuk; lalu **rusak formulanya dengan sengaja** dan tunjukkan check-nya gagal keras | ✔ **(+1 temuan)** | `lab2_gradient_break.py`; **Gambar 8**. 6 sabotase: 5 tertangkap (1.19e−02 … 3.25e−01 vs noise floor 4.885e−11), **1 lolos** → celah uji nyata |
| 3 | Sebelum melihat angka: apakah Anda akan curiga dari kurva MSE 2-view saja? Lalu jelaskan mengapa kualitas training-view saja tidak cukup; konfirmasi perbaikan > 1 dB | ✔ | Laporan §Lab 2.3; **Gambar 12**. Terukur **+2.71 dB** (9.30 → 12.02) |
| 4 | Terapkan **≥1 perbaikan** yang didorong pitfall §12 | ✔ **(keduanya)** | (A) sweep inisialisasi `sigma_raw` §12.1; (B) sudut pandang ke-3 §12.3. **Gambar 3** |

**Temuan Lab 2 butir 2 yang layak disebut di viva.** Sabotase `no_opaque_case` (membuang
penjaga `α = 1`) **lolos** uji. Bukan karena kodenya benar, tetapi karena scene uji
`tests.py` tidak pernah menghasilkan sampel buram penuh — `α` maksimumnya 0.5696, sehingga
cabang itu tidak pernah dieksekusi. Dengan memaksa `σ_raw = 2000` sehingga `α` tepat 1,
kode tanpa penjaga menghasilkan **44 gradien non-finite**. Jadi ini celah cakupan uji
nyata terhadap §12.4, dan saya laporkan apa adanya alih-alih memaksa hasilnya "lulus".

**Koreksi metodologis Lab 2 butir 4B yang saya catat.** Jalannya yang pertama memakai
*satu* sudut held-out dan *satu* seed, dan hasilnya tidak bisa dipertahankan (10° dan 180°
imbang; 40° di bawah 10°). Peringkat non-monoton seperti itu adalah derau, bukan temuan.
Saya ulang dengan **3 seed × 5 sudut held-out = 15 pengukuran per konfigurasi** dan
melaporkan sebaran ±σ. Kesimpulan akhir: korelasi dengan **sebaran sudut +0.948** vs
**jumlah view +0.854** — *coverage*, bukan *count*.

---

## 7. Lab 3 — *Ship the AR App, Decide With a Prediction*

| # | Perintah modul (ringkas) | Dikerjakan | Letak jawaban |
|---|---|---|---|
| 1 | Ganti model **atau** tulis 5 hotspot baru dengan konten riset sendiri (catat sumbernya) | ✔ (opsi b) | `ar_app/lab3_make_hotspots.py`; 5 hotspot baru + field `sources` |
| 2 | **Tulis prediksi lebih dulu**, baru uji, lalu rekonsiliasi | ✔ | `ar_app/LAB3_PREDICTION.md` (P1–P5, ditulis sebelum browser) + Laporan §Lab 3.2 |
| 3 | Publikasikan `ar_app/` ke **GitHub Pages**; deliverable-nya URL | ✔ **live** | <https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app/> — diuji dengan `verify_ar_app.py` dosen ke URL HTTPS itu: **10 ok**. Lihat §0 |
| 4 | Reproduce-from-clean; catat baris "Verified" termasuk **perangkat fisik** untuk uji AR | ✔ sebagian | Clone bersih + venv baru; `tests.py` 17 ok; GLB **byte-identical** (sha256 `71f19e78…`, 9604 B). **Perangkat AR fisik: tidak ada** — dinyatakan |
| 5 | Satu paragraf: cara mengganti candi prosedural dengan model Modul 3/4 | ✔ | Laporan §Lab 3.5 |
| 6 | Refleksi ½ halaman: apa yang diambil alih `<model-viewer>`, apa yang tetap tanggung jawab Anda | ✔ | Laporan §Lab 3.6 |

**Tiga temuan Lab 3 butir 2.**

1. `<model-viewer>` 3.5.0 melakukan **back-face culling, bukan occlusion culling**. Sebuah
   hotspot yang terkubur di dalam batu padat tetap melaporkan opacity terhitung 1.00.
2. Predikat sederhana `dot(view, data-normal) > 0` mereproduksi **360/360** keputusan
   browser sungguhan: 0 false positive, 83 false negative.
3. Visibilitas disinyalkan lewat **computed opacity** (1.0 → 0.25 `--min-hotspot-opacity`),
   **bukan** lewat atribut `data-visible`.

**Rekonsiliasi prediksi (jujur, termasuk yang meleset).** P1 salah — stupa 0 % terlihat
pada polar 100° karena normalnya `(0,1,0)` dan `cos(100°) < 0`. P2 salah — tidak ada
kedipan. P3 benar. P4 mekanismenya benar tetapi gejalanya salah — kamera terkunci pada
100°, melewati sudut alas sekitar 3,5 cm. P5 salah — yang paling sempit justru alas, 43 %.

---

## 8. Analysis Assignment (§15) — A1–A5

| Butir | Permintaan modul | Letak |
|---|---|---|
| A1 | Capture sendiri + hitung ray pinhole dengan tangan ≥3 desimal + output `ray_generator.py` yang cocok | Laporan §A1 |
| A2 | Renderer from-scratch dan gradiennya | Laporan §A2 |
| A3 | Diagnosis dari bukti | Laporan §A3 |
| A4 | Aplikasi AR + keputusan berprediksi | Laporan §A4 |
| A5 | Reproducibility & viva | Laporan §A5 |

Modul juga meminta kesiapan **viva**: menjalankan `python tests.py` di depan penguji dan
menelusuri satu commit. Perintah itu ada di §4 di atas; hasilnya **17 ok** dalam 27,9 detik
pada clone bersih.

---

## 9. Daftar gambar (13) — semua dihasilkan ulang oleh `make_figures_m5.py`

| Gambar | Berkas | Menjawab |
|---|---|---|
| 1 | `figures/m5_fig1_pinhole_ray.png` | Contoh E1; Studi Pendahuluan Q1a/b/c; Lab 1 butir 4 |
| 2 | `figures/m5_fig2_volume_compositing.png` | Contoh E2; Q2b/c |
| 3 | `figures/m5_fig3_view_coverage.png` | §12.3; Lab 2 butir 4B |
| 4 | `figures/m5_fig4_volume_pipeline.png` | §1.2 — *diagram yang wajib dihafal* |
| 5 | `figures/m5_fig5_pusaka_pipeline.png` | §1.1 — posisi Modul 5 dalam pipeline |
| 6 | `figures/m5_fig6_activations.png` | §13.3; Q3b — softplus & sigmoid |
| 7 | `figures/m5_fig7_alpha_vs_sigma.png` | §6; Q2a — `α = 1 − e^(−σδ)` |
| 8 | `figures/m5_fig8_gradient_sabotage.png` | §10.4; Lab 2 butir 2; Q3c |
| 9 | `figures/m5_fig9_lab3_visibility.png` | Lab 3 butir 2 — 72 pose kamera |
| 10 | `figures/m5_fig10_lab2_scene.png` | Lab 2 butir 1 — denah scene |
| 11 | `figures/m5_fig11_fit_novel_view.png` | §9 Langkah 3 — `fit_nerf_toy.py` |
| 12 | `figures/m5_fig12_bug_vs_fixed.png` | §9 Langkah 4 — `nerf_bug.py` |
| 13 | `figures/m5_fig13_lab2_my_scene.png` | Lab 2 butir 1 — hasil render scene saya |

Setiap gambar ditulis dalam **dua** format: `.png` (untuk laporan Word) dan `.pdf`
(vektor, untuk cetak).

---

## 10. Angka-angka yang harus cocok (untuk cross-check cepat)

Semua angka di bawah direproduksi **persis** sama dengan transkrip di PDF, dan diverifikasi
dua kali — sekali di folder kerja, sekali lagi di clone bersih dengan venv baru yang
me-resolve **NumPy 2.4.6** secara independen.

| Yang diperiksa | Nilai |
|---|---|
| Contoh E1 — arah ray ternormalisasi | `(0.625, −0.000, −0.781)` |
| Contoh E2 — warna piksel akhir | `(0.500, 0.250, 0.250)` |
| `fit_nerf_toy.py` — MSE training | `0.13714 / 0.02095 / 0.01390 / 0.01083 / 0.00912` |
| `fit_nerf_toy.py` — PSNR training | **20.69 dB** |
| `fit_nerf_toy.py` — PSNR novel view | **14.44 dB** |
| `nerf_bug.py` — buggy (2 view) | train **21.03** / novel **9.30** dB |
| `nerf_bug.py` — fixed (8 view) | train **19.49** / novel **12.02** dB |
| `nerf_bug.py` — perbaikan novel-view | **+2.71 dB** |
| `tests.py` | **17 ok** |
| Gradient check — mismatch terburuk | **4.885e−11** |
| `verify_ar_app.py` | **10 ok** |
| `pusaka_temple.glb` | sha256 `71f19e78…`, **9604 byte**, byte-identical |

---

## 11. Urutan membaca yang saya sarankan

1. **Dokumen ini** — untuk tahu ada apa saja dan di mana.
2. [`PRELIMINARY_STUDY_MODULE5.md`](PRELIMINARY_STUDY_MODULE5.md) — tugas pra-modul,
   Q1–Q5, dengan perhitungan tangan.
3. [`LAPORAN_MODUL5.md`](LAPORAN_MODUL5.md) atau `LAPORAN_MODUL5.docx` — laporan lengkap
   Lab 1–3, Analysis Assignment A1–A5, dan tiga lampiran.
4. [`README.md`](README.md) — toolchain, baris "Verified", dan catatan penyimpangan.
5. `figures/` — seluruh gambar, bisa dibangun ulang dengan satu perintah.
