# -*- coding: utf-8 -*-
"""Build LAPORAN_MODUL5.docx -- the Word report the module asks for, with every
figure embedded as an attachment.

The module's Analysis Assignment says: "Submit a structured report". This script
assembles one Word file from the Markdown that was written first, so the .docx and
the .md can never drift apart: the Markdown is the single source of truth and this
is a rendering of it.

Contents of the generated document:
  Cover page
  Part I   -- Preliminary Study (Pre-Module), Q1-Q5
  Part II  -- Lab report: Lab 1-3, Analysis Assignment A1-A5, appendices
  Part III -- Figure appendix: all 13 figures, full width, with captions

Figures are also inserted INLINE at the first "**Figure N**" reference in the text,
so the reader does not have to flip to the back.

Reads : PRELIMINARY_STUDY_MODULE5.md, LAPORAN_MODUL5.md, figures/m5_fig*.png
Writes: LAPORAN_MODUL5.docx   (nothing it reads is modified)

Run:  python make_docx_m5.py        (needs python-docx)
"""
from __future__ import annotations

import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
OUT = os.path.join(HERE, "LAPORAN_MODUL5.docx")

INK = RGBColor(0x1B, 0x28, 0x38)
ACCENT = RGBColor(0xC2, 0x41, 0x0C)
GREY = RGBColor(0x6B, 0x74, 0x80)

# figure number -> (filename, caption)
FIGURES = [
    (1, "m5_fig1_pinhole_ray.png",
     "Example E1: inverting the pinhole projection. Pixel (400,240) with f=100 px and "
     "principal point (320,240) becomes the camera-space ray (0.8, 0, -1), normalised "
     "(0.625, 0.000, -0.781)."),
    (2, "m5_fig2_volume_compositing.png",
     "Example E2: front-to-back compositing of three samples with alpha = (0.5, 0.5, 1.0). "
     "The weights (0.50, 0.25, 0.25) sum with the background weight to exactly 1.000; the "
     "final pixel is C = (0.500, 0.250, 0.250)."),
    (3, "m5_fig3_view_coverage.png",
     "Module 5 Sec. 12.3: held-out quality tracks angular COVERAGE, not view COUNT. "
     "Training PSNR stays flat across every configuration while held-out PSNR moves "
     "4.7 dB. Measured over 3 seeds x 5 held-out angles."),
    (4, "m5_fig4_volume_pipeline.png",
     "Module 5 Sec. 1.2 -- the volume-rendering pipeline, the diagram the module asks "
     "students to memorise, with the backward pass that training actually optimises."),
    (5, "m5_fig5_pusaka_pipeline.png",
     "Module 5 Sec. 1.1 -- where Module 5 sits in the Pusaka3D pipeline, from Module 1 "
     "through to the capstone."),
    (6, "m5_fig6_activations.png",
     "Preliminary Study Q3b: softplus and sigmoid with their derivatives. Softplus keeps "
     "density positive with a derivative that never reaches zero; sigmoid keeps colour "
     "inside [0,1]."),
    (7, "m5_fig7_alpha_vs_sigma.png",
     "Preliminary Study Q2a: alpha = 1 - exp(-sigma*delta) saturates. Density is "
     "unbounded, opacity is not -- which is why the density, not the opacity, is what "
     "gets stored."),
    (8, "m5_fig8_gradient_sabotage.png",
     "Lab 2 item 2: six deliberate sabotages of the hand-derived backward pass, measured "
     "against the finite-difference noise floor. Five are caught by eight orders of "
     "magnitude; the sixth is not, which exposes a real gap in tests.py."),
    (9, "m5_fig9_lab3_visibility.png",
     "Lab 3 item 2: hotspot visibility measured in a real browser over 24 azimuths x 3 "
     "polar angles (72 camera poses). Filled = visible, hollow = hidden."),
    (10, "m5_fig10_lab2_scene.png",
     "Lab 2 item 1: the toy scene in the xy plane, before and after adding my own "
     "off-axis block."),
    (11, "m5_fig11_fit_novel_view.png",
     "fit_nerf_toy.py: a held-out novel view after fitting. Train PSNR 20.69 dB vs "
     "novel-view PSNR 14.44 dB."),
    (12, "m5_fig12_bug_vs_fixed.png",
     "nerf_bug.py: the 2-view run fits its training views BETTER (21.03 dB) yet "
     "reconstructs the held-out view WORSE (9.30 dB) than the 8-view run. The diagnosis "
     "is a data bug, not a code bug."),
    (13, "m5_fig13_lab2_my_scene.png",
     "Lab 2 item 1: the same fitting pipeline run on my own modified scene."),
]
FIG_BY_NUM = {n: (f, c) for n, f, c in FIGURES}


# ---------------------------------------------------------------------------
# low-level helpers
# ---------------------------------------------------------------------------

def set_cell_bg(cell, hex_colour):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_colour)
    tcPr.append(shd)


# --- LaTeX -> readable plain text --------------------------------------------
# The Markdown uses a small, bounded set of inline maths. Word cannot render
# LaTeX, and leaving "$\sigma$" on the page would be worse than converting it,
# so the few commands actually used are mapped to Unicode. Anything unmapped is
# left exactly as written rather than silently mangled.
_GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ",
    "epsilon": "ε", "varepsilon": "ε", "theta": "θ",
    "lambda": "λ", "mu": "μ", "sigma": "σ", "tau": "τ",
    "phi": "φ", "psi": "ψ", "omega": "ω", "Sigma": "Σ",
    "Delta": "Δ", "Omega": "Ω", "pi": "π",
}
_SYM = {
    "times": "×", "cdot": "·", "in": "∈", "le": "≤",
    "ge": "≥", "ll": "≪", "gg": "≫", "gtrsim": "≳",
    "lesssim": "≲", "approx": "≈", "neq": "≠",
    "partial": "∂", "sum": "Σ", "prod": "∏", "infty": "∞",
    "to": "→", "rightarrow": "→", "Rightarrow": "⇒",
    "leftarrow": "←", "pm": "±", "degree": "°", "ldots": "…",
    "dots": "…", "cdots": "⋯", "prime": "′",
}
_SUP = str.maketrans("0123456789+-=()n", "⁰¹²³⁴⁵"
                                         "⁶⁷⁸⁹⁺⁻"
                                         "⁼⁽⁾ⁿ")
_SUB = str.maketrans("0123456789+-=()aeoxhklmnpstiruvj",
                     "₀₁₂₃₄₅₆₇₈₉"
                     "₊₋₌₍₎ₐₑₒₓₕ"
                     "ₖₗₘₙₚₛₜ"
                     "ᵢᵣᵤᵥⱼ")


def _brace(s, i):
    """Return (content, index_after) for a {...} group starting at s[i] == '{'."""
    depth, j = 0, i
    while j < len(s):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def detex(t):
    """Convert the inline LaTeX actually used in these documents to plain text."""
    if "$" not in t and "\\" not in t:
        return t

    def wrap(s):
        """Parenthesise a fraction part only when it is not already atomic."""
        return s if re.fullmatch(r"[A-Za-z0-9.\u0080-￿]{1,3}", s) else f"({s})"

    def convert(m):
        body = m.group(1)
        out, i = "", 0
        after_cmd = False          # previous token was a \command with no braces
        while i < len(body):
            ch = body[i]
            # "\mathbf d" must render "d", not " d": a brace-less command eats the
            # one space separating it from its argument.
            if after_cmd and ch == " " and body[i + 1:i + 2].isalnum():
                i += 1
                after_cmd = False
                continue
            after_cmd = False
            if ch == "\\":
                j = i + 1
                while j < len(body) and body[j].isalpha():
                    j += 1
                name = body[i + 1:j]
                if not name:                      # \, \; \! -> thin space
                    out += "" if body[j:j + 1] in ("!",) else " "
                    i = j + 1
                    continue
                rest = body[j:]
                if name in ("frac", "tfrac", "dfrac") and rest.startswith("{"):
                    num, k = _brace(body, j)
                    den, k2 = (_brace(body, k) if body[k:k + 1] == "{" else ("", k))
                    out += wrap(convert_str(num)) + "/" + wrap(convert_str(den))
                    i = k2
                    continue
                if name == "sqrt" and rest.startswith("{"):
                    inner, k = _brace(body, j)
                    out += "√(" + convert_str(inner) + ")"
                    i = k
                    continue
                if name in ("mathbf", "mathrm", "text", "texttt", "mathit",
                            "operatorname", "mathcal", "boldsymbol"):
                    if rest.startswith("{"):
                        inner, k = _brace(body, j)
                        out += convert_str(inner)
                        i = k
                    else:
                        i = j
                        after_cmd = True
                    continue
                if name == "hat":
                    if rest.startswith("{"):
                        inner, k = _brace(body, j)
                        out += convert_str(inner) + "̂"
                        i = k
                    else:
                        out += body[j:j + 1] + "̂"
                        i = j + 1
                    continue
                if name in ("quad", "qquad"):
                    out += "   "
                    i = j
                    continue
                if name in ("left", "right", "displaystyle", "limits"):
                    i = j
                    continue
                if name in _GREEK:
                    out += _GREEK[name]; i = j; after_cmd = True; continue
                if name in _SYM:
                    out += _SYM[name]; i = j; after_cmd = True; continue
                out += "\\" + name              # unknown: leave as written
                i = j
                continue
            if ch in "_^":
                table = _SUB if ch == "_" else _SUP
                if body[i + 1:i + 2] == "{":
                    inner, k = _brace(body, i + 1)
                    conv = convert_str(inner)
                    if all(c in table or c == 32 for c in map(ord, conv)):
                        out += conv.translate(table)
                    elif re.fullmatch(r"[A-Za-z0-9]+", conv):
                        out += ch + conv
                    else:
                        out += ch + "(" + conv + ")"
                    i = k
                else:
                    c = body[i + 1:i + 2]
                    out += (c.translate(table) if ord(c or " ") in table
                            else ch + c)
                    i = i + 2
                continue
            out += ch
            i += 1
        return out

    def convert_str(s):
        return convert(re.match(r"(?s)(.*)", s))

    return re.sub(r"\$([^$\n]*?)\$", convert, t)


LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
AUTOLINK = re.compile(r"<(https?://[^>\s]+)>")
CODE_RE = re.compile(r"`([^`]+)`")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*", re.S)
ITAL_RE = re.compile(r"(?<!\*)\*([^*\n]+?)\*(?!\*)")


SENTINEL = "\x00"
_SLOT = re.compile(r"\x00(\d+)\x00")


def _emit_text(par, text, size, bold, italic, spans):
    """Leaf emitter. Restores masked code spans and renders [text](url) links."""
    if not text:
        return
    pos = 0
    for m in _SLOT.finditer(text):
        if m.start() > pos:
            _emit_links(par, text[pos:m.start()], size, bold, italic)
        r = par.add_run(spans[int(m.group(1))])
        r.font.name = "Consolas"
        r.font.size = Pt(size - 1.2)
        r.font.color.rgb = ACCENT
        r.bold, r.italic = bold, italic
        pos = m.end()
    if pos < len(text):
        _emit_links(par, text[pos:], size, bold, italic)


def _emit_links(par, text, size, bold, italic):
    # A Markdown autolink, <https://...>, has no label, so LINK does not match it and
    # the angle brackets would print literally. Rewrite it as a label-equals-URL link
    # and suppress the trailing " <url>" that labelled links get.
    text = AUTOLINK.sub(lambda m: f"[{m.group(1)}]({m.group(1)})", text)
    pos = 0
    for m in LINK.finditer(text):
        if m.start() > pos:
            r = par.add_run(text[pos:m.start()])
            r.bold, r.italic = bold, italic
            r.font.size = Pt(size)
        r = par.add_run(m.group(1))
        r.bold, r.italic = bold, italic
        r.font.size = Pt(size)
        url = m.group(2)
        if url.startswith("http") and url == m.group(1):
            r.underline = True
            r.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)
        elif url.startswith("http"):
            r.underline = True
            r.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)
            u = par.add_run(f" <{url}>")
            u.font.size = Pt(size - 2.5)
            u.font.color.rgb = GREY
        pos = m.end()
    if pos < len(text):
        r = par.add_run(text[pos:])
        r.bold, r.italic = bold, italic
        r.font.size = Pt(size)


def _ital(par, text, size, bold, italic, spans):
    pos = 0
    for m in ITAL_RE.finditer(text):
        if m.start() > pos:
            _emit_text(par, text[pos:m.start()], size, bold, italic, spans)
        _ital(par, m.group(1), size, bold, True, spans)
        pos = m.end()
    if pos < len(text):
        _emit_text(par, text[pos:], size, bold, italic, spans)


def _boldpass(par, text, size, bold, italic, spans):
    pos = 0
    for m in BOLD_RE.finditer(text):
        if m.start() > pos:
            _ital(par, text[pos:m.start()], size, bold, italic, spans)
        _ital(par, m.group(1), size, True, italic, spans)
        pos = m.end()
    if pos < len(text):
        _ital(par, text[pos:], size, bold, italic, spans)


def add_runs(par, text, base_size=10.5):
    """Render inline markdown: **bold**, *italic*, `code`, [link](url), $maths$.

    Code spans are masked out FIRST so that (a) ** or * inside code is never
    mistaken for markup, and (b) `code` inside **bold** still leaves the bold
    markers adjacent, which they would not be if code were consumed first.
    """
    spans = []

    def mask(m):
        spans.append(m.group(1))
        return f"{SENTINEL}{len(spans) - 1}{SENTINEL}"

    masked = CODE_RE.sub(mask, text)
    _boldpass(par, detex(masked), base_size, False, False, spans)
    return par


def add_code(doc, lines):
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.left_indent = Inches(0.28)
    pf.space_before = Pt(5); pf.space_after = Pt(7)
    pf.line_spacing = 1.0
    r = par.add_run("\n".join(lines))
    r.font.name = "Consolas"; r.font.size = Pt(8.6)
    r.font.color.rgb = INK
    pPr = par._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    el = OxmlElement("w:left")
    el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "18")
    el.set(qn("w:space"), "6"); el.set(qn("w:color"), "C2410C")
    borders.append(el)
    pPr.append(borders)
    return par


def add_figure(doc, num, width=6.3):
    """Insert figure `num` with its caption."""
    if num not in FIG_BY_NUM:
        return
    fname, caption = FIG_BY_NUM[num]
    path = os.path.join(FIG, fname)
    if not os.path.exists(path):
        print(f"  WARNING: {fname} missing -- figure {num} not embedded")
        return
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(path, width=Inches(width))
    cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(13)
    r = cap.add_run(f"Figure {num}. ")
    r.bold = True; r.font.size = Pt(8.6); r.font.color.rgb = ACCENT
    r2 = cap.add_run(caption)
    r2.font.size = Pt(8.6); r2.font.color.rgb = GREY
    r2.italic = True


# ---------------------------------------------------------------------------
# markdown -> docx
# ---------------------------------------------------------------------------

ROW = re.compile(r"^\s*\|(.+)\|\s*$")
SEP = re.compile(r"^\s*\|[\s:|-]+\|\s*$")


def split_row(line):
    inner = ROW.match(line).group(1)
    out, cur, esc = [], "", False
    for ch in inner:
        if esc:
            cur += ch; esc = False
        elif ch == "\\":
            esc = True
        elif ch == "|":
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out


def add_table(doc, rows):
    header, body = rows[0], rows[1:]
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        add_runs(c.paragraphs[0], h, base_size=8.8)
        for r in c.paragraphs[0].runs:
            r.bold = True
        set_cell_bg(c, "E8EDF3")
    for row in body:
        cells = t.add_row().cells
        for i in range(len(header)):
            cells[i].text = ""
            val = row[i] if i < len(row) else ""
            add_runs(cells[i].paragraphs[0], val, base_size=8.8)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def render_markdown(doc, md, heading_offset=0, inline_figures=True):
    """Render a Markdown string into `doc`. Figures are inserted at the first
    '**Figure N**' mention when inline_figures is True."""
    lines = md.split("\n")
    i = 0
    seen = set()
    in_code = False
    code_buf = []
    table_buf = []

    def flush_table():
        if table_buf:
            add_table(doc, list(table_buf))
            table_buf.clear()

    while i < len(lines):
        line = lines[i].rstrip()

        # fenced code
        if line.lstrip().startswith("```"):
            if in_code:
                add_code(doc, code_buf); code_buf = []; in_code = False
            else:
                flush_table(); in_code = True
            i += 1; continue
        if in_code:
            code_buf.append(lines[i]); i += 1; continue

        # tables
        if ROW.match(line):
            if SEP.match(line):
                i += 1; continue
            table_buf.append(split_row(line)); i += 1; continue
        flush_table()

        if not line.strip():
            i += 1; continue

        # horizontal rule
        if re.fullmatch(r"-{3,}|\*{3,}|_{3,}", line.strip()):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            pPr = p._p.get_or_add_pPr()
            b = OxmlElement("w:pBdr"); el = OxmlElement("w:bottom")
            el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "6")
            el.set(qn("w:space"), "1"); el.set(qn("w:color"), "C8CFD6")
            b.append(el); pPr.append(b)
            i += 1; continue

        # headings
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            lvl = min(len(m.group(1)) + heading_offset, 9)
            txt = m.group(2).strip()
            h = doc.add_heading("", level=lvl)
            size = {1: 19.0, 2: 14.5, 3: 12.0, 4: 11.0}.get(lvl, 10.5)
            add_runs(h, txt, base_size=size)
            for r in h.runs:
                r.font.color.rgb = ACCENT if lvl <= 2 else INK
                r.bold = True
                if r.font.name == "Consolas":
                    r.font.size = Pt(size - 1.5)
            hf = h.paragraph_format
            hf.space_before = Pt(16 if lvl == 1 else 12 if lvl == 2 else 9)
            hf.space_after = Pt(5)
            hf.keep_with_next = True
            i += 1; continue

        # blockquote
        if line.lstrip().startswith(">"):
            buf = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            text = " ".join(x.strip() for x in buf if x.strip())
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Inches(0.3); pf.space_before = Pt(4)
            pf.space_after = Pt(7); pf.line_spacing = 1.5
            add_runs(p, text, base_size=10)
            for r in p.runs:
                if r.font.name != "Consolas":
                    r.font.color.rgb = RGBColor(0x33, 0x3D, 0x4A)
            pPr = p._p.get_or_add_pPr()
            b = OxmlElement("w:pBdr"); el = OxmlElement("w:left")
            el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "18")
            el.set(qn("w:space"), "8"); el.set(qn("w:color"), "C2410C")
            b.append(el); pPr.append(b)
            if inline_figures:
                for n in sorted({int(x) for x in re.findall(r"Figure\s+(\d+)", text)}):
                    if n not in seen:
                        seen.add(n); add_figure(doc, n)
            continue

        # lists
        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if m:
            indent, marker, txt = m.group(1), m.group(2), m.group(3)
            # fold continuation lines
            while (i + 1 < len(lines) and lines[i + 1].strip()
                   and not re.match(r"^\s*([-*+]|\d+\.)\s+", lines[i + 1])
                   and not re.match(r"^\s*#", lines[i + 1])
                   and not lines[i + 1].lstrip().startswith(("```", ">", "|"))
                   and lines[i + 1].startswith(" ")):
                txt += " " + lines[i + 1].strip(); i += 1
            # Word's automatic "List Number" style continues ONE list across the
            # whole document, which turned "3." into "33.". The Markdown already
            # states the number it wants, so emit that literal marker instead and
            # indent by hand -- the numbering can then never drift from the source.
            lvl = min(len(indent) // 2, 2)
            bullet = "•" if lvl == 0 else ("◦" if lvl == 1 else "–")
            label = marker if marker[0].isdigit() else bullet
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Inches(0.33 + 0.28 * lvl)
            pf.first_line_indent = Inches(-0.25)
            pf.space_after = Pt(3)
            pf.line_spacing = 1.5
            r = p.add_run(label + " " * (1 if marker[0].isdigit() else 2))
            r.font.size = Pt(10.5)
            if marker[0].isdigit():
                r.bold = True
            add_runs(p, txt)
            i += 1; continue

        # ordinary paragraph: fold soft-wrapped lines
        buf = [line]
        while (i + 1 < len(lines) and lines[i + 1].strip()
               and not re.match(r"^\s*(#|[-*+]\s|\d+\.\s|>)", lines[i + 1])
               and not lines[i + 1].lstrip().startswith("```")
               and not ROW.match(lines[i + 1].rstrip())
               and not re.fullmatch(r"-{3,}", lines[i + 1].strip())):
            i += 1; buf.append(lines[i].strip())
        text = " ".join(buf)
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(7)
        p.paragraph_format.line_spacing = 1.5
        # Left-aligned, not justified: these paragraphs carry long unbreakable
        # tokens (URLs, `code` spans), and justification stretches the spaces
        # around them into rivers.
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_runs(p, text)
        if inline_figures:
            for n in sorted({int(x) for x in re.findall(r"\*\*Figure\s+(\d+)\*\*", text)}):
                if n not in seen:
                    seen.add(n); add_figure(doc, n)
        i += 1

    if in_code and code_buf:
        add_code(doc, code_buf)
    flush_table()
    return seen


# ---------------------------------------------------------------------------
# document assembly
# ---------------------------------------------------------------------------

def base_style(doc):
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    st.font.color.rgb = INK
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.space_after = Pt(7)
    for s in doc.sections:
        s.left_margin = s.right_margin = Inches(0.85)
        s.top_margin = s.bottom_margin = Inches(0.8)


def add_page_numbers(doc):
    for section in doc.sections:
        p = section.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin")
        instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
        instr.text = " PAGE "
        end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
        for el in (begin, instr, end):
            r._r.append(el)
        r.font.size = Pt(8.5); r.font.color.rgb = GREY


def cover(doc):
    for _ in range(4):
        doc.add_paragraph()
    t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("LAPORAN PRAKTIKUM MODUL 5")
    r.bold = True; r.font.size = Pt(23); r.font.color.rgb = ACCENT

    s = doc.add_paragraph(); s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = s.add_run("AI Graphics — NeRF, World Models & AR")
    r.font.size = Pt(15); r.font.color.rgb = INK

    s2 = doc.add_paragraph(); s2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = s2.add_run("Praktikum Grafika Komputer")
    r.font.size = Pt(12); r.font.color.rgb = GREY

    doc.add_paragraph()
    line = doc.add_paragraph(); line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = line.add_run("Pinhole ray generation  ·  Volume rendering  ·  "
                     "A from-scratch differentiable renderer  ·  "
                     "WebXR / <model-viewer>")
    r.font.size = Pt(9.5); r.italic = True; r.font.color.rgb = GREY

    for _ in range(3):
        doc.add_paragraph()

    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k, v in [
        ("Isi dokumen", "Bagian I Studi Pendahuluan (Q1–Q5) · Bagian II Laporan "
                        "Lab 1–3 dan Analysis Assignment A1–A5 · "
                        "Bagian III Lampiran 13 gambar"),
        ("Lab yang dinilai", "3 (§14.1, §14.2, §14.3). Modul tidak memuat "
                             "Lab 4; bagian setelah Lab 3 adalah Optional Extension Labs "
                             "yang dinyatakan sendiri tidak dinilai."),
        ("Verifikasi", "Setiap angka direproduksi dua kali: di folder kerja, lalu diulang "
                       "pada clone bersih dengan venv baru (NumPy 2.4.6). tests.py 17 ok; "
                       "verify_ar_app.py 10 ok; pusaka_temple.glb byte-identical "
                       "(sha256 71f19e78…, 9604 B)."),
        ("Belum dikerjakan", "Lab 3 butir 3 (publikasi GitHub Pages) — memerlukan "
                             "akun dan nama repositori dari pemilik. Uji AR pada "
                             "perangkat fisik juga tidak dilakukan; Chromium headless "
                             "melaporkan canActivateAR = false. Keduanya dinyatakan "
                             "terbuka, bukan disembunyikan."),
        ("Sumber kebenaran", "Dokumen Word ini dirender dari PRELIMINARY_STUDY_MODULE5.md "
                             "dan LAPORAN_MODUL5.md oleh make_docx_m5.py, sehingga isinya "
                             "tidak dapat berbeda dari berkas Markdown-nya."),
    ]:
        cells = t.add_row().cells
        cells[0].text = ""
        rr = cells[0].paragraphs[0].add_run(k)
        rr.bold = True; rr.font.size = Pt(9); rr.font.color.rgb = ACCENT
        set_cell_bg(cells[0], "F7F3EF")
        cells[1].text = ""
        add_runs(cells[1].paragraphs[0], v, base_size=9)
    for row in t.rows:
        row.cells[0].width = Inches(1.5)
        row.cells[1].width = Inches(5.2)

    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def part_title(doc, roman, title, blurb):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(120)
    r = p.add_run(f"BAGIAN {roman}")
    r.bold = True; r.font.size = Pt(13); r.font.color.rgb = GREY
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p2.add_run(title)
    r.bold = True; r.font.size = Pt(19); r.font.color.rgb = ACCENT
    p3 = doc.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p3.add_run(blurb)
    r.font.size = Pt(10); r.italic = True; r.font.color.rgb = GREY
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def read(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        print(f"  ERROR: {name} not found")
        return None
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def main():
    missing = [f for _, f, _ in FIGURES if not os.path.exists(os.path.join(FIG, f))]
    if missing:
        print("Figures missing -- run `python make_figures_m5.py` first:")
        for m in missing:
            print("   ", m)
        return 1

    doc = Document()
    base_style(doc)
    add_page_numbers(doc)
    cover(doc)

    # ---- Part I -----------------------------------------------------------
    part_title(doc, "I", "Studi Pendahuluan (Pre-Module)",
               "Module 5 §4 — Q1 Ray generation · Q2 Volume rendering "
               "· Q3 Differentiable rendering · Q4 Provenance & consent "
               "· Q5 AR basics")
    pre = read("PRELIMINARY_STUDY_MODULE5.md")
    if pre is None:
        return 1
    render_markdown(doc, pre, heading_offset=0, inline_figures=True)

    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---- Part II ----------------------------------------------------------
    part_title(doc, "II", "Laporan Lab & Analysis Assignment",
               "Module 5 §14.1–14.3 dan §15 — Lab 1, Lab 2, Lab 3, "
               "A1–A5, beserta tiga lampiran")
    rep = read("LAPORAN_MODUL5.md")
    if rep is None:
        return 1
    render_markdown(doc, rep, heading_offset=0, inline_figures=True)

    # ---- Part III ---------------------------------------------------------
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    part_title(doc, "III", "Lampiran Gambar",
               "Ketiga belas gambar, ukuran penuh. Semuanya dibangun ulang oleh "
               "make_figures_m5.py dan tersedia juga sebagai PDF vektor di figures/.")
    for num, fname, _cap in FIGURES:
        add_figure(doc, num, width=6.6)
        src = doc.add_paragraph(); src.alignment = WD_ALIGN_PARAGRAPH.CENTER
        src.paragraph_format.space_after = Pt(18)
        r = src.add_run(f"figures/{fname}   ·   figures/{fname[:-4]}.pdf")
        r.font.name = "Consolas"; r.font.size = Pt(7.6); r.font.color.rgb = GREY

    doc.save(OUT)
    size = os.path.getsize(OUT)
    print(f"wrote {os.path.relpath(OUT, HERE)}  ({size/1024:.0f} KB, "
          f"{len(FIGURES)} figures embedded inline + in the appendix)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
