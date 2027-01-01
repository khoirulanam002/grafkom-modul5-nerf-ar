# Masjid Istiqlal — AR Viewer terpisah (Opsi 3)

Viewer AR Masjid Istiqlal untuk Modul 5. Objeknya sama dengan modul-modul sebelumnya: modelnya dibuat dari hasil tugas Modul 2, 3, dan 4. Aplikasi ini berdiri sendiri, dan aplikasi candi di `ar_app/` tidak diubah.

**Buka langsung di laptop atau HP:** <https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app_istiqlal/>

<img src="screenshots/smoke_test.png" alt="Tampilan awal viewer: model masjid dengan lima hotspot bernomor" width="260">

## Fitur

- **Model 3D bertekstur.** Bisa diputar dan diperbesar.
- **5 hotspot.** Tombol bernomor yang menempel di bagian masjid.
- **Panel info.** Ketuk hotspot untuk membaca judul dan penjelasan singkat. Di HP, panel muncul di bawah model (di sisi kiri kalau HP dimiringkan), jadi hotspot lain tetap bisa diketuk. Tutup dengan tombol ×.
- **Ganti bahasa (EN / ID).** Bahasa awalnya Indonesia. Panel yang sedang terbuka ikut berganti bahasa.
- **Mode kuis.** Aplikasi menyebut nama satu bagian, lalu kamu mengetuk hotspot yang benar. Skor tampil di banner (benar/percobaan).
- **AR.** Tombol **View in your space (AR)** menampilkan masjid setinggi 1 meter lewat kamera HP.

| No. | Hotspot | Menempel di |
|---|---|---|
| 1 | Kubah Utama (Main Dome) | sisi depan kubah besar |
| 2 | Menara Utama (Main Minaret) | batang menara tinggi di kiri belakang |
| 3 | Ruang Salat Utama (Main Prayer Hall) | tengah dinding depan |
| 4 | Teras Bertingkat (Stepped Terrace) | undakan di atap, di bawah kubah |
| 5 | Menara Sudut (Corner Minaret) | menara kecil di sudut depan kanan |

## Mencoba AR di HP

AR butuh **HTTPS**, jadi pakai alamat GitHub Pages di atas. Alamat `http://<IP-laptop>:8743` tidak bisa dipakai untuk AR.

1. Buka alamat GitHub Pages di Chrome (Android) atau Safari (iPhone). Jangan lewat browser di dalam WhatsApp atau Instagram.
2. Tunggu model masjid muncul.
3. Tekan **View in your space (AR)**, lalu izinkan kamera jika diminta.
4. Arahkan kamera pelan-pelan ke lantai atau meja.
5. Setelah permukaan terdeteksi, letakkan masjid, lalu gerakkan HP untuk melihat dari dekat dan jauh.

Yang tampil di AR tergantung HP:

| HP | AR terbuka di | Yang tampil |
|---|---|---|
| Android dengan Chrome dan ARCore | Chrome (WebXR) | model, hotspot, dan panel info; mode kuis ikut kalau dinyalakan sebelum masuk AR |
| Android lain | Scene Viewer | model saja; tanpa ARCore hanya tampilan 3D, tanpa kamera |
| iPhone | Quick Look | model saja |

Kalau yang tampil hanya model, baca penjelasan hotspot dulu, baru masuk AR.

## Menjalankan di laptop

Dari folder `ar_app_istiqlal/`:

```
python -m http.server 8743
```

Lalu buka <http://localhost:8743/index.html>. Butuh internet, karena `<model-viewer>` dimuat dari CDN.

- Jangan buka `index.html` langsung dari File Explorer (`file://`). Hotspot tidak akan termuat.
- Kalau yang muncul halaman lain atau 404, kemungkinan port 8743 sedang dipakai server lain. Ganti angkanya, misalnya 8753.

## Uji otomatis

```
pip install playwright
python -m playwright install chromium
python verify_istiqlal.py
```

Hasil yang benar diakhiri `ALL CHECKS PASSED (15 ok)`. Skrip ini menyalakan server sementara sendiri, lalu memeriksa model dan teksturnya, posisi kelima hotspot, panel info dan letaknya di layar HP, ganti bahasa, mode kuis, dan tombol AR. Sesi AR di HP tidak ikut diuji; perpindahan panel ke tampilan AR hanya ditiru.

Untuk menguji situs yang sudah online:

```
python verify_istiqlal.py https://khoirulanam002.github.io/grafkom-modul5-nerf-ar/ar_app_istiqlal
```

## Isi folder

| File | Fungsi |
|---|---|
| `index.html`, `style.css`, `app.js` | Halaman viewer |
| `assets/hotspots.json` | Posisi dan teks 5 hotspot |
| `assets/istiqlal.glb` | Model siap AR, hasil `make_istiqlal_glb.py` |
| `assets/istiqlal.obj` | Geometri dari Modul 3 |
| `assets/istiqlal_texture.png` | Atlas tekstur 768×256 |
| `make_istiqlal_glb.py` | Mengubah OBJ + tekstur menjadi `.glb` |
| `verify_istiqlal.py` | Uji otomatis |
| `screenshots/smoke_test.png` | Tangkapan layar dari uji otomatis terakhir |

`python make_istiqlal_glb.py` hanya perlu dijalankan kalau geometri atau tekstur berubah (butuh `numpy`, `pygltflib`, dan `Pillow`). Setelah itu jalankan uji otomatis lagi, karena posisi hotspot mungkin perlu disesuaikan.

## Asal aset

| Aset | Asal |
|---|---|
| Geometri | Dibuat dengan kode di Modul 3 (`web/generate_istiqlal.py`). Ukurannya ditulis manual, bukan hasil pengukuran atau scan. |
| Tekstur dinding | Foto dari Google Images. Yang tersimpan hanya thumbnail, jadi fotografer dan halaman aslinya tidak diketahui. |
| Tekstur atap | Foto udara Dreamstime nomor 163515920, hak cipta "Faza wildan \| Dreamstime.com" menurut metadata fotonya. Yang dipakai adalah gambar pratinjau yang masih ber-watermark. |
| Warna putih-abu | Warna polos dari kode. |

**Kedua foto itu belum punya izin pakai yang jelas.** Sebelum dipakai di luar tugas kuliah, ganti dengan foto sendiri atau foto berlisensi terbuka, lalu buat ulang tekstur dan `istiqlal.glb`.

## Perbedaan dengan masjid asli

- Empat menara sudut hanya ada di model ini. Masjid Istiqlal yang asli punya satu menara.
- Pelataran, selasar, dan bangunan kedua yang berkubah kecil tidak dibuat.

## Sumber isi hotspot

| No. | Yang dinyatakan | Sumber |
|---|---|---|
| 1 | Kubah besar menaungi ruang salat utama | [1], [3] |
| 2 | Hanya ada satu menara, sebagai lambang keesaan Allah | [1], [4] |
| 3 | Ruang salat utama berada di bangunan persegi panjang yang besar | [1] |
| 4 | Masjid asli punya pelataran luas yang dikelilingi selasar dan terhubung ke menara | [1] |
| 5 | Masjid asli hanya punya satu menara | [1], [2], [4], [5] |

1. Wikipedia bahasa Inggris, "Istiqlal Mosque, Jakarta": <https://en.wikipedia.org/wiki/Istiqlal_Mosque,_Jakarta>
2. Wikipedia bahasa Indonesia, "Masjid Istiqlal, Jakarta": <https://id.wikipedia.org/wiki/Masjid_Istiqlal,_Jakarta>
3. The Jakarta Post, 10 November 2010, "Istiqlal: The work of a Christian architect": <https://www.thejakartapost.com/news/2010/11/10/istiqlal-the-work-a-christian-architect>
4. detikNews, 11 Mei 2019, "Masjid Istiqlal Jakarta yang Mendunia": <https://news.detik.com/berita/d-4545313/masjid-istiqlal-jakarta-yang-mendunia>
5. RRI, 7 September 2026, "Istiqlal Mosque: Symbol of Independence and Tolerance": <https://rri.co.id/en/national/2711037/istiqlal-mosque-symbol-of-independence-and-tolerance>

Semua sumber diakses 1 Januari 2027.

**Masih perlu dicek (sources to verify):**

- Situs resmi masjid, <https://istiqlal.or.id/>, belum dibandingkan karena menolak akses otomatis (HTTP 403). Buka lewat browser biasa dan cocokkan isinya.
- Makna menara berbeda antarsumber. Sumber 1 dan 4 menyebut keesaan Allah, sedangkan sumber 5 menyebut 99 nama Allah (Asmaul Husna). Hotspot memakai yang pertama.
- Kalimat "titik tertinggi masjid" di hotspot 2 disimpulkan dari tinggi menara (96,66 m menurut sumber 1 dan 2) dan foto udara, belum dari kutipan langsung.

## Hasil uji HP yang perlu dicatat (untuk laporan/viva)

- Merek dan tipe HP
- Browser (Chrome / Safari) dan versinya
- AR berhasil atau tidak
- Apa yang terlihat (ukuran masjid dibanding meja, apakah stabil, dan lain-lain)
- Tanggal percobaan
