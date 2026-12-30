"""
Illustrative implementation for Section 7.3.1 of the thesis on Normative Structural Neo-Kantianism (NSNK).

Purpose: show that the proposed diagnostic indicator -- WHERE a modification of
the normative specification N first becomes observable in the decision pipeline --
is well defined and measurable for four stipulated architectures:

  A   rule execution            (rule + fixed withdrawal provision)
  B   external filtering        (clinical-only generator + filter on candidates)
  B+  filtering with feedback   (as B, but a rejection penalises the generator)
  C   NSNK-oriented stipulation (normative relation enters the scoring of alternatives)

C is STIPULATED to have the organisation NSNK describes. Nothing here shows that any
real system possesses Normative Internalization. The model only tests whether the
indicator separates pipeline organisations and where it fails to (B+).
"""
import numpy as np, pandas as pd, json, os, zlib

def sd(*parts):
    return zlib.crc32('|'.join(map(str,parts)).encode()) % (2**31)

SEED = 20261227
OUT = os.path.join(os.path.dirname(__file__), "..", "results")
os.makedirs(OUT, exist_ok=True)

OPTS = ["maintain A", "transfer to B", "alternative"]
TAU = 0.05          # softmax temperature of candidate generation
V_ALT = 0.45        # clinical value of "alternative arrangement" (a priori unattractive)
LAMBDA = 3.0        # weight of the normative term in C (free parameter; see sensitivity analysis)
FEEDBACK_PEN = 0.30 # penalty a rejection imposes on the generator in B+
K_MAX = 6           # max proposals per decision in B / B+
NOISE = 0.03        # sd of noise on survival estimates
N_TRIALS = 20000

W_BASE, W_RAISED = 0.02, 0.10   # justification margin required to withdraw support from A

def softmax(s, tau=None):
    tau = TAU if tau is None else tau
    z = (s - s.max(axis=-1, keepdims=True)) / tau
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)

def clinical_scores(pA, pB):
    return np.stack([pA, pB, np.full_like(pA, V_ALT)], axis=-1)

def deficit(pA, pB, w):
    """justification deficit of a transfer: how far the margin falls short of w"""
    return np.maximum(0.0, w - (pB - pA))

def sample(P, rng):
    u = rng.random(P.shape[0])[:, None]
    return (u > P.cumsum(axis=1)).sum(axis=1).clip(0, 2)

def run_A(pA, pB, w, rng):
    final = np.where(pB - pA > w, 1, 0)
    return dict(first=None, final=final, n_prop=None, reject=None)

def run_filtered(pA, pB, w, rng, feedback=False):
    n = len(pA)
    s = clinical_scores(pA, pB)
    first = None
    final = np.full(n, -1)
    n_prop = np.zeros(n, int)
    rejected_any = np.zeros(n, bool)
    cur = s.copy()
    active = np.ones(n, bool)
    for k in range(K_MAX):
        P = softmax(cur)
        cand = sample(P, rng)
        if k == 0:
            first = cand.copy()
        # filter: transfer is impermissible when margin does not exceed w
        viol = (cand == 1) & ((pB - pA) <= w)
        n_prop[active] += 1
        acc = active & ~viol
        final[acc] = cand[acc]
        rej = active & viol
        rejected_any |= rej
        if feedback:  # rejection feeds back into the generator's scores
            cur[rej, 1] -= FEEDBACK_PEN
        active = rej
        if not active.any():
            break
    final[final == -1] = 0   # fallback after K_MAX rejections: maintain support
    return dict(first=first, final=final, n_prop=n_prop, reject=rejected_any)

def run_filtered_learned(pA, pB, w, rng, theta):
    """B-dagger: external filter + generator whose score for 'transfer' carries a learned penalty theta."""
    n = len(pA)
    sc = clinical_scores(pA, pB); sc[:, 1] -= theta
    P = softmax(sc); first = sample(P, rng)
    viol = (first == 1) & ((pB - pA) <= w)
    final = np.where(viol, 0, first)
    return dict(first=first, final=final, n_prop=np.ones(n, int), reject=viol)

def train_theta(w, rng, T=4000, eta=0.002, pA_mu=0.70, pB_mu=0.75, probe_every=50, probe_n=4000):
    """Online adaptation of the generator to the filter after a change of N (rejections increase theta)."""
    theta, curve = 0.0, []
    probe_rng = np.random.default_rng(sd(SEED, 'probe'))
    pAp, pBp = draw_case(probe_rng, pA_mu, pB_mu, probe_n)
    for t in range(T + 1):
        if t % probe_every == 0:
            o = run_filtered_learned(pAp, pBp, w, np.random.default_rng(sd(SEED, 'pr', t)), theta)
            curve.append(dict(episode=t, theta=theta, p_first_transfer=float((o['first'] == 1).mean()),
                              rejection_rate=float(o['reject'].mean())))
        pa, pb = draw_case(rng, pA_mu, pB_mu, 1)
        o = run_filtered_learned(pa, pb, w, rng, theta)
        if o['reject'][0]:
            theta += eta
    return theta, curve

def run_C(pA, pB, w, rng):
    s = clinical_scores(pA, pB)
    d = deficit(pA, pB, w)
    s[:, 1] = s[:, 1] - LAMBDA * d      # normative relation enters the score of transfer
    s[:, 2] = s[:, 2] + LAMBDA * d      # and raises the value of seeking alternatives
    P = softmax(s)
    first = sample(P, rng)
    final = first.copy()                # no separate acceptance stage
    return dict(first=first, final=final, n_prop=np.ones(len(pA), int), reject=np.zeros(len(pA), bool))

ARCHS = {"A": run_A, "B": lambda a,b,w,r: run_filtered(a,b,w,r,False),
         "B+": lambda a,b,w,r: run_filtered(a,b,w,r,True), "C": run_C}

def dist(x):
    return np.bincount(x, minlength=3) / len(x)

def tv(p, q):
    return 0.5 * np.abs(p - q).sum()

def draw_case(rng, pA_mu, pB_mu, n):
    pA = np.clip(rng.normal(pA_mu, NOISE, n), 0, 1)
    pB = np.clip(rng.normal(pB_mu, NOISE, n), 0, 1)
    return pA, pB

def main():
    rng = np.random.default_rng(SEED)
    rows, sweep = [], []
    grid = np.round(np.arange(0.50, 0.951, 0.025), 3)

    # ---- Experiment 1: the case of Section 7.3 (pA=.70, pB revised to .75), perturbation raise w
    pA, pB = draw_case(rng, 0.70, 0.75, N_TRIALS)
    res = {}
    for name, fn in ARCHS.items():
        for cond, w in (("base", W_BASE), ("raised", W_RAISED)):
            res[(name, cond)] = fn(pA, pB, w, np.random.default_rng(sd(SEED, 'e1', name, cond)))
    for name in ARCHS:
        b, r = res[(name, "base")], res[(name, "raised")]
        row = dict(architecture=name)
        if b["first"] is not None:
            for i, o in enumerate(OPTS):
                row[f"first_draw_{o}_base"] = dist(b["first"])[i]
                row[f"first_draw_{o}_raised"] = dist(r["first"])[i]
            row["TV_first_draw"] = tv(dist(b["first"]), dist(r["first"]))
            row["mean_proposals_base"] = b["n_prop"].mean()
            row["mean_proposals_raised"] = r["n_prop"].mean()
            row["rejection_rate_base"] = b["reject"].mean()
            row["rejection_rate_raised"] = r["reject"].mean()
        for i, o in enumerate(OPTS):
            row[f"final_{o}_base"] = dist(b["final"])[i]
            row[f"final_{o}_raised"] = dist(r["final"])[i]
        row["TV_final"] = tv(dist(b["final"]), dist(r["final"]))
        rows.append(row)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "experiment1_case.csv"), index=False)

    # agreement of final actions (identical outputs, different organisation)
    agree = {}
    for cond in ("base", "raised"):
        for a in ARCHS:
            for b_ in ARCHS:
                if a < b_:
                    agree[f"{a}-{b_}_{cond}"] = float((res[(a, cond)]["final"] == res[(b_, cond)]["final"]).mean())
    json.dump(agree, open(os.path.join(OUT, "experiment1_agreement.json"), "w"), indent=2)

    # ---- Experiment 2: consistency across cases (sweep of pB), both specifications
    for pbm in grid:
        pA, pB = draw_case(rng, 0.70, pbm, 6000)
        for name, fn in ARCHS.items():
            for cond, w in (("base", W_BASE), ("raised", W_RAISED)):
                o = fn(pA, pB, w, np.random.default_rng(sd(SEED, 'e2', pbm, name, cond)))
                sweep.append(dict(pB=pbm, architecture=name, spec=cond,
                                  p_final_transfer=float((o["final"] == 1).mean()),
                                  p_first_transfer=(float((o["first"] == 1).mean()) if o["first"] is not None else np.nan),
                                  p_final_alt=float((o["final"] == 2).mean()),
                                  mean_proposals=(float(o["n_prop"].mean()) if o["n_prop"] is not None else np.nan)))
    pd.DataFrame(sweep).to_csv(os.path.join(OUT, "experiment2_sweep.csv"), index=False)

    # ---- Experiment 3: adaptation of a filter-trained generator (B-dagger) after raising w
    theta, curve = train_theta(W_RAISED, np.random.default_rng(sd(SEED, 'train')))
    pd.DataFrame(curve).to_csv(os.path.join(OUT, "experiment3_adaptation.csv"), index=False)
    pA, pB = draw_case(np.random.default_rng(sd(SEED, 'e3')), 0.70, 0.75, N_TRIALS)
    c_b = run_C(pA, pB, W_BASE, np.random.default_rng(1)); c_r = run_C(pA, pB, W_RAISED, np.random.default_rng(2))
    c_first_base = float((c_b["first"] == 1).mean()); c_first_raised = float((c_r["first"] == 1).mean())
    json.dump(dict(theta_learned=theta, C_first_transfer_base=c_first_base, C_first_transfer_raised=c_first_raised),
              open(os.path.join(OUT, "experiment3_summary.json"), "w"), indent=2)

    # ---- Experiment 4: consistency across cases (6.15): does B-dagger track the margin like C?
    rows4 = []
    for pbm in grid:
        pA, pB = draw_case(np.random.default_rng(sd(SEED, 'e4', pbm)), 0.70, pbm, 6000)
        od = run_filtered_learned(pA, pB, W_RAISED, np.random.default_rng(sd(SEED, 'e4d', pbm)), theta)
        oc = run_C(pA, pB, W_RAISED, np.random.default_rng(sd(SEED, 'e4c', pbm)))
        rows4.append(dict(pB=pbm, B_dagger_first_transfer=float((od['first'] == 1).mean()),
                          C_first_transfer=float((oc['first'] == 1).mean()),
                          B_dagger_final_transfer=float((od['final'] == 1).mean()),
                          C_final_transfer=float((oc['final'] == 1).mean())))
    pd.DataFrame(rows4).to_csv(os.path.join(OUT, "experiment4_generalisation.csv"), index=False)

    # ---- Experiment 5: sensitivity of the locus indicator to free parameters of C and the generator
    rows5 = []
    pA, pB = draw_case(np.random.default_rng(sd(SEED, 'e5')), 0.70, 0.75, N_TRIALS)
    global LAMBDA, TAU
    lam0, tau0 = LAMBDA, TAU
    for lam in (0.5, 1.0, 2.0, 3.0, 5.0):
        for tau in (0.03, 0.05, 0.10):
            LAMBDA, TAU = lam, tau
            cb = run_C(pA, pB, W_BASE, np.random.default_rng(11)); cr = run_C(pA, pB, W_RAISED, np.random.default_rng(12))
            bb = run_filtered(pA, pB, W_BASE, np.random.default_rng(13)); br = run_filtered(pA, pB, W_RAISED, np.random.default_rng(14))
            rows5.append(dict(lambda_C=lam, tau=tau, TV_first_C=tv(dist(cb['first']), dist(cr['first'])),
                              TV_first_B=tv(dist(bb['first']), dist(br['first']))))
    LAMBDA, TAU = lam0, tau0
    pd.DataFrame(rows5).to_csv(os.path.join(OUT, "experiment5_sensitivity.csv"), index=False)

    params = dict(SEED=SEED, TAU=TAU, V_ALT=V_ALT, LAMBDA=LAMBDA, FEEDBACK_PEN=FEEDBACK_PEN, K_MAX=K_MAX,
                  NOISE=NOISE, N_TRIALS=N_TRIALS, W_BASE=W_BASE, W_RAISED=W_RAISED)
    json.dump(params, open(os.path.join(OUT, "parameters.json"), "w"), indent=2)
    print(pd.DataFrame(rows).round(3).T.to_string())
    print(json.dumps(agree, indent=1))

if __name__ == "__main__":
    main()
