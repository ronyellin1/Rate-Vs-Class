# Cold referee report — "Rate, class, and the missing conserved quantity in language models" (Draft 8, build/rate-vs-class-draft6_pdf.md)

Read: the manuscript in full (main text, Appendices A–C, references); `outputs/trained-models/*.json` and `results.md`; `outputs/*.json` (toy); `code/check_math.py` (read, not run); `review/citation-justification.md`; the figure PNGs for Figs 2, 4, 5. Nothing in HANDOFF/START-HERE/working notes was read. Items in each section are ranked by severity (most serious first).

---

## 1. Summary verdict

**Major revision.** The mathematics is correct (Props 1–3, the Corollary, the Remark, the two-cluster reduction and eq. (6) all check, with only cosmetic gaps), and the numbers are overwhelmingly faithful to the result files — I verified ~120 distinct numbers and found one wrong table cell, two wrong sentences, and a handful of ranges that do not match their files. What decides the verdict is not arithmetic but three things. (i) The headline empirical result — "a commitment does not survive the model's own dynamics", "the dynamics supply no slow clock for the value" — is to a large extent built into the design: with a hard 64-token sliding window and no state outside it, the only carrier across hops *is* the generated text, so the experiment measures how often models re-encode a commitment in what they write (11–17% pure, 16–18% nucleus, 24–39% at T = 0.7), and should be framed as that; the "slow clock in the dynamics" language promises a test the design cannot run. (ii) The thesis "improving the rate never changes the class" is proved over depth (Prop. 1) and in the exact-conservation limit (Prop. 3), but at the position level — "the one that matters for a language model" — the class is a property of the learned kernel (δ_W), which training does change, and the paper itself dissolves the dichotomy into a scale separation on a finite window; the abstract and conclusion keep the stark slogan. (iii) The depth-level claim on trained networks, "relative to the stream the perturbation shrinks ... in every model" (abstract), depends on referencing the carrier to the raw embedding x₀, whose norm is 11–17× smaller than the stream after block 0 in Pythia; measured from block 1, Pythia-410m's deviation outgrows its stream, and the result file's own from-block-1 quantity exceeds 1 in all five models. Add the mismatched Table 1 cell, the untraceable Fig. 2 numbers, the two wrong depth sentences, and the absence of citations for the transformer, LayerNorm placement and nucleus sampling, and this is not publishable as is; with the framing honestly scoped and the errors fixed it would be a sound, modest JSTAT paper.

---

## 2. Errors (things that are wrong, with evidence)

**E1. Table 1, row "plateau, β = 0.5", column "V = I, no mask": paper 0.0004 ± 0.0004; file 0.0079 ± 0.0033.**
`outputs/toy_v2_runs_output.json` → `A_nonnormality_N12.plateau_beta0.5["V=I,nomask"]` = {mean 0.0079, std 0.0033, min 0.0012, max 0.0125}. The other 23 cells of Table 1 match the file to the printed digits. Consequently the §4.2 sentence "At plateau states the idealised flow and the masked flow do not overlap over samples (idealised maximum 0.008, mask minimum 0.042)" quotes the wrong maximum: the idealised maximum over plateau samples is 0.0125 (β = 0.5), 0.008 is the β = 2 maximum. The non-overlap claim survives (0.0125 < 0.0417) but the numbers must be corrected.

**E2. §4.3 Depth: "it spans a factor 5.1 across the four models, and the post-LN model is not the most robust (GPT-2 small is)" is false against the paper's own Appendix C.**
Appendix C lists five g_N: gpt2 0.144, pythia-160m 0.324, pythia-410m 0.732, gpt2-xl 0.064, openai-gpt 0.292 (`exp4_*.json` → `g.median[-1]`, all confirmed). Over these five the spread is 0.732/0.064 = 11.4 and the most angularly robust model is GPT-2 XL, not GPT-2 small. The 5.1 and "GPT-2 small" hold only for the four models of the pre-registered R2 — gpt2, pythia-160m, pythia-410m, openai-gpt (`results.md`, Exp 4 "Decision rules": "max/min = 5.09; most angularly robust: gpt2") — which the paper never names; "the four rule models" in Appendix C is undefined, and a reader who takes "the four models" to be the four pre-LN models gets 11.4 and GPT-2 XL. Fig. 5b shows GPT-2 XL as the lowest curve throughout.

**E3. §4.3: "In every model the angle *contracts* through depth (g_l < 1)" is false at one layer.**
`exp4_pythia-160m.json` → `g.median[11]` = 1.037 (> 1); the curve is visible rising above 1 in Fig. 5b at l/N ≈ 0.9 before dropping to 0.324 at l = 12. True at l = N for every model; not true "through depth".

**E4. §4.3 Window length: "the largest difference is 0.08 under pure sampling (0.02–0.08, all three models, all k)" — the range "0.02–0.08" matches nothing in the file.**
`exp1d_comparison.json` → `models.*.pure.reading_inputs.diff_commitment_pairs_0_4_rounded`: gpt2 {0.02, 0.05, 0.08, −0.06}, pythia-160m {0.00, −0.05, 0.05, 0.04}, pythia-410m {0.06, 0.00, −0.05, −0.05}. Absolute differences run 0.00–0.08; per-model maxima are 0.08, 0.05, 0.06. (Appendix C prints the twelve values correctly; the main-text parenthesis is wrong.)

**E5. Eq. (4) is not the GPT-2 block.** Eq. (4) has both sublayers reading the same LN(x_l) and adding in parallel. GPT-2 small/XL (and GPT-1) apply attention, then a second LayerNorm, then the MLP, sequentially; the parallel form is Pythia's (GPT-NeoX `use_parallel_residual`). Presented as "the pre-norm update", eq. (4) describes one of the two pre-norm arrangements and not the one in three of the five measured models. The argument of §4.3 ("a pre-LN block reads a normalized copy and writes into a stream that is never rescaled") survives either form, but the equation should be right or labelled.

**E6. Abstract and §2.2: "bounded by Tε, attained when nothing is forgotten" / "the bound Tε is attained by a kernel that never forgets".** For the cycle kernel with a wrong successor at rate ε, e(T) = 1 − (1−ε)^T < Tε for all T ≥ 2; the paper's own Fig. 1 data show e(50) = 0.39 against 0.50. The bound is *approached* for Tε ≪ 1, not attained. (Prop. 1's "attained" is correct; Prop. 2's is not.)

**E7. §2.2, "Proposition 2 applied to Q^W gives e(T) ≤ Wε/(1 − δ_W)".** As stated this holds for T a multiple of W (and needs sup_h TV(P^W(h,·), Q^W(h,·)) ≤ Wε, which follows from the Tε bound but is not said). For general T a remainder of at most (T mod W)ε must be added, or the statement restricted to T = mW.

**E8. Proposition 3 needs at least two non-empty sectors** for the conclusion δ(Q) = 1; with one label value, δ(Q) = δ_1 < 1. Trivial, but the statement as printed is false in the degenerate case.

**E9. Traceability: the §4.2 numbers from the seed-0 run have no result file.** "fitted rate 0.998 ≈ g", "consensus at t ≈ 6 and 24", "eigenvalue −1.000 with two zero modes ... non-normality 0.000, propagator norm 1.000", "‖F‖ ∼ 10⁻¹⁶", "measured merge times 22, 126 and 855", "no merge seen at β = 4" all come from `code/toy_v2.py`, which `print(json.dumps(report))`s to stdout and saves only `toy_v2_state.npz` (x0 and c; no results). Nothing in `outputs/` holds these numbers. The dimension sweep (seed 11) gives consistent values (U rate 0.9983, consensus t = 5 and 8 at d = 3), which is reassuring but is a different run. Either save the report or re-source the numbers.

**E10. Appendix C, Exp 1‴: "one difference of 0.12, 1.5 standard errors".** `exp1d_comparison.json` → pythia-160m nucleus pairs_0_4 k = 2: diff −0.125, se 0.0784 → 1.59 SE (1.53 using the rounded 0.12). Say 1.6, or state that the rounded difference is used.

**E11. Appendix B: "asymmetry ≤ 5 × 10⁻⁸".** `toy_v2_dsweep_output.json` → `B_saddle.n32_d3_beta0.5["asymmetry_|J-JT|/|J|"]` = 5.36 × 10⁻⁸ and `n128_d8_beta1.0` = 5.20 × 10⁻⁸. Write ≲ 5 × 10⁻⁸ or ≤ 6 × 10⁻⁸.

**E12. §4.2: "The computed eigenvalue matches (6) to all reported digits at every β ..., every d ... and every n".** `B_saddle.n128_d8_beta2.0`: numeric 0.035973 vs eq. (6) 0.035972. One cell differs in the sixth digit. The ratio range "1.0000–1.0003" is right; "all reported digits" is not.

---

## 3. Overstatements

**O1. "relative to the stream the perturbation shrinks, and the readout direction contracts, in every model" (abstract; §4.3; Appendix C r_N = 0.08–0.80).** r_N = a_N‖x₀‖/‖x_N‖ references the carrier to the raw token + position embedding, whose norm is 0.70 for Pythia-160m/410m against 9–12 after block 0 (`exp2_*.json` → `norm_by_layer[0:2]`); the first block alone multiplies the stream by 11–17× while amplifying the perturbation 9–10× (`exp4_*.json` → `a.median[1]`). Referenced to block 1, the deviation-to-carrier ratio is (a_N/a_1)/(‖x_N‖/‖x_1‖) = 0.30 (gpt2), 0.59 (pythia-160m), **1.38 (pythia-410m)**, 0.16 (gpt2-xl), 0.43 (openai-gpt): Pythia-410m's deviation *outgrows* its stream after block 1. `depth_carrier.json` itself stores `relative_amplification_from_block1` = 1.67, 5.48, 13.82, 1.17, 1.47 (a_N‖x₁‖/‖x_N‖), all > 1, and the paper does not report it. The "every model" claim is reference-point dependent and should be stated with the reference point and the block-1 alternative. (The paper's "indicative" caveat covers the context mismatch, not this.)

**O2. "The trace is the model's own restatement read back by copying" (§4.3, twice; abstract).** The not-restated trajectories remain above chance: pooled 0.556 (n = 396, z = 2.2) at W = 64 nucleus and 0.556 (n = 401, z = 2.2) at W = 256 pure (`exp1c_conditional.json` → `pooled_nucleus_k1.not_restated`, `W256_pooled_pure_k1.not_restated`). A residual ~0.05 trace without an exact restatement is present in both pools; and `own_mention` is presumably an exact-string test, so paraphrased or partial restatements are counted as "not restated". "Mostly" or "largely" is what the data support.

**O3. Ranges quoted for one decoder/window presented as general.** (a) §4.3 Window: "the restatement split is the same — restated by k = 1, 0.76–0.85; not restated, 0.53–0.59" — these are the three *pure* runs; the nucleus runs at W = 256 give 0.80, 0.69, 0.73 and 0.57, 0.50, 0.56 (`exp1c_conditional.json` → `W256_by_run`). (b) The abstract's "0.83–0.92 when it has restated it, 0.54–0.58 when it has not" is the W = 64 nucleus arm only; at W = 256 it is 0.69–0.85. (c) The main-text Window paragraph says the curve is unchanged "pure and nucleus sampling" and quotes only the pure maximum (0.08); the one nucleus difference of 0.12 outside the ±0.10 band appears only in Appendix C ("no band pre-registered"). State scope each time, and put the 0.12 in the main text.

**O4. "at chance within five hops" (abstract) / "at every size, under pure and nucleus sampling alike".** gpt2 nucleus W = 256, k = 5: 0.575 (n = 160, 95% CI [0.498, 0.649], 1.9 SE above chance; `exp1d_gpt2_W256_nucleus.json`); pythia-160m temperature 0.7, k = 5: 0.613 [0.535, 0.685], 2.9 SE. True at k = 10 everywhere; "within five hops" is not true in every run.

**O5. Scaling and "the wall".** §2.4 "that is what scaling under a fixed objective does, and why it meets a wall"; Conclusion "Scaling improves the rate; the wall is the class". The scaling evidence is four Pythia sizes, 160m–1.4b, on a probe that sits at chance for all of them with ±0.06 resolution; the paper concedes this "constrains the class and not the rate". Nothing about a wall is measured, and a wall is not a theorem of the paper either (Props 1–3 are about rates and classes, not about where present models sit). The conclusion's slogan should be labelled the hypothesis it is.

**O6. Exp 4 R2 "not met, while the data are consistent with the claim it was meant to test".** A pre-registered rule designed as the operationalisation of "angular robustness is not set by the bound" (spread < 3) fails at 5.1 (11.4 over five models), and the paper reads the failure as support. The honest statement is: the rule was a poor operationalisation; what the data show is that angular robustness varies by an order of magnitude among pre-LN models themselves, with the largest pre-LN model (GPT-2 XL) the most robust — which does say the norm bound is not what sets it, but by a different reading than the one registered.

**O7. Conclusion: "for a finite system the converse holds — exactly for what is never forgotten, as a separation of scales for what is forgotten slowly".** The second half is not a result of the paper. The Remark covers δ(Q^k) = 1 for every k; no proposition connects a slow leak to an approximately conserved quantity (that would need a quasi-stationarity/metastability statement, e.g. a second eigenvalue near 1 ⇒ almost-invariant sets). §5.1's "it already has one on the horizon of its memory ... in the sense of §2.2–2.3" is likewise asserted.

**O8. "In tokens, the longer window delays the loss by exactly its length" (§4.3; §5.3 "changes nothing else").** "Exactly" is a tautology (one hop = W tokens by construction); the per-hop curves actually differ by up to 0.08 (pure) and 0.12 (nucleus). Rhetoric, not measurement.

**O9. §4.3 Depth: "flat in post-LN GPT-1".** Raw per-layer ratios 0.84–1.60, exponential-fit R² 0.12 (`results.md`, Exp 2; `exp2_openai-gpt.json`). "No monotone trend" is what the data say; "flat" with a fitted 0.9895 that misses the band is a soft reading.

**O10. §3: "at roughly 1.045 per layer in GPT-2-class models by one technical note [14]".** The citation record says 1.045 is GPT2-XL over layers 5–41 and that some Pythia models *decrease*. "GPT-2-class models" generalises beyond the source; and the Pythia remark is relevant context the paper omits when reporting Pythia growth of 1.06–1.11.

**O11. Ambiguity arm: "lexical readings, when any sense word is produced, have commitment index 1.0".** `results.md` ambiguity table: gpt2, lexical, X_B, c_k median at k = 10 is 0.75. One exception; "1.0 in all but one cell".

---

## 4. Judgment items (defensible either way; where I lean and why)

**J1. The hypothesis test's null is largely a property of the apparatus.** Each hop re-feeds only the last W generated tokens; the transformer has no state outside the window. So "the dynamics carry no slow clock for the value" can only mean "the generated text rarely re-encodes the value", and the paper's own chain (copy, slide, rarely re-encode) says exactly that. A positive result (R2′: 0.65 at k = 10) would require the model to keep restating the value across ten windows — a bar about writing style as much as about "dynamics". *Lean:* keep the experiment, re-frame it as a measurement of re-encoding frequency and its consequence for a window-truncated chain, drop "dynamics have no slow clock on the value" or define "dynamics" as "the window chain", and say what a positive would have looked like. As framed, the first half of the abstract's last sentence ("present models carry none of it readably past the window") is close to a restatement of the sliding-window design.

**J2. The depth-level class on real networks is a mechanism claim, not a growth measurement.** The paper classifies a pre-LN block as "(C) with a layer-dependent gain". With g_l free, class (C) reproduces any growth profile (Σ g_l), so the observed exponential-by-AIC growth in all four pre-LN models cannot discriminate (U) from (C); the only discriminating evidence is the relative shrink (O1), which is reference-point sensitive. *Lean:* say explicitly that the growth curve does not test the class and that the test is whether the write scales with the stream (it does not, by construction of LN) — then the measurement is confirmatory of something known from the architecture, and the section should say so.

**J3. Position-level "class" is a learned-kernel property.** δ_W is a property of the trained Q; the objective "says nothing about" it, but training changes it. On a finite window every model is contracting; the paper's own reformulation (mixing time vs horizon) is continuous. *Lean:* the first sentence of the abstract and the conclusion should say "at the depth level and in the exact-conservation limit" or replace "never" with "does not by itself"; the position-level claim is a hypothesis about what training does to δ_W, and the paper has no evidence on it (Exp 1 measures influence on fixed text, not δ_W).

**J4. Nucleus and temperature decoding void the §2.2 "single closed class, δ_W < 1" argument** (truncated support can create multiple closed classes). Not a defect of the measurement, but the controls run on chains the theory section's asymptotic statement does not cover. *Lean:* one sentence.

**J5. Pooled z = 3.7 at k = 1** is computed over 400 trajectories that share 8 templates × 5 pairs; the paper notes "the effective n is smaller" and still quotes 3.7 in the main text and abstract-adjacent prose. *Lean:* give a cluster-robust SE (by template or by pair) or the count of templates above chance, and demote 3.7.

**J6. Table 1 "plateau" rows at β = 0.5 and 2.** `code/toy_v2_runs.py` line 58: plateau states are obtained by integrating at β = 9 to T = 60, then the Jacobian is evaluated at β ∈ {0.5, 2, 5} at that configuration — which is not a fixed point of the β = 0.5 flow (the β = 0.5 flow reaches consensus by t ≈ 5). The paper does not say so. *Lean:* state the procedure in Appendix B or drop the β = 0.5 and 2 plateau rows.

**J7. The toy's two clocks are never connected to the trained models.** No β, no lifetime, no cluster count is measured on GPT-2/Pythia; the abstract juxtaposes "lifetime ∝ e^{2β}" with trained-model numbers that measure something else. *Lean:* acceptable as "mechanism in the toy, baseline in the trained models", but the Introduction's "the computed model has both clocks in closed form; the trained models have the slow one only as storage" invites the reader to think the same clock was measured in both.

**J8. Fano bound.** With accuracies estimated from 80 samples the "lower bound" is a point estimate; below-chance accuracies give positive bits (symmetric h). The paper says "within the sampling noise". *Lean:* fine, but report it as a point estimate of a bound, and note that Fano through a binary probe can only ever certify ≤ 1 bit of what may be many bits of commitment.

**J9. The Remark's cyclic case** ("a cyclic index advances deterministically") is a conserved quantity of Q^p, not of Q. The text says so, obliquely. *Lean:* fine.

**J10. "A language model with a finite window and vocabulary has a single closed class (§2.2), so what it conserves it conserves on a horizon ... which is metastability, computed in §4.2 and measured in §4.3."** §4.3 measures the *absence* of metastability for the value (leak within ~1 hop, well inside the 10-hop horizon). *Lean:* reword to "and §4.3 finds none for the value".

---

## 5. Citation findings (from `review/citation-justification.md` and the reference list)

**C1. [28] Kunin et al. is not recorded as read.** The entry says "ICLR page; abstract not yet recorded" and "Read: Training, not inference" — contradicting the file's preamble that every reference was read at the level its claim requires. The paper's characterisation ("a Noether treatment of training dynamics in the continuous-time limit") is plausible from the title but unsupported by a recorded reading. Close it before submission.

**C2. [19] PICARD.** Paper: "rejects inadmissible tokens at each step to keep the output inside a target formal language", then "the label is a parser state, conserved exactly". Record: PICARD's abstract "claims improved validity, not a formal guarantee". The exactness should rest on [20] (whose abstract does claim a guarantee), or the PICARD clause should say "to improve validity".

**C3. [23] Arjovsky et al.** Paper: "make the recurrent map norm-preserving by construction — an invariant". Record: the modReLU can rescale, so the full update is not norm-preserving. Say "recurrent matrix".

**C4. [6] Li 2026.** Paper (§3): "eigenvalue-based predictions of perturbation survival *across depth* are wrong by six to eleven orders of magnitude [6]". Record: pseudospectral radius and Kreiss constant of the deflated *causal attention propagator*, heuristic off by 2.9 × 10⁷, 7.4 × 10⁶, 1.3 × 10¹¹ — an operator over positions within a layer, as recorded; nothing in the record says "across depth". The paper may be attributing a depth-wise measurement that [6] does not make. Verify; also 7.4 × 10⁶ is "seven orders", so "six to eleven" is loose.

**C5. [14] Heimersheim & Turner.** "GPT-2-class models" vs the source's GPT2-XL (O10); "technical note" in the text, "AI Alignment Forum" in the list — call it a forum post.

**C6. [9] Mitrophanov.** Two different DOIs: the paper gives 10.1017/S0021900200001066, the justification file 10.1239/jap/1134587812. Pick the one that resolves. The record also says the explicit inequalities were not seen; the paper's claim ("bounds of this form are standard") is safe at that level.

**C7. [7] Dobrushin.** Part II pages (329–383) and DOI are in the reference list but "Part II pages not seen" per the record. Verify.

**C8. [1] Coveney & Succi.** The record notes [1] calls scaling "wall-free, for now" by its own definition and argues the exponents are "too small to be sustainable". The paper cites [1, 2] for "why it meets a wall" and says [1] "argues intractability". "Unsustainability" is what [1] argues; "intractability" is not in the record.

**C9. Abstract-level readings.** [11], [13], [19]–[22], [27], [30]–[32] were read at abstract/landing-page level. The claims drawn are at that level and acceptable; [21] "linearly readable representations of entity states" and [22] "only those pretrained on large amounts of code" are supported by the recorded abstracts.

**C10. Decorative.** [10]/[11] frame §2.4 and carry no content used; [13] for "residual block = Euler step" is textbook and [5] already covers it; [7] is attribution only. None is harmful.

**C11. Missing citations a referee will demand.**
- The transformer itself (Vaswani et al. 2017): attention, softmax attention and eq. (4) are described with no citation anywhere in the paper.
- Layer normalization (Ba et al. 2016) and the pre-LN/post-LN distinction (Xiong et al. 2020, "On layer normalization in the transformer architecture"): the depth experiment's entire contrast rests on placement; no citation.
- Nucleus sampling (Holtzman et al. 2020): used as a control with no citation.
- Scaling laws (Kaplan et al. 2020; Hoffmann et al. 2022): "scaling" is the subject of the paper and is cited only through [1].
- Optional but expected in a physics venue: Pinsker and Fano (Cover & Thomas), the data-processing inequality, "residual stream" (Elhage et al. 2021), and the Wilson interval used in Appendix C.

---

## 6. Exposition

**X1. R1′ and R2′ are used in §4.3 ("R1′ and R2′ fail in all five runs", "in all six runs") before they are defined; the definitions are in Appendix C only.** The main text's hypothesis paragraph describes the rules without naming them.

**X2. "The four models" (E2) — name them**, and say in the main text that GPT-2 XL was outside R2 and is the most angularly robust of the five.

**X3. Symbol clashes.** δ is the Dobrushin coefficient from §2.2 onward and the perturbation vector in §4.3, Fig. 5 and Appendix C. N is 12 samples (Table 1), 6 initial conditions (Table B2), 8 at d = 128 (Table B1b), and the number of blocks (§4.3). T is the horizon (§2.2), the filler position (Exp 1) and the toy run length (400). g is the gain and g_l the angular amplification. n is the token count and the sample size.

**X4. "1/2σ(−2β)"** (§4.2) reads as (1/2)σ(−2β); write 1/[2σ(−2β)] or (2σ(−2β))⁻¹.

**X5. Fig. 4(b) shows GPT-2 and Pythia-160m (caption and figure agree), but the text discusses three models for both controls;** say "two of the three" in the text or add 410m.

**X6. §4.3 Decoding: the sentence structure implies temperature 0.7 ran on three models; it ran on two** (gpt2, pythia-160m — Appendix C).

**X7. Abstract.** ~330 words in one paragraph, with "(Prop. 1)"–"(Prop. 3)" cross-references and a 60-word sentence ("the error after T generated tokens is bounded by ... (Prop. 2)"). JSTAT abstracts are shorter and self-contained; the proposition tags should go.

**X8. §4.1: "repeat ... for d ∈ {3, 8, 32, 128} and n ∈ {32, 64, 128}"** is not the full product; n = 64, 128 were run only at d = 3, 8 (Table B1a).

**X9. Map the experiments.** "Five experiments and two controls ... grouped as depth, position and the hypothesis test" is consistent with Appendix C (Exp 1, 1′, 2, 3, 4; controls 1″, 1‴), but the reader must infer that "the hypothesis test" is Exp 1′ and "position" is Exp 1; a one-line map in §4.3 would help.

**X10. Eq. (4)** — see E5.

**X11. §4.3 and Appendix C "binomial confidence interval"; `results.md` "Wilson interval".** Say Wilson.

**X12. The same quantity is quoted with different ranges by scope** — one-hop recovery 0.54–0.64 (abstract), 0.55–0.61 (§4.3), 0.60–0.64 (nucleus); restated 0.83–0.92 vs 0.76–0.85 vs 0.69–0.80. Each is correct for its arm; none says which arm.

**X13. Two different "in-window" recoveries.** Appendix C Exp 1 "In-window label recovery 0.956–0.961" (fixed-text R3) and Exp 1′ k = 0 (0.91–0.98) will be confused.

**X14. §5.3 "9–13%, 16–18%, 24–39%"** — the pure range is over the three decoding-control models; over five it is 9–18% (`exp1b_pythia-1b.json`: 0.175 at k = 1).

**X15. Appendix C Exp 1: "unrelated prefixes decay on the same slope to TV ≈ 0.02".** No slope is in `results.md`; from `exp1_*.json` → `reference.unrelated.median` over [8, 256] the slopes are −0.62, −0.58, −0.63 against −0.54 to −0.58 for the classes, and TV₂₅₆ is 0.020, 0.027, 0.027. "A similar slope, to 0.02–0.03."

**X16. §2.1 "toward the attention-weighted average of the others"** — D_i includes the token itself (A_ii > 0); §4.2 relies on A_ii = 0.995.

**X17. Date field "Draft 8 — 7 November 2026"** and the file name "draft6" will print; code file names in captions ("From `toy_v2.py`") are fine for arXiv, unusual for JSTAT.

**X18. §4.3 "(Fig. 5)" paragraph is a single 400-word paragraph** carrying R1, R2, the carrier growth, the exponential-fit argument, Exp 3 and two limits; split it.

**X19. Table 1 "plateau" rows** — see J6.

**X20. The Remark paragraph's "measured in §4.3"** — see J10.

**X21. Abstract vs body counts are consistent** (five models; 160m–1.4b; 5.6–27; 0.91–0.98; 64 and 256; "five experiments and two controls" appears only in §4.3). No count mismatch found.

---

## 7. Numbers checked

Match: **yes** = file value rounds to the text value at the printed precision; **approx** = consistent but not as stated; **no** = mismatch.

### 7a. §4.3 and Appendix C (trained models)

| # | Text value (location) | File | Key | File value | Match |
|---|---|---|---|---|---|
| 1 | a_N gpt2 15.5 (App C, §4.3 "15–75-fold") | exp4_gpt2.json | a.median[-1] | 15.457 | yes |
| 2 | a_N pythia-160m 74.9 | exp4_pythia-160m.json | a.median[-1] | 74.94 | yes |
| 3 | a_N pythia-410m 58.6 | exp4_pythia-410m.json | a.median[-1] | 58.573 | yes |
| 4 | a_N gpt2-xl 43.2 | exp4_gpt2-xl.json | a.median[-1] | 43.166 | yes |
| 5 | a_N openai-gpt 2.77 ("2.8-fold") | exp4_openai-gpt.json | a.median[-1] | 2.768 | yes |
| 6 | R1 "5.6–27×" (abstract, §4.3, App C) | exp4_*.json | a_N ratios | 5.58, 27.07, 21.16, 15.6 | yes |
| 7 | g_N 0.144, 0.324, 0.732, 0.064, 0.292 | exp4_*.json | g.median[-1] | 0.144, 0.324, 0.732, 0.064, 0.292 | yes |
| 8 | R2 spread 5.1 "across the four models"; "GPT-2 small is" most robust | exp4_*.json; results.md Exp 4 R2 | g.median[-1] | 0.732/0.144 = 5.08 over {gpt2, 160m, 410m, openai-gpt}; 11.4 and gpt2-xl over five | no as written (E2) |
| 9 | "g_l < 1" in every model through depth | exp4_pythia-160m.json | g.median[11] | 1.037 | no (E3) |
| 10 | carrier growth 101.6, 178.7, 73.7, 565.8, 8.3; "74–566-fold", "8-fold" | depth_carrier.json; exp2_*.json | carrier_growth_xN_over_x0; norm_by_layer | 101.6, 178.7, 73.7, 565.8, 8.3 | yes |
| 11 | r_N 0.15, 0.42, 0.80, 0.08, 0.34; "0.08–0.8" | depth_carrier.json | relative_amplification_r_N | 0.152, 0.419, 0.795, 0.076, 0.335 | yes (but see O1: from_block1 = 1.67, 5.48, 13.82, 1.17, 1.47, unreported) |
| 12 | gpt2 increments blocks 2–12: 5.6, 4.4, 5.0, 5.1, 6.9, 9.0, 13.9, 20.4, 32.7, 69.5, 256; "5.6 at block 2 ... 70 at block 11 and 256" | depth_carrier.json / exp2_gpt2.json | increment_by_block[1:] / norm_by_layer | 5.6, 4.4, 5.0, 5.1, 6.9, 9.0, 13.9, 20.4, 32.7, 69.5, 256.0 | yes |
| 13 | per-layer ratio gpt2 1.149; "1.06–1.15" | exp2_gpt2.json | fits.exponential.per_layer_ratio | 1.1487 | yes |
| 14 | pythia-160m 1.111 | exp2_pythia-160m.json | same | 1.1113 | yes |
| 15 | pythia-410m 1.057 | exp2_pythia-410m.json | same | 1.0572 | yes |
| 16 | gpt2-xl 1.059 | exp2_gpt2-xl.json | same | 1.0591 | yes |
| 17 | openai-gpt 0.9895; band [0.99, 1.01] not met; "by 0.0005"; median raw 1.007 | exp2_openai-gpt.json | per_layer_ratio; decision; middle_layer_raw_ratio.median | 0.9895; met False; 1.0070 | yes |
| 18 | "Exponential fits beat linear by AIC in every model" | exp2_*.json | fits.better_by_aic | exponential ×5 | yes |
| 19 | Exp 3 table (12 values: 0.099 0.112 0.104 0.087 / 0.389 0.423 0.122 0.129 / 0.407 0.306 0.533 0.669); "0.10–0.41"; "never the lowest" | exp3_gpt2.json | table.{1,6,11}.*.index; prediction_checks.P1 | 0.0985 0.1121 0.1039 0.0868 / 0.3887 0.4225 0.1222 0.1287 / 0.4069 0.3063 0.5333 0.6691; P1 False ×3 | yes |
| 20 | Exp 1 table (gpt2 commit 0.135/0.019/0.011/0.006/−0.54; surface 0.154/0.038/0.019/0.008/−0.57; unrelated 0.600/0.106/0.046/0.020; pythia-160m 0.141/0.034/0.013/0.006/−0.57, 0.174/0.077/0.035/0.015/−0.54; pythia-410m 0.170/0.044/0.018/0.008/−0.56, 0.169/0.083/0.025/0.012/−0.58) | exp1_{gpt2,pythia-160m,pythia-410m}.json | {commitment,surface}.tv.median[0,7,63], tv_at_L.median, tv_slope_loglog; reference.unrelated.median | all as printed | yes (21 values) |
| 21 | "T^{−0.55 ± 0.03}"; "slopes −0.54 to −0.58" | exp1_*.json | tv_slope_loglog | −0.541, −0.567, −0.574, −0.538, −0.557, −0.582 | yes |
| 22 | Exp 1 rules R1, R2 not met in three models; R3 met | exp1_*.json | decision | R1 False, R2 False, R3 True ×3 | yes |
| 23 | In-window label recovery 0.956–0.961 | exp1_*.json | commitment.label.binary_argmax_accuracy | 0.96125, 0.95875, 0.95625 | yes |
| 24 | "unrelated prefixes decay on the same slope to TV ≈ 0.02" | exp1_*.json | reference.unrelated.median | slopes −0.62, −0.58, −0.63; TV₂₅₆ 0.020, 0.027, 0.027 | approx (X15) |
| 25 | Exp 1′ table, 25 commitment accuracies (gpt2 0.912/0.550/0.512/0.475/0.512; 160m 0.975/0.588/0.613/0.475/0.525; 410m 0.950/0.613/0.537/0.537/0.525; 1b 0.963/0.600/0.500/0.500/0.475; 1.4b 0.950/0.613/0.600/0.487/0.500) | exp1b_*.json | classes.commitment.accuracy | 0.9125/0.55/0.5125/0.475/0.5125; 0.975/0.5875/0.6125/0.475/0.525; 0.95/0.6125/0.5375/0.5375/0.525; 0.9625/0.6/0.5/0.5/0.475; 0.95/0.6125/0.6/0.4875/0.5 | yes |
| 26 | Exp 1′ surface k=0/1/10 (0.720/0.500/0.520; 0.700/0.580/0.460; 0.760/0.580/0.400; 0.780/0.560/0.500; 0.720/0.520/0.480); "surface at 0.70–0.78" | exp1b_*.json | classes.surface.accuracy[0,1,4] | as printed | yes |
| 27 | §4.3 ranges "0.91–0.98", "0.55–0.61", "0.50–0.61 at k=2", "0.48–0.54 at k=5", "0.48–0.53 at k=10" | exp1b_*.json | classes.commitment.accuracy | 0.9125–0.975; 0.55–0.6125; 0.5–0.6125; 0.475–0.5375; 0.475–0.525 | yes |
| 28 | own/other mention k=10: 0.16/0.06, 0.11/0.05, 0.17/0.06, 0.17/0.03, 0.14/0.05; "11–17%", "3–6%" | exp1b_*.json | trajectories[*].per_k["10"].own_mention / other_mention (commitment, n=80) | 0.1625/0.0625, 0.1125/0.05, 0.175/0.0625, 0.175/0.025, 0.1375/0.05 | yes |
| 29 | R1′ no, R2′ no, R3′ yes ×5; R2′ values | exp1b_*.json | decision.R1/R2/R3 | all False/False/True; R2 0.5125, 0.525, 0.525, 0.475, 0.5 | yes |
| 30 | n = 80 and 50; SE 0.056, 0.071; "±0.06" | exp1b_*.json | classes.*.n | 80, 50 → 0.0559, 0.0707 | yes |
| 31 | z at k=1: 0.9, 1.6, 2.0, 1.8, 2.0; pooled 3.7 (0.593, n=400); 2.1 at k=2; −0.2, 0.3 at k=5, 10 | fano_bound.json | pooled_over_models.{1,2,5,10}.z_vs_chance, accuracy; per-model (acc−0.5)/0.0559 | 0.89, 1.57, 2.01, 1.79, 2.01; 3.7, 0.5925; 2.1; −0.2, 0.3 | yes |
| 32 | "from k=5 every cell within one SE of chance" | exp1b_*.json | accuracy[3], [4] | max |acc−0.5| = 0.0375 < 0.056 | yes |
| 33 | Scale arm A₁ 0.088, 0.113, 0.100, 0.113; "within 0.04 of chance by k=5" | exp1b_scale.json | sizes.*.A_k | 0.0875, 0.1125, 0.1000, 0.1125; k=5: −0.025, 0.0375, 0.0, −0.0125 | yes |
| 34 | Fano per model 0.57–0.83 (k=0), 0.007–0.037 (k=1); pooled 0.71, 0.025, 0.008, 0.000, 0.000 | fano_bound.json | range_over_models; pooled_over_models.fano_bits_lower_bound | 0.5719–0.8313; 0.0072–0.0368; 0.7136, 0.0248, 0.008, 0.0001, 0.0002 | yes |
| 35 | Ambiguity "65–87%", "24–55%" | results.md (ambiguity arm, own frac X_A / X_B) | — | 0.65–0.87; 0.24–0.55 | yes |
| 36 | Ambiguity "lexical ... index 1.0", "referential 0.2–0.5" | results.md | c_k median | lexical 1.00 except gpt2 X_B k=10 0.75; referential k=10 0.22–0.49 | approx (O11) |
| 37 | Exp 1″ table (gpt2 nucleus 0.912/0.637/0.537/0.512/0.494 [0.42, 0.57]; 160m 0.981/0.600/0.531/0.512/0.506 [0.43, 0.58]; 410m 0.963/0.600/0.556/0.512/0.537 [0.46, 0.61]; gpt2 T0.7 0.912/0.650/0.569/0.550/0.531 [0.45, 0.61]; 160m T0.7 0.981/0.694/0.644/0.613/0.537 [0.46, 0.61]) | exp1c_*_{nucleus,lowtemp}.json; results.md | classes.commitment.accuracy; Wilson CI | as printed (CI lower 0.417 → 0.42) | yes |
| 38 | Exp 1″ surface k=10: 0.48, 0.53, 0.49, 0.51, 0.50 | exp1c_*.json | decision.R3.values["10"] | 0.48, 0.53, 0.49, 0.51, 0.50 | yes |
| 39 | Exp 1″ own/other restated by k=10: 0.23/0.03, 0.17/0.04, 0.22/0.05, 0.27/0.03, 0.41/0.02 | exp1c_*.json | trajectories per_k["10"] own/other_mention | 0.225/0.031, 0.175/0.044, 0.219/0.050, 0.269/0.025, 0.406/0.019 | yes |
| 40 | Exp 1″ topic k=1/10: 0.36/0.03, 0.43/0.01, 0.36/0.03, 0.54/0.10, 0.68/0.12; "36–43%", "54–68%" | exp1c_*.json | per_k["1"/"10"].topic | 0.3625/0.031, 0.425/0.0125, 0.3625/0.031, 0.5375/0.100, 0.675/0.125 | yes (0.425 printed 0.43 here, 0.42 in results.md) |
| 41 | loops 2, 7, 5, 47, 93 of 160; "29–58%" | exp1c_*.json | trajectories[*].degenerate (commitment) | 2, 7, 5, 47, 93 | yes |
| 42 | pure topic k=1 "25–34%", k=10 0.04–0.05 | results.md (pure arm recomputed) | — | 0.33, 0.25, 0.34; 0.04, 0.04, 0.05 | yes |
| 43 | nucleus−pure largest 0.10 (gpt2 k=5), 0.05, 0.05; "within 1.3 SE" | exp1c_comparison.json | models.*.reading_inputs.max_abs_diff_commitment_k_ge_1_pairs_0_4; differences | 0.1, 0.05, 0.05; 0.1/0.0786 = 1.27 | yes |
| 44 | T0.7 − pure at most +0.11 (gpt2 k=1), +0.10 (160m) | exp1c_comparison.json | differences.lowtemp-pure.commitment | 0.1125; 0.100 (k=1 and k=5) | yes |
| 45 | "R1′ and R2′ fail in all five runs"; k=10 "0.49–0.54" | exp1c_*.json | decision.R1.met, R2.met, R2.value | all False; 0.494–0.537 | yes |
| 46 | Conditional: 29, 26, 29 of 160; 0.90, 0.92, 0.83; 0.58, 0.54, 0.55; "16–18%", "0.83–0.92", "0.54–0.58" | exp1c_conditional.json | by_run.*_nucleus["1"].restated/not_restated | n 29, 26, 29; 0.897, 0.923, 0.828; 0.58, 0.537, 0.55 | yes |
| 47 | Pooled restated 0.88 ± 0.04 (n=84); on-subject 0.56 ± 0.05 (n=100); off 0.55 ± 0.03 (n=296) | exp1c_conditional.json | pooled_nucleus_k1 | 0.881 ± 0.035 (84); 0.56 ± 0.05 (100); 0.554 ± 0.029 (296); not_restated 0.556 z=2.2 | yes (z unreported, O2) |
| 48 | not-restated at k=10 "0.47–0.54 in every run" | exp1c_conditional.json / results.md | by_run.*["10"].not_restated | 0.52, 0.49, 0.49, 0.47, 0.54 | yes |
| 49 | T0.7 restated "24–39%" at k=1; recovery "0.89–1.00" | exp1c_conditional.json | by_run.*_lowtemp["1"].restated | 38/160 = 0.24, 63/160 = 0.39; 1.0, 0.889 | yes |
| 50 | Exp 1‴ table, 6 runs × 5 accuracies (gpt2 pure 0.912/0.581/0.550/0.544/0.469; 160m pure 0.981/0.581/0.544/0.494/0.537; 410m pure 0.963/0.631/0.519/0.494/0.481; gpt2 nuc 0.912/0.613/0.581/0.575/0.487; 160m nuc 0.981/0.544/0.463/0.519/0.512; 410m nuc 0.963/0.594/0.494/0.525/0.475) | exp1d_*_W256_*.json | classes.commitment.accuracy | as printed | yes |
| 51 | Exp 1‴ surface k=10 0.50, 0.48, 0.49, 0.49, 0.47, 0.43; own/other 0.23/0.15, 0.24/0.11, 0.23/0.12, 0.23/0.10, 0.31/0.11, 0.24/0.07; topic 0.43/0.11, 0.38/0.09, 0.39/0.07, 0.46/0.13, 0.54/0.10, 0.57/0.03; loops 0, 3, 25, 8, 40, 50 | exp1d_*.json | classes.surface.accuracy[-1]; trajectories per_k; degenerate | as printed | yes |
| 52 | "R1′ and R2′ fail in all six runs"; k=10 "0.47–0.54" | exp1d_*.json | decision | all False; 0.469–0.537 | yes |
| 53 | W256−W64 pure: +0.02/+0.05/+0.08/−0.06; 0.00/−0.05/+0.05/+0.04; +0.06/0.00/−0.05/−0.05; nucleus: −0.05/+0.01/−0.01/0.00; −0.06/−0.12/−0.02/+0.01; +0.02/−0.04/+0.06/−0.02 | exp1d_comparison.json | models.*.{pure,nucleus}.reading_inputs.diff_commitment_pairs_0_4_rounded | as printed | yes |
| 54 | "(0.02–0.08, all three models, all k)" | exp1d_comparison.json | same | 0.00 occurs twice; maxima 0.08, 0.05, 0.06 | no (E4) |
| 55 | "one difference of 0.12, 1.5 standard errors" | exp1d_comparison.json | pythia-160m.nucleus.pairs_0_4.difference_W256_minus_W64.commitment[1] | −0.125, se 0.0784 → 1.59 | approx (E10) |
| 56 | R3′ pythia-410m nucleus pairs 0–4 not met, surface 0.38 at k=10 | exp1d_pythia-410m_W256_nucleus.json | decision_pairs_0_4.R3 | met False; values["10"] 0.38 | yes |
| 57 | W256 restated pure 0.76, 0.82, 0.85; nucleus 0.80, 0.69, 0.73; not 0.55, 0.53, 0.59; 0.57, 0.50, 0.56; pooled pure 0.81 ± 0.04 (79), 0.56 ± 0.03 (401); 0.54 ± 0.05, 0.56 ± 0.03 | exp1c_conditional.json | W256_by_run; W256_pooled_pure_k1 | 0.76, 0.821, 0.846; 0.8, 0.692, 0.733; 0.548, 0.53, 0.59; 0.569, 0.496, 0.562; 0.81 ± 0.044 (79); 0.556 ± 0.025 (401); 0.538 ± 0.046; 0.563 ± 0.029 | yes |
| 58 | §4.3 "restated 0.76–0.85; not restated 0.53–0.59" (window paragraph) | exp1c_conditional.json | W256_by_run | pure only; with nucleus 0.69–0.85 / 0.50–0.59 | approx (O3) |
| 59 | other restated W256 "0.07–0.15" vs W64 "0.03–0.06" | exp1d_*.json; exp1b/exp1c | per_k["10"].other_mention | 0.07–0.15; 0.025–0.0625 | yes |
| 60 | §5.3 "9–13%, 16–18%, 24–39%" | exp1b (3 models), exp1c | per_k["1"].own_mention | 0.0875, 0.0875, 0.125; 0.18, 0.16, 0.18; 0.24, 0.39 | yes (three-model scope; five-model pure range is 9–18%) |
| 61 | Token identity "< 0.05 by l/N ≈ 0.25–0.5 (pre-LN), ≈ 0.9 (post-LN)" | exp4_*.json | token_identity | first < 0.05 at l/N = 0.08 (gpt2), 0.25 (160m), 0.33 (410m), 0.08 (xl); 0.83 (openai-gpt) | approx (true as an upper bound) |
| 62 | 130 trajectories/model; 8 + 5 templates; 1,000 draws; 12288 × 12288; 16-token context; 100 passages × 128 tokens | exp1b, exp4, exp3, exp2 JSONs | n; n_contexts × draws; jacobian_shape; context_tokens; n_passages, n_tokens | 130; 50 × 20; [12288, 12288]; 16; 100, 128 | yes |

### 7b. §4.1–4.2, Tables 1, B1–B4, Fig. 1 (toy)

| # | Text value (location) | File | Key | File value | Match |
|---|---|---|---|---|---|
| T1 | Table 1, plateau β=0.5, V=I no mask: 0.0004 ± 0.0004 | toy_v2_runs_output.json | A_nonnormality_N12.plateau_beta0.5["V=I,nomask"] | 0.0079 ± 0.0033 | **no** (E1) |
| T2 | Table 1, other 23 cells | toy_v2_runs_output.json | A_nonnormality_N12.* | all match to printed digits | yes |
| T3 | "idealised maximum 0.008, mask minimum 0.042" | toy_v2_runs_output.json | plateau_*["V=I,nomask"].max; ["V=I,mask"].min | 0.0125 (β=0.5), 0.008 (β=2), 0.0035 (β=5); 0.0417 | no on the maximum (E1) |
| T4 | Table B3 (12 values: 2.0e5/3.7e5, 2.37/4.86; 8.0/15.7, 1.23/3.15; 0.79/1.97, 0.89/2.23; 6.6e6/3.3e7, 13.6/60.8; 17.5/26.5, 1.53/2.61; 8.0/67.0, 5.88/46.6) | toy_v2_runs_output.json | B_robustness_Nr10_eps0.001.* | 199731/372187, 2.368/4.862; 8.026/15.708, 1.233/3.153; 0.793/1.965, 0.890/2.228; 6.65e6/3.33e7, 13.63/60.80; 17.50/26.48, 1.531/2.608; 8.048/67.02, 5.879/46.60 | yes |
| T5 | "2×10⁵–7×10⁶ under (U), 8–18 under (C), 0.8–8 under (I)"; "(47) eighteen times (C), within 1.3 of (U) (61)"; "within a factor of three at β=1" | toy_v2_runs_output.json | same | 46.6/2.61 = 17.9; 60.8/46.6 = 1.30; 2.37/0.89 = 2.66 | yes |
| T6 | Fig. 1 / §2.2: e(10)=0.096, e(50)=0.39, e(100)=0.62, e(400)=0.76 at ε=0.01; 0.049, 0.22, 0.39, 0.77 at ε=0.005 | toy_markov_output.json | a_nonmixing_eps0.01/0.005 | 0.0956, 0.3935, 0.619, 0.7556; 0.0489, 0.2216, 0.3927, 0.7743 | yes |
| T7 | mixing δ ≈ 0.63 (0.636, 0.625); e(400)=0.0047 (0.0020) vs bound 0.027 (0.013) | toy_markov_output.json | b_mixing_eps0.01/0.005 | 0.6356, 0.6246; 0.00474, 0.00195; 0.0274, 0.0133 | yes |
| T8 | conserved sector: within-δ 0.69, whole 1; e(400)=0.0040; peak 0.0055; mass 0.362544 ×3 | toy_markov_output.json | c_conserved_sector_mixing_within | 0.6916, 1.0; 0.00404; 0.00546; 0.362544 | yes |
| T9 | leak: e(50)=0.087, e(400)=0.137; mass 0.363 → 0.500; "thirty-four times" | toy_markov_output.json | c_prime_model_breaks_conservation | 0.0874, 0.1374; 0.499957; 0.1374/0.00404 = 34.0 | yes |
| T10 | Table B1a (U) rates (0.998/0.998, 0.999/0.998, 0.999/0.998, 0.999/0.998, 0.998/0.998, 0.998/0.998, 1.000/0.998, 1.000/0.998); "0.998–1.000" | toy_v2_dsweep_output.json | A_growth.*.U.log_slope_2nd_half | 0.9983/0.9975, 0.9994/0.9975, 0.9993/0.9975, 0.9989/0.9975, 0.9984/0.9975, 0.998/0.9976, 0.9998/0.9975, 0.9997/0.9975 | yes |
| T11 | Table B1a (C) slopes (0.76/0.92, 0.95/0.85, 0.98/0.75, 0.98/0.78, 0.83/0.91, 0.52/0.87, 0.94/0.81, 0.95/0.75); "0.52 to 0.98" | toy_v2_dsweep_output.json | A_growth.*.C.lin_slope_2nd_half | 0.7602/0.9231, 0.9532/0.8531, 0.9751/0.7472, 0.975/0.7842, 0.8284/0.9062, 0.5239/0.8724, 0.9349/0.8064, 0.9544/0.7496 | yes |
| T12 | Table B1a (I) norm 1.000 ×8 | toy_v2_dsweep_output.json | A_growth.*.I.final_mean_norm | 1.0 ×8 | yes |
| T13 | Table B1a saddle ratio 1.0000, 1.0000, 1.0001, 1.0001, 1.0000, 1.0000, 1.0001, 1.0003; "1.0000–1.0003" | toy_v2_dsweep_output.json | B_saddle.*.ratio (worst over β) | 1.0, 1.0, 1.0001, 1.0001, 1.0, 1.0, 1.0001, 1.0003 | yes |
| T14 | unstable dirs 2, 7, 31, 127, 2, 2, 7, 7; "dimension d − 1" | toy_v2_dsweep_output.json | B_saddle.*["n_unstable(>1e-6)"] | 2, 7, 31, 127, 2, 2, 7, 7 | yes |
| T15 | eq. (6) values implied: λ_u(0.5…4) = 0.5379, 0.2384, 0.03597, 0.004945, 0.000671 | toy_v2_dsweep_output.json; 2σ(−2β) | B_saddle.*.lambda_u_eq13 / numeric | 0.537883, 0.238406, 0.035972, 0.004945, 0.000671; numeric equal except n128_d8_β2 0.035973 | yes (E12 on "all digits") |
| T16 | "‖F‖ ∼ 10⁻¹⁶" at the antipode | toy_v2_dsweep_output.json | B_saddle.*["residual_\|F\|"] | 1e-16 – 3e-14 | approx (10⁻¹⁶–10⁻¹⁴) |
| T17 | "asymmetry ≤ 5 × 10⁻⁸", "non-normality 0 throughout" | toy_v2_dsweep_output.json | B_saddle.*.asymmetry, nonnormality | max 5.36e-8; 0.0 ×40 | approx (E11) |
| T18 | Table B1b mean \|cos\| 0.51, 0.30, 0.14, 0.07; §4.2 "0.07 against 0.51" | toy_v2_dsweep_output.json | D_clustering_I.*.mean_\|cos\|_t0 | 0.5062, 0.2949, 0.1438, 0.0701 | yes |
| T19 | Table B1b no-mask 0.021–0.040, 0.015–0.022, 0.005–0.012, 0.0013–0.0041; "0.02–0.04 at d=3 to 0.001–0.004 at d=128" | toy_v2_dsweep_output.json | C_nonnormality_random_configs.*["V=I,nomask"].mean | 0.0209–0.0402; 0.0153–0.022; 0.005–0.0123; 0.0013–0.0041 | yes |
| T20 | Table B1b mask 0.18–0.27, 0.11–0.17, 0.076–0.094, 0.048–0.052; ratio 4–13, 6–11, 7–19, 13–37 | toy_v2_dsweep_output.json | C_nonnormality_random_configs.*["V=I,mask"].mean | 0.1763–0.273; 0.1147–0.1674; 0.0763–0.0937; 0.0476–0.0524; ratios 4.4–13.1, 5.6–10.9, 7.2–18.7, 12.8–36.6 | yes |
| T21 | N = 12; N = 8 at d = 128 | toy_v2_dsweep_output.json | C_nonnormality_random_configs.*.N | 12; 8 | yes |
| T22 | Table B2, all 10 rows (medians, [min,max], consensus counts, t_cons medians and ranges, A_ii) | toy_v2_cluster_N_output.json | d*_beta*.clusters_t{10,50,100,200,400}, n_runs_reaching_consensus, t_consensus_median/range, mean_self_attention_A_ii_t0 | all as printed (70.5 → 71, 20.5 → 21) | yes (≈60 values) |
| T23 | "A_ii = 0.995 at β = 9 [d=128]"; "31–32 clusters to t ≈ 50, consensus at t = 140–226" | toy_v2_cluster_N_output.json | d128_beta9.0 | 0.9948; t50 [31, 32]; range [140, 226] | yes |
| T24 | "every β = 6 run sits at exactly two clusters at t = 400" (d = 3) | toy_v2_cluster_N_output.json | d3_beta6.0.clusters_t400 | median 2, [2, 2] | yes |
| T25 | Table B2 note "all 6/6, t_cons = 6–14" for d = 8, 32, 128 at β ≤ 3; "except d=3, β=3 (9–111)" | toy_v2_cluster_N_output.json | d{8,32,128}_beta{1,3}; d3_beta3 | ranges 6–7, 7–14, 6–6, 6–7, 6–6, 6–6; 9–111 | yes |
| T26 | Table B4, all 7 rows (counts, ended/censored, λ ranges, λτ ranges, λ(T−t₀) bounds) | toy_v2_plateau_eig_output.json | plateaus[*] grouped by (beta, k_clusters) | 6 (0/6) 1.70e-5–3.55e-4 ≤0.14; 5 (5/0) 1.41e-2–8.88e-2 0.11–2.67; 3 (3/0) 4.17e-2–5.16e-1 3.29–4.13; 5 (0/5) 1.50e-4–3.36e-3 ≤0.85; 5 (4/1) 1.73e-3–8.49e-2 2.37–2.75 ≤0.60; 5 (5/0) 2.47e-2–4.57e-1 2.57–5.02; 1 (1/0) 5.81e-1 4.07 | yes |
| T27 | "all 30 plateaus λ_max > 0"; "17 ended > 5 units: 2.3–5.0"; "12 censored ≤ 0.85"; "one 5-unit plateau, λτ = 0.11, excluded" | toy_v2_plateau_eig_output.json | plateaus | 30, all > 0; 17 with duration > 5: 2.29–5.02; 12 censored, max 0.846; one duration-5 plateau at 0.114 | yes |
| T28 | two-cluster plateaus "139°–178°", "7/25 to 15/17", "1.4–29× faster than eq. (6)" | toy_v2_plateau_eig_output.json | plateaus[k_clusters==2].centroid_angle_deg, cluster_sizes, lambda_max/eq6_two_cluster | 138.7°–178.3°; [7,25]…[15,17]; 1.38–28.9 | yes |
| T29 | "growth of the escape mode by 10–150" | — | e^{2.3}, e^{5.0} | 10.0, 148 | yes |
| T30 | two-clock ratios 4, 2×10², 8×10⁴, 3×10⁷ at β = 1, 3, 6, 9 | — | 1/[2σ(−2β)] | 4.19, 202, 8.1×10⁴, 3.3×10⁷ | yes |
| T31 | predicted merge times 19, 128, 931, 6.9×10³ from λ_u⁻¹ ln(100) | — | ln(100)/λ_u | 19.3, 128.0, 931, 6863 | yes |
| T32 | measured merge times 22, 126, 855; "no merge at β=4"; consensus t ≈ 6, 24; (U) rate 0.998; eigenvalue −1.000, two zero modes, non-normality 0.000, propagator 1.000 | **none** (toy_v2.py prints to stdout; npz holds only x0, c) | — | not in any result file; tmax = 5000 in code is consistent with "no merge" at 6863 | **untraceable** (E9) |
| T33 | Table 1 caption: N = 12, n = 32, d = 3 | toy_v2_runs_output.json | A_nonnormality_N12 | N12 | yes |
| T34 | Table B3: N = 10 initial conditions, ‖δ‖ = 10⁻³, t = 12 | toy_v2_runs_output.json | B_robustness_Nr10_eps0.001 (…_T12) | Nr10, eps0.001, T12 | yes |
| T35 | Appendix B: seeds 5 (Fig. 1), 11 (B1), 23 (B2), 31 (B4) | toy_*.json | seed | toy_markov: not stored; dsweep 11; cluster_N 23; plateau_eig 31 | yes (Fig. 1 seed not in file) |

Totals: §4.3/App C — 62 entries covering ~115 distinct numbers, 3 **no** (E2, E3, E4), 6 approx; toy — 35 entries covering ~150 distinct numbers, 1 **no** cell plus 1 wrong maximum (E1), 1 untraceable block (E9), 3 approx.

---

## Mathematics check (Section A, for the record)

- **Prop. 1:** correct. Convexity bound, Dini derivative for the max, (C) unit summands, (I) ⟨x, P_x v⟩ = 0 with the normalised projector; the note that I − xxᵀ conserves only on the unit sphere is right (d/dt ½‖x‖² = g⟨x,D⟩(1 − ‖x‖²)). Equality cases correct (all tokens equal / all unit copies equal); `check_math.py` confirms parallel-but-unequal does not attain. Hypotheses in statement and appendix agree.
- **Prop. 2:** correct. Telescoping identity verified; each μP^k(P − Q) is zero-mass with TV ≤ ε by convexity; contraction and submultiplicativity are the standard Dobrushin properties cited to [8]. Statement and proof agree (δ of the model kernel Q). "Attained" should be "approached" (E6).
- **Prop. 3:** correct given ≥ 2 sectors (E8). The sum over blocks uses the sector masses m_ℓ implicitly (Σ m_ℓ ε/(1 − δ_ℓ) ≤ ε/(1 − max δ_ℓ)); say so.
- **Corollary:** correct; the restricted kernel is stochastic because sectors are closed.
- **Remark:** correct and complete (⇐: disjoint supports for two closed classes or cyclic classes; ⇒ via the contrapositive: one aperiodic closed class ⇒ rows of Q^k converge to a common π ⇒ no disjoint supports for large k; [8, Thm 4.7] is the right citation per the record).
- **Two-cluster reduction and eq. (6):** verified by hand: s = σ(−β(1 − cos θ)), θ̇ = −2gs sin θ, φ̇ ≃ 2gσ(−2β)φ; λ_u(β) values match the file to 6 digits; the "ratio free of g" is 1/[2σ(−2β)]; the β → ∞ form 2ge^{−2β} is right.
- **Consensus linearisation:** correct (A = 1/n + O(h²) because tangent perturbations leave scores unchanged at first order; eigenvalue −g with multiplicity (n − 1)(d − 1), 0 with multiplicity d − 1).
- **§2.2 window argument:** correct except the remainder term (E7); nucleus/temperature decoding is outside its hypotheses (J4).
- **§2.3 information identities and the Fano bound in Appendix C:** correct; Fano values recomputed for three cells (0.572, 0.831, 0.025) and match `fano_bound.json`.
- **Eqs. (1)–(3), (5):** correct. **Eq. (4):** parallel-residual form, not GPT-2's (E5).
- **Symbols used before definition:** R1′/R2′ (X1); σ, φ₀, λ_max are defined at first use; "Lyapunov exponent" (§2.4) is used without definition but is standard.
- `check_math.py` tests exactly the statements above (Prop 1 bounds and equality cases incl. the projector caveat; Prop 2 bound, contraction, submultiplicativity; Prop 3; the four Remark cases; the reduction; λ_u by finite difference; the consensus linearisation). It was read, not run.
