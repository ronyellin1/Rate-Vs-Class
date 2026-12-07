# Consistency check — Draft 8u (after `patch_consistency.py`, 18 edits)

Scope: cold check of the 18 applied edits only — numbers against the result files, the changed sentences in context, Table 2 against Appendix C, abstract ranges against §4.3. Science not judged. Line numbers refer to `build/rate-vs-class-draft6_pdf.md` (built 10:51, after the patched manuscript at 10:50; every new string is present in both files and every replaced string is absent from both).

Ranking: 1 = fix before release; 2 = should fix; 3 = minor.

## Findings, ranked

### 1 (rank 3) — §4.3 line 198: "topic persistence 0.25–0.42 at k = 1 and 0.01–0.05 at k = 10, at W = 64" excludes an arm that is also at W = 64
- The range is the pure + nucleus W = 64 runs (pure 0.25/0.325/0.338 and 0.037/0.037/0.05; nucleus 0.3625/0.425/0.3625 and 0.031/0.0125/0.031). The temperature-0.7 arm is also at W = 64 and lies outside it: 0.54, 0.68 at k = 1 and 0.10, 0.12 at k = 10 (App C table, lines 369–370).
- Fix: "under pure and nucleus sampling at W = 64".

### 2 (rank 3) — §4.3 line 192: the scale-arm slope clause is reported without saying it was missed
- "the level at k = 1 was expected to rise with size and the slope of the decay not to change. The level does not rise … and the slopes … spread by 0.44 (Appendix C)." App C (line 360) and `exp1b_scale.json` register the clause as "slopes within ±0.3 of each other"; 0.44 is outside it, and §4.3 never says so — the reader learns the clause was missed only from App C. The next sentence ("saturates at chance") explains why the miss is uninformative, so only the statement is missing.
- Fix: "spread by 0.44, outside the ±0.3 the reading anticipated, on points within noise of chance (Appendix C)".

### 3 (rank 3) — §4.3 line 188: parenthetical now attached to the wrong noun
- "as a fraction of the norm entering the block (a lower bound on the write's norm), from 0.08 at blocks 3–5 to 1.1 at the last". It is the increment ‖x_{l+1}‖ − ‖x_l‖ that is a lower bound on the write's norm (triangle inequality), not the norm entering the block, and not the fraction.
- Fix: "and the increments (each a lower bound on the write's norm) rise with depth — … ; as a fraction of the norm entering the block, from 0.08 at blocks 3–5 to 1.1 at the last".

### 4 (rank 3) — Table 2 line 175 vs App C line 340: Exp 3 sits under "rule (registered)" and the caption "Every pre-registered rule"
- App C: "the spec's three predictions P1–P3 were checked per layer; no decision rule". §4.3 line 165 draws the distinction correctly ("three registered predictions"); the table header and caption do not.
- Fix: caption "Every pre-registered rule or prediction …", or "P1–P3 (predictions, no decision rule)" in the cell.

### 5 (rank 3) — Table 2 line 179, R3′ outcome cell is cryptic
- "met, 16/16 runs (on pairs 0–4 alone, Pythia 410m nucleus at W = 256: 0.38 at k = 10)". The 0.38 is the surface accuracy on pairs 0–4 (results.md line 343: 0.380 [0.259, 0.518], R3′ not met there) and the cell says neither "surface" nor that it falls outside [0.40, 0.60].
- Fix: "met, 16/16 runs on all pairs (on pairs 0–4 alone one run misses: Pythia 410m nucleus, W = 256, surface 0.38 at k = 10)".

## Numbers traced (all agree)
- `depth_carrier.json` gpt2 `increment_by_block` blocks 2–12: 5.58, 4.42, 4.99, 5.07, 6.94, 8.99, 13.88, 20.41, 32.71, 69.54, 256.0 → "5.6 … 69.5, 256" (App C line 397) and "5.6 at block 2, 70 at block 11, 256 at the last" (§4.3). New key `relative_increment_by_block`: 0.108, 0.077, 0.081, 0.076, 0.097, 0.114, 0.158, 0.201, 0.268, 0.449, 1.141 → "0.11, 0.08, 0.08, 0.08, 0.10, 0.11, 0.16, 0.20, 0.27, 0.45, 1.14" and "0.08 at blocks 3–5 to 1.1 at the last".
- `exp2_gpt2-xl.json` `norm_by_layer[0]` = 1.4462 → "1.4" (App C line 397; the other four ‖x₀‖ match `depth_carrier.json` 4.73, 0.70, 0.72, 2.34).
- `exp1c_conditional.json` `on_topic_not_restated.n` at k = 2/5/10, nucleus W = 64: gpt2 8/1/3, pythia-160m 10/7/1, pythia-410m 14/3/1 → "n = 1–14 … in the nucleus runs at W = 64".
- `exp1d_comparison.json` all_pairs commitment k = 1: pure W64 0.550/0.588/0.613, nucleus W64 0.637/0.600/0.600, pure W256 0.581/0.581/0.631, nucleus W256 0.613/0.544/0.594 (plus `exp1b_pythia-1b/1.4b` 0.600/0.613) → "0.54–0.64". k = 0 over the same arms 0.912–0.981 → "0.91–0.98". The abstract's two ranges now trace to §4.3 line 196 (and 0.91–0.98 also to line 192).
- `exp1b_*.json` commitment k = 1 for the five models 0.550, 0.588, 0.613, 0.600, 0.613 → §4.3 "0.55–0.61" unchanged and inside the pooled range.
- `exp1b_scale.json`: A₁ 0.0875/0.1125/0.100/0.1125 → "0.088, 0.113, 0.100, 0.113" and "0.09–0.11 above chance"; slopes −0.613 (3 pts: k = 1, 2, 10), −0.564 (4), null (1), −0.170 (2), `slope_spread` 0.443 → "−0.61 (three), −0.56 (four), none (one), −0.17 (two), spread 0.44"; recomputed by least squares on log A vs log k over A > 0.02 (`min_A_for_fit`), identical; `reading_stated_in_spec` = "level rises with size; slopes within ±0.3 of each other across sizes; no met/not-met rule" → App C's "registered reading descriptive, no rule — level rising with size, slopes within ±0.3"; |A_k| ≤ 0.037 at k = 5 and 10 → "within 0.04 of chance by k = 5".
- `exp1c_pythia-160m_nucleus.json` `topic_persistence[1]` = 0.425 → "42 %" / "0.42" (matches App C and results.md rounding); nucleus 0.3625/0.425/0.3625 vs pure 0.325/0.25/0.3375 → "36–42 % against 25–34 %".
- results.md Exp 1 commitment slopes −0.541, −0.574, −0.557 → "−0.54 to −0.57" (Table 2 and §4.3; App C keeps "−0.54 to −0.58 for both classes", correct since surface pythia-410m is −0.582).
- Post-LN miss 0.0005 on a band of width 0.02 → "a fortieth of its width".
- R3′: met in all 5 + 5 + 6 = 16 runs on all pairs (results.md decision tables at lines 90–96, 220–226, 330–336) → "16/16"; the pairs 0–4 exception is pythia-410m nucleus W256, surface 0.380 at k = 10 (results.md line 343; App C line 389).
- R1′/R2′ wording in Table 2 matches App C line 350 and results.md ("commit − surface acc at k = 1, 2, 5, 10 (≥ 0.15)"; "commit acc k=10 (≥ 0.65)").
- Implementer's symbols: `exp4_*.json` key `g`, results.md "g_N"/"g_l" and "δ added once to x_0", `depth_carrier.json` note "delta", `fano_bound.json` note "h the binary entropy" → App C's new sentence is accurate.

## Table 2 vs Appendix C
- Every rule App C states is in Table 2: Exp 1 (ratio ≥ 3, commitment slope > −0.2), Exp 2 (pre-LN ≥ 1.02; post-LN in [0.99, 1.01]), Exp 4 (R1 ≥ 3×; R2 spread < 3), Exp 1′ R1′/R2′/R3′, Exp 1″ and 1‴ bands. The scale arm (descriptive, App C line 360) and the ambiguity arm (descriptive) are no longer rows. Exp 3 is the only item App C calls "no decision rule" that the table presents under "rule" (finding 4).
- Aside, pre-existing and outside the patch: results.md's Exp 1 decision table (line 9) has R2 as a three-clause rule (commitment slope > −0.2; surface slope < −0.5; surface TV ≤ 2× floor) and an R3 "label acc ≥ 0.9"; App C and Table 2 state only the commitment-slope clause, and App C reports label recovery without calling it a rule (Table 2 does). The spec is not in the pack, so I cannot say which is the registered form.

## Changed sentences read in context (no further issues)
§2.1 "(C) is the pre-norm arrangement of §3, eq. (4)" (eq. (4) is at line 110) and "The measured growth in §4.2 realizes…" (Fig. 2a now first cited at line 132, after Fig. 1); §2.2 first paragraph states average-vs-supremum once and "forgets everything but the sector label (Proposition 3)" no longer contradicts its premise; §2.4 refers back to §2.2; the Remark's two sentences; §4.3 depth paragraph says "cannot see the norm" once; §4.3 window paragraph with the pooled-range sentence; "Three things follow" is now one statement on the subject's clock; closing sentence without the parenthetical; §5.3 KV-cache sentence and the W = 256 back-reference (the "counted in window lengths" sentence now appears only at line 196); App C scale-arm sentence and the end of the Exp 4 passage.

5 findings, all rank 3; everything else checked agrees.
