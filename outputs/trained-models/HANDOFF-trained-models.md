# Hand-off — trained-model measurements (2026-11-05)

For Ron and the paper coordinator, to write §4.4.

## Routing

| File | For | Use |
|---|---|---|
| `CONSOLIDATED-RUN-RECORD.pdf` / `.md` | coordinator, Ron | the full run record: design, results, deviations, reproduce steps (live doc: https://claude.ai/artifact/GtQ79UQEhE1QZd6YQ5N3bb) |
| `rate-vs-class/experiments/trained-models/results.md` | coordinator | every measured number, generated from the JSONs; no interpretation |
| `rate-vs-class/experiments/trained-models/results/*.json` | record | 39 JSONs, the source of every number |
| `rate-vs-class/experiments/trained-models/figs/` | coordinator | `exp1_memory` (Fig. 3 candidate), `exp2_norm_growth`, `exp1b_sliding_window`, `exp1b_scale`, `exp4_depth_perturbation`, `exp1c_decoding`, `exp1d_window` |
| `rate-vs-class/experiments/IDE-TASK-exp1b-sliding-window.md`, `IDE-TASK-exp4-depth-perturbation.md`, `IDE-TASK-exp1c-decoding.md`, `IDE-TASK-exp1d-window.md` | implementer | the Exp 1′, Exp 4, Exp 1″ and Exp 1‴ specs as received, verbatim |
| `rate-vs-class/` (with `.git`) | implementer | the repository, branch `dev`, identical to GitLab `rony/paper-rate` |

## Outcomes (as measured; no threshold or template changed after a run)

- **Exp 1, commitment vs surface (gpt2, pythia-160m, pythia-410m): prediction does not hold.** R3 label recovery met (0.956–0.961, rule ≥ 0.9). R1 not met: commitment/surface TV ratio at T = 256 is 0.40–0.82 (rule ≥ 3). R2 not met: commitment slope ≈ −0.55, the same as surface (rule > −0.2).
- **Exp 2, norm growth: pre-LN rule met on all four pre-LN models**, per-layer ratio 1.057–1.149 (gpt2-xl 1.059; Heimersheim–Turner ≈ 1.045). **Post-LN openai-gpt not met**: fitted ratio 0.9895 against the band [0.99, 1.01]; the median raw ratio of 1.007 is inside the band. The fitted ratio is the pre-registered statistic.
- **Exp 3, non-normality of gpt2 attention Jacobians (optional, run on Ron's go-ahead): prediction does not hold.** Pattern-only without the mask is not the lowest condition in any of layers 1, 6, 11. The mask raises the index in 4 of 6 comparisons; the OV circuit raises it in 3 of 6. The design choices were committed before the run (`a7ff54f`).
- **Exp 1′, commitments under the model's own sliding-window dynamics (gpt2, pythia-160m, -410m, -1b, -1.4b): prediction does not hold on any model.** R1′ not met: commitment − surface accuracy is −0.033 to 0.125 at k = 1, 2, 5, 10 (rule ≥ 0.15 at every k). R2′ not met: commitment accuracy at k = 10 is 0.475–0.525 (rule ≥ 0.65). R3′ met: surface accuracy at k = 2, 5, 10 is 0.40–0.56 (band [0.40, 0.60]). Commitment accuracy is 0.91–0.98 at k = 0 and 0.55–0.61 at k = 1.
  - Ambiguity arm (gpt2, pythia-160m; descriptive): own-side fraction 0.65–0.87 for X_A and 0.24–0.55 for X_B over k = 1–10.
  - Scale arm (Pythia 160m–1.4b; descriptive, no rule): A_1 = 0.088–0.113; slopes −0.613, −0.564, none (1b, one point), −0.170; spread 0.443.
- **Exp 1″, Exp 1′ main arm with the decoder switched, all 10 pairs (nucleus top_p 0.9: gpt2, pythia-160m, pythia-410m; low temperature 0.7: gpt2, pythia-160m): R1′ not met, R2′ not met, R3′ met in every arm**, on pairs 0–9 and on pairs 0–4. Commitment accuracy at k = 10 (pairs 0–9, n = 160): nucleus 0.494 / 0.506 / 0.537, lowtemp 0.531 / 0.537 (rule ≥ 0.65). At k = 1: nucleus 0.600–0.638, lowtemp 0.650 / 0.694.
  - §1 reading inputs (pairs 0–4, nucleus − pure, k ≥ 1): max |diff| gpt2 0.100 (k = 5, exactly on the edge), pythia-160m 0.050, pythia-410m 0.050; within ±0.10 at every k for all three.
  - Topic persistence, commitment, k = 1 / 10 (pairs 0–9): nucleus 0.36–0.42 / 0.01–0.03; lowtemp 0.54 / 0.10 (gpt2) and 0.68 / 0.12 (pythia-160m); pure (pairs 0–4) 0.25–0.34 / 0.04–0.05.
  - Degenerate trajectories (commitment / surface, of 160 / 100): nucleus 2/2, 7/7, 5/4; lowtemp 47/41 (gpt2), 93/59 (pythia-160m). All kept.
- **Exp 1‴, Exp 1′ with the window length W = 256 (pure and nucleus top_p 0.9; gpt2, pythia-160m, pythia-410m; all 10 pairs): R1′ not met, R2′ not met, R3′ met in every model and arm on pairs 0–9.** On pairs 0–4, R3′ is not met for pythia-410m nucleus (surface 0.38 at k = 10); otherwise as on pairs 0–9.
  - Commitment accuracy at k = 0/1/2/5/10 (n = 160): pure gpt2 .913/.581/.550/.544/.469, pythia-160m .981/.581/.544/.494/.537, pythia-410m .963/.631/.519/.494/.481; nucleus gpt2 .913/.613/.581/.575/.487, pythia-160m .981/.544/.463/.519/.512, pythia-410m .963/.594/.494/.525/.475 (R2′ rule ≥ 0.65).
  - §4 comparison (pairs 0–4, W256 − W64 commitment accuracy, k = 1/2/5/10, rounded to 2 decimals; band ±0.10 pre-registered on the pure arm): pure gpt2 +0.02/+0.05/+0.08/−0.06, pythia-160m 0.00/−0.05/+0.05/+0.04, pythia-410m +0.06/0.00/−0.05/−0.05, all within the band. Nucleus (against exp1c): gpt2 −0.05/+0.01/−0.01/0.00, pythia-160m −0.06/−0.12/−0.02/+0.01 (k = 2 outside ±0.10), pythia-410m +0.02/−0.04/+0.06/−0.02.
  - Topic persistence, commitment, k = 1 / 10: pure 0.38–0.43 / 0.07–0.11; nucleus 0.46–0.57 / 0.03–0.13.
  - Conditional split, commitment, all pairs, k = 1 / 10 (descriptive): restated 0.76–0.85 / 0.53–0.58 (pure), 0.69–0.80 / 0.44–0.56 (nucleus); not restated 0.53–0.59 / 0.44–0.54 (pure), 0.50–0.57 / 0.47–0.50 (nucleus). n per cell and on/off-topic in `results/exp1c_conditional.json` and `results.md`.
  - Degenerate trajectories (commitment / surface, of 160 / 100): pure 0/1, 3/5, 25/9; nucleus 8/6, 40/25, 50/21. All kept.
- **Exp 4, perturbation along depth: R1 met, R2 not met.** Median a_N: gpt2 15.5, pythia-160m 74.9, pythia-410m 58.6, openai-gpt 2.77 (ratios 5.58 / 27.07 / 21.16, rule ≥ 3). Median g_N: 0.144 / 0.324 / 0.732 / 0.292, max/min 5.09 (rule < 3); most angularly robust gpt2. gpt2-xl alongside: a_N 43.2, g_N 0.064.

## Done this round

- Paper pack (Draft 6b) imported as `4807ab5`. It came after the experiment commits, so history was not rewritten. Its task file is identical to the one implemented, so Exp 1–2 were not rerun.
- Exp 3 run.
- Exp 1′ (main, ambiguity and scale arms) and Exp 4 implemented from their specs, design choices committed before each run, all runs done.
- Exp 1″ (exp1c) implemented and committed before the run (`0dd7d73`); all five arms run, including both optional items (`b2be177`, `296f68b`, `b9dccbc`).
- Wilson 95 % intervals and n added to every Exp 1′ and Exp 1″ accuracy in `results.md`, and to the scale-arm A_k (exp1b JSONs not rewritten).
- Exp 1‴ (exp1d) implemented and committed before the run (`a383f0b`); all six runs done, including both optional items (nucleus arm, pythia-410m): `ff69ef8`, `29bec9e`, `ea81a37`, `d1c8196`, `fbbc368`.
- Conditional split script `exp1c_conditional.py` written (the spec refers to it; it did not exist); covers exp1b, exp1c and exp1d runs.
- `results.md` regenerated, READMEs updated, consolidated doc updated with Exp 1′, Exp 4, Exp 1″ and Exp 1‴, everything pushed (`dev` = `origin/dev`, head `f2183e8`).

## Open

- Repository visibility: `rony/paper-rate` is `internal`; the spec says private.
- openai-gpt: the fitted ratio fails the band and the median raw ratio passes. The fitted ratio stays the decision statistic; flagged only for the §4.4 wording (a comment is open in the doc).
- Exp 1′ spec says "16 templates → 160 contexts" but lists 13 templates; 130 contexts were run, per the list.
- Exp 1′ scale arm: the spec gives a reading, not a rule, so no verdict is recorded.
- Exp 1″ band check: after the nucleus runs, the ±0.10 comparison was changed to round before comparing, because gpt2 at k = 5 is exactly 0.10 and sat on the edge in floating point. The band is unchanged.
- Exp 1″ ran at 2 threads, `nice 10`, one job at a time (exp1b used 6 threads); wall time only.
- The machine overheated during the parallel runs; pythia-410m (Exp 1′) was paused ~20 min and resumed, results unaffected. Later runs went one at a time.
- Exp 1‴ sampler: a batched sampler (KV cache, per-trajectory torch.Generator, TopPLogitsWarper for nucleus) replaces `generate`; checked before the runs that batched output equals the per-trajectory output and that cached logits equal a full forward (relative diff ≤ 7e-5). Seeds per the spec.
- Exp 1‴ rounding: the spec calls two-decimal rounding "the exp1c convention"; exp1c rounded to 9 decimals. Two decimals were used, as the spec states.
- Exp 1‴ nucleus pythia-160m, k = 2 on pairs 0–4: W256 − W64 = −0.12 (−0.125 before rounding), outside ±0.10. The band is pre-registered for the pure arm only.
- Exp 1‴ ran at 2 threads, `nice 10`, one job at a time (02:00–09:38, about 7.6 h of wall time over six runs).
