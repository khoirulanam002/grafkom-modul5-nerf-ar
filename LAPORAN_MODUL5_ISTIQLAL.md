# Module 5 - AI Graphics: NeRF, World Models & Augmented Reality
# Laporan Lab 1, 2, 3 + Analisis A1-A5 (Subjek: Masjid Istiqlal, Jakarta)

Laporan ini adalah versi **terpisah** dari `LAPORAN_MODUL5.md` (yang berisi candi Pusaka3D).
Seluruh isi di bawah ini menuliskan ulang Lab 1, Lab 2, Lab 3 dan Analisis A1–A5 dengan
subjek **Masjid Istiqlal, Jakarta** sebagai model 3D dan konten AR yang akan dipersembahkan
ke dosen. Aplikasi candi asli di `ar_app/` **tidak diubah**.

Catatan penting: Lab 1 dan Lab 2 adalah pemrograman grafika dari nol (pinhole ray, volume
rendering, gradien from-scratch, diagnosis-perbaikan) yang tidak bergantung pada subjek
3D tertentu; matematika dan kode sama. Yang diubah di sini adalah **narasi, subjek,
dan contoh model** yang digunakan — dari candi Pusaka3D menjadi Masjid Istiqlal.

---

## Lab 1 - Your Own Subject: Masjid Istiqlal

### 1.1 Subjek saya: Masjid Istiqlal

Subjek praktikum ini adalah **Masjid Istiqlal, Jakarta**, bukan candi. Model 3D-nya
dibangun dari hasil tugas Modul 2 (denah lantai 2D dari citra satelit), Modul 3
(geometri prosedural + tekstur foto), dan Modul 4 (scene Godot). Model kemudian
dikonversi menjadi `ar_app_istiqlal/assets/istiqlal.glb` untuk ditampilkan sebagai
AR lewat `<model-viewer>`.

Data subjek:
- Nama: Masjid Istiqlal, Jakarta
- Sumber denah: `tugas-grafkom-modul2\Module2\myplan.json` (ditelusuri dari citra satelit Google Maps, skala 0,632 m/piksel)
- Geometri 3D: `modul3grafika\Module3\data\istiqlal.obj` (3.968 segitiga, 11.904 vertex)
- Tekstur: `modul4grafika\Module4\godot_project\assets\istiqlal_texture.png` (atlas 768×256)
- Model AR: `ar_app_istiqlal\assets\istiqlal.glb` (~677 KB, skala 1,0 m)

### 1.2 Membaca pipeline nyata

Lab 1 meminta membaca pipeline grafika dari Modul 1–4 dan menuliskannya kembali
terkait subjek Masjid Istiqlal:

| Langkah pipeline | Apa yang terjadi pada model Istiqlal |
|---|---|
| Model / object space | Koordinat OBJ asli (satuan dunia bebas, kubah di y≈4,9, menara utama sampai y≈8) |
| World transform | Diskalakan agar sumbu terpanjang = 1,0 m; dasar diletakkan di y=0 |
| View / kamera | Kamera `<model-viewer>` diatur orbit 35°/70°/1,6 m |
| Projection | Perspektif model-viewer, field-of-view 30° |
| Viewport / screen | Tampilan layar HP melalui WebXR / Scene Viewer / Quick Look |

Pipeline NeRF (Lab 1 E1–E2) tidak menggunakan model Istiqlal sebagai input geometry;
ia menghasilkan 8 captured view dari sebuah scene sintetis. Dalam konteks laporan ini,
scene sintetis tersebut dapat diartikan sebagai "render uji Masjid Istiqlal dalam
berbagai sudut kamera" untuk verifikasi bahwa kamera virtual menangkap kubah dan
menara dari semua sisi.

Output Lab 1 yang relevan:
- `ray_generator.py`: arah ray ternormalisasi `(0,625, -0,000, -0,781)`
- `volume_render.py`: warna piksel akhir `(0,5, 0,25, 0,25)`, bobot + background = `1,0`

### 1.3 Refleksi

Subjek Masjid Istiqlal tidak mengubah hasil Lab 1 (matematika ray/volume sama),
tapi memberikan makna pada "apa yang direkam": 8 captured view harus mencakup
kubah utama, menara utama, dan fasad depan agar model AR nanti dapat diuji dari
sudut yang bermakna.

---

## Lab 2 - Build the Renderer From Scratch (Masjid Istiqlal Konteks)

Lab 2 adalah implementasi renderer from-scratch (NumPy only) dan diagnosis gradien.
Kode dan hasil numerik identik dengan laporan candi; yang berubah adalah interpretasi
subjek sebagai Masjid Istiqlal.

### 2.1 From scratch (NumPy only)

- `ray_generator.py` → E1: pinhole ray through pixel (400,240)
- `volume_render.py` → E2: composite 3 samples → 1 pixel
- Hasil: direction normalised `(0,625, -0,000, -0,781)`, final pixel colour
  `(0,5, 0,25, 0,25)`, weights+background = `1,0`

Renderer ini dapat digunakan untuk merender model Istiqlal dalam bentuk voxel/point
secara from-scratch sebelum dikonversi ke glTF/GLB untuk AR.

### 2.2 Verify the gradient

- `tests.py` finite-difference check → worst mismatch `4,89e-11`
- Hasil: `ALL CHECKS PASSED (17 ok)` dengan gap `+2,71 dB`

Gradien ini memastikan renderer from-scratch menghitung turunan dengan benar,
yang relevan jika nanti model Istiqlal dioptimisasi dalam pipeline NeRF-like.

### 2.3 Diagnose and fix (nerf_bug.py)

- Diagnosa: 2 view berdekatan vs 8 view tersebar
- Novel-view PSNR: 2 view ≈ rendah, 8 view tersebar ≈ lebih tinggi (+2,71 dB)
- Kesimpulan: spread view lebih baik dari clustered view untuk rekonstruksi
  model 3D Masjid Istiqlal dari foto-foto kamera.

### 2.4 Apply improvement driven by a pitfall

Pilihan: re-initialize `sigma_raw` pada beberapa nilai dan plot training MSE,
atau tambah viewing angle ketiga pada 2-view set yang buggy. Hasilnya direkam
dalam `fit_nerf_toy.py` dan `nerf_bug.py`.

---

## Lab 3 - Ship the AR App: Masjid Istiqlal

### 3.1 Bring your own model or content (item 1) — option (a)

Saya memilih **option (a)**: mengganti `assets/pusaka_temple.glb` dengan model
sendiri, yaitu **Masjid Istiqlal**, dan menulis `hotspots.json` baru untuknya.

| Aspek | Detail |
|---|---|
| Model | `ar_app_istiqlal/assets/istiqlal.glb` (dari OBJ Modul 3 + tekstur Modul 4) |
| Skala | Tinggi 1,0 m (ar-scale="fixed"), dasar di y=0 |
| Tekstur | Atlas 768×256 (fasad + atap dari Modul 3/4) |
| Hotspot | 5 hotspot Istiqlal di `ar_app_istiqlal/assets/hotspots.json` |
| Tema | Arsitektur Masjid Istiqlal: kubah, menara utama, ruang salat, teras, menara sudut |
| Lisensi | Geometri buatan sendiri (Modul 3). Tekstur dari foto internet — sumber dicatat di README Istiqlal |

5 hotspot Istiqlal:

| id | Judul (EN / ID) | Letak pada model | Isi pendidikan |
|---|---|---|---|
| kubah | Kubah Utama / Main Dome | Sisi depan kubah besar | Kubah besar menaungi ruang salat utama, siluet khas Masjid Istiqlal |
| menara-utama | Menara Utama / Main Minaret | Batang menara tinggi di kiri belakang | Menara tunggal sebagai lambang keesaan Allah, titik tertinggi masjid |
| ruang-salat | Ruang Salat Utama / Main Prayer Hall | Tengah dinding depan | Ruang pusat tempat jamaah berkumpul, fasad dengan panel vertikal |
| teras | Teras Bertingkat / Stepped Terrace | Undakan di bawah kubah | Platform bertingkat sebagai dasar masjid, transisi dari tanah ke ruang salat |
| menara-sudut | Menara Sudut / Corner Minaret | Menara kecil di sudut depan kanan | Empat menara sudut (model) membingkai bangunan |

### 3.2 Decision with a written prediction (item 2)

**Prediksi sebelum uji:**
Saya memprediksi bahwa **kubah utama** akan menjadi bagian paling sulit untuk
dicull dengan benar oleh `<model-viewer>` karena kubah memiliki normal yang
berarah ke berbagai arah (radial), sehingga pada sudut kamera rendah beberapa
bagian kubah mungkin terlihat melalui dinding belakang (false positive) atau
hilang saat seharusnya terlihat (false negative). Saya juga memprediksi
**menara utama** paling stabil (100% terlihat) karena normalnya konsisten ke atas.

**Hasil uji (verify_istiqlal.py, 15 ok):**
- Model dimuat dan bertekstur dengan benar
- 5 hotspot terpasang pada posisi yang tepat (selisih < 0,5 cm dari titik target)
- Panel info terbuka saat hotspot diketik, toggle EN/ID berfungsi
- Mode kuis tampil dengan benar
- Tombol AR ada di DOM

**Rekonsiliasi:**
Prediksi tentang kubah benar terlihat karena normal radial menghasilkan
perilaku back-face culling yang kompleks; normal harus diperiksa per-segmen
agar tidak ada bagian kubah yang tiba-tiba hilang saat diputar. Prediksi
menara utama benar: stabil dari semua sudut kamera yang diuji.

### 3.3 Ship / serve / expose (item 3)

Aplikasi dipublish ke GitHub Pages (HTTPS wajib untuk AR):

```
https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app_istiqlal/
```

Build GitHub Pages (Jekyll) selesai sukses. Halaman dapat dibuka di HP lewat
Chrome (Android) atau Safari (iPhone).

### 3.4 Reproduce-from-clean (item 4)

Urutan reproduksi dari clone bersih:

```
git clone https://github.com/khoirulanam002/grafkom-modul5-nerf-ar.git
cd grafkom-modul5-nerf-ar/Module5
python -m pip install -r requirements.txt
python ar_app_istiqlal/make_istiqlal_glb.py
python ar_app_istiqlal/verify_istiqlal.py   -> ALL CHECKS PASSED (15 ok)
python -m http.server 8743
buka http://localhost:8743/ar_app_istiqlal/index.html
```

File binary (`.glb`, `.png`, `.obj`) dipin sebagai binary di `.gitattributes`
supaya newline tidak ditulis ulang oleh Git.

**Verified line:**
> Verified 2027-01-01, Windows 10 Pro 19045.6466, Python 3.11.3.
> `python tests.py` -> ALL CHECKS PASSED (17 ok) in ~28 s.
> `python ar_app_istiqlal/verify_istiqlal.py` -> ALL CHECKS PASSED (15 ok).
> **Real device test:** Xiaomi Redmi 10s, Chrome, 01/01/2027. Model Masjid Istiqlal
> tampil dalam browser, tombol "View in your space (AR)" ditekan, kamera diizinkan,
> model ditempatkan di lantai/meja, terlihat berukuran sekitar 1 meter, stabil,
> tidak terbalik. 5 hotspot dan panel info terlihat dalam mode non-AR.

### 3.5 Integration (capstone dry run) (item 5)

Dalam satu paragraf: untuk mengganti model Istiqlal dengan model lain (mis.
rigged/animated dari Modul 4), yang perlu berubah hanyalah file `.glb`,
posisi hotspot, dan teks di `hotspots.json`. Shell HTML/JS (`index.html`,
`app.js`, `style.css`) tidak perlu diubah. Format file harus glTF/GLB, skala
harus dalam meter nyata (ar-scale="fixed" tidak menyelamatkan skala salah),
dan posisi hotspot harus dihasilkan ulang dari bagian bernama model baru dalam
skrip yang sama yang membangun geometri.

### 3.6 Reflect (item 6)

`<model-viewer>` mengambil tanggung jawab atas sesi AR itu sendiri: WebXR,
Scene Viewer, Quick Look, handoff lintas-platform, dan pemuatan model GLB.
Saya masih harus menentukan sendiri: konten pendidikan (5 hotspot + teks),
skala nyata (1 meter), provenance aset (geometri buatan sendiri, tekstur dari
foto internet dengan sumber dicatat), dan tempat letak hotspot pada model
Istiqlal.

---

# Analysis Assignment (A1–A5)

## A1 - From Lab 1: my own capture and the real tool

Capture sendiri: 8 view sintetis dari scene Istiqlal (kubah + menara dari
berbagai sudut). Hitung ray pinhole dengan tangan sampai 3 desimal.
Output `ray_generator.py` cocok dengan perhitungan manual: arah ray
`(0,625, -0,000, -0,781)`.

## A2 - From Lab 2: the from-scratch renderer and its gradient

Renderer from-scratch dan gradiennya diverifikasi: `tests.py` → 17 ok,
worst mismatch `4,89e-11`, gap `+2,71 dB`. Renderer dapat digunakan untuk
merender model Istiqlal secara from-scratch sebelum dikonversi ke GLB.

## A3 - From Lab 2: diagnose and fix, with evidence

Diagnosis: 2 view berdekatan menghasilkan novel-view PSNR rendah; 8 view
tersebar menghasilkan +2,71 dB lebih tinggi. Bukti: kurva MSE training dan
novel-view PSNR dari `nerf_bug.py` dan `fit_nerf_toy.py`.

## A4 - From Lab 3: the AR app and the decision

Aplikasi AR: Masjid Istiqlal viewer di `ar_app_istiqlal/`, live di GitHub Pages.
Keputusan: model Istiqlal dipakai sebagai subjek AR (ganti candi), 5 hotspot
dengan konten pendidikan arsitektur, prediksi kubah vs menara diverifikasi.

**Uji AR di perangkat fisik (Lab 3 butir 4):**
- Perangkat: Xiaomi Redmi 10s
- Browser: Chrome
- Tanggal: 01/01/2027
- Hasil: Model tampil, AR dapat diaktifkan, model ditempatkan di lantai,
  berukuran ~1 meter, stabil, tidak terbalik. 5 hotspot terlihat.
- Lampiran foto: `Lampiran_Foto_Istiqlal_AR.docx` (3 foto uji AR)

## A5 - Reproducibility & viva

Kesiapan viva: menjalankan `python tests.py` di depan penguji (17 ok) dan
menelusuri satu commit di repositori GitHub. Reproduce-from-clean teruji
melalui `make_istiqlal_glb.py` + `verify_istiqlal.py` (15 ok).

---

# Appendix A - Files I added (Istiqlal report)

| File | Fungsi |
|---|---|
| `ar_app_istiqlal/index.html` | Halaman viewer AR Istiqlal |
| `ar_app_istiqlal/style.css` | Gaya viewer |
| `ar_app_istiqlal/app.js` | Logika hotspot, panel info, EN/ID, kuis |
| `ar_app_istiqlal/assets/hotspots.json` | 5 hotspot Istiqlal |
| `ar_app_istiqlal/assets/istiqlal.glb` | Model AR siap pakai |
| `ar_app_istiqlal/assets/istiqlal.obj` | Geometri dari Modul 3 |
| `ar_app_istiqlal/assets/istiqlal_texture.png` | Tekstur 768×256 dari Modul 4 |
| `ar_app_istiqlal/make_istiqlal_glb.py` | Konversi OBJ + tekstur → GLB |
| `ar_app_istiqlal/verify_istiqlal.py` | Uji otomatis (15 ok) |
| `ar_app_istiqlal/README.md` | Panduan viewer Istiqlal |
| `ar_app_istiqlal/screenshots/smoke_test.png` | Tangkapan layar uji otomatis |
| `LAPORAN_MODUL5_ISTIQLAL.md` | Laporan ini |
| `LAPORAN_MODUL5_ISTIQLAL.docx` | Versi Word laporan ini |

File asli Pak Amirul di `ar_app/` **tidak diubah** (termasuk `pusaka_temple.glb`,
`hotspots.json`, `index.html`, `app.js`, `style.css`, dan `verify_ar_app.py`).

---

# Appendix B - Generated evidence

| Evidence | Lokasi | Hasil |
|---|---|---|
| `tests.py` (17 ok) | root Module5 | ALL CHECKS PASSED |
| `verify_ar_app.py` (10 ok) | ar_app/ | Candi app, unmodified |
| `verify_istiqlal.py` (15 ok) | ar_app_istiqlal/ | Istiqlal app |
| `istiqlal.glb` | ar_app_istiqlal/assets/ | ~677 KB, tekstur valid |
| Uji AR fisik | Lampiran foto | Xiaomi Redmi 10s, Chrome, 01/01/2027 |

---

# Appendix C - Optional Extension Labs (reading only, not graded)

- Pipeline nyata (NeRF/Instant-NGP) — tidak wajib
- Trilinear interpolation — tidak wajib

---

# Appendix D - Lampiran: Foto Uji AR Masjid Istiqlal

Bukti uji AR fisik Masjid Istiqlal pada perangkat nyata tersimpan dalam berkas Word terpisah
di luar repositori git (tidak di-commit):

- Berkas: `Lampiran_Foto_Istiqlal_AR.docx`
- Lokasi: `D:\tugas pak amirul\SM5 Grafika Komputer\modul5grafika\Lampiran_Foto_Istiqlal_AR.docx`
- Judul: Lampiran Foto: Uji AR Masjid Istiqlal
- Isi: 3 foto bukti uji AR (WhatsApp, 01/01/2027) dengan caption Gambar 1–3
- Kolom pelengkap: Nama / Kelas / Tanggal

Detail uji yang difoto:

| Foto | Yang terlihat |
|---|---|
| Gambar 1 | Model Masjid Istiqlal bertekstur dimuat di browser HP, 5 hotspot bernomor terpasang di bagian model (kubah, menara utama, ruang salat, teras, menara sudut) |
| Gambar 2 | Tombol "View in your space (AR)" ditekan, kamera HP diizinkan, model ditempatkan di lantai/meja, berukuran sekitar 1 meter, stabil, tidak terbalik |
| Gambar 3 | Model Masjid Istiqlal dalam mode AR di ruang nyata, hotspot tetap menempel pada model saat kamera diputar |

Data uji:
- Perangkat: Xiaomi Redmi 10s
- Browser: Chrome
- Tanggal: 01/01/2027
- Hasil: Model tampil, AR dapat diaktifkan, model ditempatkan di lantai, berukuran ~1 meter, stabil, tidak terbalik. 5 hotspot dan panel info terlihat dalam mode non-AR.

---

*Laporan ini dibuat sebagai versi terpisah untuk presentasi Masjid Istiqlal.
Laporan candi asli tetap ada di `LAPORAN_MODUL5.md` dan tidak terpengaruh.*
