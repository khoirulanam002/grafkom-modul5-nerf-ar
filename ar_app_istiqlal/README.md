# Masjid Istiqlal — AR Viewer terpisah (Opsi 3)

Ini adalah **viewer AR terpisah** untuk Masjid Istiqlal, dibuat dari hasil tugas kamu di Modul 2, 3, dan 4. Tujuannya: coba dulu di HP kalian sebelum memutuskan apakah Istiqlal akan mengganti candi di Lab 3 Modul 5.

## Isi folder

| File/Folder | Fungsi |
|---|---|
| `assets/istiqlal.obj` | Geometri Masjid Istiqlal (dari Modul 3) |
| `assets/istiqlal_texture.png` | Atlas tekstur 768×256 (dari Modul 4) |
| `assets/istiqlal.glb` | Model tunggal siap AR (hasil jalankan skrip di bawah) |
| `make_istiqlal_glb.py` | Skrip ubah OBJ + tekstur → .glb |
| `index.html` | Halaman viewer AR pakai `<model-viewer>` |
| `README.md` | Panduan ini (Anda membaca ini) |

## Langkah 1 — Buat file .glb

Buka terminal di folder ini (`ar_app_istiqlal/`), lalu jalankan:

```
python make_istiqlal_glb.py
```

Hasil: `assets/istiqlal.glb` (model tunggal, ukuran dibagi agar yang terbesar = 1 meter, dasar di lantai y=0).

## Langkah 2 — Jalankan viewer

Di folder yang sama, nyalakan server lokal:

```
python -m http.server 8743
```

Buka di browser HP (Android = Chrome, iPhone = Safari):

```
http://<IP-laptop-kamu>:8743/index.html
```

Atau kalau buka langsung dari laptop:

```
http://localhost:8743/index.html
```

## Langkah 3 — Coba AR di HP

1. Buka link di browser HP.
2. Tunggu model muncul (candi/masjid berwarna batu).
3. Tekan **View in your space (AR)**.
4. Izinkan kamera jika HP meminta.
5. Arahkan kamera pelan-pelan ke meja atau lantai.
6. Tunggu titik/lingkaran muncul di permukaan, lalu ketuk layar untuk meletakkan masjid.
7. Gerakkan HP untuk lihat dari dekat dan jauh.

## Catatan penting

- Buka lewat **aplikasi browser** (Chrome/Safari), jangan lewat browser di dalam WhatsApp/Instagram.
- AR butuh koneksi internet dan HTTPS atau `localhost`. GitHub Pages (nanti kalau dipublish) sudah HTTPS, jadi aman.
- Model ini **belum ada hotspot** (tombol informasi pada tiap bagian masjid). Kalau memutuskan memakai Istiqlal untuk Lab 3, hotspot perlu ditambahkan kembali (sama seperti yang sudah kamu lakukan untuk candi).
- Tekstur asli berasal dari foto internet (Modul 3/4). Untuk keperluan tugas, catat sumber foto tersebut di laporan agar jujur tentang provenance aset.

## Hasil yang perlu kamu catat (untuk laporan/viva)

- Merek dan tipe HP
- Browser (Chrome / Safari) dan versinya
- AR berhasil atau tidak
- Apa yang terlihat (ukuran masjid relatif meja, apakah stabil, dll)
- Tanggal percobaan
