#!/usr/bin/env python3
"""Deterministic generator for the three conceptual vector figures of the
SPARTACUS institutional-design framework.

Pinned environment & font policy:
  - Tested on Python 3.10.12 / Matplotlib 3.10.9.
  - Serif font pinned to Liberation Serif (metric-compatible with Times New Roman
    on Linux) with DejaVu Serif fallback, preventing silent cross-run font drift.
  - Fixed svg.hashsalt and SOURCE_DATE_EPOCH ensure deterministic SVG/PNG/PDF
    outputs within the same pinned environment.

Outputs (per figure, opaque white background, zero embedded author metadata):
  - EPS (editable vector master)
  - SVG (editable vector master)
  - PDF (vector master)
  - PNG (300 DPI raster preview / DOCX embedding at 6.35 in print width;
    figure canvas 8.2 in wide -> ~0.774x scale, so 10.2–10.5 pt matplotlib text
    displays at ~8.0+ pt on the printed page).

Strictly conceptual: zero invented scores, zero synthetic data, zero claimed
causal effect sizes.
"""
import argparse
import os

os.environ.setdefault("SOURCE_DATE_EPOCH", "1798502400")  # 2026-12-29T00:00:00Z

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

# Reset to library defaults so any user matplotlibrc cannot alter rendering or PDF compression
matplotlib.rcdefaults()

# Deterministically prefer Liberation Serif v2 (fonts-liberation2) if both v1 and v2 are installed
_lib2_serif = [
    f for f in fm.fontManager.ttflist
    if f.name == "Liberation Serif" and "/liberation2/" in f.fname.replace("\\", "/")
]
if len(_lib2_serif) >= 4:
    fm.fontManager.ttflist = [
        f for f in fm.fontManager.ttflist
        if not (f.name == "Liberation Serif" and "/liberation2/" not in f.fname.replace("\\", "/"))
    ]

PINNED_FONT_STACK = ["Liberation Serif", "DejaVu Serif"]

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": PINNED_FONT_STACK,
    "axes.edgecolor": "none",
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 300,
    "savefig.bbox": None,
    "savefig.pad_inches": 0.1,
    "svg.fonttype": "none",
    "svg.hashsalt": "spartacus-conceptual-v2",
    "ps.fonttype": 42,
    "pdf.fonttype": 42,
    "pdf.compression": 6,
})

NAVY = "#1B365D"
NAVY_LIGHT = "#EBF1F8"
TEAL = "#1F6E8C"
TEAL_LIGHT = "#EBF6F9"
SAGE = "#2E6F40"
SAGE_LIGHT = "#EDF6F0"
AMBER = "#9C6615"
AMBER_LIGHT = "#FDF6E7"
SLATE = "#334155"
SLATE_LIGHT = "#F1F5F9"
BORDER_GREY = "#64748B"
RED_MUTED = "#8B2635"
RED_LIGHT = "#FBEFF1"
TEXT_DARK = "#0F172A"


def draw_box(ax, x, y, w, h, title, body="", fc="#FFFFFF", ec=NAVY, lw=1.4,
             title_color=NAVY, title_size=10.6, body_size=10.0, title_bold=True,
             align="center", ls="-", pad=0.006, title_y_frac=None, body_y_frac=None):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad={pad},rounding_size=0.012",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=2
    )
    ax.add_patch(patch)
    cx = x + w / 2.0 if align == "center" else x + 0.012
    ha = "center" if align == "center" else "left"
    if body:
        ty = y + h * (title_y_frac if title_y_frac is not None else 0.80)
        by = y + h * (body_y_frac if body_y_frac is not None else 0.36)
        ax.text(cx, ty, title, ha=ha, va="center", fontsize=title_size,
                fontweight="bold" if title_bold else "normal",
                color=title_color, zorder=3, linespacing=1.12)
        ax.text(cx, by, body, ha=ha, va="center", fontsize=body_size,
                color=TEXT_DARK, zorder=3, linespacing=1.18)
    else:
        ax.text(cx, y + h / 2.0, title, ha=ha, va="center", fontsize=title_size,
                fontweight="bold" if title_bold else "normal",
                color=title_color, zorder=3, linespacing=1.15)


def draw_arrow(ax, x1, y1, x2, y2, color=SLATE, lw=1.5, ls="-",
               rad=0.0, label="", lx=None, ly=None, label_size=9.6,
               label_bg="white", head_size=11, style="->"):
    if style == "<->":
        astyle = f"<|-|>,head_length={head_size*0.50},head_width={head_size*0.28}"
    else:
        astyle = f"-|>,head_length={head_size*0.52},head_width={head_size*0.30}"
    arrow = FancyArrowPatch(
        (x1, y1), (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle=astyle,
        color=color, linewidth=lw, linestyle=ls, zorder=4
    )
    ax.add_patch(arrow)
    if label:
        mx = lx if lx is not None else (x1 + x2) / 2.0
        my = ly if ly is not None else (y1 + y2) / 2.0
        ax.text(mx, my, label, ha="center", va="center", fontsize=label_size,
                color=color, style="italic", zorder=5,
                bbox=dict(boxstyle="round,pad=0.18", facecolor=label_bg, edgecolor="none", alpha=1.0))


def _normalize_eps_metadata(eps_path):
    """Strip nondeterministic CreationDate timestamp from EPS header."""
    with open(eps_path, "r", encoding="latin-1") as f:
        lines = f.readlines()
    cleaned = [
        "%%CreationDate: 2026-12-29T00:00:00Z\n" if ln.startswith("%%CreationDate:") else ln
        for ln in lines
    ]
    with open(eps_path, "w", encoding="latin-1") as f:
        f.writelines(cleaned)


def save_all_formats(fig, out_dir, stem):
    os.makedirs(out_dir, exist_ok=True)
    pdf_meta = {"Creator": "SPARTACUS Reproducible Figure Builder", "Author": "", "Title": stem}
    svg_meta = {"Creator": "SPARTACUS Reproducible Figure Builder", "Date": None}
    png_p = os.path.join(out_dir, f"{stem}.png")
    pdf_p = os.path.join(out_dir, f"{stem}.pdf")
    svg_p = os.path.join(out_dir, f"{stem}.svg")
    eps_p = os.path.join(out_dir, f"{stem}.eps")
    fig.savefig(png_p, dpi=300, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.10)
    fig.savefig(pdf_p, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.10, metadata=pdf_meta)
    fig.savefig(svg_p, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.10, metadata=svg_meta)
    fig.savefig(eps_p, facecolor="white", edgecolor="none", bbox_inches="tight", pad_inches=0.10)
    plt.close(fig)
    _normalize_eps_metadata(eps_p)


def build_figure_1(out_dir):
    """Figure 1: SPARTACUS overall institutional architecture (4 domains)."""
    fig, ax = plt.subplots(figsize=(8.2, 6.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.50, 0.972, "SPARTACUS Institutional Architecture: Four Separated Domains",
            ha="center", va="center", fontsize=12.6, fontweight="bold", color=NAVY)
    ax.text(0.50, 0.938, "Conceptual synthesis — proposed mechanisms (untested; preregistered pilot required)",
            ha="center", va="center", fontsize=10.0, style="italic", color=SLATE)

    # Three upper domains (x: 0.015..0.305, 0.355..0.645, 0.695..0.985; w=0.290 each)
    # Domain 2
    draw_box(ax, 0.015, 0.395, 0.290, 0.475, "", fc=TEAL_LIGHT, ec=TEAL, lw=1.5)
    ax.text(0.160, 0.840, "Domain 2: Individual\nAttainment (Two-Tier)",
            ha="center", va="center", fontsize=10.4, fontweight="bold", color=TEAL, linespacing=1.12)

    draw_box(ax, 0.028, 0.595, 0.264, 0.205,
             "Tier 1: Thresholds",
             "• Independent trade exams\n"
             "• Portable; open to prior skill\n"
             "• Veto-free extra mobility\n"
             "• Published cap & appeals",
             fc="#FFFFFF", ec=TEAL, lw=1.1, title_color=TEAL, title_size=10.0,
             body_size=9.3, align="left", title_y_frac=0.87, body_y_frac=0.38)

    draw_box(ax, 0.028, 0.412, 0.264, 0.158,
             "Tier 2: Honours (Opt.)",
             "• Local + migrant contests\n"
             "• Scarce craft excellence\n"
             "• Detached from visas/rights",
             fc="#FFFFFF", ec=BORDER_GREY, lw=1.0, ls="--", title_color=SLATE,
             title_size=10.0, body_size=9.3, align="left", title_y_frac=0.84, body_y_frac=0.35)

    # Domain 3
    draw_box(ax, 0.355, 0.395, 0.290, 0.475, "", fc=SAGE_LIGHT, ec=SAGE, lw=1.5)
    ax.text(0.500, 0.840, "Domain 3: Provider\nAccountability & Pilots",
            ha="center", va="center", fontsize=10.4, fontweight="bold", color=SAGE, linespacing=1.12)

    draw_box(ax, 0.368, 0.595, 0.264, 0.205,
             "Adjusted Contribution",
             "• Entry-to-exit external tests\n"
             "• Baseline, exposure, attrition\n"
             "• Multi-year uncertainty bands\n"
             "• Descriptive (not causal)",
             fc="#FFFFFF", ec=SAGE, lw=1.1, title_color=SAGE, title_size=10.0,
             body_size=9.3, align="left", title_y_frac=0.87, body_y_frac=0.38)

    draw_box(ax, 0.368, 0.412, 0.264, 0.158,
             "Alumni Registry",
             "• Switches, stay & return\n"
             "• Provider-level aggregates\n"
             "• Consent & pilot triggers",
             fc="#FFFFFF", ec=SAGE, lw=1.1, title_color=SAGE, title_size=10.0,
             body_size=9.3, align="left", title_y_frac=0.84, body_y_frac=0.35)

    # Domain 4
    draw_box(ax, 0.695, 0.395, 0.290, 0.475, "", fc=AMBER_LIGHT, ec=AMBER, lw=1.5, ls="--")
    ax.text(0.840, 0.840, "Domain 4: Voluntary\nRecognition (Optional)",
            ha="center", va="center", fontsize=10.4, fontweight="bold", color=AMBER, linespacing=1.12)

    draw_box(ax, 0.708, 0.595, 0.264, 0.205,
             "Unified Visibility",
             "• Shared local + migrant set\n"
             "• No separate 'foreign' tier\n"
             "• Voluntary craft profiles\n"
             "• Optional exhibits or cards",
             fc="#FFFFFF", ec=AMBER, lw=1.0, ls="--", title_color=AMBER, title_size=10.0,
             body_size=9.3, align="left", title_y_frac=0.87, body_y_frac=0.38)

    draw_box(ax, 0.708, 0.412, 0.264, 0.158,
             "Non-Coercion Rules",
             "• Opt-in & free withdrawal\n"
             "• Zero visa, pay or rights link\n"
             "• No scarcity or resale design",
             fc="#FFFFFF", ec=AMBER, lw=1.0, ls="--", title_color=AMBER, title_size=10.0,
             body_size=9.3, align="left", title_y_frac=0.84, body_y_frac=0.35)

    # Shared exam evidence connector (symmetric, NOT causal/dependent)
    ax.plot([0.310, 0.350], [0.700, 0.700], color=SLATE, lw=1.3, ls=":", zorder=3)
    ax.text(0.330, 0.896, "Shared exam evidence (decoupled metrics)", ha="center", va="center", fontsize=9.3,
            color=SLATE, style="italic",
            bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor=BORDER_GREY, lw=0.7, alpha=1.0))

    # Strict rights/visa firewall between Domain 3 and Domain 4
    ax.plot([0.670, 0.670], [0.398, 0.872], color=RED_MUTED, lw=1.4, ls=":", zorder=3)
    ax.text(0.750, 0.896, "Strict rights/visa firewall", ha="center", va="center", fontsize=9.4,
            color=RED_MUTED, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.16", facecolor=RED_LIGHT, edgecolor=RED_MUTED, lw=0.7, alpha=1.0))

    # Governance Bar
    draw_box(ax, 0.015, 0.242, 0.970, 0.112,
             "Independent Governance & Worker-Voice Oversight",
             "External examiners (zero financial stake)  •  Worker organisations & labour inspectorates\n"
             "Origin-community skill input  •  Independent appeals & randomised anti-gaming audits",
             fc=SLATE_LIGHT, ec=SLATE, lw=1.2, title_color=SLATE, title_size=10.4, body_size=9.8,
             title_y_frac=0.77, body_y_frac=0.32)

    # Bottom Foundation Bar (Domain 1)
    draw_box(ax, 0.015, 0.068, 0.970, 0.138,
             "Domain 1 — Unconditional Universal Labour Rights Floor (Non-Contingent)",
             "No coercion or retaliation • Workplace safety • Lawful wages • Zero worker-paid recruitment fees\n"
             "Worker voice & remedy • Ordinary mobility & abuse-transfer protection (NEVER tied to exams/cards)",
             fc=NAVY_LIGHT, ec=NAVY, lw=1.9, title_color=NAVY, title_size=10.6, body_size=9.8,
             title_y_frac=0.78, body_y_frac=0.33)

    # Vertical structural support arrows
    for cx, col, ls_a in [(0.160, TEAL, "-"), (0.500, SAGE, "-"), (0.840, AMBER, "--")]:
        draw_arrow(ax, cx, 0.212, cx, 0.237, color=NAVY, lw=1.5)
        draw_arrow(ax, cx, 0.360, cx, 0.390, color=col, lw=1.4, ls=ls_a)

    ax.text(0.50, 0.025,
            "Solid = core rules/oversight; dashed = optional or proposed (untested); dotted = shared-input / rights firewall.",
            ha="center", va="center", fontsize=9.4, color=SLATE)

    save_all_formats(fig, out_dir, "Figure_1_SPARTACUS_Institutional_Architecture")


def build_figure_2(out_dir):
    """Figure 2: Individual absolute attainment vs. provider educational contribution."""
    fig, ax = plt.subplots(figsize=(8.2, 6.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.50, 0.972, "Decoupling Individual Attainment from Provider Skill-Performance Assessment",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color=NAVY)
    ax.text(0.50, 0.938, "Aligned qualitative tracks — conceptual workflow (no invented scores or causal estimates)",
            ha="center", va="center", fontsize=9.9, style="italic", color=SLATE)

    # TRACK A (Top)
    draw_box(ax, 0.015, 0.615, 0.970, 0.292, "", fc=TEAL_LIGHT, ec=TEAL, lw=1.5)
    ax.text(0.030, 0.883, "TRACK A — INDIVIDUAL WORKER: ABSOLUTE CRITERION-REFERENCED ATTAINMENT",
            ha="left", va="center", fontsize=9.8, fontweight="bold", color=TEAL)

    draw_box(ax, 0.028, 0.632, 0.210, 0.222,
             "1. Entry Profile",
             "Diverse prior skills\n(formal or informal).\nBaseline logged;\nno penalty on\nprior mastery.",
             fc="#FFFFFF", ec=TEAL, lw=1.1, title_color=TEAL, title_size=10.1, body_size=9.7,
             title_y_frac=0.87, body_y_frac=0.39)

    draw_box(ax, 0.270, 0.632, 0.220, 0.222,
             "2. External Exam",
             "Independent trade\n& safety test:\n• Quality & safety\n• Autonomy\n• Consistency",
             fc="#FFFFFF", ec=TEAL, lw=1.1, title_color=TEAL, title_size=10.1, body_size=9.7,
             title_y_frac=0.87, body_y_frac=0.39)

    draw_box(ax, 0.522, 0.632, 0.210, 0.222,
             "3. Absolute Standard",
             "Judged strictly vs.\npre-published\nmastery threshold\n(never relative\nrank/rationing).",
             fc="#FFFFFF", ec=TEAL, lw=1.1, title_color=TEAL, title_size=10.1, body_size=9.7,
             title_y_frac=0.87, body_y_frac=0.39)

    draw_box(ax, 0.764, 0.632, 0.208, 0.222,
             "4. Worker Outcome",
             "Portable Tier 1\ncredential & veto-\nfree mobility.\nNon-pass never\ncuts basic rights.",
             fc="#FFFFFF", ec=NAVY, lw=1.4, title_color=NAVY, title_size=10.1, body_size=9.7,
             title_y_frac=0.87, body_y_frac=0.39)

    draw_arrow(ax, 0.242, 0.743, 0.266, 0.743, color=TEAL, lw=1.6)
    draw_arrow(ax, 0.494, 0.743, 0.518, 0.743, color=TEAL, lw=1.6)
    draw_arrow(ax, 0.736, 0.743, 0.760, 0.743, color=NAVY, lw=1.6)

    # MIDDLE SEPARATION BANNER (corrected semantics!)
    ax.text(0.50, 0.546,
            "Worker credentials: absolute mastery  |  Provider skill-performance assessment: adjusted full-cohort gains\n"
            "(within wider accreditation, unconditional rights safeguards, governance audits & post-exit evidence)",
            ha="center", va="center", fontsize=9.6, fontweight="bold", color=RED_MUTED, linespacing=1.18,
            bbox=dict(boxstyle="round,pad=0.22", facecolor=RED_LIGHT, edgecolor=RED_MUTED, lw=0.9, alpha=1.0))

    ax.text(0.50, 0.484,
            "Shared independent exam records feed Track A (individual mastery) and Track B (cohort gains) separately.",
            ha="center", va="center", fontsize=9.5, style="italic", color=SLATE)

    # TRACK B (Bottom)
    draw_box(ax, 0.015, 0.165, 0.970, 0.292, "", fc=SAGE_LIGHT, ec=SAGE, lw=1.5)
    ax.text(0.030, 0.433, "TRACK B — TRAINING PROVIDER: ADJUSTED SKILL-PERFORMANCE ASSESSMENT",
            ha="left", va="center", fontsize=10.2, fontweight="bold", color=SAGE)

    draw_box(ax, 0.028, 0.182, 0.210, 0.222,
             "1. Cohort Baseline",
             "Standardised entry\ntest for all entrants\n(makes cream-skim\ndetectable; helps\nreduce incentives).",
             fc="#FFFFFF", ec=SAGE, lw=1.1, title_color=SAGE, title_size=10.1, body_size=9.7,
             title_y_frac=0.87, body_y_frac=0.39)

    draw_box(ax, 0.270, 0.182, 0.220, 0.222,
             "2. Exposure/Attrition",
             "Log duration, exits,\nselection & transfers\nin full denominator\n(helps detect &\ndiscourage parking).",
             fc="#FFFFFF", ec=SAGE, lw=1.1, title_color=SAGE, title_size=10.1, body_size=9.7,
             title_y_frac=0.87, body_y_frac=0.39)

    draw_box(ax, 0.522, 0.182, 0.210, 0.222,
             "3. Adjusted Metric",
             "Baseline-, exposure-\n& attrition-adjusted\nexit gains; multi-year\nuncertainty bands\n(not noisy cutoffs).",
             fc="#FFFFFF", ec=SAGE, lw=1.1, title_color=SAGE, title_size=10.1, body_size=9.7,
             title_y_frac=0.87, body_y_frac=0.39)

    draw_box(ax, 0.764, 0.182, 0.208, 0.222,
             "4. Wider Review",
             "Feeds broader\naccreditation with\nrights compliance,\naudits, appeals &\nalumni evidence.",
             fc="#FFFFFF", ec=NAVY, lw=1.4, title_color=NAVY, title_size=10.1, body_size=9.7,
             title_y_frac=0.87, body_y_frac=0.39)

    draw_arrow(ax, 0.242, 0.293, 0.266, 0.293, color=SAGE, lw=1.6)
    draw_arrow(ax, 0.494, 0.293, 0.518, 0.293, color=SAGE, lw=1.6)
    draw_arrow(ax, 0.736, 0.293, 0.760, 0.293, color=NAVY, lw=1.6)

    # Methodological boundary box
    draw_box(ax, 0.015, 0.022, 0.970, 0.112,
             "Methodological Boundary: Adjusted Indicators Are Descriptive, Not Causal Provider Effects",
             "Observational baseline/attrition adjustments remain subject to unobserved selection and small-firm noise.\n"
             "Causal identification requires prospective evaluation (e.g. preregistered staggered rollout or randomised offers).",
             fc=AMBER_LIGHT, ec=AMBER, lw=1.2, ls="--", title_color=AMBER, title_size=10.1, body_size=9.6,
             title_y_frac=0.77, body_y_frac=0.32)

    save_all_formats(fig, out_dir, "Figure_2_Attainment_vs_Provider_Contribution")


def build_figure_3(out_dir):
    """Figure 3: Post-exit alumni outcome and provider reputation feedback loop."""
    fig, ax = plt.subplots(figsize=(8.2, 6.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.50, 0.972, "Post-Exit Alumni Outcome and Provider Reputation Feedback Loop",
            ha="center", va="center", fontsize=12.4, fontweight="bold", color=NAVY)
    ax.text(0.50, 0.938, "Proposed incentive hypothesis — dashed arrows denote untested links requiring pilot evaluation",
            ha="center", va="center", fontsize=9.8, style="italic", color=SLATE)

    # Node 1 (Left)
    draw_box(ax, 0.015, 0.460, 0.235, 0.285,
             "1. Training Provider /\nReceiving Firm",
             "Delivers trade &\nlanguage training\nabove rights floor.\nNo coercive penalty\nwhen alumni switch\nor return home.",
             fc=NAVY_LIGHT, ec=NAVY, lw=1.5, title_color=NAVY, title_size=10.2, body_size=9.7,
             title_y_frac=0.84, body_y_frac=0.36)

    # Node 2 (Top-Center)
    draw_box(ax, 0.295, 0.595, 0.410, 0.295, "", fc=TEAL_LIGHT, ec=TEAL, lw=1.5)
    ax.text(0.500, 0.855, "2. Autonomous Worker Choice\n(Three Equally Legitimate Outcomes)",
            ha="center", va="center", fontsize=10.2, fontweight="bold", color=TEAL, linespacing=1.12)

    draw_box(ax, 0.308, 0.612, 0.120, 0.195,
             "Switch\nFirm",
             "Lawful host\nmove for\nbetter pay\nor safety",
             fc="#FFFFFF", ec=TEAL, lw=1.0, title_color=TEAL, title_size=9.9, body_size=9.4,
             title_y_frac=0.80, body_y_frac=0.33)

    draw_box(ax, 0.440, 0.612, 0.120, 0.195,
             "Stay /\nSettle",
             "Advance at\nfirm or gain\nlonger-term\nstatus",
             fc="#FFFFFF", ec=TEAL, lw=1.0, title_color=TEAL, title_size=9.9, body_size=9.4,
             title_y_frac=0.80, body_y_frac=0.33)

    draw_box(ax, 0.572, 0.612, 0.120, 0.195,
             "Voluntary\nReturn",
             "Apply skills\nin origin\ncountry &\nlocal trades",
             fc="#FFFFFF", ec=TEAL, lw=1.0, title_color=TEAL, title_size=9.9, body_size=9.4,
             title_y_frac=0.80, body_y_frac=0.33)

    # Node 3 (Right)
    draw_box(ax, 0.750, 0.460, 0.235, 0.285,
             "3. Verified Post-Exit\nOutcomes",
             "• Durable skill use\n  (host & origin)\n• Safe work & pay\n• Origin livelihoods\n• Independent checks\n  (no self-reporting)",
             fc=SAGE_LIGHT, ec=SAGE, lw=1.5, title_color=SAGE, title_size=10.2, body_size=9.6,
             align="left", title_y_frac=0.84, body_y_frac=0.36)

    # Node 4 (Center-Bottom — explicitly privacy-preserving provider-level aggregate public layer!)
    draw_box(ax, 0.285, 0.245, 0.430, 0.235,
             "4. Privacy-Preserving Public Registry\n(Provider-Level Aggregate Data Only)",
             "• No exposed identifiable worker records\n"
             "• Full-cohort totals, opt-out & missingness\n"
             "• Non-double-credit across sequential firms\n"
             "• Descriptive longitudinal metrics (not causal)",
             fc="#FFFFFF", ec=SAGE, lw=1.5, title_color=SAGE, title_size=10.0, body_size=9.5,
             align="left", title_y_frac=0.82, body_y_frac=0.34)

    # Bottom Safeguards Box
    draw_box(ax, 0.015, 0.025, 0.970, 0.165,
             "Mandatory Privacy, Anti-Coercion & Multi-Actor Governance Safeguards",
             "• Informed consent & unconditional opt-out (zero legal, visa or employment penalty)\n"
             "• Anti-coercion & anti-screening audits: sanctions for pressuring leavers or falsifying records\n"
             "• Multi-actor oversight (worker organisations, examiners, inspectorates, origin communities) & pilot checks",
             fc=RED_LIGHT, ec=RED_MUTED, lw=1.4, title_color=RED_MUTED, title_size=10.2, body_size=9.6,
             align="left", title_y_frac=0.82, body_y_frac=0.36)

    # Arrows
    draw_arrow(ax, 0.252, 0.710, 0.292, 0.745, color=TEAL, lw=1.6, rad=-0.10)
    ax.text(0.240, 0.790, "Portable\nTier 1 skill", ha="center", va="center", fontsize=9.4,
            color=TEAL, style="italic",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=1.0))

    draw_arrow(ax, 0.708, 0.745, 0.748, 0.710, color=SAGE, lw=1.6, rad=-0.10)
    ax.text(0.778, 0.790, "Consent-based\nfollow-up", ha="center", va="center", fontsize=9.4,
            color=SAGE, style="italic",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=1.0))

    draw_arrow(ax, 0.855, 0.455, 0.720, 0.350, color=SAGE, lw=1.6, rad=-0.16)
    ax.text(0.852, 0.320, "Aggregated\nfull-cohort data", ha="center", va="center", fontsize=9.4,
            color=SAGE, style="italic",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=1.0))

    # Proposed untested reputation feedback (dashed)
    draw_arrow(ax, 0.282, 0.350, 0.140, 0.455, color=AMBER, lw=1.9, ls="--", rad=-0.16)
    ax.text(0.148, 0.315, "Proposed feedback:\nrewards training quality\n(untested hypothesis)",
            ha="center", va="center", fontsize=9.3, color=AMBER, style="italic",
            bbox=dict(boxstyle="round,pad=0.16", facecolor=AMBER_LIGHT, edgecolor=AMBER, lw=0.7, alpha=1.0))

    draw_arrow(ax, 0.500, 0.195, 0.500, 0.240, color=RED_MUTED, lw=1.5)

    save_all_formats(fig, out_dir, "Figure_3_Alumni_Reputation_Feedback_Loop")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures"))
    args = ap.parse_args()
    build_figure_1(args.out_dir)
    build_figure_2(args.out_dir)
    build_figure_3(args.out_dir)
    print(f"Generated 3 figures (EPS/SVG/PDF/PNG) in {args.out_dir}")


if __name__ == "__main__":
    main()
