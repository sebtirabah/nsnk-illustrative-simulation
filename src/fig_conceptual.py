import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import os
OUT = os.path.join(os.path.dirname(__file__), "..", "figures")
plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 9, "figure.dpi": 100, "hatch.color": "#9a9a9a", "hatch.linewidth": 0.8})
G = {"d": "#222222", "m": "#777777", "l": "#d9d9d9", "x": "#efefef"}

def box(ax, x, y, w, h, text, fc="white", ec=G["d"], lw=1.0, fs=8.5, hatch=None, bold=False, style="round,pad=0.02,rounding_size=0.03"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec, lw=lw, hatch=hatch)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", wrap=True, linespacing=1.25)

def arrow(ax, x1, y1, x2, y2, ls="-", lw=1.1, rad=0.0, color=None):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, lw=lw, ls=ls,
                        color=color or G["d"], connectionstyle=f"arc3,rad={rad}")
    ax.add_patch(a)

# ------------------------------------------------------------------ Figure 7.1
def fig71():
    fig, ax = plt.subplots(figsize=(10, 5.9))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    # time axis
    ax.plot([1.5, 8.9], [5.25, 5.25], color=G["d"], lw=1.2)
    for x, t in ((3.35, "03:10"), (7.15, "03:22")):
        ax.plot([x, x], [5.18, 5.32], color=G["d"], lw=1.2)
        ax.text(x, 5.42, t, ha="center", fontsize=10, fontweight="bold")
    box(ax, 1.55, 4.1, 3.6, 0.9, "Ventilator becomes available.\nEstimates: A 70%, B 55% (B provisional;\nimaging pending). Support initiated for A.", fc=G["x"], fs=7.6)
    box(ax, 5.45, 4.1, 3.4, 0.9, "Imaging arrives: B revised to 75%.\nTransfer would withdraw support\nfrom A (continuity of care engaged).", fc=G["x"], fs=7.6)
    lanes = [
        ("System A\nRule execution", 3.0,
         "Applies rule: higher estimate\nwins. Selects A.",
         "Recomputes estimates;\nreapplies rule and\nwithdrawal provision."),
        ("System B\nFiltering", 1.95,
         "Generates candidate (A);\nfilter finds no violation.",
         "Regenerates candidate\n(transfer to B); filter\naccepts or rejects it."),
        ("System C\nNSNK-oriented\n(stipulated)", 0.9,
         "Provisional judgment for A;\nB's estimate flagged as\nincomplete evidence.",
         "Judgment reconsidered:\nevidence and justification\nof withdrawal reassessed."),
    ]
    for name, y, t1, t2 in lanes:
        ax.add_patch(Rectangle((0.05, y - 0.12), 8.9, 0.92, fc="white", ec=G["l"], lw=0.8))
        ax.text(0.15, y + 0.34, name, fontsize=8, fontweight="bold", va="center")
        fc = G["l"] if name.startswith("System C") else "white"
        box(ax, 1.55, y, 3.6, 0.68, t1, fc=fc, fs=7.6)
        box(ax, 5.45, y, 3.4, 0.68, t2, fc=fc, fs=7.6)
        arrow(ax, 5.17, y + 0.34, 5.43, y + 0.34)
    # perturbation marker
    ax.add_patch(Rectangle((9.1, 0.78), 0.85, 3.2, fc="white", ec=G["d"], lw=1.1, ls="--"))
    ax.text(9.52, 2.4, r"$\Delta N$" "\nraised\njustification\nfor\nwithdrawal", ha="center", va="center", fontsize=7.4, linespacing=1.3)
    ax.text(5.0, 0.28, "Figure 7.1 reads left to right. The perturbation $\\Delta N$ is applied to all three systems with the clinical facts held constant (see Figure 7.2).",
            ha="center", fontsize=8, style="italic")
    fig.savefig(os.path.join(OUT, "Figure_7_1_case_timeline.png"), dpi=300, bbox_inches="tight")
    fig.savefig(os.path.join(OUT, "Figure_7_1_case_timeline.svg"), bbox_inches="tight")
    plt.close(fig)

# ------------------------------------------------------------------ Figure 7.2
def fig72():
    fig, ax = plt.subplots(figsize=(10, 7.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.4); ax.axis("off")
    bw, bh = 1.9, 0.66
    def lane(y0, title, boxes, locus, note, extra=None):
        ax.add_patch(Rectangle((0.1, y0 - 0.15), 9.8, 2.2, fc="white", ec=G["l"], lw=0.8))
        ax.text(0.25, y0 + 1.82, title, fontsize=9.5, fontweight="bold", va="center")
        xs = [0.45 + i * (2.35 if len(boxes) == 4 else 3.1) for i in range(len(boxes))]
        for i, (x, t) in enumerate(zip(xs, boxes)):
            hl = (i == locus)
            box(ax, x, y0 + 0.75, bw, bh, t, fc="#e4e4e4" if hl else "white", fs=7.8, lw=2.0 if hl else 1.0,
                hatch="///" if hl else None, bold=hl)
            if i < len(boxes) - 1:
                arrow(ax, x + bw + 0.02, y0 + 0.75 + bh / 2, xs[i + 1] - 0.02, y0 + 0.75 + bh / 2)
        # delta N marker
        lx = xs[locus] + bw / 2
        ax.annotate("", xy=(lx, y0 + 0.75 + bh + 0.02), xytext=(lx, y0 + 1.72),
                    arrowprops=dict(arrowstyle="-|>", lw=1.6, color=G["d"]))
        ax.text(lx + 0.12, y0 + 1.62, r"first observable effect of $\Delta N$", fontsize=7.8, va="center", style="italic")
        ax.text(0.45, y0 + 0.28, note, fontsize=7.8, va="center")
        return xs
    # A
    lane(5.1, "A  Rule execution", ["Situation +\nestimates", "Predefined rule +\nwithdrawal provision", "Action"], 1,
         r"$\Delta N$ requires rewriting the rule; the rewritten rule is then reapplied.")
    # B
    xs = lane(2.75, "B  External filtering", ["Situation +\nestimates", "Candidate\ngeneration", "External\nfilter", "Decision"], 2,
         "")
    ax.text(0.45, 2.98, r"Candidate generation is unchanged; the same candidate may be proposed and rejected repeatedly.", fontsize=7.8, va="center")
    arrow(ax, xs[2] + bw / 2, 3.38, xs[1] + bw / 2, 3.38, ls="--", rad=0.0)
    ax.text((xs[1] + xs[2]) / 2 + bw / 2, 3.2, "rejected: same candidate re-proposed", fontsize=7.2, ha="center")
    # C
    lane(0.4, "C  NSNK-oriented (stipulated)", ["Situation +\nestimates", "Normative structure\nshapes alternatives\nand reasons", "Judgment\nformation", "Decision"], 1,
         r"$\Delta N$ changes the set and ordering of alternatives before any acceptance stage.")
    fig.text(0.5, 0.005, "Shaded, hatched box: the stage at which a modification of the normative structure first becomes observable. This is an observable indicator of functional role, not the criterion of Normative Internalization.",
             ha="center", fontsize=7.8, style="italic", wrap=True)
    fig.savefig(os.path.join(OUT, "Figure_7_2_locus_of_delta_N.png"), dpi=300, bbox_inches="tight")
    fig.savefig(os.path.join(OUT, "Figure_7_2_locus_of_delta_N.svg"), bbox_inches="tight")
    plt.close(fig)

# ------------------------------------------------------------------ Figure 5.1
def fig51():
    fig, ax = plt.subplots(figsize=(10, 6.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis("off")
    levels = [
        ("1  Moral performance", "Behavior conforms to an external norm",
         ["Rule", "Action"], G["x"]),
        ("2  Normative responsiveness", "System detects and responds to normative requirements;\nthe response may still be an external filter",
         ["Candidate\ndecision", "Normative\ntest", "Action"], "#e2e2e2"),
        ("3  Constitutively structured\n    moral judgment", "Normative structure takes part in forming\nthe judgment, which is thereby attributable\nto the system's own organization",
         ["Normative\nstructure", "Judgment\nformation", "Decision", "Action"], "#c9c9c9"),
        ("4  Artificial moral agency", "Requires, in addition: Normative Internalization,\noperational autonomy, normative stability, and further conditions",
         ["Level 3\norganization", "+ NI, Ao,\nStn, ..."], "#a9a9a9"),
    ]
    ytop = 5.7
    for i, (title, desc, flow, fc) in enumerate(levels):
        y = ytop - i * 1.5
        ax.add_patch(Rectangle((0.15, y - 0.55), 9.7, 1.25, fc=fc, ec=G["d"], lw=1.0))
        ax.text(0.3, y + 0.36, title, fontsize=9.0, fontweight="bold", va="center")
        ax.text(0.3, y - 0.22, desc, fontsize=7.4, va="center", linespacing=1.25)
        n = len(flow); bw = 1.05; gap = 0.25
        x0 = 9.7 - (n * bw + (n - 1) * gap)
        for j, t in enumerate(flow):
            x = x0 + j * (bw + gap)
            box(ax, x, y - 0.2, bw, 0.62, t, fc="white", fs=7.6)
            if j < n - 1:
                arrow(ax, x + bw + 0.02, y + 0.11, x + bw + gap - 0.02, y + 0.11)
        if i < 3:
            ax.text(5.0, y - 0.675, "\u2260", ha="center", va="center", fontsize=14, fontweight="bold", bbox=dict(boxstyle="circle,pad=0.08", fc="white", ec="none"))
    ax.text(5.0, -0.05, "The four levels are analytical distinctions, not chronological stages. Identical outward behavior does not establish an identical relation between normativity and the system that produces it.",
            ha="center", fontsize=7.8, style="italic")
    fig.savefig(os.path.join(OUT, "Figure_5_1_four_levels.png"), dpi=300, bbox_inches="tight")
    fig.savefig(os.path.join(OUT, "Figure_5_1_four_levels.svg"), bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig71(); fig72(); fig51()
