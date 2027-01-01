"""Verifikasi otomatis viewer AR Masjid Istiqlal di browser headless.

Mengikuti pola ar_app/verify_ar_app.py (Playwright + fungsi check()), dengan satu
beda: skrip ini menyalakan http.server sementara sendiri di port yang kosong,
jadi cukup satu terminal dan tidak bentrok dengan server lain di port 8743.

Yang TIDAK diuji: sesi AR di HP (WebXR / Scene Viewer / Quick Look). Bagian itu
hanya bisa dicoba di HP asli lewat HTTPS; lihat README.md.

Butuh : pip install playwright
        python -m playwright install chromium
        koneksi internet (model-viewer dimuat dari CDN jsdelivr)

Pakai : python verify_istiqlal.py              -> menguji file di folder ini
        python verify_istiqlal.py <base_url>   -> menguji situs yang sudah online
"""
from __future__ import annotations

import os
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
SCREENSHOT = os.path.join(HERE, "screenshots", "smoke_test.png")

MAX_GAP_M = 0.01      # hotspot paling jauh 1 cm dari permukaan model (tinggi model 1 m)
MIN_COLOURED = 0.05   # model putih polos menghasilkan 0%, model bertekstur jauh di atas 5%

READY = """
() => {
    const el = document.querySelector('model-viewer');
    return !!el && el.loaded && el.modelIsVisible && el.querySelectorAll('.hotspot').length > 0;
}
"""

MODEL_STATE = """
() => {
    const el = document.querySelector('model-viewer');
    return {
        exists: !!el,
        loaded: !!(el && el.loaded),
        visible: !!(el && el.modelIsVisible),
        canvas: !!(el && el.shadowRoot && el.shadowRoot.querySelector('canvas')),
    };
}
"""

# Bagian piksel model yang benar-benar berwarna. Dinding dan atap memakai foto,
# jadi kalau tekstur gagal dimuat model menjadi abu-abu/putih dan nilainya 0.
COLOURED_SHARE = """
async () => {
    const img = new Image();
    img.src = document.querySelector('model-viewer').toDataURL('image/png');
    await img.decode();
    const canvas = document.createElement('canvas');
    canvas.width = img.width;
    canvas.height = img.height;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0);
    const px = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    let model = 0, coloured = 0;
    for (let i = 0; i < px.length; i += 4) {
        if (px[i + 3] < 250) continue;   // latar transparan dan bayangan
        model += 1;
        const rgb = [px[i], px[i + 1], px[i + 2]];
        if (Math.max(...rgb) - Math.min(...rgb) > 30) coloured += 1;
    }
    return model ? coloured / model : 0;
}
"""

# Tembakkan sinar dari kamera ke titik layar tiap hotspot. Kalau hotspot menempel,
# titik pertama yang terkena di model sama dengan posisi yang tertulis di JSON.
HOTSPOT_STATE = """
() => {
    const el = document.querySelector('model-viewer');
    const box = el.getBoundingClientRect();
    return [...el.querySelectorAll('.hotspot')].map((button) => {
        const r = button.getBoundingClientRect();
        const x = r.left + r.width / 2;
        const y = r.top + r.height / 2;
        const want = button.dataset.position.split(' ').map(parseFloat);
        const hit = el.positionAndNormalFromPoint(x, y);
        return {
            slot: button.slot,
            shown: button.hasAttribute('data-visible')
                && x > box.left && x < box.right && y > box.top && y < box.bottom,
            gap: hit && Math.hypot(hit.position.x - want[0], hit.position.y - want[1],
                                   hit.position.z - want[2]),
        };
    });
}
"""

_checks = 0


def check(name, condition):
    global _checks
    status = "ok" if condition else "FAIL"
    print(f"[{status}] {name}")
    assert condition, f"gagal: {name}"
    _checks += 1


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def start_server():
    handler = partial(QuietHandler, directory=HERE)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)   # port 0 = pilih port kosong
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"


def run_checks(base_url, save_screenshot):
    page_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        page = browser.new_page(viewport={"width": 390, "height": 800})
        page.on("pageerror", lambda exc: page_errors.append(str(exc)))
        page.goto(f"{base_url}/index.html", timeout=30000)
        try:
            page.wait_for_function(READY, timeout=30000)
        except PlaywrightTimeout:
            pass   # biarkan pemeriksaan di bawah yang menyebut bagian mana yang gagal

        state = page.evaluate(MODEL_STATE)
        check("elemen model-viewer ada", state["exists"])
        check("model selesai dimuat", state["loaded"])
        check("model tampil di layar", state["visible"])
        check("kanvas WebGL dibuat di dalam model-viewer", state["canvas"])

        # Matikan animasi petunjuk geser supaya kamera diam saat hotspot diukur dan diklik.
        page.evaluate("() => { document.querySelector('model-viewer').interactionPrompt = 'none'; }")
        page.wait_for_timeout(500)

        share = page.evaluate(COLOURED_SHARE)
        check(f"model bertekstur, bukan putih polos ({share:.0%} piksel model berwarna)", share > MIN_COLOURED)

        hotspots = page.evaluate(HOTSPOT_STATE)
        check(f"5 hotspot muncul dari hotspots.json (ditemukan {len(hotspots)})", len(hotspots) == 5)
        hidden = [h["slot"] for h in hotspots if not h["shown"]]
        check(f"semua hotspot terlihat di tampilan awal (tidak terlihat: {', '.join(hidden) or 'tidak ada'})",
              not hidden)
        floating = [h["slot"] for h in hotspots if h["gap"] is None or h["gap"] > MAX_GAP_M]
        check(f"semua hotspot menempel di permukaan model (melayang: {', '.join(floating) or 'tidak ada'})",
              not floating)
        check("tombol AR ada di halaman", page.evaluate("!!document.getElementById('ar-button')"))

        if save_screenshot:
            os.makedirs(os.path.dirname(SCREENSHOT), exist_ok=True)
            page.screenshot(path=SCREENSHOT)

        page.click("button[slot='hotspot-kubah']")
        title = page.inner_text("#info-title")
        check(f"klik hotspot-kubah membuka panel info (judul '{title}')",
              page.is_visible("#info-panel") and len(title) > 0)

        # Sengaja tidak mengklik hotspot lagi: panel yang sedang terbuka harus ikut berganti bahasa.
        page.click("#lang-toggle")
        title_en = page.inner_text("#info-title")
        check(f"tombol EN/ID mengganti judul panel ('{title}' -> '{title_en}')",
              len(title_en) > 0 and title_en != title)

        page.click("#quiz-toggle")
        target = page.inner_text("#quiz-target")
        check(f"mode kuis menampilkan banner dan target ('{target}')",
              page.is_visible("#quiz-banner") and len(target) > 0)

        check(f"tidak ada error JavaScript di halaman ({len(page_errors)} error)", not page_errors)
        browser.close()


def main():
    server = None
    if len(sys.argv) > 1:
        base_url = sys.argv[1].rstrip("/")
    else:
        server, base_url = start_server()

    print(f"Menguji {base_url}/index.html\n")
    try:
        # Tangkapan layar hanya disimpan untuk pengujian lokal, supaya mengecek
        # situs yang sudah online tidak mengubah file di repo.
        run_checks(base_url, save_screenshot=server is not None)
    finally:
        if server:
            server.shutdown()

    print(f"\nALL CHECKS PASSED ({_checks} ok)")
    print("Catatan: sesi AR di HP tidak ikut diuji di sini. Coba langsung di HP; lihat README.md.")


if __name__ == "__main__":
    main()
