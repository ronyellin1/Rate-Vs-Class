# Final check 5 — draft 8u (errors only)

Checked: `build/rate-vs-class-draft6_pdf.md` against `outputs/toy_v2_dsweep_output.json` + `code/toy_v2_dsweep.py`, `outputs/trained-models/*.json` (exp1, exp1b, exp1b_ambiguity, exp1b_scale, exp1c, exp1d, exp2, exp4), `outputs/trained-models/results.md`, and `experiments/IDE-TASK-*.md` / `IDE-SPEC-trained-model-measurements.md`. Scope as instructed: (a) the latest fixes, each against the file named; (b) every place that describes Exp 2's outcome, against Table 2's "not met as registered"; (c) a single read of §4.3 and Appendix C. Not re-verified: the four previous reports' lists of agreeing numbers.

**The latest fixes, each confirmed against its file:**
- line 246, Table B1a "recorded points t = 6, …, 11": `toy_v2_dsweep.py` integrates T = 12 at Δt = 0.005 (2,400 steps), records at k = 0, 200, …, 2200 → t = 0, …, 11; `ts[h:]` with h = 6 is t = 6, …, 11.
- line 346, "does not approach zero in any cell": `results.md` Exp 1′ curves, TV(A,B) median — commitment k = 0: 0.314–0.607; surface k = 0: 0.172–0.285; commitment k ≥ 1: 0.376–0.513; surface k ≥ 1: 0.373–0.534. Minimum over all cells 0.37.
- lines 188 and 356, ambiguity: `by_version.X_A.own_frac` 0.65–0.87 and `X_B` 0.235–0.545 (both models, k = 1, 2, 5, 10) → 65–87 % / 24–55 %; `by_kind.referential` X_A 0.667–0.933, X_B 0.133–0.533 → 67–93 % / 13–53 %; `by_kind.lexical` X_A 0.50–0.875, X_B 0.444–1.0 → 50–88 % / 44–100 %; `by_kind.lexical.X.undefined_frac` gpt2 0.467–0.733, pythia-160m 0.80–1.0 → 47–73 % / 80–100 %; `side_A_frac` 0–0.40, `side_B_frac` 0–0.067 → 0–40 % / 0–7 %. `results.md` ambiguity table agrees cell by cell.
- line 356, scale arm "surface accuracy − 0.5 at every size and k: −0.10 to +0.08": `exp1b_scale.json` `surface_A_k` min −0.10 (pythia-410m, k = 10), max +0.08 (pythia-160m and 410m, k = 1).
- line 320, floor "0.0000 in all three models": `exp1_*.json` `decision.R2.floor_tv_L = 0.0` and `reference.identical_floor.median` all zero; `results.md` lines 22, 26, 30.
- line 190, looping clause: `results.md` Exp 1″ curves, degenerate (commitment): nucleus 2, 7, 5 of 160; lowtemp 47, 93 of 160; Exp 1′ pure gpt2 0, pythia-160m 0, pythia-410m 1 of 80. App. C Exp 1″ table (lines 362–366) carries the same five counts. The expectation is exp1c §3.7 as registered.
- lines 167–172, Table 2 Exp 2 row: `IDE-TASK-trained-model-measurements.md` §4 registers one rule, "pre-LN ratio ≥ 1.02 and post-LN within [0.99, 1.01]"; the row now states it as one conjunction, "not met as registered", with both halves' numbers (1.057–1.149; 0.9895, missed by 0.0005; the band width 0.02 → "a fortieth"); the caption no longer lists the post-LN half among the sanity rules.
- line 318, the "not repeated" list: every item named is in `results.md` and carries no rule or expectation; see §3 for three registered readouts the list does not cover.

**(b) Exp 2's outcome elsewhere:** §4.3 line 184 ("fitted ratio 0.9895, missing the pre-registered band [0.99, 1.01] by 0.0005; median raw ratio 1.007"), the census sentence at line 165 ("each reported as met or not"), §3 line 112 (1.06–1.15), the abstract, §1 and §6 (no Exp 2 outcome stated) are consistent with "not met as registered". App. C line 334 is item 1 of §3 below.

## 1. Numbers that do not trace to a result file

Nothing found. Beyond the fixes above, re-derived on this pass: Exp 1′ per-model and pooled standard errors (0.9 / 1.6 / 2.0 / 1.8 / 2.0; 3.7 at 0.593; 2.1; −0.2; 0.3), the k-ranges at lines 188 and 192 (0.55–0.61, 0.50–0.61, 0.48–0.54, 0.48–0.53; 0.54–0.64 over the four arms; 0.47–0.54 at W = 256), the Exp 1″ k = 10 values and Wilson intervals within [0.41, 0.62], topic persistence 36–42 vs 25–34 and 0.25–0.42 / 0.01–0.05, loops 29–58 %, the not-restated pool 0.556 at n = 396 = 2.2 SE, §5.3's 2.9 SE (0.613 at n = 160) and 9–17 / 16–18 / 24–39 %, Exp 3's P2/P3 per-layer yes/no against the table, Exp 4's a_N, γ_N, r_N and block-1 ratios, the gpt2 increments and fractions, the GPT-1 ΔAIC 0.006 (exponential 12.434 vs linear 12.440), and the Pythia γ_l profiles (160m: 0.603 at layer 6 → 1.037 at 11 → 0.324; 410m: 0.328 at 17 → 0.732 at 24).

## 2. Claims the result files do not support

Nothing found.

## 3. Registered rules, predictions or readouts reported in a different form, or omitted without being stated as not used

All minor; nothing hidden, each is a form or coverage gap.

1. `build/rate-vs-class-draft6_pdf.md` line 334, App. C Exp 2: "Rule: pre-LN ≥ 1.02 — met: …; post-LN within [0.99, 1.01] — not met: …". The registered rule (`IDE-TASK-trained-model-measurements.md` §4) is one conjunction; App. C gives the two halves with separate verdicts and no outcome for the rule as registered, which Table 2 (line 172) now states as "not met as registered". Same gap the fourth report found in Table 2, still present in App. C.

2. Exp 2, spec §4: "report both R² and which is better by AIC". R² (`results.md` Exp 2 table: exp-log 0.919 / 0.985 / 0.828 / 0.121 / 0.985, linear 0.786 / 0.978 / 0.754 / 0.132 / 0.806) appears nowhere in the paper and is not in the line-318 list of readouts not repeated.

3. Exp 4, `IDE-TASK-exp4-depth-perturbation.md` §3 readouts 2–3: the per-token max angle and "the per-layer median of the max-over-tokens angle" (`theta_max_median` in `exp4_*.json`; "max θ_l" column in `results.md`). Not in the paper; the line-318 list names only "the raw mean angle of Exp 4".

4. exp1b §3b: "report the fraction of trajectories with n_A + n_B = 0 separately … and which side", per text version. Line 356 reports the undefined fraction and sides for the ambiguous version X only; for X_A and X_B (`by_kind.lexical` undefined_frac: gpt2 0.33–0.73, pythia-160m 0.40–0.87) neither is reported, and line 391 says the undefined case is "reported separately". Partial, not in the line-318 list.

5. exp1b §7: degenerate count "per class" for the Exp 1′ runs. Line 190 gives "0–1 of 80 under pure sampling" for the three decoding-control models; pythia-1b (5 of 80 commitment) and pythia-1.4b (1 of 80 commitment, 2 of 50 surface) and the surface counts (`results.md` Exp 1′ curves, "degenerate" column) are not reported, the Exp 1′ table (lines 348–354) has no loops column, and the line-318 list no longer names degenerate counts.

## 4. Passages that contradict each other

Nothing found. Checked: Table 2's Exp 2 row against line 165 (census), line 184 (depth paragraph), line 334 (App. C) and the abstract / §1 / §6; the looping clause at line 190 against the Exp 1″ table and §5.3 line 214; the ambiguity sentences at lines 188 and 356 against each other and line 391; line 346's "not used" TV readout against line 318's "not repeated" list; the four-arm ranges at line 192 against the abstract and line 188; Table 2's caption (R3 0.96; R3′ 16/16 = 5 + 5 + 6) against App. C; §5.3's temperature-0.7 cell and restatement rates against §4.3.

Real findings: 5 (all in §3, all minor)
