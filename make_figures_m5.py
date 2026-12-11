# -*- coding: utf-8 -*-
"""Rebuild every figure Module 5 refers to, plus the diagrams its Preliminary
Study asks students to draw.

Why this file exists: README.md's "Verified" table references
`../../figures/make_figures_m5.py`, which writes m5_fig1_pinhole_ray.pdf,
m5_fig2_volume_compositing.pdf and m5_fig3_view_coverage.pdf -- but that
folder is NOT present in the material handed out. Rather than cite figures
nobody can see, this script regenerates them from the same numbers the code
actually produces, and adds the diagrams the Preliminary Study requires
("diagrams, small worked examples") and the evidence plots for my own labs.

Every figure is written as BOTH .png (for the Word report) and .pdf (vector,
for print). Output: figures/

Run: python make_figures_m5.py
"""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

INK = "#1b2838"
ACCENT = "#c2410c"
BLUE = "#1d4ed8"
GREY = "#8a94a0"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": INK, "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.titlesize": 10, "figure.dpi": 150,
})

_written = []


def save(fig, name, caption):
    for ext in ("png", "pdf"):
        p = os.path.join(FIG, f"{name}.{ext}")
        fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    _written.append((name, caption))
    print(f"  wrote figures/{name}.png + .pdf   -- {caption}")


# ===========================================================================
# FIGURE 1 -- the pinhole ray (Example E1), drawn to scale
# ===========================================================================

def fig1_pinhole_ray():
    fig, (ax, axr) = plt.subplots(1, 2, figsize=(11.4, 4.8),
                                  gridspec_kw={"width_ratios": [1.0, 1.15]})
    fig.subplots_adjust(wspace=0.28)

    # ---- left: the image plane, in pixels -------------------------------
    ax.add_patch(Rectangle((0, 0), 640, 480, fc="#eef2f7", ec=INK, lw=1.2))
    ax.axhline(240, color=GREY, lw=0.8, ls=":")
    ax.axvline(320, color=GREY, lw=0.8, ls=":")
    ax.plot(320, 240, "o", color=INK, ms=6)
    ax.annotate("principal point" + "\n" + "$(c_x,c_y)=(320,240)$", (320, 240),
                xytext=(110, 400), fontsize=8,
                arrowprops=dict(arrowstyle="->", color=INK, lw=0.8))
    ax.plot(400, 240, "o", color=ACCENT, ms=8)
    ax.annotate("pixel $(u,v)=(400,240)$", (400, 240), xytext=(360, 110),
                fontsize=8, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))
    ax.annotate("", xy=(400, 213), xytext=(320, 213),
                arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.4))
    ax.text(360, 200, "$u-c_x = 80$ px", ha="center", fontsize=8, color=ACCENT)
    ax.set_xlim(-30, 670); ax.set_ylim(500, -10)
    ax.set_xlabel("u  (pixel column)")
    ax.set_ylabel("v  (pixel row - grows downward)")
    ax.set_title("(a) image plane: the pixel we invert", loc="left", pad=10)

    # ---- right: camera space, the ray ------------------------------------
    f = 1.0
    axr.plot([-1.75, 1.95], [0, 0], color=GREY, lw=1.0, zorder=1)
    axr.text(1.80, 0.09, "$+x$", fontsize=8, color=GREY)
    axr.plot([0, 0], [0.30, -1.95], color=GREY, lw=1.0, zorder=1)
    axr.text(0.05, -1.90, "$-z$ (viewing axis)", fontsize=8, color=GREY)

    axr.plot([-1.6, 1.6], [-f, -f], color=INK, lw=1.8, zorder=2)
    axr.text(-1.58, -f + 0.10, "image plane,  $z=-1$", fontsize=8)

    axr.plot([0], [0], "o", color=INK, ms=9, zorder=5)
    axr.text(-1.00, -0.13, "camera origin $o$", fontsize=8.5, ha="center")

    dx, dz = 0.8, -1.0
    axr.annotate("", xy=(dx, dz), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=2.6), zorder=4)
    axr.plot([dx, dx], [0, dz], color=ACCENT, lw=0.9, ls=":", zorder=3)
    axr.plot(dx, dz, "o", color=ACCENT, ms=8, zorder=5)
    axr.annotate("", xy=(0.8, 0.22), xytext=(0.0, 0.22),
                 arrowprops=dict(arrowstyle="<->", color=ACCENT, lw=1.2))
    axr.text(0.40, 0.31, r"$x=\frac{u-c_x}{f}=\frac{80}{100}=0.8$",
             fontsize=9, color=ACCENT, ha="center")
    axr.text(0.90, -1.06, r"$\mathbf{d}_{cam}=(0.8,\ 0,\ -1)$",
             fontsize=9.5, color=ACCENT, va="top")

    n = np.hypot(dx, dz)
    axr.annotate("", xy=(dx / n, dz / n), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2.2), zorder=4)
    axr.plot(dx / n, dz / n, "o", color=BLUE, ms=7, zorder=5)
    axr.text(0.36, -0.72, r"$\hat{\mathbf{d}}$", fontsize=12, color=BLUE)
    axr.text(-1.72, -1.44, r"$\hat{\mathbf{d}}=(0.625,\ 0,\ -0.781)$",
             fontsize=9.5, color=BLUE)
    axr.text(-1.72, -1.70, r"$|\mathbf{d}|=\sqrt{0.8^2+1^2}=\sqrt{1.64}=1.2806$",
             fontsize=9)

    th = np.linspace(-np.pi / 2, np.arctan2(dz, dx), 60)
    axr.plot(0.30 * np.cos(th), 0.30 * np.sin(th), color=GREY, lw=0.9)
    axr.text(-0.36, -0.42, r"$38.7^\circ$", fontsize=8.5, color=GREY)

    axr.set_xlim(-1.85, 2.05); axr.set_ylim(-2.05, 0.66)
    axr.set_aspect("equal"); axr.set_xticks([]); axr.set_yticks([])
    for sp in axr.spines.values():
        sp.set_visible(False)
    axr.set_title("(b) camera space: the ray that pixel came from", loc="left", pad=10)

    fig.suptitle("Figure 1 - Example E1: inverting the pinhole projection "
                 "($f=100$ px, principal point $(320,240)$, pixel $(400,240)$)",
                 fontsize=11, y=1.04)
    fig.text(0.5, -0.06,
             "The v axis is drawn flipped (row 0 at the top) because image rows grow DOWNWARD while "
             "camera-space $y$ grows upward. That single sign" + "\n" +
             "difference is the whole reason the formula reads $y=-(v-c_y)/f$; omitting it renders "
             "every image upside down.",
             ha="center", fontsize=8.2, color=GREY)
    save(fig, "m5_fig1_pinhole_ray", "E1: pixel -> camera-space ray, drawn to scale")


# ===========================================================================
# FIGURE 2 -- volume compositing (Example E2)
# ===========================================================================

def fig2_volume_compositing():
    alphas = np.array([0.5, 0.5, 1.0])
    cols = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    names = ["sample 1 (red)", "sample 2 (green)", "sample 3 (blue)"]
    T, w = np.empty(3), np.empty(3)
    t = 1.0
    for i in range(3):
        T[i] = t; w[i] = t * alphas[i]; t *= (1 - alphas[i])
    bg = t
    final = (w[:, None] * np.array(cols)).sum(0)

    fig = plt.figure(figsize=(11.0, 4.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.55, 0.80, 0.80], wspace=0.46)

    # (a) the ray with 3 samples
    ax = fig.add_subplot(gs[0])
    ax.plot([0, 4.3], [0, 0], color=INK, lw=1.4, zorder=1)
    ax.plot(0, 0, "o", color=INK, ms=8); ax.text(-0.1, 0.30, "camera $o$", fontsize=8)
    ax.annotate("", xy=(4.5, 0), xytext=(4.2, 0),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
    ax.text(4.35, 0.22, "$t$", fontsize=9)
    for i, x in enumerate([1.1, 2.2, 3.3]):
        ax.plot(x, 0, "o", color=cols[i], ms=18, mec=INK, mew=1.1, zorder=3)
        ax.text(x, 0.42, names[i].split()[1] + " " + names[i].split()[2], ha="center", fontsize=8)
        ax.text(x, -0.40, f"$\\alpha_{i+1}={alphas[i]:.1f}$", ha="center", fontsize=8.5)
        ax.text(x, -0.72, f"$T_{i+1}={T[i]:.2f}$", ha="center", fontsize=8, color=GREY)
        ax.text(x, -1.02, f"$w_{i+1}={w[i]:.2f}$", ha="center", fontsize=8.5, color=ACCENT)
    ax.add_patch(Rectangle((3.10, -0.20), 0.40, 0.40, fc="none", ec=INK, lw=1.6, ls="--"))
    ax.annotate("hard surface: $\\alpha_3=1$, so\nnothing behind it contributes",
                xy=(3.50, 0.14), xytext=(4.05, 0.74), fontsize=7.6, ha="center",
                arrowprops=dict(arrowstyle="->", color=INK, lw=0.8))
    ax.set_xlim(-0.5, 5.4); ax.set_ylim(-1.35, 1.10)
    ax.axis("off")
    ax.set_title("(a) three samples along one ray", loc="left")

    # (b) stacked weights
    ax2 = fig.add_subplot(gs[1])
    bottom = 0.0
    for i in range(3):
        ax2.bar(0, w[i], bottom=bottom, width=0.5, color=cols[i], ec=INK, lw=1.0)
        ax2.text(0, bottom + w[i] / 2, f"$w_{i+1}$={w[i]:.2f}", ha="center",
                 va="center", fontsize=9,
                 color="white" if i != 1 else INK, fontweight="bold")
        bottom += w[i]
    ax2.axhline(1.0, color=ACCENT, lw=1.4, ls="--")
    ax2.text(0.0, 1.095, "weights + background", ha="center", fontsize=8, color=ACCENT)
    ax2.text(0.0, 1.035, f"$= {w.sum():.2f} + {bg:.2f} = 1.000$", ha="center",
             fontsize=9, color=ACCENT, fontweight="bold")
    ax2.text(0.0, -0.105, f"background weight $={bg:.2f}$:\nnothing gets past sample 3",
             ha="center", va="top", fontsize=7.6, color=GREY)
    ax2.set_ylim(0, 1.18); ax2.set_xlim(-0.55, 0.55)
    ax2.set_xticks([]); ax2.set_ylabel("compositing weight $w_i = T_i\\,\\alpha_i$")
    ax2.set_title("(b) the weights are a true average", loc="left")

    # (c) the resulting colour
    ax3 = fig.add_subplot(gs[2])
    for i, (c, lab) in enumerate(zip(cols, "RGB")):
        ax3.add_patch(Rectangle((0.04 + i * 0.32, 0.80), 0.24, 0.10,
                                fc=c, ec=INK, lw=0.8))
        ax3.text(0.16 + i * 0.32, 0.735, f"${lab}\\times{w[i]:.2f}$",
                 ha="center", fontsize=8)
    ax3.annotate("", xy=(0.5, 0.58), xytext=(0.5, 0.69),
                 arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.4))
    ax3.text(0.56, 0.625, "sum", fontsize=7.8, color=GREY, va="center")
    ax3.add_patch(Rectangle((0.04, 0.14), 0.88, 0.42, fc=tuple(final), ec=INK, lw=1.4))
    ax3.text(0.5, 0.045, f"$C=({final[0]:.3f},\\ {final[1]:.3f},\\ {final[2]:.3f})$",
             ha="center", fontsize=9.5)
    ax3.set_xlim(0, 1); ax3.set_ylim(0, 1); ax3.axis("off")
    ax3.set_title("(c) final pixel", loc="left")

    fig.suptitle("Figure 2 — Example E2: front-to-back compositing, "
                 r"$\alpha_i = 1-e^{-\sigma_i\delta_i}$,  $T_i=\prod_{j<i}(1-\alpha_j)$,"
                 r"  $C=\sum_i T_i\alpha_i c_i$", fontsize=10, y=1.03)
    save(fig, "m5_fig2_volume_compositing", "E2: alpha/transmittance/weights -> one pixel")


# ===========================================================================
# FIGURE 3 -- view coverage beats view count (Lab 2 item 4B + nerf_bug.py)
# ===========================================================================

# label, n views, angular spread (deg), train PSNR, novel mean, sigma
COVERAGE = [
    ("[0, 20]  (the bug)",      2,  20, 21.03,  9.38, 0.18),
    ("[0, 20, 10]",             3,  20, 21.07,  9.79, 0.42),
    ("[0, 20, 40]",             3,  40, 19.26,  9.63, 0.26),
    ("[0, 20, 90]",             3,  90, 21.00, 10.10, 0.22),
    ("[0, 20, 180]",            3, 180, 20.89, 10.60, 0.57),
    ("[0, 20, 120, 240]",       4, 240, 19.01, 13.41, 2.01),
    ("[0, 45, ..., 315] (fix)", 8, 315, 19.49, 14.11, 2.16),
]


def _ring(ax, angles, title, psnr, colour):
    ax.add_patch(plt.Circle((0, 0), 1.0, fc="none", ec=GREY, lw=1.0, ls=":"))
    ax.add_patch(Rectangle((-0.17, -0.17), 0.34, 0.34, fc="#d9e2ec",
                           ec=INK, lw=1.2, zorder=2))
    ax.text(0, 0, "scene", ha="center", va="center", fontsize=7, zorder=3)
    for a in angles:
        r = np.deg2rad(a)
        x, y = np.cos(r), np.sin(r)
        ax.annotate("", xy=(0.26 * x, 0.26 * y), xytext=(x, y),
                    arrowprops=dict(arrowstyle="-|>", color=colour, lw=1.3))
        ax.plot(x, y, "o", color=colour, ms=6, zorder=4)
    # the held-out novel view
    r = np.deg2rad(190)
    x, y = np.cos(r), np.sin(r)
    ax.plot(x, y, "*", color=ACCENT, ms=15, zorder=5)
    ax.annotate("", xy=(0.26 * x, 0.26 * y), xytext=(x, y),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.2, ls="--"))
    ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.35, 1.45)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, loc="center", fontsize=9)
    ax.text(0, -1.30, f"novel @190$\\degree$ = {psnr:.2f} dB", ha="center",
            fontsize=8.5, color=ACCENT, fontweight="bold")


def fig3_view_coverage():
    fig = plt.figure(figsize=(11.4, 4.9))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.9], wspace=0.22)

    _ring(fig.add_subplot(gs[0]), [0, 20],
          "(a) 2 clustered views\n(`nerf_bug.py`, the bug)", 9.31, BLUE)
    _ring(fig.add_subplot(gs[1]), list(range(0, 360, 45)),
          "(b) 8 spread views\n(`nerf_bug.py`, the fix)", 12.02, BLUE)

    ax = fig.add_subplot(gs[2])
    spread = np.array([c[2] for c in COVERAGE], float)
    novel = np.array([c[4] for c in COVERAGE], float)
    sig = np.array([c[5] for c in COVERAGE], float)
    train = np.array([c[3] for c in COVERAGE], float)
    nviews = np.array([c[1] for c in COVERAGE], float)

    ax.errorbar(spread, novel, yerr=sig, fmt="o", color=ACCENT, ms=8,
                capsize=4, lw=1.4, zorder=4, label="held-out (novel) PSNR, mean $\\pm\\sigma$")
    ax.plot(spread, train, "s--", color=GREY, ms=6, lw=1.1, zorder=3,
            label="training PSNR (nearly flat)")
    offs = [(8, -16), (8, 6), (8, -16), (8, 6), (8, -16), (-52, -4), (-54, 4)]
    for s, nv, c, off in zip(spread, novel, COVERAGE, offs):
        ax.annotate(f"{int(c[1])} views", (s, nv), textcoords="offset points",
                    xytext=off, fontsize=7.6, color=INK)
    ax.set_xlabel("angular spread of the training views  (degrees)")
    ax.set_ylabel("PSNR (dB)")
    ax.set_xlim(-18, 358); ax.set_ylim(7.6, 26.2)
    ax.grid(alpha=0.25, ls=":")
    ax.legend(loc="lower right", fontsize=8, framealpha=0.96)
    ax.set_title("(c) quality tracks COVERAGE, not COUNT", loc="left")
    ax.text(0.025, 0.975,
            "Correlation with held-out PSNR:\n"
            "angular spread $+0.948$   vs   view count $+0.854$.\n"
            "4 spread views recover 85 % of the 8-view fix.",
            transform=ax.transAxes, fontsize=7.8, color=INK, va="top",
            bbox=dict(fc="#fdf2e9", ec=ACCENT, lw=0.8, boxstyle="round,pad=0.4"))

    fig.suptitle("Figure 3 - Module 5 §12.3 / §2.4: training PSNR is flat while held-out PSNR "
                 "moves 4.7 dB; the difference is view COVERAGE", fontsize=10, y=1.02)
    save(fig, "m5_fig3_view_coverage",
         "view coverage vs view count; 2 vs 8 cameras and the measured PSNRs")


# ===========================================================================
# FIGURE 4 -- the volume-rendering pipeline (§1.2, "the diagram to memorise")
# ===========================================================================

def _box(ax, x, y, w, h, title, body, fc="#eef2f7", ec=INK, tc=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012",
                                fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h - 0.085, title, ha="center", va="top",
            fontsize=9.2, fontweight="bold", color=tc or INK)
    ax.text(x + w / 2, y + h - 0.34, body, ha="center", va="top", fontsize=7.8,
            color=INK, linespacing=1.45)


def _flow(ax, x0, x1, y, label=""):
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=2.0))
    if label:
        ax.text((x0 + x1) / 2, y + 0.035, label, ha="center", fontsize=7.4,
                color=ACCENT)


def fig4_volume_pipeline():
    fig, ax = plt.subplots(figsize=(12.6, 3.5))
    w, h, y = 2.00, 1.52, 0.72
    xs = [0.10, 2.62, 5.14, 7.66, 10.18]
    boxes = [
        ("1. Pixel $(u,v)$",
         "the thing we want\na colour for\n$(400,240)$"),
        ("2. Ray $\\mathbf{o}+t\\mathbf{d}$",
         "invert the pinhole\n$x=\\frac{u-c_x}{f}$,  $y=-\\frac{v-c_y}{f}$\n$z=-1$, then normalise"),
        ("3. Samples $t_i$",
         "march along the ray;\nquery $(\\sigma_i, c_i)$ at each\nsample from the field"),
        ("4. Composite",
         "$\\alpha_i=1-e^{-\\sigma_i\\delta_i}$\n$T_i=\\prod_{j<i}(1-\\alpha_j)$\n$C=\\sum_i T_i\\alpha_i c_i$"),
        ("5. Pixel colour",
         "one RGB value,\ndifferentiable all the\nway back to $\\sigma, c$"),
    ]
    fcs = ["#eef2f7", "#eef2f7", "#eef2f7", "#fdf2e9", "#e8f0e8"]
    for x, (t, b), fc in zip(xs, boxes, fcs):
        _box(ax, x, y, w, h, t, b, fc=fc)
    for i in range(4):
        _flow(ax, xs[i] + w + 0.04, xs[i + 1] - 0.04, y + h / 2)

    ax.annotate("", xy=(xs[0] + w / 2, y - 0.10), xytext=(xs[4] + w / 2, y - 0.10),
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.6,
                                connectionstyle="arc3,rad=-0.22", ls="--"))
    ax.text((xs[0] + xs[4]) / 2 + w / 2, -1.30,
            "backward pass: $\\partial C/\\partial\\alpha_k = T_k c_k - \\frac{1}{1-\\alpha_k}"
            "\\left(\\sum_{i>k} T_i\\alpha_i c_i + T_N c_{bg}\\right)$"
            "   -- this is what training optimises",
            ha="center", fontsize=8.8, color=BLUE)

    ax.set_xlim(-0.1, 12.4); ax.set_ylim(-1.75, 2.45); ax.axis("off")
    fig.suptitle("Figure 4 - Module 5 §1.2: the volume-rendering pipeline "
                 "(the diagram to memorise)", fontsize=11, y=1.00)
    save(fig, "m5_fig4_volume_pipeline", "pixel -> ray -> samples -> composite -> pixel colour")


# ===========================================================================
# FIGURE 5 -- where Module 5 sits in Pusaka3D (§1.1)
# ===========================================================================

def fig5_pusaka_pipeline():
    fig, ax = plt.subplots(figsize=(12.6, 3.3))
    mods = [
        ("Module 1", "raster &\ntransforms"),
        ("Module 2", "lighting &\nshading"),
        ("Module 3", "textures &\nmaterials"),
        ("Module 4", "meshes &\nscene graph"),
        ("Module 5", "NeRF capture\n+ WebXR AR"),
    ]
    w, h, y = 1.90, 1.08, 0.70
    xs = [0.10, 2.32, 4.54, 6.76, 8.98]
    for i, ((t, b), x) in enumerate(zip(mods, xs)):
        last = (i == 4)
        _box(ax, x, y, w, h, t, b,
             fc="#fdf2e9" if last else "#eef2f7",
             ec=ACCENT if last else INK,
             tc=ACCENT if last else INK)
        if i < 4:
            _flow(ax, x + w + 0.03, xs[i + 1] - 0.03, y + h / 2)
    _flow(ax, xs[4] + w + 0.03, 11.55, y + h / 2)
    _box(ax, 11.60, y - 0.14, 1.55, h + 0.28, "Capstone",
         "Pusaka3D:\nthe heritage\nAR viewer", fc="#e8f0e8", ec=INK)

    ax.text(xs[4] + w / 2, y - 0.14,
            "$\\uparrow$ you are here", ha="center", fontsize=9, color=ACCENT,
            fontweight="bold")
    ax.text(6.6, 0.04,
            "Module 5 is the first module where the geometry is MEASURED from photographs "
            "instead of authored by hand,\nand the first where the result is shown on a phone "
            "in the real world rather than in a desktop window.",
            ha="center", fontsize=8.4, color=GREY, linespacing=1.5)
    ax.set_xlim(-0.1, 13.3); ax.set_ylim(-0.25, 2.2); ax.axis("off")
    fig.suptitle("Figure 5 - Module 5 §1.1: Module 5 inside the Pusaka3D pipeline",
                 fontsize=11, y=1.02)
    save(fig, "m5_fig5_pusaka_pipeline", "Modules 1-5 -> Pusaka3D capstone")


# ===========================================================================
# FIGURE 6 -- activations and their derivatives (Preliminary Study Q3b)
# ===========================================================================

def fig6_activations():
    x = np.linspace(-6, 6, 601)
    sp = np.log1p(np.exp(-np.abs(x))) + np.maximum(x, 0)   # stable softplus
    sg = 1.0 / (1.0 + np.exp(-x))

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.8, 4.0))
    fig.subplots_adjust(wspace=0.26)

    a1.plot(x, sp, color=BLUE, lw=2.2, label=r"$\mathrm{softplus}(x)=\ln(1+e^{x})$")
    a1.plot(x, sg, color=ACCENT, lw=1.8, ls="--",
            label=r"$\frac{d}{dx}\mathrm{softplus}(x)=\mathrm{sigmoid}(x)$")
    a1.axhline(0, color=GREY, lw=0.8); a1.axvline(0, color=GREY, lw=0.8)
    a1.plot(0, np.log(2), "o", color=BLUE, ms=7)
    a1.annotate(r"$\mathrm{softplus}(0)=\ln 2\approx0.693$", (0, np.log(2)),
                xytext=(0.9, 2.15), fontsize=8, color=BLUE,
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.8))
    a1.text(-5.8, 6.95,
            "output is ALWAYS $>0$:\nthat is why $\\sigma=\\mathrm{softplus}(\\sigma_{raw})$\n"
            "-- density can never go negative,\nand the gradient never dies",
            fontsize=7.8, color=INK, va="top",
            bbox=dict(fc="#eef2f7", ec=GREY, lw=0.7, boxstyle="round,pad=0.35"))
    a1.set_ylim(-0.4, 8.6); a1.set_xlim(-6, 6)
    a1.grid(alpha=0.25, ls=":"); a1.legend(loc="upper right", fontsize=8.0)
    a1.set_title("(a) density branch: softplus", loc="left")
    a1.set_xlabel("$\\sigma_{raw}$ (the free parameter)")

    a2.plot(x, sg, color=BLUE, lw=2.2, label=r"$s(x)=\mathrm{sigmoid}(x)$")
    a2.plot(x, sg * (1 - sg), color=ACCENT, lw=1.8, ls="--",
            label=r"$s'(x)=s(x)\,(1-s(x))$")
    a2.axhline(0, color=GREY, lw=0.8); a2.axhline(1, color=GREY, lw=0.8, ls=":")
    a2.axvline(0, color=GREY, lw=0.8)
    a2.plot(0, 0.5, "o", color=BLUE, ms=7)
    a2.plot(0, 0.25, "o", color=ACCENT, ms=7)
    a2.annotate("$s'(0)=0.25$: the steepest\nthe colour branch ever learns",
                (0, 0.25), xytext=(0.55, 0.40), fontsize=8, color=ACCENT,
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.8))
    a2.text(-5.85, 0.72,
            "output is ALWAYS in $(0,1)$:\nthat is why $c=\\mathrm{sigmoid}(c_{raw})$\n"
            "-- colours stay inside the\nvalid RGB range by construction",
            fontsize=7.8, color=INK,
            bbox=dict(fc="#eef2f7", ec=GREY, lw=0.7, boxstyle="round,pad=0.35"))
    a2.set_ylim(-0.08, 1.12); a2.set_xlim(-6, 6)
    a2.grid(alpha=0.25, ls=":"); a2.legend(loc="lower right", fontsize=8.4)
    a2.set_title("(b) colour branch: sigmoid", loc="left")
    a2.set_xlabel("$c_{raw}$ (the free parameter)")

    fig.suptitle("Figure 6 - why the two activations are not interchangeable "
                 "(Preliminary Study Q3b)", fontsize=11, y=1.00)
    save(fig, "m5_fig6_activations", "softplus / sigmoid and their derivatives")


# ===========================================================================
# FIGURE 7 -- alpha as a function of sigma (Preliminary Study Q2a)
# ===========================================================================

def fig7_alpha_vs_sigma():
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    s = np.linspace(0, 12, 601)
    for d, col, ls in [(0.05, GREY, ":"), (0.2, BLUE, "-"), (0.5, ACCENT, "--")]:
        ax.plot(s, 1 - np.exp(-s * d), color=col, lw=2.0, ls=ls,
                label=f"$\\delta={d}$")
    ax.axhline(1.0, color=INK, lw=1.0, ls=":")
    ax.text(11.9, 1.015, "$\\alpha=1$ (fully opaque)", ha="right", fontsize=8)

    ax.plot(0, 0, "o", color=INK, ms=7)
    ax.annotate("$\\sigma\\to0\\;\\Rightarrow\\;\\alpha\\to0$\nempty space:\n"
                "the sample is invisible,\n$T$ passes through unchanged",
                (0.05, 0.02), xytext=(0.15, 1.355), fontsize=8.2, va="top",
                bbox=dict(fc="white", ec=GREY, lw=0.7, boxstyle="round,pad=0.3"),
                arrowprops=dict(arrowstyle="->", color=INK, lw=0.9))
    ax.annotate("$\\sigma\\to\\infty\\;\\Rightarrow\\;\\alpha\\to1$\nhard surface: this sample\n"
                "takes the whole pixel and\neverything behind it is hidden",
                (9.0, 1 - np.exp(-9 * 0.5)), xytext=(6.1, 1.355), fontsize=8.2,
                color=ACCENT, va="top",
                bbox=dict(fc="white", ec=ACCENT, lw=0.7, boxstyle="round,pad=0.3"),
                arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.9))

    ax.set_xlabel("volume density $\\sigma$  (per unit length)")
    ax.set_ylabel("opacity of one sample  $\\alpha = 1-e^{-\\sigma\\delta}$")
    ax.set_xlim(0, 12); ax.set_ylim(0, 1.42)
    ax.grid(alpha=0.25, ls=":"); ax.legend(loc="center right", fontsize=9, framealpha=0.97)
    fig.suptitle("Figure 7 - $\\alpha=1-e^{-\\sigma\\delta}$ saturates: density is unbounded, "
                 "opacity is not (Preliminary Study Q2a)", fontsize=10.2, y=0.99)
    save(fig, "m5_fig7_alpha_vs_sigma", "alpha vs sigma for three step sizes")


# ===========================================================================
# FIGURE 8 -- the six gradient sabotages (Lab 2 item 2)
# ===========================================================================

SABOTAGE = [
    ("no_sigmoid",     3.254e-01, True),
    ("no_suffix",      1.595e-01, True),
    ("no_softplus",    3.839e-02, True),
    ("no_background",  3.158e-02, True),
    ("no_one_minus",   1.190e-02, True),
    ("no_opaque_case", 4.885e-11, False),
]
NOISE = 4.885e-11


def fig8_gradient_sabotage():
    fig, ax = plt.subplots(figsize=(9.6, 4.4))
    names = [s[0] for s in SABOTAGE]
    vals = [s[1] for s in SABOTAGE]
    caught = [s[2] for s in SABOTAGE]
    y = np.arange(len(names))[::-1]
    cols = [ACCENT if c else GREY for c in caught]
    ax.barh(y, vals, color=cols, ec=INK, lw=0.9, height=0.62)
    for yy, v, c in zip(y, vals, caught):
        ax.text(v * 1.5, yy, f"{v:.3e}" + ("   FAIL (caught)" if c else
                                           "   PASS <- NOT caught"),
                va="center", fontsize=8.4,
                color=ACCENT if c else INK, fontweight="bold" if not c else "normal")
    ax.axvline(NOISE, color=INK, lw=1.4, ls="--")
    ax.text(NOISE * 1.35, len(names) - 0.08,
            f"finite-difference noise floor of the\nCORRECT gradient = {NOISE:.3e}",
            fontsize=8, color=INK, va="center",
            bbox=dict(fc="white", ec=INK, lw=0.7, boxstyle="round,pad=0.3"))
    ax.set_ylim(-0.62, 6.55)
    ax.set_xscale("log")
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=9)
    ax.set_xlim(1e-11, 1e3)
    ax.set_xlabel("max |analytic $-$ finite-difference| over all 1728 voxel parameters  "
                  "(log scale)")
    ax.grid(axis="x", alpha=0.25, ls=":")
    ax.set_title("Figure 8 - Lab 2 item 2: five sabotages are caught by 8 decimal places, "
                 "one is not", loc="left", fontsize=10.5)
    ax.text(0.985, 0.06,
            "`no_opaque_case` survives because `tests.py` never produces $\\alpha=1$\n"
            "(its maximum is 0.5696). Forcing $\\sigma_{raw}=2000$ makes $\\alpha$ exactly 1\n"
            "and the unguarded code yields 44 non-finite gradients -- a real test gap.",
            transform=ax.transAxes, ha="right", fontsize=7.9,
            bbox=dict(fc="#fdf2e9", ec=ACCENT, lw=0.8, boxstyle="round,pad=0.4"))
    save(fig, "m5_fig8_gradient_sabotage",
         "FD error of 6 deliberate backward-pass sabotages")


# ===========================================================================
# FIGURE 9 -- Lab 3 hotspot visibility, measured in the browser
# ===========================================================================

def fig9_lab3_visibility():
    path = os.path.join(HERE, "ar_app", "lab3_occlusion_results.json")
    if not os.path.exists(path):
        print("  SKIP fig9: run ar_app/lab3_occlusion_test.py first")
        return
    with open(path, "r", encoding="utf-8") as fh:
        res = json.load(fh)
    azis = [int(a) for a in res["azimuths"]]
    polars = [str(p) for p in res["polars"]]
    ids = ["base", "body", "relief", "roof", "stupa"]
    normals = {"base": 45, "body": 45, "relief": 0, "roof": 45, "stupa": None}

    fig = plt.figure(figsize=(13.6, 5.0))
    gs = fig.add_gridspec(1, len(polars) + 1, width_ratios=[1, 1, 1, 1.55],
                          wspace=0.55)

    rads = {"base": 1.00, "body": 0.86, "relief": 0.72, "roof": 0.58, "stupa": 0.44}
    colmap = {"base": BLUE, "body": "#0e7490", "relief": ACCENT,
              "roof": "#7c3aed", "stupa": "#15803d"}

    for j, p in enumerate(polars):
        ax = fig.add_subplot(gs[j], projection="polar")
        for hid in ids:
            r = rads[hid]
            on = [a for a in azis if res["opacity"][p][str(a)][hid] >= res["threshold"]]
            off = [a for a in azis if a not in on]
            ax.plot(np.deg2rad(on), [r] * len(on), "o", ms=4.6,
                    color=colmap[hid], zorder=3)
            ax.plot(np.deg2rad(off), [r] * len(off), "o", ms=4.0, mfc="white",
                    mec=GREY, mew=0.9, zorder=2)
        ax.set_rmax(1.12); ax.set_rticks([]); ax.set_theta_zero_location("N")
        ax.grid(alpha=0.25)
        ax.set_thetagrids(range(0, 360, 90), fontsize=7.5)
        ax.tick_params(axis="x", pad=-2)
        ax.set_title(f"({'abc'[j]}) camera polar = {p}$\\degree$", fontsize=9.5, pad=14)

    ax = fig.add_subplot(gs[-1])
    vis = [res["summary"][h]["visible"] for h in ids]
    tot = [res["summary"][h]["total"] for h in ids]
    pct = [100.0 * v / t for v, t in zip(vis, tot)]
    yy = np.arange(len(ids))[::-1]
    ax.barh(yy, pct, color=[colmap[h] for h in ids], ec=INK, lw=0.9, height=0.6)
    for y_, p_, v_, t_ in zip(yy, pct, vis, tot):
        ax.text(p_ + 1.5, y_, f"{p_:.0f} %  ({v_}/{t_})", va="center", fontsize=8.4)
    ax.set_yticks(yy); ax.set_yticklabels(ids, fontsize=9)
    ax.set_xlim(0, 118); ax.set_ylim(-0.6, 4.6)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("% of the 72 camera poses\nwhere the hotspot is visible", fontsize=8.6)
    ax.grid(axis="x", alpha=0.25, ls=":")
    ax.set_title("(d) visibility budget per hotspot", loc="left", fontsize=10)

    handles = [plt.Line2D([], [], ls="", marker="o", ms=6, color=colmap[h],
                          label=f"{h}  (ring {i + 1} from the outside)")
               for i, h in enumerate(ids)]
    handles.append(plt.Line2D([], [], ls="", marker="o", ms=6, mfc="white",
                              mec=GREY, mew=1.0, label="hidden at that camera pose"))
    fig.legend(handles=handles, loc="lower center", ncol=6, fontsize=8,
               frameon=False, bbox_to_anchor=(0.5, -0.07))

    fig.text(0.5, -0.20,
             "`<model-viewer>` 3.5.0 performs BACK-FACE culling, not occlusion culling: the predicate "
             "$\\mathrm{dot}(\\mathrm{view},\\ \\mathrm{data\\_normal})>0$ alone reproduces "
             "360/360 of the live browser's decisions\n(0 false positives, 83 false negatives). "
             "A hotspot buried inside solid stone still reports computed opacity 1.00 -- "
             "visibility is signalled by opacity, NOT by the `data-visible` attribute.",
             ha="center", fontsize=8.2, color=INK, linespacing=1.6,
             bbox=dict(fc="#fdf2e9", ec=ACCENT, lw=0.8, boxstyle="round,pad=0.5"))

    fig.suptitle("Figure 9 - Lab 3: hotspot visibility measured in a real browser over "
                 "24 azimuths x 3 polar angles (filled = visible, hollow = hidden)",
                 fontsize=10.6, y=1.02)
    save(fig, "m5_fig9_lab3_visibility",
         "measured hotspot visibility vs camera orbit")


# ===========================================================================
# FIGURE 10 -- the Lab 2 scene, before and after my added shape
# ===========================================================================

def fig10_lab2_scene():
    tiers = [(0.90, -1.00, -0.50), (0.65, -0.50, -0.10),
             (0.40, -0.10, 0.35), (0.15, 0.35, 0.80)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 4.6))
    fig.subplots_adjust(wspace=0.22)

    for ax, add in ((a1, False), (a2, True)):
        for hw, lo, hi in tiers:
            ax.add_patch(Rectangle((-hw, lo), 2 * hw, hi - lo,
                                   fc="#c7d3e0", ec=INK, lw=1.1))
        ax.add_patch(Rectangle((-1.0, -1.0), 2.0, 2.0, fc="none", ec=GREY,
                               lw=1.2, ls="--"))
        if add:
            ax.add_patch(Rectangle((0.775 - 0.12, -0.60), 0.24, 0.35,
                                   fc="#b3401a", ec=INK, lw=1.3, zorder=4))
            ax.annotate("my added shrine\n$x\\in[0.655,0.895]$\n$z\\in[0.655,0.895]$\n"
                        "$y\\in[-0.60,-0.25]$\ncolour $(0.70,0.25,0.20)$",
                        (0.72, -0.42), xytext=(-1.18, 1.02), fontsize=7.6,
                        color=ACCENT, va="top",
                        bbox=dict(fc="white", ec=ACCENT, lw=0.7,
                                  boxstyle="round,pad=0.3"),
                        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.0))
        ax.set_xlim(-1.25, 1.25); ax.set_ylim(-1.25, 1.1)
        ax.set_aspect("equal")
        ax.set_xlabel("$x$"); ax.set_ylabel("$y$ (up)")
        ax.grid(alpha=0.2, ls=":")
    a1.set_title("(a) lecturer's scene: 4 stacked tiers", loc="left")
    a2.set_title("(b) Lab 2 item 1: one extra off-axis block", loc="left")
    a1.text(0, 0.92, "$\\sigma = 15.0$ inside, $0$ outside", ha="center", fontsize=8,
            color=GREY)
    fig.suptitle("Figure 10 - Lab 2 item 1: the toy scene in the $xy$ plane, before and after "
                 "my change ($\\sigma_{scene}=15$, grid $12^3$, extent $1.0$)",
                 fontsize=10, y=1.00)
    save(fig, "m5_fig10_lab2_scene", "toy scene cross-section, lecturer's vs mine")


# ===========================================================================
# FIGURES 11-13 -- the rendered evidence (the .ppm files the labs write)
# ===========================================================================

def read_ppm(path):
    """Minimal binary-PPM (P6, maxval 255) reader -- no Pillow dependency."""
    with open(path, "rb") as fh:
        raw = fh.read()
    fields, i = [], 0
    while len(fields) < 4:
        while i < len(raw) and raw[i:i + 1].isspace():
            i += 1
        if raw[i:i + 1] == b"#":
            while raw[i:i + 1] not in (b"\n", b""):
                i += 1
            continue
        j = i
        while j < len(raw) and not raw[j:j + 1].isspace():
            j += 1
        fields.append(raw[i:j]); i = j
    assert fields[0] == b"P6" and fields[3] == b"255", fields[:4]
    w, h = int(fields[1]), int(fields[2])
    i += 1                                   # exactly one whitespace byte
    px = np.frombuffer(raw[i:i + w * h * 3], dtype=np.uint8)
    return px.reshape(h, w, 3)


def _ppm_panel(ax, path, title, sub):
    img = read_ppm(os.path.join(HERE, path))
    ax.imshow(img, interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor(INK); sp.set_linewidth(1.3)
    ax.set_title(title, fontsize=9.5, pad=6)
    ax.set_xlabel(sub, fontsize=8, color=GREY, labelpad=5)


def _ppm_strip(name, panels, suptitle, caption, note=None):
    for p in panels:
        if not os.path.exists(os.path.join(HERE, p[0])):
            print(f"  SKIP {name}: {p[0]} missing")
            return
    fig, axes = plt.subplots(1, len(panels), figsize=(3.3 * len(panels), 3.5))
    for ax, (path, t, s) in zip(np.atleast_1d(axes), panels):
        _ppm_panel(ax, path, t, s)
    fig.suptitle(suptitle, fontsize=10.4, y=1.03)
    if note:
        fig.text(0.5, -0.07, note, ha="center", fontsize=8.2, color=INK,
                 linespacing=1.6,
                 bbox=dict(fc="#fdf2e9", ec=ACCENT, lw=0.8,
                           boxstyle="round,pad=0.45"))
    save(fig, name, caption)


def fig11_fit_evidence():
    _ppm_strip(
        "m5_fig11_fit_novel_view",
        [("out/novel_view_target.ppm", "(a) ground truth",
          "`scene_density_color` rendered directly"),
         ("out/novel_view_predicted.ppm", "(b) the fitted voxel grid",
          "held-out angle, never seen in training"),
         ("out/novel_view_diff_x4.ppm", "(c) |difference| $\\times 4$",
          "brighter = larger error")],
        "Figure 11 - `fit_nerf_toy.py`: a held-out novel view after 5 fitting iterations "
        "(20x16 px, nearest-neighbour upscaled)",
        "fit_nerf_toy held-out novel view: target / predicted / diff",
        note="Train PSNR 20.69 dB vs novel-view PSNR 14.44 dB. The 6.25 dB gap IS the lesson of "
             "§2.4:\nfitting the training views is not the same thing as learning the scene.")


def fig12_bug_evidence():
    _ppm_strip(
        "m5_fig12_bug_vs_fixed",
        [("out/bug_novel_target.ppm", "(a) ground truth",
          "the held-out 190$\\degree$ view"),
         ("out/bug_novel_buggy.ppm", "(b) 2 clustered views",
          "train 21.03 dB / novel 9.30 dB"),
         ("out/bug_novel_fixed.ppm", "(c) 8 spread views",
          "train 19.49 dB / novel 12.02 dB")],
        "Figure 12 - `nerf_bug.py`: the diagnosis is a DATA bug, not a code bug",
        "nerf_bug.py: target vs 2-view vs 8-view reconstruction",
        note="The buggy run has the HIGHER training PSNR (21.03 > 19.49) and the LOWER novel-view "
             "PSNR (9.30 < 12.02).\nThat reversal (+2.71 dB on held-out, -1.54 dB on training) is "
             "the signature of insufficient view coverage.")


def fig13_myscene_evidence():
    _ppm_strip(
        "m5_fig13_lab2_my_scene",
        [("out/lab2_myscene_novel_target.ppm", "(a) ground truth",
          "my scene + the added shrine"),
         ("out/lab2_myscene_novel_predicted.ppm", "(b) fitted voxel grid",
          "held-out angle"),
         ("out/lab2_myscene_novel_diff_x4.ppm", "(c) |difference| $\\times 4$",
          "brighter = larger error")],
        "Figure 13 - Lab 2 item 1: the same pipeline on MY modified scene",
        "lab2 my-scene novel view: target / predicted / diff")


if __name__ == "__main__":
    print("Rebuilding Module 5 figures ->", FIG)
    fig1_pinhole_ray()
    fig2_volume_compositing()
    fig3_view_coverage()
    fig4_volume_pipeline()
    fig5_pusaka_pipeline()
    fig6_activations()
    fig7_alpha_vs_sigma()
    fig8_gradient_sabotage()
    fig9_lab3_visibility()
    fig10_lab2_scene()
    fig11_fit_evidence()
    fig12_bug_evidence()
    fig13_myscene_evidence()
    print(f"\n{len(_written)} figures written.")
