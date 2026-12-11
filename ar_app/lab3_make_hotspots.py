# -*- coding: utf-8 -*-
"""Lab 3, item 1(b) -- "keep the temple and write 5 new hotspots with your
own researched educational content on a different theme (record your
sources)."

Original theme (lecturer's):  candi COSMOLOGY
  Bhurloka / Bhuvarloka / Svarloka, the finial as Mount Meru.

My theme:                     candi CONSTRUCTION TECHNOLOGY & CONSERVATION
  where the stone came from, how blocks were joined without mortar, how
  reliefs were carved, and how collapsed candi are put back together
  (anastylosis) -- ending with the 1973-1983 UNESCO Borobudur campaign.

Why this theme: it is a different *kind* of knowledge from cosmology
(engineering and conservation rather than symbolism), it is verifiable
against dated public sources, and it gives the same five geometric parts a
completely new reading -- which is the point of separating the content
(hotspots.json) from the shell (index.html / app.js).

Design decisions, stated:
  * the five hotspot IDS and POSITIONS are deliberately UNCHANGED. They were
    authored in make_temple_glb.py in the same function as the geometry, so
    they cannot drift from the .glb (section 11.3's named failure mode). Only
    the educational text changes. This also means verify_ar_app.py runs
    unmodified against my version.
  * every hotspot carries a "sources" list, so a marker never has to ask
    where a claim came from. Figures that public sources disagree on are
    marked as such in the text itself rather than quietly rounded.
  * the lecturer's original cosmology content is PRESERVED, not overwritten,
    as assets/hotspots_cosmology_original.json.

Run (from ar_app/):  python lab3_make_hotspots.py
"""
from __future__ import annotations

import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
TARGET = os.path.join(ASSETS, "hotspots.json")
BACKUP = os.path.join(ASSETS, "hotspots_cosmology_original.json")

SRC_BOROBUDUR_WIKI = "en.wikipedia.org/wiki/Borobudur (accessed 2026-12-10)"
SRC_UNESCO_592 = "whc.unesco.org/en/list/592 -- Borobudur Temple Compounds, inscribed 1991, criteria (i)(ii)(vi)"
SRC_ANASTYLOSIS = "en.wikipedia.org/wiki/Anastylosis (accessed 2026-12-10)"
SRC_BRITANNICA = "britannica.com/topic/Borobudur (accessed 2026-12-10)"
SRC_TORCH = "torch.ox.ac.uk -- Oxford Research Centre in the Humanities, 'April Fakes: Bust of Queen Nefertiti' / Prambanan reconstruction dates"
SRC_HEIDELBERG = "journals.ub.uni-heidelberg.de -- Heritage journal article on Borobudur ashlar petrology (andesite/basalt, river-bed quarrying)"

# positions/normals copied verbatim from make_temple_glb.HOTSPOTS so they can
# never drift from the generated geometry.
HOTSPOTS = [
    dict(
        id="base", part="base", position=(0.12, 0.04, 0.12), normal=(0.71, 0.0, 0.71),
        name_en="Material: andesite from the river beds",
        name_id="Material: Batu Andesit dari Sungai",
        text_en=(
            "A candi of this size is solid stone, not brick. Borobudur alone is "
            "estimated to use over 1.6 million blocks of volcanic andesite (with "
            "some basalt), quarried from nearby river beds and hauled to the site. "
            "The lowest course carries every block above it, so the largest, "
            "soundest stones go here -- which is also why the base is the part "
            "that most often has to be rebuilt first."),
        text_id=(
            "Candi seukuran ini dibangun dari batu masif, bukan batu bata. "
            "Borobudur sendiri diperkirakan memakai lebih dari 1,6 juta blok batu "
            "andesit vulkanik (sebagian basal), yang diambil dari dasar sungai di "
            "sekitarnya lalu diangkut ke lokasi. Lapisan terbawah menanggung "
            "seluruh blok di atasnya, sehingga batu terbesar dan terkuat "
            "diletakkan di sini -- ini juga sebabnya bagian kaki yang paling "
            "sering harus dibangun ulang lebih dahulu."),
        sources=[SRC_BOROBUDUR_WIKI, SRC_HEIDELBERG],
    ),
    dict(
        id="body", part="body", position=(0.09, 0.12, 0.09), normal=(0.71, 0.0, 0.71),
        name_en="Joinery: no mortar at all",
        name_id="Sambungan: Tanpa Perekat Sama Sekali",
        text_en=(
            "The blocks are held together by their own weight, their shape, and "
            "friction -- no mortar, no cement. Faces were rubbed against each "
            "other until the joints closed to a very narrow line, then the stones "
            "were set dry and keyed by interlocking profiles. The engineering "
            "consequence matters: a dry-joint wall can be taken apart block by "
            "block and reassembled, which is exactly what makes the conservation "
            "method on the roof hotspot possible."),
        text_id=(
            "Blok-blok batu saling menahan hanya dengan berat sendiri, bentuknya, "
            "dan gaya gesek -- tanpa perekat, tanpa semen. Permukaan batu digosok "
            "satu terhadap yang lain sampai sambungannya menjadi garis yang sangat "
            "tipis, lalu dipasang kering dan dikunci oleh profil yang saling "
            "mengait. Konsekuensi tekniknya penting: dinding sambungan kering "
            "dapat dibongkar blok demi blok lalu dipasang kembali -- justru inilah "
            "yang memungkinkan metode konservasi pada hotspot atap."),
        sources=[SRC_BOROBUDUR_WIKI, SRC_UNESCO_592],
    ),
    dict(
        id="relief", part="relief", position=(0.05, 0.12, 0.094), normal=(0.0, 0.0, 1.0),
        name_en="Carving: the panels were cut in place",
        name_id="Pahatan: Panel Dipahat di Tempat",
        text_en=(
            "Relief panels are not applied decoration -- they are carved into the "
            "wall blocks themselves, which means the masonry had to be set first "
            "and the image cut across the finished joints afterwards. Borobudur's "
            "panels are most often counted as 2,672 in total (about 1,460 "
            "narrative plus 1,212 decorative), though published figures differ "
            "depending on what is counted; some sources say 'more than 2,600' or "
            "'nearly 3,000'. They were meant to be read in sequence while walking "
            "clockwise around each terrace."),
        text_id=(
            "Panel relief bukan hiasan yang ditempelkan -- panel dipahat langsung "
            "pada blok dinding, sehingga pasangan batu harus disusun lebih dahulu "
            "dan gambarnya dipahat melintasi sambungan yang sudah jadi. Panel "
            "Borobudur paling sering dihitung berjumlah 2.672 (sekitar 1.460 "
            "naratif ditambah 1.212 dekoratif), walaupun angka yang diterbitkan "
            "berbeda-beda tergantung apa yang dihitung; sebagian sumber menyebut "
            "'lebih dari 2.600' atau 'hampir 3.000'. Panel dimaksudkan dibaca "
            "berurutan sambil berjalan searah jarum jam mengelilingi setiap teras."),
        sources=[SRC_BOROBUDUR_WIKI, SRC_UNESCO_592, SRC_BRITANNICA],
    ),
    dict(
        id="roof", part="roof", position=(0.045, 0.27, 0.045), normal=(0.71, 0.0, 0.71),
        name_en="Conservation: anastylosis (take apart, rebuild)",
        name_id="Konservasi: Anastilosis (Bongkar, Bangun Ulang)",
        text_en=(
            "Most standing Javanese candi you can visit today were re-erected, not "
            "found intact. The method is anastylosis: every fallen block is "
            "catalogued, its original position deduced from its cut faces and "
            "carving, and the structure rebuilt from its own material, with new "
            "stone used only where a piece is missing. It was first applied at "
            "Borobudur by the Dutch engineer Theodoor van Erp between 1907 and "
            "1911; Prambanan was excavated and partly reconstructed the same way "
            "between 1911 and 1953."),
        text_id=(
            "Sebagian besar candi Jawa yang masih berdiri dan dapat dikunjungi "
            "hari ini sesungguhnya telah dibangun ulang, bukan ditemukan utuh. "
            "Metodenya adalah anastilosis: setiap blok yang runtuh didata, posisi "
            "aslinya disimpulkan dari bidang potong dan pahatannya, lalu bangunan "
            "disusun kembali dari materialnya sendiri, dengan batu baru hanya pada "
            "bagian yang hilang. Metode ini pertama diterapkan di Borobudur oleh "
            "insinyur Belanda Theodoor van Erp antara 1907 dan 1911; Prambanan "
            "diekskavasi dan direkonstruksi sebagian dengan cara yang sama antara "
            "1911 dan 1953."),
        sources=[SRC_ANASTYLOSIS, SRC_TORCH, SRC_BOROBUDUR_WIKI],
    ),
    dict(
        id="stupa", part="stupa", position=(0.0, 0.42, 0.0), normal=(0.0, 1.0, 0.0),
        name_en="The 1973-1983 rescue, and what a crown really holds",
        name_id="Penyelamatan 1973-1983, dan Apa yang Ditahan Puncak",
        text_en=(
            "The upper terraces are the hardest part to keep standing: they are "
            "the narrowest, the most exposed, and water drains through them into "
            "everything below. Between 1973 and the early 1980s the Indonesian "
            "government and UNESCO dismantled Borobudur's lower terraces almost "
            "completely, cleaned and treated the stones, and rebuilt them over a "
            "new drainage and waterproofing layer -- published end dates for the "
            "campaign vary between 1982 and 1983. The site was inscribed on the "
            "World Heritage List in 1991. Its summit carries 72 openwork stupas, "
            "each with a Buddha image inside."),
        text_id=(
            "Teras bagian atas adalah bagian yang paling sulit dipertahankan: "
            "paling sempit, paling terbuka, dan air meresap melewatinya ke seluruh "
            "bagian di bawahnya. Antara 1973 hingga awal 1980-an, Pemerintah "
            "Indonesia bersama UNESCO membongkar hampir seluruh teras bawah "
            "Borobudur, membersihkan dan merawat batunya, lalu menyusunnya kembali "
            "di atas lapisan drainase dan kedap air yang baru -- tanggal akhir "
            "kampanye yang diterbitkan bervariasi antara 1982 dan 1983. Situs ini "
            "masuk Daftar Warisan Dunia pada 1991. Puncaknya memuat 72 stupa "
            "berlubang, masing-masing berisi satu arca Buddha."),
        sources=[SRC_UNESCO_592, SRC_BRITANNICA, SRC_BOROBUDUR_WIKI],
    ),
]


def main():
    os.makedirs(ASSETS, exist_ok=True)

    if os.path.exists(TARGET) and not os.path.exists(BACKUP):
        shutil.copy2(TARGET, BACKUP)
        print(f"  preserved the lecturer's cosmology content -> "
              f"{os.path.relpath(BACKUP, HERE)}")
    elif os.path.exists(BACKUP):
        print(f"  lecturer's cosmology content already preserved at "
              f"{os.path.relpath(BACKUP, HERE)}")

    payload = {
        "model": "pusaka_temple.glb",
        "theme": "construction technology and conservation of Javanese candi",
        "theme_replaces": "the lecturer's Hindu-Buddhist cosmology theme "
                          "(preserved in hotspots_cosmology_original.json)",
        "authored_by": "Lab 3 item 1(b), Module 5 -- student-written, sourced content",
        "_comment": "Hotspot IDs, positions and normals are copied verbatim from "
                    "make_temple_glb.HOTSPOTS so they cannot drift from the "
                    "generated geometry. Only the educational text is new. "
                    "Claims describe Javanese candi in general, with Borobudur and "
                    "Prambanan named explicitly where a figure is specific to them; "
                    "the procedural model itself is not a scan of any real site.",
        "sources": sorted({s for h in HOTSPOTS for s in h["sources"]}),
        "hotspots": [{k: (list(v) if isinstance(v, tuple) else v)
                      for k, v in h.items()} for h in HOTSPOTS],
    }
    with open(TARGET, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(f"  wrote {os.path.relpath(TARGET, HERE)} "
          f"({len(HOTSPOTS)} hotspots, theme: {payload['theme']})")
    for h in HOTSPOTS:
        print(f"    - {h['id']:<7} {h['name_en']}")
    print(f"  {len(payload['sources'])} distinct sources recorded in the JSON itself")
    return payload


if __name__ == "__main__":
    main()
