# Final check — draft 8u (errors only)

Checked: `build/rate-vs-class-draft6_pdf.md` against `outputs/toy_*.json`, `outputs/trained-models/*.json`, `outputs/trained-models/results.md`, and `experiments/IDE-TASK-*.md`, `experiments/IDE-SPEC-trained-model-measurements.md`. Scope as instructed: abstract vs §4.3 and App. C; Table 2 vs App. C and specs; §4.3 depth / position / hypothesis / decoding / window paragraphs vs results.md and JSONs; §4.2 and Tables 1, B1a, B1b, B2, B3, B4 vs toy JSONs; §2.2–2.3 and Fig. 1 vs `toy_markov_output.json`; reference numbering.

## 1. Numbers that do not trace to a result file

1. `build/rate-vs-class-draft6_pdf.md` line 256, Table B1a, row n = 64, d = 8, "(C) slope 0.94 / 0.81". `toy_v2_dsweep_output.json` → `A_growth.n64_d8_beta1.0.C.lin_slope_2nd_half = 0.9349`, which rounds to 0.93, not 0.94. (β = 5 entry 0.8064 → 0.81 is correct.)
2. line 264, Table B1b, row d = 8, "mean |cos| 0.30". `toy_v2_dsweep_output.json` → `D_clustering_I.n32_d8_*.mean_|cos|_t0 = 0.2949`, which rounds to 0.29. (The other three rows, 0.51 / 0.14 / 0.07, trace to 0.5062 / 0.1438 / 0.0701.)
3. line 341, Appendix C Exp 3 table, block 6, "pattern only, mask 0.423". `exp3_gpt2.json` → `table.6.pattern_only_mask.index = 0.4224863…`, which rounds to 0.422 (results.md prints 0.4225; the paper rounded that a second time).
4. line 140, §4.2: "those that ended within the run lasted 2.3–5.0 times λ_max^{-1}". `toy_v2_plateau_eig_output.json` has 18 ended plateaus; one (β = 6, run 2, three clusters, duration 5) has λ_max × duration = 0.114. The 2.3–5.0 range is over the 17 plateaus longer than five units, as Appendix B (line 298) states; the §4.2 sentence names all ended plateaus.

Everything else checked traces: abstract ranges (0.91–0.98, 0.54–0.64, 5.6–27, 74–566, 0.08–0.8, four of five); Table 2 outcomes and ranges; §4.3 depth (15–75, 2.8, 4–17, 0.30/0.59/1.37/0.16/0.43, γ by layer for Pythia 160m and 410m, 1.06–1.15, 1.059, 0.9895, 1.007, ΔAIC 4–128 and 0.006, 1.04–1.09 over layers 7–44, increments 5.6…256 and 0.08…1.14, index 0.10–0.41, identity thresholds 0.08–0.33 and 0.8); position (slopes, ratios, TV table, unrelated slopes −0.58 to −0.63); hypothesis (all per-k ranges, 0.9–2.0 SE, 3.7 / 3.1 / 6 of 8, Fano 0.57–0.83 / 0.025 / pooled list, scale levels and slopes, own/other mention, ambiguity 65–87 / 24–55); decoding (0.10 / 0.05 / 0.05, 1.3 SE, k = 10 0.49–0.54 with CIs, topic 36–42 vs 25–34, 54–68, loops 29–58 %, restated 16–18 % at 0.83–0.92 vs 0.54–0.58, pooled 0.88 ± 0.04 / 0.56 ± 0.05 / 0.55 ± 0.03 / 0.556 n = 396 2.2 SE, n = 1–14); window (0.08 / 0.05 / 0.06, 0.47–0.54, restated 0.76–0.85 / 0.69–0.80 / 0.50–0.59, pooled 0.81 ± 0.04 vs 0.56 ± 0.03, 0.12 at 1.6 SE, 0.07–0.15 vs 0.03–0.06, the per-k difference lists); §5.3 (0.61 at k = 5, 2.9 SE; 9–17 / 16–18 / 24–39 %); §4.2 and Tables 1, B2, B3, B4 and the remaining cells of B1a/B1b; §2.2–2.3 and Fig. 1 data (all values in `toy_markov_output.json`, 34× ratio = 0.1374 / 0.00404).

## 2. Claims the result files do not support

Nothing found.

## 3. Registered rules or predictions reported in a different form, or omitted

Nothing found. R1–R3 (Exp 1), the Exp 2 pre-LN and post-LN bands, P1–P3 (Exp 3), R1–R2 (Exp 4), R1′–R3′ (Exp 1′/1″/1‴), the scale-arm reading (level rises; slopes within ±0.3), the Exp 1″ ±0.10 band and its R2′-met contingency, and the Exp 1‴ ±0.10 band (pure, pairs 0–4, rounded to two decimals) all appear with their registered thresholds, sets and outcomes.

## 4. Passages that contradict each other

1. line 216, §5.3: "a longer window moves the hop at which the label is lost and changes nothing else" — against line 385, Appendix C: "The other value is restated more often than at W = 64 (0.07–0.15 by k = 10 against 0.03–0.06)" (and the same tables show topic persistence at k = 10 of 0.03–0.13 at W = 256 against 0.01–0.05 at W = 64). The per-hop recovery curve is unchanged within the band; "nothing else" is contradicted by the paper's own Appendix C.

Real findings: 5
