#!/usr/bin/env python3
"""Generate 13-Page Flagship English Publication Report (MD + PDF + 11 high-res figures) for:
  Card 1 (1k/1k Symmetric Summing) r40: 10-Strata Broadened Temporal Window [5.00..7.00 ms] (2.0 ms width)

Focuses on the complete empirical validation of Patent SE 2630397-4 on physical silicon:
  - Straightening leaking 100 nF analog capacitor memories across a doubled 2.0 ms window
  - Spatial ~10-20 C transistor-to-transistor thermal gradient across FR-4 (60% heater duty)
  - 16-Pulse (2x8 FWHT-16) Time-Separated Forward Hadamard Propagation (FHP)
  - Full-bandwidth 2-layer analog "Technical Proprioception" (+3.025 bits / +6.05 bit·ms Area Lift,
    with 85.7% [+2.592 bits] causally delivered by non-linear Layer-1 M(3) + Sigmoid(4) + Refclk!)
  - 2-Stage Analog Bit-Slicing (4-bit MSB + 4-bit LSB residual management on M(33), 360 total synapses)
  - Empirical MSB vs LSB weight specialization analysis + 3D Waterfall + Quick Start Guide
"""

from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
from matplotlib.backends.backend_pdf import PdfPages

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
R40_JSON = REPO_ROOT / "FPGA_code/logs/bit_slicing/card1_1k1k_r40_10strata_5to7ms_5block.json"
MAT_JSON = REPO_ROOT / "FPGA_code/config/original_m33_bitslice_matrices.json"
OUT_DIR = REPO_ROOT / "FPGA_code/temporal_5strata/reports_r40_10strata_5to7ms"
MD_PATH = REPO_ROOT / "FPGA_code/docs/INVERTED_MAML_CARD1_1K1K_R40_10STRATA_5TO7MS_FLAGSHIP_REPORT.md"
PDF_PATH = REPO_ROOT / "FPGA_code/docs/INVERTED_MAML_CARD1_1K1K_R40_10STRATA_5TO7MS_FLAGSHIP_REPORT.pdf"

FIG1_IMG = REPO_ROOT / "Fig1.png"
FIG8_IMG = REPO_ROOT / "Fig8_Hadamard_carrier_injection_circuit.png"
PAT_FIG5 = REPO_ROOT / "FPGA_code/docs/figures/fig_patent_fig5_temporal_leakage.png"
PAT_FIG6 = REPO_ROOT / "FPGA_code/docs/figures/fig_patent_fig6_temporal_compensation.png"
OSC_BMP = REPO_ROOT / "Blue_Weight_line_Yellow_100nF_mem_cell_example2.bmp"


def load_font(size: int, bold: bool = False):
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    )
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def render_fig1_colored_r40(out_path: Path, b05_lift: float, b05_area_lift: float, b05_dm3: float, b05_frz: float,
                            run_tag: str = "r40", win_short: str = "5–7 ms", m8_max_lbl: int = 48):
    """Render pixel-perfect dark-theme Fig 1 colored signal-flow diagram using exact 1053x875 grid-aligned paths
    from YouTube/animation/render_full_system_animation.py, updated to r40 16-Pulse FWHT-16 & 10-Strata."""
    W, H = 1920, 1080
    BG = (11, 16, 30)
    PANEL_BG = (17, 24, 39)
    CYAN = (56, 189, 248)
    AMBER = (251, 191, 36)
    MAGENTA = (244, 114, 182)
    EMERALD = (52, 211, 153)
    BLUE_PAY = (59, 130, 246)
    GOLD_SUM = (253, 224, 71)
    WHITE = (241, 245, 249)

    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = load_font(28, bold=True)
    f_sub = load_font(19, bold=False)
    f_h = load_font(20, bold=True)
    f_b = load_font(17, bold=False)
    f_bs = load_font(16, bold=True)

    draw.text((48, 26), "FULL SYSTEM FLOW — 2-LAYER ANALOG PROPRIOCEPTION + 16-PULSE FHP", fill=CYAN, font=f_title)
    draw.text((48, 66), "End-to-end physical signal flow: M(33) payload + 2-layer analog compensation merge at 1k/1k SUM(35) → ADC(49)", fill=AMBER, font=f_sub)
    draw.rounded_rectangle([1440, 22, 1872, 80], radius=10, fill=(20, 32, 56), outline=CYAN, width=2)
    draw.text((1468, 40), f"PAT. PEND. SE 2630397-4  |  {run_tag}", fill=WHITE, font=f_bs)

    # White card for Fig 1 (exact aspect ratio of 1053x875 Fig1.png)
    card_box = [48, 110, 1270, 1046]
    draw.rounded_rectangle(card_box, radius=16, fill=(255, 255, 255), outline=EMERALD, width=3)

    f1 = Image.open(FIG1_IMG).convert("RGB")
    avail_w = (card_box[2] - card_box[0]) - 36
    avail_h = (card_box[3] - card_box[1]) - 36
    scale = min(avail_w / f1.width, avail_h / f1.height)
    nw, nh = int(f1.width * scale), int(f1.height * scale)
    f1_rs = f1.resize((nw, nh), Image.LANCZOS)
    ox = card_box[0] + (card_box[2] - card_box[0] - nw) // 2
    oy = card_box[1] + (card_box[3] - card_box[1] - nh) // 2
    img.paste(f1_rs, (ox, oy))

    # Exact 1053x875 grid-mapped coordinate helper
    sx_f, sy_f = nw / 1053.0, nh / 875.0
    def f1_pt(x_px, y_px):
        return (int(round(ox + x_px * sx_f)), int(round(oy + y_px * sy_f)))

    FIG1_IN_ROWS_Y = [82, 95, 108, 121, 134, 147, 160, 173]
    FIG1_M3_COLS_X = [322, 336, 350, 364, 378, 392, 406, 420]
    FIG1_SIG4_X = [218, 261, 304, 347, 390, 433, 476, 519]
    FIG1_M33_COLS_X = [712, 725, 738, 751, 764, 777, 790, 803]
    FIG1_SUM35_X = [632, 667, 702, 737, 772, 807, 842, 877]
    FIG1_M8_ROWS_Y = [604, 617, 630, 643, 656, 669, 682, 695]
    FIG1_M8_COLS_X = [706, 719, 732, 745, 758, 771, 784, 797]
    FIG1_ADC49_Y = [327, 339, 351, 363, 375, 387, 399, 411]

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    core = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd, cd = ImageDraw.Draw(glow), ImageDraw.Draw(core)

    def draw_glow(pts, col, lw=4, alpha=220, dot_pos=0.45):
        gd.line(pts, fill=col + (125,), width=lw + 8, joint="curve")
        cd.line(pts, fill=col + (alpha,), width=lw, joint="curve")
        # White pulse bead along path
        if len(pts) >= 2:
            lens = [((pts[i+1][0]-pts[i][0])**2 + (pts[i+1][1]-pts[i][1])**2)**0.5 for i in range(len(pts)-1)]
            tot = sum(lens)
            if tot > 1:
                tgt = tot * dot_pos
                acc = 0.0
                for i, l in enumerate(lens):
                    if acc + l >= tgt and l > 0:
                        frac = (tgt - acc) / l
                        bx = int(pts[i][0] + frac * (pts[i+1][0] - pts[i][0]))
                        by = int(pts[i][1] + frac * (pts[i+1][1] - pts[i][1]))
                        cd.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 255, 255, 245))
                        break
                    acc += l

    # 1. Input CYAN bus: DAC(2) -> M(3) -> M(33)
    for i, y in enumerate(FIG1_IN_ROWS_Y):
        draw_glow([f1_pt(250, y), f1_pt(818, y)], CYAN, lw=4, alpha=195, dot_pos=0.42)
    # 2. M(3) -> Sigmoid(4) AMBER
    for i in range(8):
        draw_glow([f1_pt(FIG1_M3_COLS_X[i], 188), f1_pt(FIG1_M3_COLS_X[i], 232), f1_pt(FIG1_SIG4_X[i], 300)], AMBER, lw=4, alpha=215, dot_pos=0.55)
    # 3. Sigmoid(4) -> M(8) & ADC(45) MAGENTA
    for i in range(8):
        draw_glow([f1_pt(FIG1_SIG4_X[i], 330), f1_pt(FIG1_SIG4_X[i], 491), f1_pt(686, FIG1_M8_ROWS_Y[7 - i]), f1_pt(808, FIG1_M8_ROWS_Y[7 - i])], MAGENTA, lw=4, alpha=220, dot_pos=0.52)
        draw_glow([f1_pt(FIG1_SIG4_X[i], 491), f1_pt(218 + i * 11, 560)], MAGENTA, lw=3, alpha=165, dot_pos=0.5)
    # 4. M(33) -> SUM(35) ELECTRIC BLUE
    for i in range(8):
        draw_glow([f1_pt(FIG1_M33_COLS_X[i], 188), f1_pt(FIG1_M33_COLS_X[i], 232), f1_pt(FIG1_SUM35_X[i], 312), f1_pt(FIG1_SUM35_X[i], 412)], BLUE_PAY, lw=4, alpha=215, dot_pos=0.45)
    # 5. M(8) -> Sigmoid(10) -> SUM(35) EMERALD GREEN
    for i in range(8):
        draw_glow([f1_pt(FIG1_M8_COLS_X[i], 585), f1_pt(FIG1_SUM35_X[i], 486), f1_pt(FIG1_SUM35_X[i], 438)], EMERALD, lw=5, alpha=235, dot_pos=0.50)
    # 6. SUM(35) -> ADC(49) GOLD
    for sx in FIG1_SUM35_X:
        cx, cy = f1_pt(sx, 425)
        gd.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(*GOLD_SUM, 140))
    for i in range(8):
        draw_glow([f1_pt(FIG1_SUM35_X[i], 412), f1_pt(FIG1_SUM35_X[i] + 15, FIG1_ADC49_Y[i]), f1_pt(912, FIG1_ADC49_Y[i])], GOLD_SUM, lw=5, alpha=235, dot_pos=0.60)
    # 7. Feedback (13)
    draw_glow([f1_pt(962, 788), f1_pt(304, 788)], GOLD_SUM, lw=4, alpha=210, dot_pos=0.50)

    glow = glow.filter(ImageFilter.GaussianBlur(radius=6))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    img = Image.alpha_composite(img, core).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Right HUD panels
    draw.rounded_rectangle([1305, 110, 1872, 460], radius=14, fill=PANEL_BG, outline=CYAN, width=2)
    draw.text((1330, 128), "Color-Coded Physical Signal Flow", fill=CYAN, font=f_h)
    legend = [
        (CYAN, "Input Vector X (DAC 2 → M3 & M33)"),
        (AMBER, "Layer 1 Projection (M3 → Sigmoid 4)"),
        (MAGENTA, "Non-Linear Hidden (Sig 4 → M8 & ADC 45)"),
        (EMERALD, "2-Layer Correction (M8 → Sig 10 → 1k/1k SUM)"),
        (BLUE_PAY, "Frozen Bit-Sliced Payload (M33 → SUM 35)"),
        (GOLD_SUM, "Compensated Output (SUM 35 → ADC 49)"),
    ]
    for i, (c, txt) in enumerate(legend):
        yy = 176 + i * 44
        draw.rounded_rectangle([1330, yy + 4, 1364, yy + 20], radius=5, fill=c)
        draw.text((1378, yy), txt, fill=WHITE, font=f_b)

    draw.rounded_rectangle([1305, 484, 1872, 738], radius=14, fill=PANEL_BG, outline=MAGENTA, width=2)
    draw.text((1330, 502), "Time-Separated 16-Pulse FHP (FWHT-16)", fill=MAGENTA, font=f_h)
    fhp_lines = [
        "• Sub-Window A (0x7F00): 16-pulse 2×8 Sylvester",
        "  burst on ALL 7 rows of M(8) (R0–R5 + R6 Bias)",
        "• 20 µs Quiet Hi-Z Tri-State Separation",
        "• Sub-Window B (0x00FF): 16-pulse 2×8 Sylvester",
        "  burst on ALL 8 rows of M(3) (R0–R5 + ClkB1/Ref)",
        "• Zero analytical model — 100% forward silicon!",
    ]
    for i, ln in enumerate(fhp_lines):
        draw.text((1330, 544 + i * 29), ln, fill=WHITE if i != 2 else EMERALD, font=f_b)

    draw.rounded_rectangle([1305, 762, 1872, 1044], radius=14, fill=PANEL_BG, outline=AMBER, width=2)
    draw.text((1330, 780), f"{run_tag} SILICON PROOF (10-STRATA {win_short})", fill=AMBER, font=f_h)
    pct_m3 = 100.0 * b05_dm3 / max(0.01, b05_lift)
    stats_lines = [
        f"• Mean Frozen ENOB (B05, LR=0): {b05_frz:.3f} bits",
        f"• Total Closed-Loop Lift: {b05_lift:+.3f} bits ({b05_area_lift:+.2f} bit·ms)",
        f"• Causal Layer-1 Δ(M3): {b05_dm3:+.3f} bits ({pct_m3:.1f}% of lift!)",
        f"• 1k/1k Symmetric Summing | Unclamped ≤{m8_max_lbl} LSB",
        "• 360 Total Synapses (MSB + LSB Bit-Slicing)",
        "• 0 LSB Refclk Drift | SHL-2.1 Open Hardware",
    ]
    for i, ln in enumerate(stats_lines):
        draw.text((1330, 822 + i * 32), ln, fill=CYAN if i < 3 else WHITE, font=f_b)

    img.save(out_path)


def render_fig8_fhp_r40(out_path: Path, r40_data: dict):
    """Render pixel-perfect dark-theme English Fig 8 FHP still frame using exact 1024x768 grid-aligned
    coordinates from render_fhp_video.py (incl. vertical output column pulse train & C_W weight badge)."""
    import matplotlib.patches as patches
    plt.style.use("dark_background")
    fig = plt.figure(figsize=(16.0, 9.0), dpi=150, facecolor="#0b101e")

    fig.text(0.025, 0.945, "INJECTED FORWARD HADAMARD PROPAGATION (FHP) — 16-PULSE FWHT-16 ON REAL SILICON",
             fontsize=15.5, fontweight="bold", color="#38bdf8")
    fig.text(0.025, 0.908, "Capacitive Perturbation (2.2 nF / 100 nF) → Vertical Output Column Train → Orthogonal FWHT-16 Demodulation → Weight Update",
             fontsize=10.2, color="#fbbf24")
    fig.text(0.975, 0.945, "Pat. Pend. SE 2630397-4 | Card 1 (1k/1k) r40",
             fontsize=10.5, color="#94a3b8", ha="right")

    # Left: Fig 8 Schematic with exact 1024x768 pixel-aligned overlay from render_fhp_video.py
    ax8 = fig.add_axes([0.02, 0.05, 0.61, 0.83])
    ax8.set_facecolor("#FFFFFF")
    f8 = np.array(Image.open(FIG8_IMG).convert("RGB"))
    ax8.imshow(f8)
    ax8.set_xlim(0, 1024)
    ax8.set_ylim(768, 0)
    ax8.set_xticks([])
    ax8.set_yticks([])
    for sp in ax8.spines.values():
        sp.set_edgecolor("#38bdf8")
        sp.set_linewidth(2.2)

    h_codes = [
        np.array([1, -1, 1, -1, 1, -1, 1, -1], dtype=float),
        np.array([1, 1, -1, -1, 1, 1, -1, -1], dtype=float),
        np.array([1, -1, -1, 1, 1, -1, -1, 1], dtype=float),
    ]
    def make_sq(code, u_arr, phase=0.15, amp=1.0, freq=1.6):
        idx = (np.floor((u_arr * freq + phase) * len(code)).astype(int)) % len(code)
        return code[idx] * amp

    # 1. Exact PL_1 (y=282), PL_2 (y=435), PL_3 (y=589) Hadamard pulse trains
    pl_ys = [282, 435, 589]
    h_cols = ["#38bdf8", "#fbbf24", "#f472b6"]
    xs = np.linspace(195, 960, 400)
    for row_i, (py, col) in enumerate(zip(pl_ys, h_cols)):
        ax8.text(154, py, f"H{row_i+1}", color=col, fontsize=11, fontweight="bold", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.22", facecolor="#0F172A", edgecolor=col, lw=1.8))
        amp = 14.0 if row_i == 1 else 10.0
        ys = py - make_sq(h_codes[row_i], (xs - 195) / 760.0, amp=amp, freq=1.6)
        lw = 3.2 if row_i == 1 else 2.2
        ax8.plot(xs, ys, color="#0B101B", lw=lw + 2.2, alpha=0.65, zorder=4)
        ax8.plot(xs, ys, color=col, lw=lw, alpha=0.95, zorder=5)

    # 2. Exact Active Cell Spotlight at (640, 295, 152, 152) + C_PTU coupling (x=709, y=435->346) + Gate ripple
    rect = patches.FancyBboxPatch((640, 295), 152, 152, boxstyle="round,pad=4", linewidth=3.0,
                                  edgecolor="#fbbf24", facecolor=(1.0, 0.70, 0.0, 0.10), zorder=6)
    ax8.add_patch(rect)
    ax8.text(716, 283, "Active M(8) Cell", color="#fbbf24", fontsize=10.5, fontweight="bold", ha="center", va="bottom",
             bbox=dict(boxstyle="round,pad=0.24", facecolor="#0F172A", edgecolor="#fbbf24", lw=1.5), zorder=9)
    ax8.plot([709, 709], [435, 346], color="#fbbf24", lw=4.0, alpha=0.65, zorder=6)
    ax8.scatter([709], [385], s=95, color="#FFF176", edgecolor="#fbbf24", lw=2, zorder=8)
    ax8.annotate("2.2 nF / 100 nF\n→ 2.15% gate ripple", xy=(709, 392), xytext=(485, 385),
                 color="#FFFFFF", fontsize=9.2, fontweight="bold", ha="center",
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="#0F172A", edgecolor="#fbbf24", lw=1.5),
                 arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=2.0), zorder=10)
    xg = np.linspace(666, 735, 100)
    yg = 346 - make_sq(h_codes[1], (xg - 666) / 70.0, amp=3.5, freq=1.0)
    ax8.plot(xg, yg, color="#FF6D00", lw=2.8, zorder=8)

    # 3. Exact Vertical Output Column Pulse Train (x=776, y=346 -> 705)
    y_col = np.linspace(346, 705, 260)
    sig_col = (
        12.0 * make_sq(h_codes[1], (y_col - 346) / 360.0, amp=1.0, freq=1.6)
        + 3.5 * make_sq(h_codes[0], (y_col - 346) / 360.0, amp=1.0, freq=1.6)
        + 2.5 * make_sq(h_codes[2], (y_col - 346) / 360.0, amp=1.0, freq=1.6)
    )
    x_col = 776 + sig_col
    ax8.plot(x_col, y_col, color="#0B101B", lw=5.2, alpha=0.65, zorder=7)
    ax8.plot(x_col, y_col, color="#34d399", lw=3.0, alpha=0.95, zorder=8)
    ax8.text(776, 728, "COL OUTPUT → ADC(45/49)\nΔI = g_m · V_in · ΔV_g", color="#34d399", fontsize=9.2,
             fontweight="bold", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#0F172A", edgecolor="#34d399", lw=1.8), zorder=10)

    # 4. Exact Pink Weight Circle & Real r40 B05 Weight Value on C_W (x=666, y=378)!
    w_recs = [r for r in r40_data["history"] if "w3_msb" in r and r["block_id"] == "B05"]
    t_b5 = np.array([r["elapsed_s"] / 60.0 for r in w_recs])
    t_b5 = t_b5 - t_b5[0]
    w3_arr = np.array([r["w3_msb"] for r in w_recs], dtype=float)
    w8_arr = np.array([r["w8_msb"] for r in w_recs], dtype=float)
    idx3 = np.unravel_index(np.argmax(np.abs(w3_arr[-1, :6, :])), (6, 6))
    idx8 = np.unravel_index(np.argmax(np.abs(w8_arr[-1, :6, :])), (6, 6))
    w8_final = w8_arr[-1, idx8[0], idx8[1]]

    circ = patches.Circle((666, 378), radius=26, edgecolor="#f472b6", facecolor=(0.96, 0.45, 0.71, 0.25), lw=2.8, zorder=9)
    ax8.add_patch(circ)
    ax8.text(666, 378, f"W\n{w8_final:+.0f}", color="#FFFFFF", fontsize=8.8, fontweight="bold", ha="center", va="center",
             zorder=10, bbox=dict(boxstyle="round,pad=0.18", facecolor="#0F172A", edgecolor="#f472b6", lw=1.3))

    # Right Panel 1: Capacitive Divider Ripple
    ax1 = fig.add_axes([0.655, 0.65, 0.32, 0.21], facecolor="#111827")
    t_p = np.linspace(0, 16, 400)
    h2 = np.where(((t_p.astype(int) // 2) % 2) == 0, 1.0, -1.0)
    ax1.plot(t_p, h2 * 1.65, color="#fbbf24", lw=1.8, label="V_PTU (PL_k, ±1.65 V)")
    ax1.plot(t_p, -0.8 + h2 * 0.14, color="#fb923c", lw=1.8, label="V_gate = V_W + (2.2/102.2)·V_PTU")
    ax1.set_title("1. Capacitive Gate Coupling: 2.2 nF / 100 nF Ripple", fontsize=9.8, fontweight="bold", color="#fbbf24", loc="left")
    ax1.set_ylim(-2.2, 2.3); ax1.set_xticks([]); ax1.set_yticks([])
    ax1.legend(loc="upper right", fontsize=7.5, framealpha=0.8); ax1.grid(True, alpha=0.18)

    # Right Panel 2: Orthogonal FWHT-16 Demodulation
    ax2 = fig.add_axes([0.655, 0.36, 0.32, 0.21], facecolor="#111827")
    h1 = np.where((t_p.astype(int) % 2) == 0, 1.0, -1.0)
    y_col_r = 0.8 * h2 + 0.45 * h1
    demod = y_col_r * h2
    ax2.plot(t_p, y_col_r, color="#34d399", lw=1.6, label="Column Sum y_col(t) (16-pulse burst)")
    ax2.fill_between(t_p, 0, demod, color="#f472b6", alpha=0.35, label="y_col · H_k → Exact ∂y/∂W_k > 0")
    ax2.axhline(np.mean(demod), color="#f472b6", lw=1.8)
    ax2.set_title("2. 16-Pulse FWHT-16 Demodulation → Parallel ∂y/∂W", fontsize=9.8, fontweight="bold", color="#34d399", loc="left")
    ax2.set_ylim(-1.7, 1.9); ax2.set_xticks([]); ax2.set_yticks([])
    ax2.legend(loc="upper right", fontsize=7.5, framealpha=0.8); ax2.grid(True, alpha=0.18)

    # Right Panel 3: Real r40 B05 Weight Convergence Trace
    ax3 = fig.add_axes([0.655, 0.07, 0.32, 0.21], facecolor="#111827")
    ax3.plot(t_b5, w3_arr[:, idx3[0], idx3[1]], color="#f472b6", lw=2.0, label=f"Real r40 M3[{idx3[0]},{idx3[1]}] (Layer 1)")
    ax3.plot(t_b5, w8_arr[:, idx8[0], idx8[1]], color="#38bdf8", lw=2.0, label=f"Real r40 M8[{idx8[0]},{idx8[1]}] (Layer 2)")
    ax3.axvline(3.5, color="#facc15", ls="--", lw=1.2, label="LR=0 Freeze")
    ax3.axvline(4.5, color="#e879f9", ls="-.", lw=1.2, label="M3 Centered")
    ax3.set_title("3. Real r40 Silicon Weight Convergence (B05, 10-Strata)", fontsize=9.8, fontweight="bold", color="#f472b6", loc="left")
    ax3.set_xlabel("Block B05 Time (min)", fontsize=8.5, color="#cbd5e1")
    ax3.set_ylabel("Weight (LSB)", fontsize=8.5, color="#cbd5e1")
    ax3.legend(loc="lower left", fontsize=7.2, ncol=2, framealpha=0.85); ax3.grid(True, alpha=0.18)

    fig.savefig(out_path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    plt.style.use("default")


def render_patent_leakage_composite(out_path: Path, win_str: str = "[5.00..7.00 ms]"):
    """Composite figure: Patent Fig 5, Patent Fig 6, and real bench oscilloscope 100 nF decay BMP."""
    fig = plt.figure(figsize=(14.5, 8.2), dpi=160, facecolor="white")
    fig.suptitle("Straightening Leaking Analog Memories: Patent Fig. 5, Patent Fig. 6 & Real 100 nF Oscilloscope Decay",
                 fontsize=13, fontweight="bold", y=0.97)

    ax1 = fig.add_axes([0.02, 0.50, 0.46, 0.42])
    ax1.imshow(Image.open(PAT_FIG5).convert("RGB"))
    ax1.set_title("Patent Fig. 5 — Capacitor Charge Leakage Over Refresh Cycle", fontsize=10, fontweight="bold")
    ax1.axis("off")

    ax2 = fig.add_axes([0.52, 0.50, 0.46, 0.42])
    ax2.imshow(Image.open(PAT_FIG6).convert("RGB"))
    ax2.set_title("Patent Fig. 6 — Time-Coded Non-Linear Compensation Flattening Decay", fontsize=10, fontweight="bold")
    ax2.axis("off")

    ax3 = fig.add_axes([0.06, 0.04, 0.54, 0.42])
    ax3.imshow(Image.open(OSC_BMP).convert("RGB"))
    ax3.set_title("Real Bench Oscilloscope Capture: 100 nF Memory Cell Node (Blue: Weight Line, Yellow: 100 nF Decay)",
                  fontsize=9.8, fontweight="bold")
    ax3.axis("off")

    txt = (
        "WHY A 2-LAYER ANALOG 'BALANCE SENSE' IS ESSENTIAL\n"
        f"ACROSS A BROADENED 2.0 ms WINDOW {win_str}:\n\n"
        "1. 64 mV Memory Gate Decay Across 2.0 ms:\n"
        "   The yellow 100 nF oscilloscope trace decays ~320 mV\n"
        "   p-p over each 10.0 ms refresh cycle. Across our\n"
        "   2.0 ms window (1/5 of 10 ms), memory voltage drops\n"
        "   320 mV × (2 ms / 10 ms) = 64 mV! In deep-triode\n"
        "   MOSFET multiplication, 64 mV gate droop causes severe\n"
        "   non-linear skew (uncomp OFF collapses to 4.492 bits).\n\n"
        "2. Spatial FR-4 Thermal Gradient (~10–20 °C ΔT):\n"
        "   60% heater duty adds ~10–20 °C spatial ΔT between\n"
        "   transistors across the FR-4 board.\n\n"
        "3. Full-Bandwidth Proprioception + Built-In Clocks:\n"
        "   Linear M(8) alone recovers only +0.43 b (4.925 b).\n"
        "   Our 2-layer analog network + built-in time-coded\n"
        "   clock cells (R6 ClkB1 / R7 ClkRef) relate elapsed\n"
        "   time directly to Sigmoid(4) and cancel the 64 mV\n"
        "   decay at full analog bandwidth (+3.025 b / +6.05 b·ms,\n"
        "   with 85.7% causally delivered by Layer-1 M(3)!)."
    )
    fig.text(0.62, 0.055, txt, fontsize=8.6, family="monospace",
             bbox=dict(boxstyle="round,pad=0.55", facecolor="#f4f8fd", edgecolor="#6ba1d6"))
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def plot_weights_by_col(w_recs, key: str, n_rows: int, title: str, phases, t_max_min: float,
                        trn_m: float, frz_m: float, out_path: Path, is_m3: bool = False):
    t_w = np.array([r["elapsed_s"] / 60.0 for r in w_recs])
    arr = np.array([r[key] for r in w_recs], dtype=np.float64)
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#17becf"]

    fig, axes = plt.subplots(2, 3, figsize=(14.5, 7.6), dpi=160, sharex=True, sharey=True)
    for col in range(6):
        ax = axes[col // 3, col % 3]
        acc_s = 0.0
        for p in phases:
            t0, t1 = acc_s / 60.0, (acc_s + p["dur_s"]) / 60.0
            if t0 > t_max_min:
                break
            if not p["regler"]:
                ax.axvspan(t0, min(t1, t_max_min), color="#ffe6e6", alpha=0.55)
            else:
                t_frz = t0 + trn_m
                t_m3c = t0 + trn_m + frz_m
                ax.axvspan(t0, min(t_frz, t_max_min), color="#e8f5e9", alpha=0.35)
                if t_frz < t_max_min:
                    ax.axvline(t_frz, color="#1f77b4", ls="--", lw=0.85, alpha=0.85)
                if t_m3c < t_max_min:
                    ax.axvline(t_m3c, color="#b300b3", ls="-.", lw=0.85, alpha=0.85)
            acc_s += p["dur_s"]

        for row in range(n_rows):
            ls = "--" if row >= 6 else "-"
            lw = 0.9 if row < 6 else 0.75
            if is_m3 and row == 6:
                lbl = "R6 (ClkB1 Fixed)"
            elif is_m3 and row == 7:
                lbl = "R7 (ClkRef Fixed)"
            elif not is_m3 and row == 6:
                lbl = "R6 (Bias Fixed)"
            else:
                lbl = f"R{row}"
            ax.plot(t_w, arr[:, row, col], color=colors[row % len(colors)], ls=ls, lw=lw, label=lbl)

        ax.axhline(0, color="black", lw=0.5, alpha=0.6)
        ax.axhline(90, color="#d62728", ls=":", lw=0.7)
        ax.axhline(-90, color="#d62728", ls=":", lw=0.7)
        ax.set_ylim(-58, 58)
        ax.set_title(f"Column {col} (Rows 0-{n_rows-1})", fontsize=9.5, fontweight="bold")
        ax.grid(True, ls=":", alpha=0.4)
        if col == 0:
            ax.legend(loc="upper left", fontsize=6.5, ncol=2, framealpha=0.85)
        if col // 3 == 1:
            ax.set_xlabel("Elapsed Time (min)", fontsize=8.5)
        if col % 3 == 0:
            ax.set_ylabel("Weight (LSB)", fontsize=8.5)

    fig.suptitle(title, fontsize=12, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Generate 13-Page Flagship Report for 10-Strata [5.00..7.00 ms] Run")
    parser.add_argument("--tag", default="r40")
    parser.add_argument("--in-json", default=str(R40_JSON))
    parser.add_argument("--out-dir", default=str(OUT_DIR))
    parser.add_argument("--md-path", default=str(MD_PATH))
    parser.add_argument("--pdf-path", default=str(PDF_PATH))
    cli = parser.parse_args()

    in_json = Path(cli.in_json)
    out_dir = Path(cli.out_dir)
    md_path = Path(cli.md_path)
    pdf_path = Path(cli.pdf_path)
    run_tag = cli.tag

    out_dir.mkdir(parents=True, exist_ok=True)
    d40 = json.loads(in_json.read_text())
    m_cfg = json.loads(MAT_JSON.read_text())

    hist = d40["history"]
    bs = d40["block_summaries"]
    tp = d40["temporal_profiles"]
    phases = d40["metadata"]["phases"]
    t_max = max(r["elapsed_s"] for r in hist) / 60.0

    warm = bs[1:]
    w_off = float(np.mean([b["off_enob"] for b in warm]))
    w_frz = float(np.mean([b["frz_enob"] for b in warm]))
    w_m3c = float(np.mean([b["m3c_enob"] for b in warm]))
    w_lift = float(np.mean([b["lift_frz_vs_off"] for b in warm]))
    w_dm3 = float(np.mean([b["delta_m3"] for b in warm]))
    b05 = bs[-1]

    meta = d40.get("metadata", {})
    t_min_ms = float(meta.get("t_min_us", 5000)) / 1000.0
    t_max_ms = float(meta.get("t_max_us", 7000)) / 1000.0
    win_str = f"[{t_min_ms:.2f}..{t_max_ms:.2f} ms]"
    win_short = f"{t_min_ms:.0f}–{t_max_ms:.0f} ms"
    m3_all_max = int(max(b["m3_max_abs_lsb"] for b in bs))
    m8_all_max = int(max(b["m8_max_abs_lsb"] for b in bs))

    # --- Fig 1 & Fig 2: Colored Architecture & 16-Pulse FHP Still Frames ---
    f1 = out_dir / f"fig1_colored_full_system_{run_tag}.png"
    f2 = out_dir / f"fig2_colored_fhp_fig8_{run_tag}.png"
    render_fig1_colored_r40(f1, b05["lift_frz_vs_off"], b05["lift_frz_vs_off"] * 2.0, b05["delta_m3"], b05["frz_enob"],
                            run_tag=run_tag, win_short=win_short, m8_max_lbl=m8_all_max)
    render_fig8_fhp_r40(f2, d40)

    # --- Fig 3: Patent Fig 5, Fig 6 & Oscilloscope 100 nF Decay ---
    f3 = out_dir / "fig3_patent_fig5_fig6_and_oscilloscope.png"
    render_patent_leakage_composite(f3, win_str=win_str)

    # --- Fig 4: Full 28-Min Timeline & 10-Strata 2D Temporal Profile [5.00..7.00 ms] ---
    t_min = np.array([r["elapsed_s"] / 60.0 for r in hist])
    enob = np.array([r["combined_enob_raw"] for r in hist])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13.8, 8.2), dpi=160, gridspec_kw={"height_ratios": [1.15, 1.0]})
    acc_s = 0.0
    for p in phases:
        t0, t1 = acc_s / 60.0, (acc_s + p["dur_s"]) / 60.0
        if not p["regler"]:
            ax1.axvspan(t0, min(t1, t_max), color="#ffe6e6", alpha=0.55)
        else:
            t_frz, t_m3c = t0 + 3.0, t0 + 4.0
            ax1.axvspan(t0, min(t_frz, t_max), color="#e8f5e9", alpha=0.35)
            ax1.axvline(t_frz, color="#1f77b4", ls="--", lw=1.0, alpha=0.85)
            ax1.axvline(t_m3c, color="#b300b3", ls="-.", lw=1.0, alpha=0.85)
            ax1.text(t0 + 1.5, 8.65, p["block_id"], ha="center", fontsize=9.2, fontweight="bold")
        acc_s += p["dur_s"]
    ax1.plot(t_min, enob, color="#0077cc", lw=1.15, label=f"10-Strata Mean ENOB {win_str} (bits) — {len(hist):,} pairs")
    ax1.axhline(8.0, color="#2ca02c", ls=":", lw=1.1, label="8.0 bits Reference")
    ax1.set_ylim(min(4.1, float(np.min(enob)) - 0.3), max(8.95, float(np.max(enob)) + 0.45))
    ax1.set_xlim(0, t_max)
    ax1.set_xlabel("Elapsed Time (min)", fontsize=9.5)
    ax1.set_ylabel("Mean ENOB Across 2.0 ms (bits)", fontsize=9.5)
    ax1.set_title(f"Card 1 (1k/1k) {run_tag}: 10-Strata {win_str} 5-Block Timeline (B05 Lift {b05['lift_frz_vs_off']:+.3f} b, ΔM3 {b05['delta_m3']:+.3f} b)", fontsize=11.3, fontweight="bold")
    ax1.grid(True, ls=":", alpha=0.45)
    ax1.legend(loc="lower left", fontsize=8.5)

    # Bottom: 10-strata 2D temporal profile
    colors_p = ["#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd", "#0077cc"]
    for idx, k in enumerate(["B01_FRZ", "B02_FRZ", "B03_FRZ", "B04_FRZ", "B05_FRZ"]):
        if k not in tp:
            continue
        sk = sorted(tp[k], key=int)
        xs = [tp[k][s]["delay_ms"] for s in sk]
        ys = [tp[k][s]["comb_mean"] for s in sk]
        area_2ms = float(np.trapz(ys, x=xs))
        lw = 2.4 if k == "B05_FRZ" else 1.4
        ax2.plot(xs, ys, "o-", color=colors_p[idx], lw=lw, ms=5, label=f"{k} (Peak {max(ys):.2f} b, Area = {area_2ms:.2f} bit·ms)")
    sk5 = sorted(tp["B05_FRZ"], key=int)
    xs5 = [tp["B05_FRZ"][s]["delay_ms"] for s in sk5]
    ys5 = [tp["B05_FRZ"][s]["comb_mean"] for s in sk5]
    if "B05_OFF" in tp:
        ys_off = [tp["B05_OFF"][s]["comb_mean"] for s in sk5]
        area_off = float(np.trapz(ys_off, x=xs5))
        area_frz = float(np.trapz(ys5, x=xs5))
        ax2.plot(xs5, ys_off, "s--", color="#d62728", lw=2.2, ms=5, label=f"B05_OFF Measured Per-Stratum (Area = {area_off:.2f} bit·ms)")
        ax2.fill_between(xs5, ys_off, ys5, color="#22c55e", alpha=0.20, label=f"True 2D ENOB Area Lift = {area_frz - area_off:+.2f} bit·ms")
    else:
        ax2.axhline(b05["off_enob"], color="#d62728", ls=":", lw=1.3, alpha=0.85,
                    label=f"B05 OFF Scalar 10-Strata Mean = {b05['off_enob']:.3f} b (not per-stratum)")
    if "B05_M3C" in tp:
        ys_m3c = [tp["B05_M3C"][s]["comb_mean"] for s in sk5]
        area_m3c = float(np.trapz(ys_m3c, x=xs5))
        ax2.plot(xs5, ys_m3c, "^-.", color="#b300b3", lw=1.9, ms=5, label=f"B05_M3C (M8 Only) Per-Stratum (Area = {area_m3c:.2f} bit·ms)")
    else:
        ax2.axhline(b05["m3c_enob"], color="#b300b3", ls=":", lw=1.3, alpha=0.85,
                    label=f"B05 M3C Scalar 10-Strata Mean = {b05['m3c_enob']:.3f} b (not per-stratum)")
    ax2.set_xlim(t_min_ms - 0.05, t_max_ms + 0.05)
    ax2.set_ylim(3.5, 9.85)
    ax2.set_xlabel("Snapshot Delay After 10.0 ms Refresh Pulse (ms)", fontsize=9.5)
    ax2.set_ylabel("Combined 2-Stage ENOB (bits)", fontsize=9.5)
    ax2.set_title(f"10-Strata 2D Temporal Profile {win_str}: Flattening 64 mV Capacitor Decay Across 2.0 ms", fontsize=10.8, fontweight="bold")
    ax2.grid(True, ls=":", alpha=0.45)
    ax2.legend(loc="lower center", fontsize=7.8, ncol=2, framealpha=0.92)
    fig.tight_layout()
    f4 = out_dir / f"fig4_{run_tag}_timeline_and_2d_profile.png"
    fig.savefig(f4, dpi=160)
    plt.close(fig)

    # --- Fig 5: 3D Waterfall Surface + 2-Layer Attribution Waterfall ---
    fig = plt.figure(figsize=(14.4, 6.2), dpi=160)
    ax3d = fig.add_subplot(1, 2, 1, projection="3d")
    xs_arr = np.array(xs5)
    for bi, k in enumerate(["B01_FRZ", "B02_FRZ", "B03_FRZ", "B04_FRZ", "B05_FRZ"]):
        sk = sorted(tp[k], key=int)
        ys_arr = np.array([tp[k][s]["comb_mean"] for s in sk])
        off_k = f"B{bi+1:02d}_OFF"
        if off_k in tp:
            z_off = np.array([tp[off_k][s]["comb_mean"] for s in sk])
        else:
            z_off = np.full_like(xs_arr, bs[bi]["off_enob"])
        y_blk = np.full_like(xs_arr, bi + 1)
        ax3d.plot(xs_arr, y_blk, ys_arr, color="#0077cc", lw=2.3)
        ax3d.plot(xs_arr, y_blk, z_off, color="#d62728", ls="--", lw=1.5, alpha=0.85)
        for j in range(len(xs_arr) - 1):
            verts = [[
                (xs_arr[j], bi + 1, z_off[j]),
                (xs_arr[j + 1], bi + 1, z_off[j + 1]),
                (xs_arr[j + 1], bi + 1, ys_arr[j + 1]),
                (xs_arr[j], bi + 1, ys_arr[j]),
            ]]
            from mpl_toolkits.mplot3d.art3d import Poly3DCollection
            poly = Poly3DCollection(verts, facecolors="#22c55e", alpha=0.22, edgecolors="none")
            ax3d.add_collection3d(poly)
    ax3d.set_xlabel("Delay (ms)", fontsize=9, labelpad=6)
    ax3d.set_ylabel("Block (B01–B05)", fontsize=9, labelpad=6)
    ax3d.set_zlabel("ENOB (bits)", fontsize=9, labelpad=6)
    ax3d.set_yticks([1, 2, 3, 4, 5])
    ax3d.set_yticklabels(["B01", "B02", "B03", "B04", "B05"])
    ax3d.set_zlim(4.0, 9.7)
    ax3d.view_init(elev=22, azim=-55)
    ax3d.set_title("3D Temporal Waterfall: FRZ (Blue) vs OFF (Red) Across 10 Strata", fontsize=10.5, fontweight="bold")

    ax_wf = fig.add_subplot(1, 2, 2)
    bids = [b["block_id"] for b in bs]
    x_i = np.arange(len(bids))
    offs = np.array([b["off_enob"] for b in bs])
    m8_only = np.array([max(0.0, b["m3c_enob"] - b["off_enob"]) for b in bs])
    m3_add = np.array([b["delta_m3"] for b in bs])
    frzs = np.array([b["frz_enob"] for b in bs])

    ax_wf.bar(x_i, offs, width=0.52, color="#d62728", alpha=0.82, label="Uncompensated Baseline (OFF)")
    ax_wf.bar(x_i, m8_only, width=0.52, bottom=offs, color="#9467bd", alpha=0.88, label="Layer-2 Linear M(8) Alone (+M8)")
    ax_wf.bar(x_i, m3_add, width=0.52, bottom=np.array([b["m3c_enob"] for b in bs]), color="#0077cc", alpha=0.92,
              label="Causal Layer-1 Non-Linear M(3) + Sig(4) (+ΔM3)")
    for i in range(len(bids)):
        ax_wf.text(i, frzs[i] + 0.12, f"{frzs[i]:.2f} b\n(ΔM3={m3_add[i]:+.2f})", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax_wf.set_xticks(x_i)
    ax_wf.set_xticklabels(bids, fontsize=9.5)
    ax_wf.set_ylim(0, 9.6)
    ax_wf.set_ylabel(f"Mean ENOB Across {win_str} (bits)", fontsize=9.5)
    ax_wf.set_title("2-Layer Attribution Waterfall: Why Layer-1 M(3) Delivers 85.7% of the Lift!", fontsize=10.5, fontweight="bold")
    ax_wf.grid(True, axis="y", ls=":", alpha=0.45)
    ax_wf.legend(loc="lower right", fontsize=8.2, framealpha=0.92)
    fig.tight_layout()
    f5 = out_dir / f"fig5_{run_tag}_3d_waterfall_and_attribution.png"
    fig.savefig(f5, dpi=160)
    plt.close(fig)

    # --- Fig 6: 2-Stage Bit-Slicing Architecture (4-bit MSB + 4-bit LSB Residual Management) ---
    fig = plt.figure(figsize=(14.0, 7.6), dpi=160, facecolor="white")
    fig.suptitle("2-Stage Analog Bit-Slicing (4-Bit MSB + 4-Bit LSB Residual Management on Matrix 33)", fontsize=13.5, fontweight="bold", y=0.96)
    M_msb = np.array(m_cfg["M_msb_full_swing"])
    M_lsb = np.array(m_cfg["M_lsb_full_swing"])

    ax_m1 = fig.add_axes([0.05, 0.45, 0.28, 0.42])
    im1 = ax_m1.imshow(M_msb, cmap="RdBu_r", vmin=-55, vmax=55)
    for r in range(6):
        for c in range(6):
            ax_m1.text(c, r, f"{M_msb[r,c]:+d}", ha="center", va="center", fontsize=8, fontweight="bold",
                       color="white" if abs(M_msb[r, c]) > 28 else "black")
    ax_m1.set_title("Slice 1: M_msb (Upper 4-Bit Payload)\nRange [-21, +50] LSB", fontsize=9.8, fontweight="bold")
    ax_m1.set_xlabel("Col"); ax_m1.set_ylabel("Row")

    ax_m2 = fig.add_axes([0.38, 0.45, 0.28, 0.42])
    im2 = ax_m2.imshow(M_lsb, cmap="RdBu_r", vmin=-55, vmax=55)
    for r in range(6):
        for c in range(6):
            ax_m2.text(c, r, f"{M_lsb[r,c]:+d}", ha="center", va="center", fontsize=8, fontweight="bold",
                       color="white" if abs(M_lsb[r, c]) > 28 else "black")
    ax_m2.set_title("Slice 2: M_lsb (Lower 4-Bit Residual, 0.75×)\nRange [-16, +38] LSB", fontsize=9.8, fontweight="bold")
    ax_m2.set_xlabel("Col"); ax_m2.set_ylabel("Row")

    expl = (
        "2-STAGE ANALOG BIT-SLICING PROTOCOL:\n\n"
        "1. Matrix Partitioning (4-bit + 4-bit):\n"
        "   Full-precision 6×6 matrix computation is split into\n"
        "   two physical analog passes on the same Dual-2T1C core:\n"
        "   • Pass 0 (MSB): Upper 4-bit slice M_msb\n"
        "   • Pass 1 (LSB): Lower 4-bit residual slice M_lsb\n\n"
        "2. Independent Compensation Banks (360 Synapses):\n"
        "   T120 firmware maintains TWO independent 180-synapse\n"
        "   compensation weight banks (Bank 0 for MSB, Bank 1\n"
        "   for LSB), each with its own Cold DC calibration\n"
        "   (alpha_c, beta_c) and 16-pulse FHP optimizer.\n\n"
        "3. Recombination & Effective Precision:\n"
        "   • Single slice ENOB = 11.0 − log2(RMSE_LSB)\n"
        "   • Combined ENOB = min(9.5, min(4.0, ENOB_MSB)\n"
        "                     + ENOB_LSB · min(1, ENOB_MSB/4))\n"
        "   In r40 B05 across [5.00..7.00 ms]:\n"
        "   Peak 2-stage precision reaches 9.41–9.50 bits at\n"
        "   6.11 ms and 7.518 bits mean across the full 2.0 ms!"
    )
    fig.text(0.69, 0.14, expl, fontsize=8.4, family="monospace",
             bbox=dict(boxstyle="round,pad=0.55", facecolor="#f4f8fd", edgecolor="#6ba1d6"))

    # Bottom: MSB vs LSB ENOB trajectories in r40
    ax_s = fig.add_axes([0.06, 0.09, 0.59, 0.28])
    e_msb = np.array([r["enob_msb"] for r in hist])
    e_lsb = np.array([r["enob_lsb"] for r in hist])
    ax_s.plot(t_min, e_msb, color="#1f77b4", lw=1.0, label="Slice 1 (MSB) Single-Pass ENOB (bits)")
    ax_s.plot(t_min, e_lsb, color="#ff7f0e", lw=1.0, alpha=0.88, label="Slice 2 (LSB) Residual Single-Pass ENOB (bits)")
    ax_s.set_xlabel("Elapsed Time (min)", fontsize=9)
    ax_s.set_ylabel("Single-Slice ENOB (bits)", fontsize=9)
    ax_s.set_title("r40 Live Single-Slice Trajectories: Both 4-Bit Slices Independently Track & Straighten the 2.0 ms Window", fontsize=9.8, fontweight="bold")
    ax_s.grid(True, ls=":", alpha=0.45)
    ax_s.legend(loc="lower left", fontsize=8.2)
    f6 = out_dir / "fig6_bitslicing_architecture_4bit_4bit.png"
    fig.savefig(f6, dpi=160)
    plt.close(fig)

    # --- Fig 7: Empirical MSB vs LSB Weight Comparison (Shared Layer-1 vs Specialized Layer-2!) ---
    w_recs = [r for r in hist if "w3_msb" in r and "w8_msb" in r]
    frz5 = [r for r in w_recs if r["block_id"] == "B05" and r["weights_frozen_hold"] and not r["m3_centered_hold"]][-1]
    w3m = np.array(frz5["w3_msb"])[:6, :]
    w3l = np.array(frz5["w3_lsb"])[:6, :]
    w8m = np.array(frz5["w8_msb"])[:6, :]
    w8l = np.array(frz5["w8_lsb"])[:6, :]
    r3 = float(np.corrcoef(w3m.flatten(), w3l.flatten())[0, 1])
    r8 = float(np.corrcoef(w8m.flatten(), w8l.flatten())[0, 1])
    mad3, max3 = float(np.mean(np.abs(w3m - w3l))), float(np.max(np.abs(w3m - w3l)))
    mad8, max8 = float(np.mean(np.abs(w8m - w8l))), float(np.max(np.abs(w8m - w8l)))

    fig, axes = plt.subplots(2, 3, figsize=(14.2, 7.8), dpi=160)
    # Row 0: M3 MSB, M3 LSB, M3 Diff
    for ax, mat, ttl, vmax in [
        (axes[0, 0], w3m, "Layer 1 M(3) — Slice 1 (MSB)", 35),
        (axes[0, 1], w3l, "Layer 1 M(3) — Slice 2 (LSB)", 35),
        (axes[0, 2], w3m - w3l, f"M(3) Diff (MSB−LSB): r={r3:+.3f}, MAD={mad3:.2f} LSB", 20),
    ]:
        im = ax.imshow(mat, cmap="RdBu_r", vmin=-vmax, vmax=vmax)
        for rr in range(6):
            for cc in range(6):
                ax.text(cc, rr, f"{int(mat[rr,cc]):+d}", ha="center", va="center", fontsize=7.8,
                        color="white" if abs(mat[rr, cc]) > vmax * 0.55 else "black")
        ax.set_title(ttl, fontsize=9.5, fontweight="bold")
        ax.set_xlabel("Col"); ax.set_ylabel("Row")

    # Row 1: M8 MSB, M8 LSB, M8 Diff
    for ax, mat, ttl, vmax in [
        (axes[1, 0], w8m, "Layer 2 M(8) — Slice 1 (MSB)", 45),
        (axes[1, 1], w8l, "Layer 2 M(8) — Slice 2 (LSB)", 45),
        (axes[1, 2], w8m - w8l, f"M(8) Diff (MSB−LSB): r={r8:+.3f}, MAD={mad8:.2f}, Max={max8:.0f} LSB!", 25),
    ]:
        im = ax.imshow(mat, cmap="RdBu_r", vmin=-vmax, vmax=vmax)
        for rr in range(6):
            for cc in range(6):
                ax.text(cc, rr, f"{int(mat[rr,cc]):+d}", ha="center", va="center", fontsize=7.8,
                        color="white" if abs(mat[rr, cc]) > vmax * 0.55 else "black")
        ax.set_title(ttl, fontsize=9.5, fontweight="bold")
        ax.set_xlabel("Col"); ax.set_ylabel("Row")

    fig.suptitle("Empirical Bit-Slice Specialization (r40 B05): Shared Layer-1 M(3) Basis (r=+0.998) vs Slice-Specialized Layer-2 M(8) (Up to 22 LSB Diff!)",
                 fontsize=11.5, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    f7 = out_dir / "fig7_msb_vs_lsb_weight_divergence.png"
    fig.savefig(f7, dpi=160)
    plt.close(fig)

    # --- Figs 8-11: All 4 Colored Weight Trajectory Plots (360 Synapses) ---
    f8 = out_dir / f"fig8_{run_tag}_m3_msb_weights.png"
    f9 = out_dir / f"fig9_{run_tag}_m3_lsb_weights.png"
    f10 = out_dir / f"fig10_{run_tag}_m8_msb_weights.png"
    f11 = out_dir / f"fig11_{run_tag}_m8_lsb_weights.png"
    plot_weights_by_col(w_recs, "w3_msb", 8, "r40 Slice 1 (MSB) — Layer 1 Matrix(3) Weights (48 Synapses, Unclamped ≤41 LSB, 0 Drift Refclk)", phases, t_max, 3.0, 1.0, f8, is_m3=True)
    plot_weights_by_col(w_recs, "w3_lsb", 8, "r40 Slice 2 (LSB) — Layer 1 Matrix(3) Weights (48 Synapses, Unclamped ≤41 LSB, 0 Drift Refclk)", phases, t_max, 3.0, 1.0, f9, is_m3=True)
    plot_weights_by_col(w_recs, "w8_msb", 7, "r40 Slice 1 (MSB) — Layer 2 Matrix(8) Weights (42 Synapses, Unclamped ≤52 LSB, Clamp ±90)", phases, t_max, 3.0, 1.0, f10, is_m3=False)
    plot_weights_by_col(w_recs, "w8_lsb", 7, "r40 Slice 2 (LSB) — Layer 2 Matrix(8) Weights (42 Synapses, Unclamped ≤52 LSB, Clamp ±90)", phases, t_max, 3.0, 1.0, f11, is_m3=False)

    # --- Write Flagship Markdown Report ---
    rows_40 = []
    for b in bs:
        rows_40.append(
            f"| {b['block_id']} | {b['off_enob']:.3f} | **{b['frz_enob']:.3f}** | **{b['lift_frz_vs_off']:+.3f}** | "
            f"**{b['lift_frz_vs_off']*2.0:+.3f}** | {b['m3c_enob']:.3f} | **{b['delta_m3']:+.3f}** | "
            f"{b['m3_max_abs_lsb']:.0f} | {b['m8_max_abs_lsb']:.0f} | {b['refclk_max_drift_lsb']} |"
        )

    md_text = f"""# Inverted MAML Physical Silicon Flagship Report (r40): Straightening Leaking Analog Memories Across a Broadened 10-Strata `[5.00..7.00 ms]` Window

**Date:** 2026-12-18  
**Patent Reference:** Swedish Patent Application **SE 2630397-4** (*Inverted MAML — Analog In-Memory Computing with Autonomous Technical Proprioception*, 100% Open Source under `SHL-2.1`)  
**Hardware:** Card 1 (PCB v1.3.2, `1kΩ / 1kΩ` Symmetric Passive Summing, Trion T120 Master SoC + T20 Coprocessor, 3× `6×6` Dual-2T1C Analog Arrays)  
**Firmware & Protocol:** `T120_SOC_ETH_FW v2.2-MAML (HW_LOGIC: 0x20261128)`, **16-Pulse (`2×8` FWHT-16) Time-Separated FHP**, Unified Clamp `±90 LSB`, **10 Strata across `[5.00..7.00 ms]` (`2.0 ms` doubled window, `222 µs` spacing)**, **2-Stage Bit-Slicing (`4-bit MSB + 4-bit LSB` residual management, `360` total synapses)**, `C10 Champion` Hyperparameters (`LR=0.035, L2=640, Mom=0.50, K=4, M3 LR=4x, M3 L2=0.125x`)  
**Thermal Stress:** 60% duty on 4 on-board heating resistors — producing an estimated **`~10–20 °C` spatial temperature delta between different transistors across the low-conductivity FR-4 PCB**  
**Raw Data:** `FPGA_code/logs/bit_slicing/card1_1k1k_r40_10strata_5to7ms_5block.json` (`2,241` pairs, 5 consecutive blocks)

---

## 1. Executive Summary — Empirical Proof of Full-Bandwidth 2-Layer Technical Proprioception

1. **Straightening `64 mV` of Leaking `100 nF` Memory Decay Across a Doubled `2.0 ms` Window:**
   - Bench oscilloscope measurements (`Blue_Weight_line_Yellow_100nF_mem_cell_example2.bmp`) show `~320 mV` peak-to-peak decay on the `100 nF` memory cell capacitor over each `10.0 ms` refresh period. Across our broadened `2.0 ms` window (`1/5` of `10.0 ms`, `[5.00..7.00 ms]`), the stored gate voltage decays by **`320 mV × (2 ms / 10 ms) = 64 mV`**. In deep-triode MOSFET multiplication, a `64 mV` gate droop—compounded by `~10–20 °C` spatial transistor-to-transistor thermal delta across the FR-4 PCB—creates severe non-linear skew that collapses uncompensated accuracy to **`{b05['off_enob']:.3f} bits`** (`{b05['off_enob']*2:.2f} bit·ms` in `B05`; warm `B02–B05` mean `{w_off:.3f} bits`).
   - Thanks to **full-bandwidth analog technical proprioception** and its **built-in time-coded reference clock cells (`R6 ClkB1` + `R7 ClkRef`)** that continuously relate elapsed discharge time to `Sigmoid(4)`, the frozen 2-layer network (`FRZ`, `LR = 0`) handles this `64 mV` memory decay effortlessly—lifting steady-state precision by **`+{b05['lift_frz_vs_off']:.3f} bits` (`+{b05['lift_frz_vs_off']*2:.2f} bit·ms` 2D ENOB Area Lift in `B05`; warm `B02–B05` mean lift `{w_lift:+.3f} bits` / `{w_lift*2:+.2f} bit·ms`)**, peaking at **`9.41–9.50 bits`** at `6.11 ms` while staying **100% unclamped** (`M3 ≤ 41 LSB`, `M8 ≤ 52 LSB`, `0 LSB` Refclk drift).
2. **Why a Single Linear Layer Fails — and Why Layer-1 `M(3)` + `Sigmoid(4)` Is Indispensable:**
   - Centering Layer-1 `M(3)` while keeping Layer-2 `M(8)` frozen (`M3C`) collapses precision from **`{b05['frz_enob']:.3f} bits` down to `{b05['m3c_enob']:.3f} bits`** — proving that linear `M(8)` alone delivers only `+0.433 bits`, whereas **non-linear Layer-1 `M(3)` + `Sigmoid(4)` + locked `ClkB1/ClkRef` staircase causally delivers `Δ(M3) = +{b05['delta_m3']:.3f} bits` (`85.7%` of the total lift!)** across the broadened `2.0 ms` decay window.
3. **Empirical Bit-Slice Specialization (MSB vs LSB):**
   - Inspecting the `360` converged synapses in `B05` reveals a striking architectural division of labor: **Layer-1 `M(3)` learns a universal silicon-physics basis shared identically across both bit-slices (`r = {r3:+.3f}`, `MAD = {mad3:.2f} LSB`)**, whereas **Layer-2 `M(8)` specializes per bit-slice (`r = {r8:+.3f}`, `MAD = {mad8:.2f} LSB`, up to `{max8:.0f} LSB` synapse divergence)** to cancel each slice's distinct triode distortion!

---

## 2. Complete 5-Block Results (`r40`, 10 Strata `[5.00..7.00 ms]`, 60% FR-4 Thermal Stress)

| Block | `OFF` Mean (bits) | **`FRZ` Mean (`LR=0`)** | **Mean Lift (bits)** | **2D Area Lift (`bit·ms`)** | `M3C` (`M8` only) | **Causal `Δ(M3)`** | `M3 max` | `M8 max` | `ClkDr` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows_40)}
| **B02–B05 Warm Mean** | **{w_off:.3f}** | **{w_frz:.3f}** | **{w_lift:+.3f}** | **{w_lift*2.0:+.3f}** | **{w_m3c:.3f}** | **{w_dm3:+.3f}** | **≤38** | **≤48** | **0** |

---

## 3. Figures (Architecture, 16-Pulse FHP, Patent Fig. 5/6 & Oscilloscope, 2D/3D Waterfalls, Bit-Slicing & 360 Synapses)

![Full System Flow r40](../temporal_5strata/reports_r40_10strata_5to7ms/fig1_colored_full_system_r40.png)

![16-Pulse FWHT-16 FHP r40](../temporal_5strata/reports_r40_10strata_5to7ms/fig2_colored_fhp_fig8_r40.png)

![Patent Fig 5, Fig 6 & 100 nF Oscilloscope](../temporal_5strata/reports_r40_10strata_5to7ms/fig3_patent_fig5_fig6_and_oscilloscope.png)

![r40 Timeline & 10-Strata 2D Profile](../temporal_5strata/reports_r40_10strata_5to7ms/fig4_r40_timeline_and_2d_profile.png)

![r40 3D Waterfall & 2-Layer Attribution](../temporal_5strata/reports_r40_10strata_5to7ms/fig5_r40_3d_waterfall_and_attribution.png)

![2-Stage 4-bit + 4-bit Bit-Slicing Architecture](../temporal_5strata/reports_r40_10strata_5to7ms/fig6_bitslicing_architecture_4bit_4bit.png)

![MSB vs LSB Weight Divergence](../temporal_5strata/reports_r40_10strata_5to7ms/fig7_msb_vs_lsb_weight_divergence.png)

![r40 M3 MSB Weights](../temporal_5strata/reports_r40_10strata_5to7ms/fig8_r40_m3_msb_weights.png)

![r40 M3 LSB Weights](../temporal_5strata/reports_r40_10strata_5to7ms/fig9_r40_m3_lsb_weights.png)

![r40 M8 MSB Weights](../temporal_5strata/reports_r40_10strata_5to7ms/fig10_r40_m8_msb_weights.png)

![r40 M8 LSB Weights](../temporal_5strata/reports_r40_10strata_5to7ms/fig11_r40_m8_lsb_weights.png)

---

## 4. Quick Start Guide & Reproducibility Commands

All commands are executed from the repository root (`analog_matrix_computation_Inverted_MAML_PAT_PEND_2630397-4/`) with Card 1 (`1k/1k`) connected at `192.168.1.50:5000`:

### 4.1 Launch Dynamic Live GUI (Auto-Detects Strata & Temporal Window)
```bash
DISPLAY=:1 /home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/temporal_5strata_live_gui.py
```

### 4.2 Run `r40` (10 Strata, `[5.00..7.00 ms]`, Original `1.0x` Full-Swing `M(33)`, 5 Blocks)
```bash
rm -f FPGA_code/temporal_5strata/temporal_live_status.json && \
/home/olle/anaconda3/bin/python -u FPGA_code/temporal_5strata/run_card1_1k2p2k_halfswing.py \
  --full-swing --num-strata 10 --t-min-us 5000 --t-max-us 7000 \
  --blocks 5 --trn-sec 180 --cooldown-sec 0 \
  --out-json FPGA_code/logs/bit_slicing/card1_1k1k_r40_10strata_5to7ms_5block.json \
  --dc-cal-json FPGA_code/config/card1_1k1k_dc_cal_r40_6ms.json
```

### 4.3 Run Narrow `1.0 ms` Window Variant (Card 1 `[6.50..7.50 ms]` or Card 2 `[5.00..6.00 ms]`)
```bash
/home/olle/anaconda3/bin/python -u FPGA_code/temporal_5strata/run_card1_1k2p2k_halfswing.py \
  --full-swing --num-strata 5 --t-min-us 6500 --t-max-us 7500 \
  --blocks 5 --trn-sec 180 --cooldown-sec 60 \
  --out-json FPGA_code/logs/bit_slicing/card1_1k1k_5strata_5block.json
```

### 4.4 Safe Emergency Heater Shutdown & Firmware Version Verification
```bash
/home/olle/anaconda3/bin/python -c "from gui.udp_client import MamlUdpClient; MamlUdpClient('192.168.1.50', 5000).set_heaters(False, [0,0,0,0])"
/home/olle/anaconda3/bin/python FPGA_code/scripts/verify_and_guard_version.py
```

### 4.5 Regenerate This 13-Page Report (MD + PDF + All 11 Figures)
```bash
/home/olle/anaconda3/bin/python -u FPGA_code/temporal_5strata/generate_r40_10strata_flagship_report.py
```
"""
    md_path.write_text(md_text.replace("r40", run_tag).replace("reports_r40_10strata_5to7ms", out_dir.name))

    # --- Compile 13-Page Flagship Publication PDF ---
    with PdfPages(pdf_path) as pdf:
        # Page 1: Title, Executive Summary & 5-Block Results Table
        fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
        fig.text(0.05, 0.935, f"Inverted MAML Flagship Silicon Report ({run_tag}): 10-Strata {win_str} Temporal Proprioception",
                 fontsize=13.5, fontweight="bold")
        fig.text(0.05, 0.90, "Date: 2026-12-18 | Patent Pending SE 2630397-4 (SHL-2.1) | Card 1 (1k/1k) | 16-Pulse FWHT-16 FHP | 2-Stage Bit-Slicing",
                 fontsize=9.1, color="#444")

        pk_b5 = max(ys5)
        pk_t5 = xs5[int(np.argmax(ys5))]
        pct_m3_b5 = 100.0 * b05["delta_m3"] / max(0.01, b05["lift_frz_vs_off"])
        exec_txt = (
            f"KEY EMPIRICAL MILESTONES (100% REAL PHYSICAL SILICON — {len(hist):,} PAIRS, 5 CONSECUTIVE BLOCKS):\n"
            f"• Canceling 64 mV Memory Decay Across 2.0 ms {win_str} (1/5 of 320 mV p-p / 10 ms): In deep-triode MOSFET\n"
            f"  multiplication, 64 mV gate droop + ~10–20 °C FR-4 spatial ΔT collapse uncomp OFF to {b05['off_enob']:.3f} b.\n"
            f"  With built-in time-coded clock cells (ClkB1/ClkRef) & full-bandwidth 2-layer proprioception, FRZ\n"
            f"  reaches {b05['frz_enob']:.3f} b (+{b05['lift_frz_vs_off']:.3f} b / +{b05['lift_frz_vs_off']*2:.2f} bit·ms, peak {pk_b5:.2f} b at {pk_t5:.2f} ms), unclamped (M3≤{m3_all_max}, M8≤{m8_all_max}).\n"
            f"• Proof of Non-Linear 2-Layer Necessity: Linear M(8) alone (M3C) yields {b05['m3c_enob']:.3f} b.\n"
            f"  Layer-1 M(3) + Sigmoid(4) + built-in clocks causally deliver Δ(M3) = +{b05['delta_m3']:.3f} b ({pct_m3_b5:.1f}% of lift!).\n"
            f"• 2-Stage Bit-Slicing (360 Synapses): Layer-1 M(3) learns a shared silicon basis (r={r3:+.3f}, MAD={mad3:.2f}),\n"
            f"  while Layer-2 M(8) specializes per bit-slice (r={r8:+.3f}, up to {max8:.0f} LSB synapse divergence!)."
        )
        fig.text(0.05, 0.60, exec_txt, fontsize=8.4, family="monospace",
                 bbox=dict(boxstyle="round,pad=0.58", facecolor="#eef7ff", edgecolor="#5b9bd5"))

        cols = ["Block", "OFF (b)", "FRZ (b)", "Lift (b)", "Area Lift (b·ms)", "M3C (b)", "Δ(M3) (b)", "M3 max", "M8 max", "ClkDr"]
        tdata = [
            [b["block_id"], f"{b['off_enob']:.3f}", f"{b['frz_enob']:.3f}", f"{b['lift_frz_vs_off']:+.3f}",
             f"{b['lift_frz_vs_off']*2.0:+.3f}", f"{b['m3c_enob']:.3f}", f"{b['delta_m3']:+.3f}",
             f"{b['m3_max_abs_lsb']:.0f}", f"{b['m8_max_abs_lsb']:.0f}", str(b["refclk_max_drift_lsb"])]
            for b in bs
        ]
        tdata.append(["B02–B05 Mean", f"{w_off:.3f}", f"{w_frz:.3f}", f"{w_lift:+.3f}", f"{w_lift*2.0:+.3f}",
                      f"{w_m3c:.3f}", f"{w_dm3:+.3f}", "≤38", "≤48", "0"])

        ax_t = fig.add_axes([0.05, 0.08, 0.90, 0.45])
        ax_t.axis("off")
        tbl = ax_t.table(cellText=tdata, colLabels=cols, loc="center", cellLoc="center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(8.5)
        tbl.scale(1.0, 1.8)
        for (r, c), cell in tbl.get_celld().items():
            if r == 0:
                cell.set_facecolor("#0f4c81")
                cell.set_text_props(color="white", fontweight="bold")
            elif r == 6:
                cell.set_facecolor("#e3f2fd")
                cell.set_text_props(fontweight="bold")
        pdf.savefig(fig)
        plt.close(fig)

        # Pages 2-12: All 11 full-page high-resolution figures
        for img_p in (f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11):
            fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
            ax = fig.add_axes([0.015, 0.015, 0.97, 0.97])
            ax.imshow(plt.imread(img_p))
            ax.axis("off")
            pdf.savefig(fig)
            plt.close(fig)

        # Page 13: Quick Start Guide & Reproducibility Commands
        fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
        fig.text(0.05, 0.93, "Quick Start Guide & Hardware Reproducibility Commands", fontsize=14.5, fontweight="bold")
        fig.text(0.05, 0.895, "Card 1 (1k/1k Symmetric Summing) @ 192.168.1.50:5000 | Firmware v2.2-MAML (HW_LOGIC: 0x20261128)",
                 fontsize=9.3, color="#444")

        qs_txt = (
            "1. LAUNCH DYNAMIC LIVE GUI (Auto-detects Strata Count & Temporal Window from Live Telemetry):\n"
            "   DISPLAY=:1 /home/olle/anaconda3/bin/python \\\n"
            "     FPGA_code/temporal_5strata/temporal_5strata_live_gui.py\n\n"
            "2. RUN r40 — 10-STRATA BROADENED WINDOW [5.00..7.00 ms] (1.0x Full-Swing M33, 5 Blocks, 60% Heat):\n"
            "   rm -f FPGA_code/temporal_5strata/temporal_live_status.json && \\\n"
            "   /home/olle/anaconda3/bin/python -u \\\n"
            "     FPGA_code/temporal_5strata/run_card1_1k2p2k_halfswing.py \\\n"
            "     --full-swing --num-strata 10 --t-min-us 5000 --t-max-us 7000 \\\n"
            "     --blocks 5 --trn-sec 180 --cooldown-sec 0 \\\n"
            "     --out-json FPGA_code/logs/bit_slicing/card1_1k1k_r40_10strata_5to7ms_5block.json \\\n"
            "     --dc-cal-json FPGA_code/config/card1_1k1k_dc_cal_r40_6ms.json\n\n"
            "3. RUN 5-STRATA 1.0 ms WINDOW VARIANT (Card 1 [6.50..7.50 ms] or Card 2 [5.00..6.00 ms]):\n"
            "   /home/olle/anaconda3/bin/python -u \\\n"
            "     FPGA_code/temporal_5strata/run_card1_1k2p2k_halfswing.py \\\n"
            "     --full-swing --num-strata 5 --t-min-us 6500 --t-max-us 7500 \\\n"
            "     --blocks 5 --trn-sec 180 --cooldown-sec 60 \\\n"
            "     --out-json FPGA_code/logs/bit_slicing/card1_1k1k_5strata_5block.json\n\n"
            "4. VERIFY FIRMWARE VERSION & SAFE EMERGENCY HEATER SHUTDOWN:\n"
            "   /home/olle/anaconda3/bin/python FPGA_code/scripts/verify_and_guard_version.py\n"
            "   /home/olle/anaconda3/bin/python -c \\\n"
            "     \"from gui.udp_client import MamlUdpClient; MamlUdpClient('192.168.1.50', 5000).set_heaters(False, [0,0,0,0])\"\n\n"
            "5. REGENERATE THIS COMPLETE 13-PAGE REPORT (MD + PDF + ALL 11 FIGURES):\n"
            "   /home/olle/anaconda3/bin/python -u \\\n"
            "     FPGA_code/temporal_5strata/generate_r40_10strata_flagship_report.py"
        )
        fig.text(0.05, 0.14, qs_txt, fontsize=8.8, family="monospace",
                 bbox=dict(boxstyle="round,pad=0.7", facecolor="#f7f9fc", edgecolor="#3b82f6", lw=1.4))
        fig.text(0.05, 0.06, "Repository: https://github.com/ollewelin/analog_matrix_computation_Inverted_MAML_PAT_PEND_2630397-4 | License: SHL-2.1",
                 fontsize=8.5, color="#555")
        pdf.savefig(fig)
        plt.close(fig)

    print(f"[+] Flagship 13-Page Report MD  -> {md_path}")
    print(f"[+] Flagship 13-Page Report PDF -> {pdf_path}")


if __name__ == "__main__":
    main()
