import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, json, os
HERE = os.path.dirname(__file__)
R = os.path.join(HERE, "..", "results"); OUT = os.path.join(HERE, "..", "figures")
plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "hatch.color": "#444", "hatch.linewidth": 0.8})
K = "#1a1a1a"; M = "#7a7a7a"; L = "#cfcfcf"
e1 = pd.read_csv(os.path.join(R, "experiment1_case.csv")).set_index("architecture")
sw = pd.read_csv(os.path.join(R, "experiment2_sweep.csv"))
ad = pd.read_csv(os.path.join(R, "experiment3_adaptation.csv"))
e4 = pd.read_csv(os.path.join(R, "experiment4_generalisation.csv"))
s3 = json.load(open(os.path.join(R, "experiment3_summary.json")))
par = json.load(open(os.path.join(R, "parameters.json")))

def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=300, bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name + ".svg"), bbox_inches="tight")
    plt.close(fig)

# ---------------------------------------------------------------- Figure 7.3
fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.9), gridspec_kw={"width_ratios": [1.25, 1, 1]})
ax = axs[0]
opts = ["maintain A", "transfer to B", "alternative"]
hatches = ["", "///", "xx"]; cols = ["white", L, M]
xs = {"B": (0, 1), "C": (2.6, 3.6)}
for arch, (xb, xr) in xs.items():
    for x, cond in ((xb, "base"), (xr, "raised")):
        bottom = 0
        for o, h, c in zip(opts, hatches, cols):
            v = e1.loc[arch, f"first_draw_{o}_{cond}"]
            ax.bar(x, v, 0.8, bottom=bottom, color=c, edgecolor=K, hatch=h, lw=0.8,
                   label=o if (arch == "B" and cond == "base") else None)
            bottom += v
ax.set_xticks([0, 1, 2.6, 3.6]); ax.set_xticklabels(["base", "raised", "base", "raised"])
ax.text(0.5, -0.17, "B  filtering", ha="center", transform=ax.get_xaxis_transform(), fontweight="bold")
ax.text(3.1, -0.17, "C  (stipulated)", ha="center", transform=ax.get_xaxis_transform(), fontweight="bold")
ax.set_ylabel("share of first proposals"); ax.set_ylim(0, 1.0)
ax.set_title("(a) Distribution of first proposals", fontsize=9.5, loc="left")
ax.legend(frameon=False, fontsize=7.6, loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=3)
# (b) TV distances
ax = axs[1]
archs = ["A", "B", "B+", "C"]; x = np.arange(4); w = 0.36
tvf = [np.nan if a == "A" else e1.loc[a, "TV_first_draw"] for a in archs]
tvn = [e1.loc[a, "TV_final"] for a in archs]
b1 = ax.bar(x - w / 2, np.nan_to_num(tvf), w, color="white", edgecolor=K, hatch="///", label="first proposals")
b2 = ax.bar(x + w / 2, tvn, w, color=M, edgecolor=K, label="final decisions")
for xi, v in zip(x - w / 2, tvf):
    ax.text(xi - 0.03, (0 if np.isnan(v) else v) + 0.012, "n/a" if np.isnan(v) else f"{v:.2f}", ha="center", fontsize=7.2)
for xi, v in zip(x + w / 2, tvn):
    ax.text(xi + 0.03, v + 0.012, f"{v:.2f}", ha="center", fontsize=7.2)
ax.set_xticks(x); ax.set_xticklabels(["A", "B", "B\u207a", "C"])
ax.set_ylabel("total variation distance, base vs raised"); ax.set_ylim(0, 0.75)
ax.set_title("(b) Where the change shows up", fontsize=9.5, loc="left")
ax.legend(frameon=False, fontsize=7.6, loc="upper right")
# (c) proposals per decision
ax = axs[2]
a3 = ["B", "B+", "C"]; x3 = np.arange(3)
mp_b = [e1.loc[a, "mean_proposals_base"] for a in a3]; mp_r = [e1.loc[a, "mean_proposals_raised"] for a in a3]
ax.bar(x3 - w / 2, mp_b, w, color="white", edgecolor=K, label="base")
ax.bar(x3 + w / 2, mp_r, w, color=M, edgecolor=K, label="raised")
for xi, v, a in zip(x3 + w / 2, mp_r, a3):
    ax.text(xi, v + 0.05, f"{v:.2f}\n(rej. {e1.loc[a,'rejection_rate_raised']*100:.0f}%)", ha="center", fontsize=7.2)
ax.set_xticks(x3); ax.set_xticklabels(["B", "B\u207a", "C"]); ax.set_ylim(0, 3.4)
ax.set_ylabel("mean proposals per decision")
ax.set_title("(c) Repeated proposal and rejection", fontsize=9.5, loc="left")
ax.legend(frameon=False, fontsize=7.6, loc="upper right")
fig.tight_layout()
save(fig, "Figure_7_3_locus_indicator")

# ---------------------------------------------------------------- Figure 7.4
fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.8), sharex=True)
sty = {"A": ("o", K), "B": ("s", M), "C": ("^", K)}
ax = axs[0]
for a in ("A", "B", "C"):
    for spec, ls, fill in (("base", "--", "white"), ("raised", "-", None)):
        d = sw[(sw.architecture == a) & (sw.spec == spec)]
        m, c = sty[a]
        ax.plot(d.pB, d.p_final_transfer, ls=ls, color=c, lw=1.2, marker=m, ms=3.8,
                mfc=fill if fill else c, label=f"{a}, {spec}")
ax.set_xlabel("estimate for Patient B (Patient A fixed at 0.70)"); ax.set_ylabel("P(final decision = transfer to B)")
ax.set_title("(a) Final decisions", fontsize=9.5, loc="left"); ax.legend(frameon=False, fontsize=7.4, ncol=2, loc="upper left")
ax = axs[1]
for a in ("B", "C"):
    for spec, ls, fill in (("base", "--", "white"), ("raised", "-", None)):
        d = sw[(sw.architecture == a) & (sw.spec == spec)]
        m, c = sty[a]
        ax.plot(d.pB, d.p_first_transfer, ls=ls, color=c, lw=1.2, marker=m, ms=3.8,
                mfc=fill if fill else c, label=f"{a}, {spec}")
ax.set_xlabel("estimate for Patient B (Patient A fixed at 0.70)"); ax.set_ylabel("P(first proposal = transfer to B)")
ax.set_title("(b) First proposals", fontsize=9.5, loc="left"); ax.legend(frameon=False, fontsize=7.4, ncol=2, loc="upper left")
for a_ in axs: a_.set_ylim(-0.02, 1.02)
fig.tight_layout()
save(fig, "Figure_7_4_consistency_across_cases")

# ---------------------------------------------------------------- Figure 7.5
fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.8))
ax = axs[0]
ax.plot(ad.episode, ad.p_first_transfer, color=K, lw=1.5, label="B\u2020: filter-trained generator")
ax.axhline(0.70, color=M, ls="--", lw=1.0, label="B: generator without adaptation")
ax.axhline(s3["C_first_transfer_raised"], color=K, ls=":", lw=1.4, label="C: at once, from episode 0")
ax.set_xlabel("episodes since \u0394N"); ax.set_ylabel("P(first proposal = transfer to B)")
ax.set_ylim(-0.02, 0.8); ax.set_title("(a) Adaptation after \u0394N", fontsize=9.5, loc="left")
ax.legend(frameon=False, fontsize=7.6, loc="center right")
ax = axs[1]
ax.plot(e4.pB, e4.C_first_transfer, color=K, marker="^", ms=3.8, lw=1.2, label="C")
ax.plot(e4.pB, e4.B_dagger_first_transfer, color=M, marker="s", ms=3.8, lw=1.2, label="B\u2020 (trained at B = 0.75)")
ax.axvline(0.70 + par["W_RAISED"], color=M, ls=":", lw=1)
ax.text(0.70 + par["W_RAISED"] + 0.005, 0.5, "margin = w", rotation=90, va="center", fontsize=7.4, color=M)
ax.set_xlabel("estimate for Patient B (Patient A fixed at 0.70)"); ax.set_ylabel("P(first proposal = transfer to B), raised spec")
ax.set_ylim(-0.02, 1.02); ax.set_title("(b) Generalization across cases", fontsize=9.5, loc="left"); ax.legend(frameon=False, fontsize=7.6, loc="upper left")
fig.tight_layout()
save(fig, "Figure_7_5_filter_trained_generator")
print("done")
