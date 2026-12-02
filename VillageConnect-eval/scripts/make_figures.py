"""Regenerate all manuscript figures at 400 dpi (PNG) and as vector PDF.

Usage:  python scripts/make_figures.py [--out docs/figures]
Figures 4, 5 and 7 are screenshots of the running application and are taken
from docs/original_screenshots; all other figures are drawn here from the
numbers reported in the manuscript or from data/simulation_results.json.
"""
import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from villageconnect import stats as vs  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.8,
                     "savefig.dpi": 400, "figure.dpi": 100})
INK, GREY, LIGHT = "#1f2933", "#6b7280", "#f3f4f6"
BLUE, GREEN, AMBER, RED, TEAL, PURPLE = "#1f5f99", "#2f7d4f", "#c77d12", "#b23a3a", "#1c7c7c", "#5b4a9b"
LEVEL_COL = [GREEN, AMBER, BLUE, RED]


def save(fig, out, name):
    fig.savefig(out / f"{name}.png", bbox_inches="tight", facecolor="white")
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def box(ax, x, y, w, h, text, fc="white", ec=INK, fs=8, bold=False, tc=INK, lw=1.0, r=0.02, ls="-"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
            fontweight="bold" if bold else "normal", linespacing=1.25)


def arrow(ax, p, q, color=INK, lw=1.1, style="-|>", ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=9, lw=lw, color=color, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}"))


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * h / w)
    ax.axis("off")
    return fig, ax


# ------------------------------------------------------------------ Figure 1
def fig1(out):
    fig, ax = canvas(6.6, 3.5)
    ax.set_ylim(0, 53)
    box(ax, 0.5, 36, 12.5, 12, "Citizen\nwith a\nproblem", fc=LIGHT, bold=True, fs=7.4)
    steps = [("Paper form or\nvisit to the\npanchayat office", "Accessibility"), ("Manual sorting\nand routing", "Classification"),
             ("Follow-up by\npersonal contact", "Escalation"), ("Status known\nonly to the clerk", "Transparency")]
    fails = ["Literacy, distance and\nconnectivity exclude\nmany citizens", "Delay before the case\nreaches the competent\nauthority",
             "No institutional\nconsequence\nfor inaction", "No public view of\ncase status or officer\nresponsiveness"]
    xs = [16.5, 37.5, 58.5, 79.5]; w = 18.5
    arrow(ax, (13, 42), (16.5, 42))
    for k, (x, (t, tag), f) in enumerate(zip(xs, steps, fails)):
        box(ax, x, 36, w, 12, t, fc="white", ec=GREY, fs=7.2)
        if k < 3: arrow(ax, (x + w, 42), (xs[k + 1], 42))
        ax.text(x + w / 2, 32.2, tag, ha="center", fontsize=7.8, color=RED, fontweight="bold")
        arrow(ax, (x + w / 2, 30.5), (x + w / 2, 26.5), color=RED, ls="--")
        box(ax, x, 12.5, w, 13.5, f, fc="#fbeeee", ec=RED, fs=6.8)
        ax.plot([x + w / 2, x + w / 2], [12.5, 9.5], color=RED, lw=1.0)
    ax.plot([xs[0] + w / 2, xs[3] + w / 2], [9.5, 9.5], color=RED, lw=1.0)
    arrow(ax, (50, 9.5), (50, 7.2), color=RED)
    box(ax, 14, 0.5, 72, 6.7, "Low trust and low participation in village-level institutions", fc="#fbeeee", ec=RED, bold=True, fs=7.6)
    save(fig, out, "fig1_paper_process")


# ------------------------------------------------------------------ Figure 2
def fig2(out):
    fig, ax = canvas(6.8, 5.0)
    ax.set_ylim(0, 76)
    cols = [GREEN, BLUE, PURPLE, AMBER, TEAL]
    heads = ["1  Citizen\ninterface", "2  Backend\nengine", "3  AI\nclassification", "4  Escalation\nengine", "5  Transparency\ndashboard"]
    items = [["Web portal (PWA)", "React Native app", "WhatsApp / SMS", "Photo upload\n(< 200 KB)"],
             ["API gateway and\nrate limiting", "Phone-OTP auth", "Role-based access\n(4 roles)", "Notification\nwebhooks"],
             ["Three-prompt LLM\nensemble (text)", "ResNet-50\n(image)", "Agreement score \u03c1\nand fusion rule", "Human-review\nqueue"],
             ["Finite-state\nmachine L1\u2013L4", "6-hour scheduler", "Deadlines\n7 / 14 / 21 days", "Escalation log"],
             ["Public status feed\n(anonymised)", "Officer index \u03a6", "Escalation counts", "Category and\nvillage views"]]
    w, gap, x0 = 18.2, 1.8, 1.0
    for i, (c, h, its) in enumerate(zip(cols, heads, items)):
        x = x0 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, 32), w, 43, boxstyle="round,pad=0,rounding_size=0.02", fc="white", ec=c, lw=1.4))
        ax.add_patch(FancyBboxPatch((x, 64), w, 11, boxstyle="round,pad=0,rounding_size=0.02", fc=c, ec=c))
        ax.text(x + w / 2, 69.5, h, ha="center", va="center", color="white", fontsize=7.4, fontweight="bold", linespacing=1.2)
        for k, t in enumerate(its):
            box(ax, x + 1.2, 55.5 - k * 7.7, w - 2.4, 6.6, t, fc=LIGHT, ec="none", fs=6.5)
        if i < 4:
            arrow(ax, (x + w, 52), (x + w + gap, 52), lw=1.3)
        arrow(ax, (x + w / 2, 32), (x + w / 2, 27.6), color=GREY, style="<|-|>")
    box(ax, 1, 14.5, 98, 13, "", fc="#eef3f9", ec=BLUE, lw=1.2)
    ax.text(50, 25.2, "Data layer (Supabase)", ha="center", fontsize=8.2, fontweight="bold", color=BLUE)
    for k, t in enumerate(["PostgreSQL with\nrow-level security", "Object storage\n(signed URLs, 1 h)", "Real-time\nsubscriptions", "Edge Functions\n(server-side)"]):
        box(ax, 3.5 + k * 23.7, 16, 21, 6.6, t, fc="white", ec=BLUE, fs=6.6)
    box(ax, 1, 0.5, 47, 9.5, "External LLM service\nAnthropic API (Claude Sonnet 4.5)\ncalled only from Edge Functions", fc="#faf5e8", ec=AMBER, fs=7)
    box(ax, 52, 0.5, 47, 9.5, "Messaging providers\nWhatsApp / SMS gateway, e-mail\nnotification of officers and citizens", fc="#faf5e8", ec=AMBER, fs=7)
    arrow(ax, (25, 14.5), (25, 10.2), color=AMBER, style="<|-|>")
    arrow(ax, (75, 14.5), (75, 10.2), color=AMBER, style="<|-|>")
    save(fig, out, "fig2_architecture")


# ------------------------------------------------------------------ Figure 3
def fig3(out):
    fig, ax = canvas(6.6, 7.4)
    ax.set_ylim(-8, 109)
    box(ax, 24, 99, 52, 8, "Complaint: text (+ optional photograph)", fc=LIGHT, bold=True, fs=7.6)
    box(ax, 22, 86.5, 50, 8, "Preprocessing: Telugu transliteration,\nsanitisation, 1,000-character limit", fs=7)
    arrow(ax, (50, 99), (50, 94.5)); arrow(ax, (50, 86.5), (50, 83))
    ax.plot([14, 58], [83, 83], color=INK, lw=1.0)
    for k, t in enumerate(["Prompt 1\ndirect\ninstruction", "Prompt 2\nfew-shot\n(3 examples)", "Prompt 3\ndeliberation\nstyle"]):
        cx = 14 + k * 22
        arrow(ax, (cx, 83), (cx, 81.2), lw=1.0)
        box(ax, cx - 10, 69.5, 20, 11.5, t, ec=BLUE, fs=6.9)
        arrow(ax, (cx, 69.5), (cx, 65.2))
    box(ax, 4, 55, 64, 10, "Plurality label C_text and agreement score \u03c1 \u2208 {0, 0.5, 1}\n(Eq. 2: all agree = 1, two agree = 0.5, all differ = 0)", fc="#eef3f9", ec=BLUE, fs=7)
    box(ax, 74, 76, 24, 13, "ResNet-50 on the\nphotograph \u2192 C_image\n(only if a photo exists)", ec=PURPLE, fs=6.6)
    box(ax, 74, 62, 24, 8, "External API down\nor latency > 10 s", fc="#faf5e8", ec=AMBER, fs=6.6)
    box(ax, 74, 51, 24, 7, "Keyword fall-back\nclassifier", fc="#faf5e8", ec=AMBER, fs=6.6)
    arrow(ax, (86, 62), (86, 58.2), color=AMBER)
    arrow(ax, (74, 54.5), (68.2, 57.5), color=AMBER)
    dx, dy = 36, 41
    ax.add_patch(plt.Polygon([[dx, dy + 8], [dx + 14, dy], [dx, dy - 8], [dx - 14, dy]], fc="#fff", ec=INK, lw=1.1))
    ax.text(dx, dy, "\u03c1 \u2265 \u03c4 (0.5)?", ha="center", va="center", fontsize=7.4, fontweight="bold")
    arrow(ax, (36, 55), (36, 49))
    ax.text(18, 42.6, "yes", fontsize=7.2, color=GREEN, fontweight="bold")
    ax.text(52, 43, "no", fontsize=7.2, color=RED, fontweight="bold")
    box(ax, 3, 24, 22, 10, "Accept C_text\n(route: text)", fc="#edf6f0", ec=GREEN, fs=7.2)
    arrow(ax, (22, 41), (14, 34.2))
    d2x, d2y = 68, 30
    ax.add_patch(plt.Polygon([[d2x, d2y + 8], [d2x + 15, d2y], [d2x, d2y - 8], [d2x - 15, d2y]], fc="#fff", ec=INK, lw=1.1))
    ax.text(d2x, d2y, "photo present and\nC_text = C_image?", ha="center", va="center", fontsize=6.4, fontweight="bold")
    arrow(ax, (50, 41), (68, 38.2), rad=-0.15)
    ax.plot([98.7, 98.7], [82.5, 30], color=PURPLE, lw=1.0); ax.plot([98, 98.7], [82.5, 82.5], color=PURPLE, lw=1.0)
    arrow(ax, (98.7, 30), (83.2, 30), color=PURPLE)
    box(ax, 38, 8, 24, 10, "Accept shared label\n(route: image)", fc="#edf6f0", ec=GREEN, fs=7.2)
    box(ax, 70, 8, 27, 10, "Human review\n(administrator\nassigns category)", fc="#fbeeee", ec=RED, fs=6.9)
    arrow(ax, (60, 25), (52, 18.2)); ax.text(52.5, 22.5, "yes", fontsize=7.2, color=GREEN, fontweight="bold")
    arrow(ax, (76, 24.3), (80, 18.2)); ax.text(80.5, 21.3, "no", fontsize=7.2, color=RED, fontweight="bold")
    ax.plot([14, 14], [24, 3], color=INK, lw=1.1); ax.plot([14, 83.5], [3, 3], color=INK, lw=1.1)
    ax.plot([83.5, 83.5], [8, 3], color=INK, lw=1.1); ax.plot([50, 50], [8, 3], color=INK, lw=1.1)
    box(ax, 22, -6.5, 56, 6.5, "Store category and confidence; route to the escalation engine", fc=LIGHT, bold=True, fs=7.2)
    arrow(ax, (50, 3), (50, 0.2))
    save(fig, out, "fig3_classification_pipeline")


# ------------------------------------------------------------------ Figure 4 / 5 / 7
def fig4(out):
    a = Image.open(ROOT / "docs/original_screenshots/fig4a_citizen_portal.jpg")
    b = Image.open(ROOT / "docs/original_screenshots/fig4b_performance_board.jpg")
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.5), gridspec_kw={"width_ratios": [a.width / a.height, b.width / b.height]})
    for ax, im, lab in zip(axs, (a, b), ("(a) Citizen portal (landing page)", "(b) Public performance board")):
        ax.imshow(im, interpolation="lanczos"); ax.axis("off"); ax.set_title(lab, fontsize=8.5, pad=4)
    save(fig, out, "fig4_web_interface")


def passthrough(out, src, name, width_in):
    im = Image.open(ROOT / "docs/original_screenshots" / src)
    fig = plt.figure(figsize=(width_in, width_in * im.height / im.width))
    ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(im, interpolation="lanczos"); ax.axis("off")
    fig.savefig(out / f"{name}.png", dpi=400, facecolor="white"); plt.close(fig)


# ------------------------------------------------------------------ Figure 6
def fig6(out):
    fig, ax = canvas(6.6, 3.7)
    ax.set_ylim(-1, 58)
    box(ax, 0.5, 33, 11.5, 10, "Submission\nt\u2080", fc=LIGHT, bold=True, fs=7.2)
    names = ["Sarpanch", "Mandal\nOfficer", "MLA", "District\nCollector"]
    spans = ["days 0\u20137", "days 7\u201314", "days 14\u201321", "day 21 onward"]
    xs = [17, 39, 61, 83]
    wbox = 16
    for i, (x, n, s_, c) in enumerate(zip(xs, names, spans, LEVEL_COL)):
        ax.add_patch(FancyBboxPatch((x, 28), wbox, 20, boxstyle="round,pad=0,rounding_size=0.02", fc="white", ec=c, lw=1.6))
        ax.add_patch(FancyBboxPatch((x, 41), wbox, 7, boxstyle="round,pad=0,rounding_size=0.02", fc=c, ec=c))
        ax.text(x + wbox / 2, 44.5, f"Level {i + 1}", ha="center", va="center", color="white", fontsize=7.6, fontweight="bold")
        ax.text(x + wbox / 2, 36.2, n, ha="center", va="center", fontsize=7.2, fontweight="bold", linespacing=1.15)
        ax.text(x + wbox / 2, 30.6, s_, ha="center", va="center", fontsize=6.4, color=GREY)
    arrow(ax, (12, 38), (17, 38))
    for i in range(3):
        gx0, gx1 = xs[i] + wbox, xs[i + 1]
        arrow(ax, (gx0, 38), (gx1, 38), color=RED, lw=1.5)
        ax.text((gx0 + gx1) / 2, 51.2, f"\u0394t > {7 * (i + 1)} d", fontsize=6.3, color=RED, ha="center")
        ax.plot([(gx0 + gx1) / 2] * 2, [49.2, 39.4], color=RED, lw=0.6, ls=":")
    x4 = xs[3]
    ax.add_patch(FancyArrowPatch((x4 + 11.5, 48.4), (x4 + 4.5, 48.4), arrowstyle="-|>", mutation_scale=8, lw=1.2, color=RED,
                                 connectionstyle="arc3,rad=1.6"))
    ax.text(x4 + 8, 56.2, "escalate: stays at L4", fontsize=6.2, color=RED, ha="center")
    box(ax, 33, 8, 34, 8, "Closed (absorbing state)", fc="#edf6f0", ec=GREEN, bold=True, fs=7.6)
    for x in xs:
        arrow(ax, (x + wbox / 2, 28), (50 + (x + wbox / 2 - 50) * 0.28, 16.2), color=GREEN, ls="--", lw=1.0)
    ax.text(50, 21.8, "resolve (from any level)", fontsize=6.8, color=GREEN, ha="center", bbox=dict(fc="white", ec="none", pad=1.2))
    box(ax, 0.5, -1, 99, 6.2, "Scheduler tick every 6 h: update status; WhatsApp alert to the officer at level j+1; e-mail to the officer at level j;\n"
        "increment the escalation counter; refresh the public dashboard", fc=LIGHT, ec="none", fs=6.1)
    save(fig, out, "fig6_escalation_fsm")


# ------------------------------------------------------------------ Data figures
def fig8(out):
    rows = [("Keyword matching", 0.62, 500), ("TF-IDF + SVM", 0.71, 500), ("ResNet-50 (image test)", 0.79, 480),
            ("BERT (fine-tuned)", 0.83, 500), ("Claude Sonnet 4.5\nprompt ensemble", 0.87, 500)]
    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    for i, (n, p, N) in enumerate(rows):
        lo, hi = vs.wilson_interval(p, N)
        ax.errorbar(p * 100, i, xerr=[[p * 100 - lo * 100], [hi * 100 - p * 100]], fmt="o", color=BLUE if "Claude" in n else INK,
                    capsize=3, ms=6, lw=1.4)
        ax.text(hi * 100 + 0.8, i, f"{p * 100:.0f}%  ({lo * 100:.1f}\u2013{hi * 100:.1f})", va="center", fontsize=7.6)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    ax.set_xlim(54, 100); ax.set_xlabel("Accuracy (%), with 95% Wilson interval")
    ax.grid(axis="x", color="#e5e7eb", lw=0.6); ax.set_axisbelow(True)
    save(fig, out, "fig8_accuracy_intervals")


def fig9(out):
    cats = ["Water", "Roads", "Electricity", "Healthcare", "Sanitation", "Other"]
    P = [0.93, 0.91, 0.88, 0.84, 0.82, 0.79]; R = [0.89, 0.87, 0.85, 0.79, 0.84, 0.81]; F = [0.91, 0.89, 0.86, 0.81, 0.83, 0.80]
    x = np.arange(len(cats)); w = 0.26
    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    for k, (v, lab, c) in enumerate(((P, "Precision", "#9db8d2"), (R, "Recall", "#5d8ab5"), (F, "F1", BLUE))):
        b = ax.bar(x + (k - 1) * w, v, w, label=lab, color=c)
        if lab == "F1":
            for r, val in zip(b, v):
                ax.text(r.get_x() + r.get_width() / 2, val + 0.008, f"{val:.2f}", ha="center", fontsize=6.8)
    ax.set_xticks(x); ax.set_xticklabels(cats); ax.set_ylim(0.6, 1.0); ax.set_ylabel("Score")
    ax.axhline(0.85, color=GREY, lw=0.8, ls="--"); ax.text(5.45, 0.853, "macro F1 0.85", fontsize=6.8, color=GREY, ha="right")
    ax.legend(frameon=False, ncol=3, loc="upper right", fontsize=7.5, bbox_to_anchor=(1, 1.13))
    save(fig, out, "fig9_per_category")


def fig10(out):
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.8))
    ns = np.arange(50, 601, 10)
    hw = [(vs.wilson_interval(0.89, n)[1] - vs.wilson_interval(0.89, n)[0]) / 2 * 100 for n in ns]
    axs[0].plot(ns, hw, color=BLUE, lw=1.6)
    for n in (50, 100, 200, 300, 500):
        h = (vs.wilson_interval(0.89, n)[1] - vs.wilson_interval(0.89, n)[0]) / 2 * 100
        axs[0].plot(n, h, "o", color=INK, ms=3.5)
    axs[0].set_xlabel("Multimodal subset size n"); axs[0].set_ylabel("Half-width of 95% interval (pp)")
    axs[0].set_title("(a) Precision of an 89% estimate", fontsize=8.5)
    ds = np.linspace(0.01, 0.06, 60)
    for psi, c in ((0.05, TEAL), (0.10, BLUE), (0.15, PURPLE)):
        axs[1].plot(ds * 100, [vs.mcnemar_sample_size(d, psi) for d in ds], color=c, lw=1.6, label=f"\u03c8 = {psi:.2f}")
    axs[1].set_yscale("log"); axs[1].set_xlabel("Accuracy difference \u03b4 (pp)"); axs[1].set_ylabel("Paired complaints required")
    axs[1].axvline(2, color=GREY, lw=0.8, ls="--"); axs[1].legend(frameon=False, fontsize=7.5)
    axs[1].set_title("(b) McNemar sample size (80% power)", fontsize=8.5)
    fig.tight_layout(); save(fig, out, "fig10_power")


def fig11(out, sim):
    dm = sim["deadline_model"]; load = dm["load"]
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.0), gridspec_kw={"width_ratios": [1, 1.25]})
    from scipy import stats as sst
    t = np.linspace(0, 40, 400)
    axs[0].plot(t, sst.lognorm.cdf(t, s=dm["sigma"], scale=np.exp(dm["mu"])) * 100, color=BLUE, lw=1.7, label="Fitted log-normal")
    axs[0].plot([7, 14, 21], [68, 87, 95], "o", color=RED, ms=5, label="Simulation (Section 7.4)")
    axs[0].set_xlabel("Days since submission"); axs[0].set_ylabel("Complaints resolved (%)"); axs[0].legend(frameon=False, fontsize=7.4, loc="lower right")
    axs[0].set_title("(a) Fit to the simulated cumulative shares", fontsize=8.2)
    names = list(load.keys()); left = np.zeros(len(names))
    for j, lvl in enumerate(("L1", "L2", "L3", "L4")):
        v = np.array([load[n][lvl] * 100 for n in names])
        axs[1].barh(range(len(names)), v, left=left, color=LEVEL_COL[j], label=f"Resolved at level {j + 1}")
        for i, (l, val) in enumerate(zip(left, v)):
            if val > 6: axs[1].text(l + val / 2, i, f"{val:.0f}", ha="center", va="center", color="white", fontsize=7)
        left += v
    axs[1].set_yticks(range(len(names))); axs[1].set_yticklabels([n.replace(" (deployed)", "\n(deployed)") for n in names], fontsize=7.4)
    axs[1].invert_yaxis(); axs[1].set_xlabel("Share of complaints (%)"); axs[1].set_xlim(0, 100)
    axs[1].set_title("(b) Predicted level at resolution", fontsize=8.2)
    axs[1].legend(frameon=False, fontsize=6.6, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    fig.tight_layout(); save(fig, out, "fig11_deadline_model")


def fig12(out, sim):
    wr, sh = sim["weight_robustness"], sim["shrinkage"]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9))
    conc = [10, 30, 100]; x = np.arange(3); w = 0.36
    for k, (lab, c) in enumerate((("independent", "#9db8d2"), ("correlated", BLUE))):
        axs[0].bar(x + (k - 0.5) * w, [wr[lab][f"tau_b_alpha{a}"] for a in conc], w, color=c, label=f"Components {lab}\n(invariant pairs {wr[lab]['invariant_pairs_mean'] * 100:.0f}%)")
    axs[0].set_xticks(x); axs[0].set_xticklabels([f"\u03b1 = {a}" for a in conc]); axs[0].set_ylim(0.6, 1.2); axs[0].set_yticks([0.6, 0.7, 0.8, 0.9, 1.0])
    axs[0].set_ylabel("Mean Kendall \u03c4_b vs default ranking"); axs[0].legend(frameon=False, fontsize=6.6, loc="upper left")
    axs[0].set_title("(a) Weight perturbation (Dirichlet)", fontsize=8.4)
    ks = list(sh.keys()); rm = [sh[k]["rmse"] for k in ks]
    axs[1].plot(ks, rm, "o-", color=BLUE, lw=1.6); axs[1].set_xlabel("Prior strength \u03ba (complaints)"); axs[1].set_ylabel("RMSE of resolution rate", color=BLUE)
    ax2 = axs[1].twinx(); ax2.spines["right"].set_visible(True)
    ax2.plot(ks, [sh[k]["split_half_spearman"] for k in ks], "s--", color=RED, lw=1.4); ax2.set_ylabel("Split-half Spearman \u03c1", color=RED); ax2.set_ylim(0.4, 0.8); axs[1].set_ylim(0.0, 0.14)
    axs[1].set_title("(b) Effect of shrinkage", fontsize=8.4)
    fig.tight_layout(); save(fig, out, "fig12_index_robustness")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(ROOT / "docs/figures")); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    sim = json.loads((ROOT / "data/simulation_results.json").read_text())
    fig1(out); fig2(out); fig3(out); fig4(out)
    passthrough(out, "fig5_mobile_app.jpg", "fig5_mobile_app", 1.7)
    passthrough(out, "fig7_public_dashboard.jpg", "fig7_public_dashboard", 5.6)
    fig6(out); fig8(out); fig9(out); fig10(out); fig11(out, sim); fig12(out, sim)
    print("figures written to", out)
