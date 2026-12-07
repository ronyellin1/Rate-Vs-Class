# Final check 6 — draft 8u (errors only)

Checked: `build/rate-vs-class-draft6_pdf.md` against `outputs/trained-models/results.md`, `exp1b_ambiguity_{gpt2,pythia-160m}.json`, `exp2_*.json`, `exp1c_conditional.json`, and `experiments/IDE-SPEC-trained-model-measurements.md`, `IDE-TASK-exp4-depth-perturbation.md`, `IDE-TASK-exp1b-sliding-window.md`, `IDE-TASK-exp1c-decoding-control.md`, `IDE-TASK-exp1d-window-length.md`. Scope as instructed: (a) the four latest fixes; (b) every readout in the readout sections of the specs, classified as reported / named in the line-318 "not repeated" sentence / neither; (c) the abstract, §1 and §6 against §4.3. Not re-verified: the five previous reports' lists of agreeing numbers.

**(a) The four fixes, each confirmed against its file:**
- line 334, App. C Exp 2: one conjunction, "not met as registered", both halves with numbers (1.149 / 1.111 / 1.057 / 1.059; 0.9895, median raw 1.007) — `results.md` Exp 2 table and `exp2_*.json` `decision`. R² exp-log 0.919 / 0.985 / 0.828 / 0.985 → 0.92 / 0.99 / 0.83 / 0.99, GPT-1 0.121 → 0.12; linear 0.786 / 0.978 / 0.754 / 0.806 → 0.79 / 0.98 / 0.75 / 0.81, GPT-1 0.132 → 0.13. ΔAIC 9.68 / 4.09 / 15.6 / 127.6 and 0.006 (`fits.exponential.nonlinear_raw_fit.aic` vs `fits.linear.aic`).
- line 318, the "not repeated" list: every item named (preference means, bias reference, per-template breakdowns, surface-class mention rates, per-cell CIs, Exp 1 symmetric-KL, Exp 4 raw mean angle θ̄_l and per-layer median of the max-over-tokens angle) is in `results.md` (Exp 4 table columns θ̄_l and max θ_l) and carries no rule or expectation in its spec.
- lines 188 / 356, ambiguity "(33–73 % and 40–87 % in the two disambiguated versions)": `exp1b_ambiguity_gpt2.json` `by_kind.lexical` X_A undefined_frac 0.733 / 0.667 / 0.600 / 0.533, X_B 0.733 / 0.533 / 0.467 / 0.333 → 33–73 %; pythia-160m X_A 0.733 / 0.533 / 0.467 / 0.400, X_B 0.867 / 0.867 / 0.867 / 0.667 → 40–87 %. Read per model, pooled over X_A and X_B, which is how the sentence's "(gpt2) and (Pythia 160m)" parallel sets it up.
- line 346, "0/0, 0/0, 1/0, 5/0, 1/2 of 80 / 50": `results.md` Exp 1′ curves, degenerate column — gpt2 0 / 0, pythia-160m 0 / 0, pythia-410m 1 / 0, pythia-1b 5 / 0, pythia-1.4b 1 / 2, in the table's order.

## 1. Numbers that do not trace to a result file

Nothing found. Re-derived on this pass, besides the fixes above: the Exp 1″ table (lines 362–366) and Exp 1‴ table (lines 378–383) cell by cell against `results.md` Exp 1″ / 1‴ curves; the W256 − W64 difference lists and the pairs-0–4 R3′ exception (line 385); the restatement splits at lines 190, 370 and 385 against `exp1c_conditional.json` (29 / 26 / 29 of 160 at 0.897 / 0.923 / 0.828; not restated 0.580 / 0.537 / 0.550; k = 10 not-restated 0.47–0.54 over the five W = 64 decoding runs; W = 256 restated 0.76 / 0.82 / 0.85 pure, 0.80 / 0.69 / 0.73 nucleus; not restated 0.55 / 0.53 / 0.59 and 0.57 / 0.50 / 0.56; pooled 0.81 ± 0.04 n = 79, 0.556 ± 0.025 n = 401, 0.538 ± 0.046 / 0.563 ± 0.029); the on-topic-and-not-restated cells n = 8, 1, 3, 10, 7, 1, 14, 3, 1 (line 194); the loop counts and the 0.9–2.0 / 3.7 standard errors; the gpt2 increments and fractions from `exp2_gpt2.json` `norm_by_layer`; GPT-2 XL raw ratios 1.039–1.087 over layers 7–44; the T^{−0.56 ± 0.02} slope (six slopes, mean −0.560, s.d. 0.018); the Fano values 0.570 / 0.831 / 0.025 / 0.0072 / 0.037 recomputed from the accuracies.

## 2. Claims the result files do not support

Nothing found.

Borderline, not counted: line 334, "An exponential fit beats a linear one by AIC in the four pre-LN models … and not in GPT-1 (0.006)". `exp2_openai-gpt.json`: exponential AIC 12.4337, linear 12.4400 — the exponential fit is nominally better by 0.006, and `results.md` prints "better by AIC: exponential" for openai-gpt. §4.3 (line 184) says "indistinguishable", which is the accurate reading; line 334's "not" is literally the wrong sign, with the number beside it. Also checked and found supported: "mostly the model's own restatement" (abstract, line 190) — the restated trajectories carry 59 % of the above-chance excess at k = 1 in the pooled nucleus W = 64 runs (84 × 0.381 = 32.0 against 396 × 0.056 = 22.2) and 52 % in the pooled pure W = 256 runs (79 × 0.31 = 24.5 against 401 × 0.056 = 22.5); more than half in both, so "mostly" holds, narrowly.

## 3. Registered rules, predictions or readouts reported in a different form, or omitted without being stated as not used

Rules, predictions and pre-registered readings: all reported as registered (Exp 1 R1–R3; Exp 2 as one conjunction; Exp 3 P1–P3 per layer; Exp 4 R1–R2 on the four named models; Exp 1′ R1′–R3′; the scale-arm reading; Exp 1″'s ±0.10 band with its R2′-met contingency and the looping expectation; Exp 1‴'s ±0.10 band, pure, pairs 0–4, two decimals; exp1b readout 4's expectation stated and the readout stated as not used).

Readout census (reported = R, named in the line-318 sentence = N):

| spec | readout | status |
|---|---|---|
| Exp 1 §3.3.1 | TV median/IQR curve, slope over [8, L] | R (Fig. C1, line 322 table) |
| Exp 1 §3.3.1 | same for KL | N |
| Exp 1 §3.3.2 | label recovery accuracy / preference ratio | R (0.956–0.961) / N |
| Exp 1 §3.3.3 | unrelated-prefix reference; identical-prefix floor | R / R (0.0000) |
| Exp 1 §3.4 | per-template breakdowns | N |
| Exp 1 §3.5 | fixed-text ambiguity c_T vs T | R (Fig. C1 right; index defined line 391) |
| Exp 2 §4 | fitted ratio; R² of both fits; AIC winner | R / R / R |
| Exp 2 §4 | raw per-layer ratios | **partial — see item 1** |
| Exp 3 §5 | 3 × 4 table; P1–P3 | R / R |
| Exp 4 §3.1–3.3 | a_l median/IQR; g_l; θ̄_l; max angle; its per-layer median | R / R / N / N / N |
| Exp 4 §3.4 | token-identity fraction | R (line 393) |
| exp1b §3b | lexical c_k; undefined fraction (X, X_A, X_B); which side (X) | R / R / R |
| exp1b §3b | referential c_k; own reading for X_A, X_B | R / R |
| exp1b §3b | which side, referential X | **neither — see item 2** |
| exp1b §3c | A_k level, slope, points used, surface A_k, reading | R / R / R / R / R |
| exp1b §4.1 | accuracy; mean/median preference | R / N |
| exp1b §4.2 | bias reference | N |
| exp1b §4.3 | own/other mention, commitment / surface | R / N |
| exp1b §4.4 | TV(A,B) per k | R as not used (line 346) |
| exp1b §4.5 | per-template | N |
| exp1b §7 | degenerate count per class, Exp 1′ | R (line 346) |
| exp1c §3.6 | topic persistence, both arms, pure recomputed, surface | R (table; line 368; Fig. C2c) |
| exp1c §3.7 | degeneracy per arm with expectation | R (line 190; table) |
| exp1c §4 | accuracy with CIs; nucleus − pure with SE; mention and topic side by side | R (Fig. C2a; "within 1.3 SE"; tables) |
| exp1c §6 | n and Wilson interval per cell | N (and Figs C2a, C3a) |
| exp1d §3.6–3.9 | topic; degeneracy; token-horizon view; conditional recovery | R / R / R (Fig. C3b) / R |
| exp1d §4 | W256 − W64 with SE; mention / topic / restated split side by side | R (line 385) |

1. `build/rate-vs-class-draft6_pdf.md` line 334 (and 184): Exp 2 spec §4, "plus the raw per-layer ratios". The paper gives the layer-1 ratios of all five models (4–17), GPT-2 XL's over layers 7–44, GPT-1's median, and gpt2's blocks 2–12 as increments and fractions (line 393, which fix the ratios); the raw ratios of Pythia 160m and 410m beyond layer 1 (`results.md`, Exp 2 "Raw per-layer ratios") are neither reported nor named in the line-318 list. Minor.

2. line 356, ambiguity arm: exp1b §3b registers, for the referential templates, "c_k … and which side". The side is reported for the lexical ambiguous version X (0–40 % A, 0–7 % B) and, as the own-reading fraction, for X_A and X_B of both kinds; for the referential ambiguous version X it is not (`by_kind.referential.X.side_A_frac`: gpt2 0.20 / 0.53 / 0.73 / 0.73, pythia-160m 0.60 / 0.60 / 0.67 / 0.67 at k = 1, 2, 5, 10), and it is not in the line-318 list. Minor; it bears on line 188's "whether that asymmetry is position or prior is not separated here" only as a datum, not a contradiction.

## 4. Passages that contradict each other

Nothing found. Checked: abstract vs §4.3 (5.6–27×; every model / four of five; γ_N < 1 in all five; 0.91–0.98 and 0.54–0.64 over the four arms vs 0.55–0.61 at pure W = 64 and 0.47–0.54 at k = 10 for W = 256; "within the registered band" vs the unbanded nucleus 0.12); §1 and §6 "storage only" / "none in their dynamics beyond one or two hops, at every size, decoder and window length" vs §4.3 line 194 and §5.3's temperature-0.7 cell at k = 5 (restated 0.75 n = 64, not restated 0.521 n = 96 in `exp1c_conditional.json`, so accounted for by the storage the sentences name); §6's "converse holds exactly for what is never forgotten" vs the Remark; §6's two failures vs §5.1 and §4.3's two arms; Exp 2's outcome at lines 165, 172, 184, 334 and §3 line 112 (all "not met as registered" / 1.06–1.15); line 334's "not in GPT-1" vs line 184's "indistinguishable" (consistent with each other; see §2 borderline); line 190's looping clause vs the Exp 1″ table and §5.3; line 216's "restates both values somewhat more often" vs line 385 (own 0.23–0.24 vs 0.11–0.17 pure, other 0.07–0.15 vs 0.03–0.06; gpt2 nucleus own equal at 0.23 — "somewhat" holds on the whole); the Table 2 caption's 16/16 vs the pairs-0–4 exception at line 385 (stated).

Real findings: 2 (both in §3, both minor)
