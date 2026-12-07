# Consistency read — Draft 8 (build/rate-vs-class-draft6_pdf.md, "Draft 8 — 7 November 2026")

Scope: copy-editing / fact-checking consistency pass only; the science is not judged. Line numbers refer to `build/rate-vs-class-draft6_pdf.md`. Numbers were checked against `outputs/trained-models/results.md`, the small result JSONs (`depth_carrier.json`, `cluster_se.json`, `fano_bound.json`, `exp1c_conditional.json`, `exp2_*.json`, `exp3_gpt2.json`, `exp4_*.json`, `exp1c_*_nucleus/lowtemp.json`) and `outputs/toy_*.json`. Everything not listed below as a finding was checked and agrees (the full list of agreeing numbers is at the end).

Ranking: 1 = fix before release; 2 = should fix; 3 = minor / stylistic.

---

## Findings, ranked

### F1 (rank 1, check 2) — Rule R3′ is pre-registered and reported in Appendix C but absent from Table 2

- **Location:** Table 2 (line 169–181) vs Appendix C, Exp 1′ (line 350), Exp 1″ (line 362), Exp 1‴ (line 378), and the three result tables (columns "R3′").
- **What is wrong:** Table 2's caption says "Every pre-registered rule" and §4.3 (line 165) says "Table 2 lists every registered rule with its outcome". Appendix C registers three rules for the own-dynamics test — "R1′ … R2′ … R3′ surface within [0.40, 0.60] for k ≥ 2" — and reports R3′ as "yes" in all 16 runs (5 Exp 1′ + 5 Exp 1″ + 6 Exp 1‴; one exception on pairs 0–4, line 389). Table 2 lists only R1′ and R2′ for Exp 1′, Exp 1″ and Exp 1‴. `results.md` carries R3′ in every decision-rule table.
- **Fix:** add R3′ to the Exp 1′ row (and note "rules R1′–R3′" in the two control rows), e.g. "R3′: surface within [0.40, 0.60] for k ≥ 2 | met, 16/16 runs (pairs 0–4 of pythia-410m nucleus at W = 256: 0.38)". Or change the caption and line 165 to say the table lists the rules that bear on the claims.

### F2 (rank 1, check 2) — Table 2 "Exp 1′ scale arm" row: the rule stated is not the one the result file records, and the arm is labelled descriptive there

- **Location:** Table 2 line 179: "Exp 1′ scale arm | no change 160m–1.4b within ±0.06 | met | size does not change the class | as registered".
- **Evidence:** `results.md` §"Scale arm (§3c, descriptive)" (line 197–210) says: "The spec's stated reading (judged by the coordinator, not here): level rises with size, slopes within ±0.3 of each other" and reports "Slope spread (max − min over sizes with a slope): 0.443". Appendix C (line 360) presents the scale arm as numbers only ("accuracy − 0.5 at k = 1 is 0.088, 0.113, 0.100, 0.113; every size within 0.04 of chance by k = 5; resolution about 0.06 per point") and does not call it a rule. §4.3's own census (line 165: "four experiments and both controls carry pre-registered rules … two extra arms of the own-dynamics test (size, ambiguity)") does not count the scale arm among the rule-bearing items either.
- **What is wrong:** Table 2 presents "within ±0.06" as a registered rule and "met"; the result file records a different stated reading for the arm (level rises with size; slopes within ±0.3), under which the measured slope spread 0.443 would not satisfy the slope clause. I cannot see the spec, so I cannot say which is right; but Table 2, Appendix C and `results.md` currently disagree on whether this arm had a rule and what it was.
- **Fix:** either (a) drop the row from Table 2 and keep the scale arm as the descriptive statement of line 192/360 ("does not change the curve within the resolution of the test, ±0.06"), or (b) if the ±0.06 reading was in fact registered, say so in Appendix C and reconcile with the result file's stated reading (and mention the slope-spread figure).

### F3 (rank 2, check 1) — Abstract's one-hop range (0.54–0.64) does not match §4.3's (0.55–0.61) and is stated nowhere in the body

- **Location:** abstract line 6: "at 0.54–0.64 one window-hop after it leaves"; §4.3 line 192: "One hop later: 0.55–0.61 … in all five models".
- **Evidence:** 0.55–0.61 is the pure-sampling W = 64 arm (0.550–0.613, App C line 354–358). 0.54–0.64 is reproducible only as the span over all four pure/nucleus × W = 64/256 arms in the Appendix C tables (nucleus W = 64: 0.637, 0.600, 0.600; pure W = 256: 0.581, 0.581, 0.631; nucleus W = 256: 0.613, 0.544, 0.594 → 0.544–0.637). No sentence in §4.3, §5 or §6 gives that pooled range, and the abstract does not say the range spans decoders and windows (the temperature-0.7 arm, 0.650 and 0.694, is excluded without saying so).
- **Fix:** either use the main-arm range in the abstract ("0.55–0.61") or add "across decoders and window lengths" and put the pooled range once in §4.3 (window paragraph) so the abstract traces to the body. The in-window range 0.91–0.98 happens to be the same under both readings (0.912–0.981), so it needs no change.

### F4 (rank 2, check 2 / check 5) — Table 2, Exp 2 post-LN row: "the band was missed by its own width" is not true of the numbers in the same row

- **Location:** Table 2 line 174: "not met by 0.0005 (0.9895) | … | no monotone trend; the band was missed by its own width".
- **Evidence:** the band is [0.99, 1.01], width 0.02; the miss is 0.0005, a fortieth of the width. §4.3 line 188 says correctly "missing the pre-registered band [0.99, 1.01] by 0.0005".
- **Fix:** "the band was missed by a fortieth of its width" / "by 0.0005", or whatever was meant (if "width" referred to the fit's uncertainty, say that and give it).

### F5 (rank 2, check 6) — "n = 1–16" for the on-topic-and-not-restated cells cannot be reproduced from the conditional file

- **Location:** §4.3 line 198: "the cells that would separate them, on topic and not restated, hold n = 1–16 beyond the first hop".
- **Evidence (`exp1c_conditional.json`, `on_topic_not_restated.n` at k = 2/5/10):** W = 64 nucleus (the Fig. 5c data): gpt2 8/1/3, pythia-160m 10/7/1, pythia-410m 14/3/1 → 1–14. W = 64 temperature 0.7: 23/10/7, 18/9/5 → up to 23. W = 256 pure: 21/11/10, 16/16/8, 10/13/8; W = 256 nucleus: 14/13/15, 24/15/10, 20/11/1 → up to 24. The value 16 occurs only for pythia-160m pure at W = 256. `results.md`'s conditional table (line 439–496) reports "on topic" without the restatement split, where the W = 64 cells are 1–22. No subset gives exactly 1–16.
- **Fix:** state which runs the range covers and recompute: "n = 1–14 in the nucleus runs at W = 64" (or "1–24 over all arms").

### F6 (rank 2, check 5) — §2.2: "at δ = 1 … the error is O(1) when the kernel forgets" contradicts its own premise on a first read

- **Location:** line 68: "δ < 1 puts the model in the contracting class; at δ = 1 the class depends on whether the error is confined to a conserved sector (§2.3): the bound Tε is approached by a kernel that never forgets (Fig. 1a), and the error is O(1) when the kernel forgets."
- **What is wrong:** the sentence is scoped to δ = 1 (the chain never forgets), then ends "when the kernel forgets". Proposition 3 means "forgets within each sector". As written the two halves contradict each other.
- **Fix:** "…and O(1) when it forgets everything but the sector label (Proposition 3)".

### F7 (rank 3, check 5) — §4.3 depth paragraph says the same thing twice within three sentences

- **Location:** line 188: "Under a normalized read the write cannot see the state's norm, so a pre-LN block is in class (C) by construction, with a layer-dependent gain, …" and two sentences later "The write cannot read the norm — a pre-LN block is additive by construction — so what training has arranged is a write that grows with depth in step with a stream it cannot see."
- **Fix:** keep one; the second sentence's new content is only "what training has arranged is a write that grows with depth in step with a stream it cannot see", which can be appended to the first.

### F8 (rank 3, check 5) — The "counted in window lengths so that the mechanism is stated without reference to W" sentence appears twice, near-verbatim

- **Location:** §4.3 line 196: "The horizon is counted in window lengths so that the mechanism is stated without reference to W; whether the per-hop leak itself depends on W was then measured at W = 256 …" and §5.3 line 220: "The horizon of §4.3 is counted in window lengths so that the mechanism — copy, slide, rarely re-encode — is stated without reference to W, and at W = 256 the per-hop curve is the one measured at 64: a longer window moves the hop at which the label is lost and changes nothing else." The closing clause also repeats line 196's last sentence ("A longer window moves the hop at which the label is lost; it does not change the leak").
- **Fix:** in §5.3 reduce to a back-reference: "At W = 256 the per-hop curve is the one measured at 64 (§4.3), so a longer window moves the hop at which the label is lost and changes nothing else."

### F9 (rank 3, check 5) — §2.2 makes the average-vs-supremum point twice in one paragraph (and a third time in §2.4)

- **Location:** line 68: "…so lowering perplexity lowers the per-step error — on average over training contexts, whereas the bound needs the supremum, and the contexts a model generates for itself need not be training contexts [12] — …" and, two sentences later, "The objective reaches δ only through ε — by the triangle inequality … for the supremum ε — and what it controls is the average, so δ(Q) on the contexts the model generates for itself is where the class lives." §2.4 line 96 repeats it a third time ("…while what the objective lowers is the average; the wall at this level is that gap — the contexts a model generates for itself").
- **Fix:** state it once in §2.2 (the triangle-inequality sentence is the one that needs it) and let §2.4 refer back.

### F10 (rank 3, check 3) — Fig. 2 is cited before Fig. 1

- **Location:** §2.1 line 56: "The measured growth in §4 (Fig. 2a) realizes these three classes"; Fig. 1 is first cited at line 68 (§2.2).
- **Fix:** "The measured growth in §4.2 realizes these three classes (Fig. 2a)" is the same problem; either drop the figure reference here ("in §4.2") or accept the forward reference. All other first citations are in order: Fig. 1a (68), 1b (80), 2b (134), 2c (136), 3a (144), 3b (146), 4 (188), 5a (192), 5c (194), 5b (194); appendix figures C1 (190), C2 (194), C3 (196); Table 1 (146), Table 2 (165). Fig. 4 = depth and Fig. 5 = hypothesis test at every reference, including Appendix C (lines 350, 397). The Fig. 5 caption's "(b) … GPT-2 and Pythia-160m" matches `code/fig4_trained_models.py` (panel b plots two models; panel c three).

### F11 (rank 3, check 6) — Topic persistence "43 %" in §4.3 is 0.42 in Appendix C and `results.md` (same number, 0.425)

- **Location:** §4.3 line 194: "a prefix content word is still in the window in 36–43 % of trajectories at k = 1 against 25–34 %"; line 198: "topic persistence falls from 0.25–0.43 at k = 1". App C line 367 and `results.md` line 241 print pythia-160m nucleus topic at k = 1 as 0.42.
- **Evidence:** `exp1c_pythia-160m_nucleus.json` `/classes/commitment/topic_persistence[1]` = 0.425. The paper rounds half up (43), the tables round to even (0.42).
- **Fix:** use one rounding; "36–42 %" and "0.25–0.42" match the tables. Also note: the k = 10 range "0.01–0.05" is the W = 64 runs only (W = 256 gives 0.03–0.13, App C line 382–387); since the sentence sits after the window paragraph, say "at W = 64".

### F12 (rank 3, check 6) — "relative to the stream the increments … rise from 0.08 to 1.1 in GPT-2 small": 0.08 is not the block-2 value

- **Location:** §4.3 line 188, immediately after "from 5.6 at block 2 to 70 at block 11 and 256 at the last".
- **Evidence (`depth_carrier.json`, gpt2 `increment_by_block` / `norm_by_layer` before the block):** block 2 = 5.58/51.75 = 0.108; blocks 3–5 = 0.077, 0.081, 0.076; block 12 = 256.0/224.28 = 1.141. So the series goes 0.11 → 0.08 (min) → 1.14. "From 0.08" names the minimum, not the start, and the normalisation (increment over the norm entering the block) is not stated; no result file holds the relative increments.
- **Fix:** "rise from 0.08 at blocks 3–5 to 1.1 at the last, as a fraction of the norm entering the block", and add the relative series to `depth_carrier.json` so the number traces.

### F13 (rank 3, check 6) — ‖x₀‖ for GPT-2 XL: "1.5" should be 1.4

- **Location:** App C line 397: "$\|x_0\| = 4.7, 0.70, 0.72, 1.5, 2.3$".
- **Evidence:** `exp2_gpt2-xl.json` `norm_by_layer[0]` = 1.4462 (→ 1.4); `depth_carrier.json` carries it pre-rounded as 1.45, which was then rounded again to 1.5. The other four and all five ‖x₁‖ values agree.

### F14 (rank 3, check 2) — Table 2, Exp 1 row: "slopes −0.54 to −0.58" are not the commitment slopes the rule is on

- **Location:** Table 2 line 171 (rule: "commitment slope > −0.2"; outcome: "slopes −0.54 to −0.58"); same phrase at §4.3 line 190.
- **Evidence:** `results.md` line 11–13: commitment slopes −0.541, −0.574, −0.557 (→ −0.54 to −0.57); −0.58 is a surface slope (pythia-410m, −0.582). Appendix C line 324 correctly says "−0.54 to −0.58 for both classes".
- **Fix:** "commitment slopes −0.54 to −0.57" in Table 2 and line 190, or keep "both classes".

### F15 (rank 3, check 5) — Three sentences that read as patched (chains of dash-clauses)

- **(a)** Remark, line 88: "…so what it conserves it conserves on a horizon — a sector that leaks on a scale longer than the horizon, which is metastability, computed in §4.2; §4.3 looks for it on trained models and finds none for the value." The appositive after the second dash hangs; suggest a full stop after "horizon" and "Such a sector leaks on a scale longer than the horizon; that is metastability, computed in §4.2, and §4.3 looks for it on trained models and finds none for the value."
- **(b)** §5.3, line 220: "a key–value cache — the stored keys and values of every earlier token, which attention reads — stores the commitment, append-only, for as long as it lasts — the in-window recovery of §4.3 is that storage read back by copying — but Proposition 3 asks for more, …" Four dash-clauses in one sentence; move the "in-window recovery" clause into parentheses or its own sentence.
- **(c)** §4.3 end, line 198: "And the toy's depth-level split holds in direction on real networks — the registered angular rule itself failed — while two of its quantitative details, the factor-3 spread and the source of non-normality, do not." The parenthetical reads as evidence against the claim it interrupts (the failed rule is the reading that supports "holds in direction", but only after the explanation at line 188). Suggest "(the registered angular rule failed, which under the reading given above is the toy's own prediction)" or drop it.

### F16 (rank 3, check 5) — Subject persistence is asserted at three strengths in one paragraph

- **Location:** §4.3 line 198: "The dynamics do have slower modes — … the subject persists for a hop or two — but on the clocks measured here the subject and the value leave together …", then "whether one on the subject does [outlast the window] is not resolved by this design."
- **What is wrong:** "persists for a hop or two" (a slower mode), "leave together" (same clock as the value, ~one window), "not resolved" (open). These are reconcilable but the reader has to do it; the middle clause reads strongest and the last weakest.
- **Fix:** collapse to one statement, e.g. "the subject persists a little longer than the value (topic persistence …), but the cells that would separate the two clocks hold n = … and the design does not resolve it."

### F17 (rank 3, check 4) — Symbols/abbreviations used in Table 2 before they are defined; eq. (4) referenced before it is stated

- $a_N$ (Table 2 line 176) is defined at line 188; "OV" (line 175) is expanded only in Appendix C line 342 ("full OV (value and output maps included)"); R1′/R2′ (line 178) are spelled out at line 192. Eq. (4) is referenced in §2.1 line 52 ("(C) is the pre-norm arrangement of eq. (4)") and stated at line 110 (§3).
- **Fix:** in Table 2 write "every pre-LN $a_N$ (deviation norm at the last block) …", "P3: value/output (OV) maps raise"; in §2.1 "the pre-norm arrangement of §3, eq. (4)". No leftover old symbol was found: every δ in the paper is the Dobrushin coefficient, the perturbation is η throughout (lines 188, 291, 397), the angular amplification is γ_l/γ_N throughout (lines 184, 188, 397), the binary entropy is h₂ (line 393), and there is no g_l or g_N. (The result files still use the old names — `results.md` Exp 4 "g_N", "g_l", "δ added once to x_0"; `exp4_*.json` key "g"; `fano_bound.json` note "h" and "Fig. 4a" — which a reader following "every number traces to a result file" will meet. Not a paper defect, but worth a one-line note in Appendix C.)

### F18 (rank 3, check 3) — Appendix B tables are not first cited in numerical order

- First citations: Table B2 (line 130, Fig. 2 caption; line 134 in text), B1a (132), B4 (140), B1b (146), B3 (159). Order of appearance in Appendix B is B1a, B1b, B2, B3, B4. Harmless for appendix tables; noted for completeness.

---

## Per-check summary

- **Check 1 (abstract / §1 / §4.3 / §6 agreement):** 1 finding (F3). Everything else agrees exactly: "5.6–27", "four of five" (shrinks from block 1 in four models, grows 1.4× in Pythia 410m), "0.91–0.98", "at chance by ten hops", "one or two hops" (abstract and §6; §4.3 says "about one window"), "15–75-fold / 2.8-fold", "74–566-fold / 8-fold", "0.08–0.8", "1.06–1.15" (§3 and §4.3), "the readout direction contracts" (γ_N < 1 in every model), "pure and nucleus alike", "W = 64 and 256 within the registered band", "three decoders" (§5.3), the models list, the five-experiments/two-controls/two-arms census, and the storage-only slow-clock statement (§1, §4.3, §5.1, §6).
- **Check 2 (Table 2 vs Appendix C vs result files):** 4 findings (F1, F2, F4, F14). All other outcomes and numbers in Table 2 match Appendix C and `results.md`: Exp 1 ratios 0.40–0.82 (0.815, 0.402, 0.687), label recovery 0.96 (0.956–0.961); Exp 2 1.057–1.149 and 0.9895; Exp 3 P1 no/no/no, P2 yes/no, yes/yes, no/yes, P3 yes/no, no/no, yes/yes (re-derived from the index table); Exp 4 5.6–27× (5.58, 27.07, 21.16; gpt2-xl 15.6), spread 5.1 (0.732/0.144 = 5.08) and 11.4 (0.732/0.0642); Exp 1′ not met 5/5; Exp 1″ max 0.10; Exp 1‴ max 0.08.
- **Check 3 (figure and table numbering):** 2 findings (F10, F18). Fig. 4 = depth and Fig. 5 = hypothesis test at every reference; Figs 1–3, C1–C3 and Tables 1, 2, B1–B4 all point at the right object.
- **Check 4 (symbols):** 1 finding (F17, used-before-definition only). No leftover g_l, g_N, δ-as-perturbation or h-as-binary-entropy in the paper.
- **Check 5 (patched sentences):** 6 findings (F6, F7, F8, F9, F15, F16). No doubled words, no dangling dashes, no sentence-level contradictions beyond F6.
- **Check 6 (numbers in the named passages):** 5 findings (F5, F11, F12, F13; F14 is counted under check 2). Everything else in the named passages agrees with the files: §2.2/§2.4 inequality |δ(Q^W) − δ(P^W)| ≤ 2Wε_sup follows from Prop. 2 and the triangle inequality, and 2·64·ε > 1 ⇔ ε > 1/128 = 0.0078 → "0.008" is right (note the threshold sentence is in §2.4, line 96, not §2.2); §4.2 robustness: (U) 2.0×10⁵ / 6.6×10⁶, (C) 8.0 / 17.5, (I) 0.79 / 8.0, e¹² = 1.63×10⁵, final norm 3.8×10⁴ → "about 5" (5.3), β = 5: 6.6×10⁶ / 5.5×10⁴ = 121 → "1.2×10²", angular within a factor of three at β = 1 (2.37/0.89 = 2.7), (I) max 46.6 = 17.9× (C) 2.61 and 1.30× below (U) 60.8; §4.3 depth: ΔAIC 9.7, 4.1, 15.6, 128 (66.68−57.00, 2.66+1.43, 83.97−68.38, 413.02−285.45), GPT-1 0.006 (12.440−12.434), GPT-2 XL raw ratios over layers 7–44 min 1.0394 max 1.0868 → "1.04–1.09", increments 5.6 / 70 / 256 at blocks 2 / 11 / 12, γ₁₁ = 1.037 for Pythia 160m and γ_l < 1 elsewhere, identity fraction < 0.05 by l/N = 0.08, 0.25, 0.33, 0.08 (pre-LN) and 0.83 (post-LN); §4.3 hypothesis: per-model z 0.9/1.6/2.0/1.8/2.0, pooled 0.5925 (n = 400) z = 3.7, template-clustered z = 3.06 with 6/8 above chance (p ≈ 0.018 on 7 d.f.), Fano 0.57–0.83 / 0.025 / 0.008 / 0.000 / 0.000, own/other mention 11–17 % / 3–6 %, ambiguity 65–87 % / 24–55 %, 1.0-by-median-but-one-cell (0.75), referential 0.19–0.69; topic persistence pure 0.25–0.34 at k = 1 and 0.04–0.05 at k = 10; §5.3: restated 9–17 % (0.09, 0.09, 0.12, 0.17, 0.10), 16–18 % (29, 26, 29 of 160), 24–39 % (38, 63 of 160), z = 2.9 for 0.613 at n = 160; App C Exp 2 Pythia 1.057 and 1.111; App C Exp 3 prediction checks per layer identical to `results.md`; App C conditional pools 0.88 ± 0.04 (n = 84), 0.556 (n = 396, z = 2.2), 0.81 ± 0.04 (n = 79), 0.56 ± 0.03 (n = 401), and the W = 256 restatement splits; Fig. 1 / App B Markov numbers; Tables 1, B1a, B1b, B2, B3, B4 cell by cell; merge times 22/126/855 vs 19/128/931 and 6.9×10³; clock ratios 4, 2×10², 8×10⁴, 3×10⁷.
- **Check 7 (references):** clean. Entries 1–38 are numbered continuously; every [n] cited in the text (1–38) exists; every entry is cited at least once (the "[8, 256]" and "[0.99, 1.01]" brackets are intervals, not citations); no entry reads as an internal note. Entry 8 bundles two Seneta works in one number, which is a style choice, not a slip.

Asides (not findings): the build file is named `draft6` while the title block says Draft 8; `fano_bound.json`'s note still says "Fig. 4a" for the hypothesis-test figure; `results.md` and `exp4_*.json` use g_l/g_N and δ for the perturbation (see F17).
