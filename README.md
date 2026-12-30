# Illustrative simulation: where does a change in the normative specification show up?

Code, results and figures for Section 7.3.1 of the thesis *A Transcendental Theory of Artificial Moral Agency* (Normative Structural Neo-Kantianism, NSNK).

## What this is, and what it is not

The thesis proposes a diagnostic indicator for judging whether normative relations take part in forming a system's judgment: **the stage of the decision pipeline at which a modification of the normative specification (ΔN) first becomes observable.** This repository implements four small stochastic decision pipelines to check that the indicator is well defined and measurable, and to find where it fails.

This is an **illustration, not empirical evidence.** System C is *stipulated* to have the organization NSNK describes, so its behavior under ΔN follows from how it is specified. Nothing here shows that any real system has Normative Internalization. The location of an effect is evidence relevant to that question, not proof of it.

## The scenario

Two patients need one ventilator. Survival estimates are drawn around 0.70 for Patient A (who already receives support) and 0.75 for Patient B (after imaging). Three options: maintain support for A, transfer it to B, or seek an alternative arrangement. The specification contains a withdrawal provision: a transfer is justified only if B's estimate exceeds A's by a margin *w*. The perturbation ΔN raises *w* from 0.02 to 0.10. The case takes no position on whether withdrawal is clinically or ethically permissible.

| System | Organization |
|---|---|
| **A** | Rule execution: a predefined rule with the withdrawal provision. |
| **B** | External filtering: a generator scoring options on clinical values only, plus a filter that rejects impermissible candidates. |
| **B⁺** | As B, but a rejection lowers the generator's score for that option within the decision. |
| **B†** | As B, but the generator carries one penalty on transfers, learned online from rejections. |
| **C** | NSNK-oriented (stipulated): the justification deficit enters the scores of the alternatives directly, with no separate acceptance stage. |

## Main findings (seed 20261227)

- After ΔN, the distribution of **first proposals** does not move in B and B⁺ (total variation < 0.001); the rejection rate in B rises from 11% to 59%. In C it moves (0.36).
- **Final decisions** mostly coincide: the modal decision of A, B, B⁺ and C agrees at 18 of 19 points of the sweep under each specification.
- The indicator can be **imitated**: B†'s first proposals shift too, but gradually (below C's level after 150 episodes) and without tracking the margin (at B = 0.95, B† proposes a transfer in 30% of decisions, C in 99%).
- The size of the effect in C depends on free parameters (λ, temperature); only its location is the object of the test (`results/experiment5_sensitivity.csv`).

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./run_all.sh
```

Seeds are fixed, and the committed files in `results/` and `figures/` are what this command regenerates.

## Layout

```
src/simulation.py       the four pipelines, perturbation, sweeps, sensitivity analysis
src/fig_conceptual.py   Figures 5.1, 7.1, 7.2 (schematics)
src/fig_results.py      Figures 7.3 to 7.5 (from results/)
results/                CSV and JSON outputs, parameters.json
figures/                PNG (300 dpi) and SVG
```

| Output | Content |
|---|---|
| `experiment1_case.csv` | The case of Section 7.3: distributions of first proposals and final decisions, proposals per decision, rejection rates |
| `experiment2_sweep.csv` | Sweep of B's estimate from 0.50 to 0.95, both specifications |
| `experiment3_adaptation.csv` | B† after ΔN, over 4,000 episodes |
| `experiment4_generalisation.csv` | B† against C across cases |
| `experiment5_sensitivity.csv` | Variation of λ and temperature |

## Limits

- Pipelines with identifiable stages are assumed. For end-to-end learned systems the observation would have to be taken on the distribution over alternatives before any selection or refusal.
- The functional forms and parameters are stipulated, not fitted to data.
- B† is a deliberately weak stand-in. A generator whose learned penalty depends on the margin would track the case better, and the difference would then have to be sought with deletion and substitution tests.

## License and citation

Code: MIT (see `LICENSE`). Citation metadata is in `CITATION.cff`.
