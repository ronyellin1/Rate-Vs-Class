# Cold referee report — "Rate, class, and the missing conserved quantity in language models" (Draft 8, 7 Nov 2026)

Read: `build/rate-vs-class-draft6_pdf.md` in full (abstract to reference list); `outputs/trained-models/*.json`, `results.md` (deviations section only); `outputs/*.json`; `code/check_math.py`, `code/cluster_se.py`, `code/depth_carrier.py` (read, not run); `review/citation-justification.md`. No earlier draft, report or handoff was opened. Numbers were checked by loading the JSON files with a throwaway script; nothing in the pack was modified.

---

## 1. Summary verdict

**Minor revision.** The mathematics is correct (Propositions 1–3, the Corollary, the Remark, the two-cluster reduction and eq. (6) all check, with one phrase in the Prop. 3 proof to tighten). Of roughly 170 numbers traced, all but a handful match the result files, and the mismatches are confined to Appendix C ranges and one traceability gap. The experimental design, pre-registration and reporting of failed rules are unusually honest. What keeps it from "as is" are three things, all fixable by wording and a regenerated result file, none requiring new runs:

1. **"None" versus the data.** The abstract ("present models carry none of it readably past the window"), §4.3 ("the dynamics supply none of their own for the value"), §5.3 ("restatement is the only route by which a value survives") and §6 ("none in their dynamics") are contradicted by the paper's own numbers: a pooled one-hop recovery of 0.59 (3.7 s.e. i.i.d., 3.1 with templates as units), a not-restated pool at 0.556 (n = 396, 2.2 s.e.) under nucleus sampling and again 0.556 (n = 401, 2.2 s.e.) at W = 256, and §4.3's own sentence that the value "survives about one window after its text is gone". The correct statement is "nothing resolvable beyond one hop at ±0.06 per cell; the one-hop residual not explained by restatement is 0.05 above chance (2.2 s.e.)".
2. **The position-level division of labour is stated more cleanly than it is.** §2.2 says "the objective says nothing about δ, and δ decides the class"; §6 says the objective "leaves the class to a forgetting coefficient it does not touch". Neither is right as written. (a) With ε the supremum TV distance, the triangle inequality gives |δ(Q) − δ(P)| ≤ 2ε, so lowering ε pins the model's coefficient to the truth's; what the objective does not control is δ off the training distribution, through the average-versus-supremum gap the paper mentions once. (b) Proposition 2 is an upper bound: δ < 1 guarantees the contracting class, but δ = 1 does not imply accumulation — Proposition 3 (δ(Q) = 1, e(T) = O(ε)) is the paper's own counterexample. §2.4 already concedes δ is "a property of the trained kernel, which training may move"; §6 contradicts it.
3. **An unproved converse and three Appendix C slips.** §5.1 and §6 extend the Remark to "a separation of scales for what is forgotten slowly" (a leaking sector); nothing in the paper proves that, and §1 says so ("beyond that it is a picture"). In Appendix C: the from-block-1 ratios 0.30/0.59/1.37/0.16/0.43 are attributed to `depth_carrier.json`, whose key of that name holds a different quantity (1.67/5.48/13.82/1.17/1.47) that would support the opposite sentence; the token-identity depths "0.25–0.5 pre-LN, ≈0.9 post-LN" are 0.08–0.33 and 0.83 in the files; the referential commitment index "0.2–0.5" is 0.19–0.69 in the files.

Everything else below is wording, scope or citation hygiene.

---

## 2. Errors (file/key evidence), most severe first

**E1. Appendix C, depth paragraph — from-block-1 ratios not in the cited file; the file's key with that name holds a different quantity.** Text: "the same ratio taken from block 1, (a_N/a_1)/(‖x_N‖/‖x_1‖), is 0.30, 0.59, 1.37, 0.16, 0.43 … From `depth_carrier.py` (`depth_carrier.json`)". File: `depth_carrier.json` → `by_model.*.relative_amplification_from_block1` = 1.67, 5.48, 13.82, 1.17, 1.47, computed in `depth_carrier.py` line 35 as `aN / carrier_from_block1`, i.e. a_N‖x_1‖/‖x_N‖ *without* dividing by a_1. That quantity says the deviation grows relative to the stream from block 1 in *every* model. The paper's quantity is the sensible one and its arithmetic is right (recomputed from `exp4_*.json` `a.median[1]` = 5.538, 9.309, 10.083, 7.164, 3.418 and `exp2_*.json` `norm_by_layer`: 0.301, 0.589, 1.371, 0.164, 0.429), but it exists in no result file, so the §4.3 promise "every number below traces to a result file" fails exactly where the abstract's "in four of five from the first block" rests. Fix: add a_1 and the correct key to `depth_carrier.py`/`.json` (and rename or drop the misleading key).

**E2. Appendix C, Exp 4 — token-identity depths wrong.** Text: "falls below 0.05 by l/N ≈ 0.25–0.5 in pre-LN models and by l/N ≈ 0.9 in post-LN." Files `exp4_*.json` → `token_identity`: first layer below 0.05 is l = 1 of 12 (gpt2, 0.0494 → l/N = 0.083), l = 3 of 12 (pythia-160m, 0.25), l = 8 of 24 (pythia-410m, 0.333), l = 4 of 48 (gpt2-xl, 0.083), l = 10 of 12 (openai-gpt, 0.833). Should read "≈ 0.08–0.33" and "≈ 0.8".

**E3. Appendix C, ambiguity arm — referential index range too narrow.** Text: "referential readings 0.2–0.5". Files `exp1b_ambiguity_{gpt2,pythia-160m}.json` → `by_kind.referential.{X,X_A,X_B}.c_median` span 0.19–0.69 (k = 1 values 0.57, 0.69, 0.63 in gpt2; 0.62, 0.52 in pythia-160m); `c_mean` spans 0.25–0.59. The quoted range drops k = 1. (The lexical statement "1.0 in all but one cell (0.75)" holds for `c_median` only; `c_mean` is 0.65–0.93 in several cells — say "median".)

**E4. §2.2 — "halving ε halves the plateau".** `toy_markov_output.json` → `b_mixing_eps0.01.e(T=400)` = 0.00474, `b_mixing_eps0.005.e(T=400)` = 0.00195: ratio 0.41, not 0.5 (and δ moves 0.636 → 0.625). "Roughly halves". The Tε-class statement ("halves the curve at every T before saturation") is fine: 0.0956 → 0.0489 at T = 10.

**E5. §4.2 — "matches (6) to five significant digits at every β … every d … every n (ratio 1.0000–1.0003)".** The same sentence contradicts itself: 1.0003 (`toy_v2_dsweep_output.json` → `B_saddle.n128_d8_beta4.0.ratio`) is four significant digits. Five holds at d = 3 (seed-0 file: `antipodal_saddle_I.*.ratio` = 1.0 to six digits).

**E6. §4.2 — "Over six initial conditions (Table B2), every β = 6 run sits at exactly two clusters at t = 400".** True at d = 3 and 8 (`toy_v2_cluster_N_output.json` → `d3_beta6.0.clusters_t400` = [2, 2], `d8_beta6.0` = [2, 2]); at d = 32 and 128 all six β = 6 runs reach consensus (`d32_beta6.0.n_runs_reaching_consensus` = 6, `d128_beta6.0` = 6). Scope the sentence to d = 3.

**E7. Appendix C, Exp 2 — "Exponential fits beat linear by the Akaike information criterion in every model".** Literally true (`exp2_*.json` → `fits.better_by_aic` = "exponential" ×5) but for openai-gpt the AICs are 12.434 vs 12.440 (Δ = 0.006) with r² = 0.13 — no preference at all. The sentence also sits oddly beside §4.3's own argument that the growth curve cannot tell (U) from (C); drop it or restrict to pre-LN.

**E8. Appendix A, Proposition 3 proof — "the within-block errors add to at most ε/(1 − max_ℓ δ_ℓ)".** They add with the initial sector masses m_ℓ as weights (Σ_ℓ m_ℓ ε/(1−δ_ℓ) ≤ ε/(1 − max δ_ℓ)); an unweighted sum would give L times the bound. One phrase.

**E9. §2.2 — "the bound Tε is attained by a kernel that never forgets".** The deterministic cycle with error ε gives e(T) = 1 − (1−ε)^T < Tε (file: 0.0956 vs 0.10 at T = 10; 0.3935 vs 0.50 at T = 50). The abstract's "approached" is the right word; §2.2 later says "tracks", which is also fine.

**E10. §4.3, position — "T^{−0.55 ± 0.03}".** The six fitted slopes (`exp1_*.json` → `decision.R2.{commitment,surface}_slope`) are −0.541, −0.567, −0.574, −0.538, −0.557, −0.582: mean −0.56, spread ±0.02. Minor; "−0.56 ± 0.02" or "−0.54 to −0.58" as in Appendix C.

**E11. Half-down rounding in three places.** 0.175 → "0.17" (Exp 1′ own-mention at k = 10 for pythia-410m and pythia-1b, hence "11–17%" in §4.3 should be "11–18%"; Exp 1″ pythia-160m nucleus "0.17 / 0.04"), 0.125 → "0.12" (Exp 1″ pythia-160m temperature-0.7 topic at k = 10), 0.075 → "0.07" (Exp 1‴ pythia-410m nucleus other-restated). Elsewhere 0.025 → "0.03". Harmless, but inconsistent.

**E12. §4.3 — "crosses 1 at one interior layer, g_11 = 1.04".** Correct (`exp4_pythia-160m.json` → `g.median[11]` = 1.0371), listed here only because the sentence "In every model the angle has contracted by the last block" is right and the exception is correctly confined to Pythia-160m; no action.

---

## 3. Overstatements, most severe first

**O1. "None" / "only route" (abstract, §4.3, §5.3, §6).** See verdict item 1. Specific numbers against each: pooled k = 1 recovery 0.5925 (n = 400; `cluster_se.json` z_iid 3.7, z_template 3.06); not-restated pool 0.556 (n = 396, z = 2.2; `exp1c_conditional.json` → `pooled_nucleus_k1.not_restated`) and 0.556 (n = 401, z = 2.2; `W256_pooled_pure_k1.not_restated`). Under nucleus sampling the restated trajectories account for about 59% of the pooled one-hop excess over chance (84 × 0.381 = 32 of 54 excess correct); "mostly" is defensible, "only" and "none" are not. §4.3's own "survives about one window after its text is gone" is the honest version and should be the one the abstract and §6 carry.

**O2. "δ decides the class" (§2.2), "how much the model forgets … decides whether it accumulates at all" (§1).** Proposition 2 is one-directional. δ < 1 ⇒ contracting class. δ = 1 ⇏ accumulating class: Proposition 3 has δ(Q) = 1 and e(T) ≤ ε/(1 − max δ_ℓ). The paper uses exactly this to "resolve the tension" in §2.3, so the §2.2 sentence is rhetoric that the next section refutes. Say "δ < 1 puts the model in the contracting class; at δ = 1 the class depends on whether the error is confined to a conserved sector".

**O3. "The objective says nothing about δ" (§2.2); "a forgetting coefficient it does not touch" (§6).** |δ(Q) − δ(P)| ≤ 2ε for sup-TV ε (and |δ(Q^W) − δ(P^W)| ≤ 2Wε). The objective therefore does constrain δ(Q) — toward the truth's — in the limit it is supposed to reach. The genuine gap is that scaling lowers the *average* KL on training contexts while the bound needs the *supremum* over self-generated contexts; the paper says this once in §2.2 and should make it the stated mechanism, and §6 should agree with §2.4 ("which training may move, but not by lowering ε").

**O4. The "separation of scales" converse (§5.1, §6).** "Proposition 3 and its converse say that a model with long memory … already has one on the horizon of its memory — a sector that leaks on a longer scale" and "for a finite system the converse holds — exactly for what is never forgotten, as a separation of scales for what is forgotten slowly". Only the exact case is proved (Remark). A slowly mixing finite chain does have a bottleneck (Cheeger), but the paper neither states nor cites that, and §1 explicitly disclaims it. Either prove/cite the approximate version or keep §5.1/§6 at the strength of §1.

**O5. §4.3 — "The dynamics do have slow modes — a sense once produced is kept, the subject is returned to".** Topic persistence falls monotonically in every arm: pure 0.25–0.34 → 0.04–0.05, nucleus 0.36–0.43 → 0.01–0.03, temperature 0.7 0.54–0.68 → 0.10–0.12 (`exp1c_comparison.json` → `topic_persistence`). The subject is kept for a while, not returned to. "A sense once produced is kept" is supported (lexical index 1.0 by median).

**O6. §4.2, robustness — "five to six orders of magnitude bought by the conserved norm".** The (U) absolute amplification 2.0×10⁵ at t = 12 (`toy_v2_runs_output.json` → `B_robustness_Nr10_eps0.001.U_beta1.0.abs_amplification_T12_mean`) is e^{gt} = 1.6×10⁵ — the carrier's own growth (final mean norm 3.8×10⁴, `toy_v2_output.json` → `growth.U_beta1.0.final_mean_norm`). Relative to the stream, (U) amplifies by ~5. This is precisely the point §4.3 makes for trained models ("the stream's own growth, not a sensitivity"); the toy paragraph should make it too, and lead with the angular row.

**O7. §4.3, depth — "later blocks write bigger; the write does not scale with the stream".** Empirically it scales faster than the stream: increment/‖x_l‖ in GPT-2 (`depth_carrier.json` → `by_model.gpt2.increment_by_block` over `norm_by_layer`) rises monotonically 0.077 (block 3) → 0.20 (block 9) → 0.45 (block 11) → 1.14 (block 12). The by-construction claim (a normalized read cannot see the norm) is fine; the empirical phrasing is not. Say "the write cannot read the norm; empirically the increments grow with depth".

**O8. §4.2 — "in GPT-2 the learned attention pattern alone is strongly non-normal (§4.3), because a learned W_Q ≠ W_K makes the kernel asymmetric on its own".** The "because" is untested (no W_Q = W_K control; one 16-token context; descriptive per Exp 3). "Presumably because".

**O9. §4.3, position — "a power law, with no characteristic scale".** Fitted over 1.5 decades (T ∈ [8, 256]) with no goodness of fit reported. "Consistent with a power law over 8–256 tokens".

**O10. Abstract — "per hop the same at a window of 64 and of 256 tokens".** The same within the pre-registered ±0.10 band under pure sampling (maxima 0.08, 0.05, 0.06); under nucleus one difference is 0.12 with no band set. "Unchanged within the band".

**O11. §4.3 — the registered angular rule.** The pre-registered reading of R2 (spread < 3) failed (5.1; 11.4 over five) and the conclusion is kept "by a different reading". The paper is transparent, and the abstract's "the readout direction contracts" is a separate, true statement (g_N < 1 in all five). But the closing line "the toy's depth-level split holds in direction on real networks" should not be read as the rule passing; one clause making that explicit would remove any suspicion.

---

## 4. Judgment items (which way I lean, and why)

**J1. The Lipschitz point (O3) — is it fatal to the level-2 thesis?** No. The thesis survives through two facts the paper already has: the objective controls an average, the bound needs a supremum over self-generated contexts; and Prop. 3 shows the quantity that matters when δ = 1 is the within-sector δ_ℓ plus the leak, not δ itself. But the paper should state the bound |δ(Q) − δ(P)| ≤ 2ε and locate the rate/class split in the average-versus-supremum gap, rather than in "the objective says nothing about δ". I lean: required wording change, no new work.

**J2. The depth-level "class" on trained models is by construction only.** With a layer-dependent gain the (C) bound is ‖x_N‖ ≤ ‖x_0‖ + Σ_l g_l, which says nothing about growth with depth once g_l itself rises geometrically (GPT-2 increments 5.6 → 256). The paper concedes "the growth curve by itself cannot tell (U) from (C)"; Exp 2's rule (ratio ≥ 1.02) therefore tests that growth exists, not which class. I lean: acceptable as written if O7 is fixed and the AIC sentence (E7) is dropped; the honest summary is "pre-LN streams grow; the class is assigned by construction, not measured".

**J3. The one-hop trace with eight template clusters.** z = 3.06 with G = 8 should be read against t₇: two-sided p ≈ 0.018, not the 0.002 a normal reference implies; and six of eight templates above chance is a sign-test p = 0.29. The per-model statement (0.9–2.0 s.e.) is honest. I lean: report "p ≈ 0.02 with templates as the unit" and keep "suggestive"; the paper's conclusion (lost by k = 5) does not depend on it.

**J4. Carrier growth from different contexts (Exp 2 passages vs Exp 4 contexts).** Appendix C says "indicative"; the abstract states "relative to the stream the perturbation shrinks in every model" flatly. r_N ≤ 0.80 with margin in four models and 0.80 in Pythia-410m; the from-block-1 figure for Pythia-410m is 1.37, so that model is the one where context dependence could flip the sign. I lean: keep the abstract sentence but add "indicative" in §4.3 and fix E1.

**J5. Pure sampling and the single closed class in floating point.** The §2.2 argument that δ_W < 1 strictly assumes every token has positive probability; in fp32 a softmax underflows to exact zero for logit gaps above ~87 nats, so some transitions are genuinely absent. This cannot make a difference to anything measured, but "strictly" is an exact-arithmetic statement. I lean: footnote.

**J6. "Exactly symmetric" Jacobian at the fixed points (§4.2).** Numerically ≤ 6×10⁻⁸ (`B_saddle.*.asymmetry_|J-JT|/|J|`, max 5.4×10⁻⁸). The consensus linearization is symmetric analytically (Appendix A); for the antipodal saddle only the numeric is given. I lean: "symmetric to finite-difference precision", or one line of symmetry argument.

**J7. Fano bound on sample accuracies.** A population inequality applied to a sample estimate; the paper says "within the sampling noise" and reports it as a lower bound "on what the dynamics leaves readable, not on every trace". I lean: fine; it is used descriptively.

**J8. "Mostly the model's own restatement" (abstract, §4.3).** Under nucleus sampling at W = 64 the restated trajectories carry about 59% of the pooled one-hop excess over chance (84 × 0.381 = 32 of 54 excess correct); at W = 256 pure about 52% (79 × 0.31 = 24.5 of 47). "Mostly" is therefore a bare majority, not the bulk. I lean: defensible; give the fraction once and the reader can judge, and do not let it harden into "only" (O1).

**J9. Class as a horizon-relative notion.** §2.2 makes the position-level class a separation of two clocks relative to the horizon of use, so the opening slogan "improving the rate never changes the class" is true only at fixed horizon. §2.4 says so. I lean: fine; one clause in the abstract ("on a fixed horizon") would close it.

**J10. The temperature-0.7 arm.** Pythia-160m at k = 5 is 0.6125 with n = 160 (2.8 s.e. above chance) and 58% of trajectories loop; the paper reports it and R2′ still fails at k = 10. I lean: fine as reported, since loops are literal restatement, which is the paper's point.

---

## 5. Citation findings

Checked each entry of `review/citation-justification.md` against the sentence in the paper that cites it.

**Sentences attributing more than the recorded reading supports:**

- **[28] Kunin et al.** — the record says "abstract not yet recorded"; "Read: Training, not inference." The sentence ("a Noether treatment of training dynamics in the continuous-time limit") is right by the paper's title and abstract, but the record shows it was not read at any level. Read the abstract and record it.
- **[18] Fernando & Guitchounts** — "main text (partial)". §3 attributes a specific result ("the early layers of the residual stream are strongly non-normal"). Pin the claim to the measure and models used in the source.
- **[1] Coveney & Succi** — §1 cites [1, 2] for "why it meets a wall". The record notes that [1], by its own definition (a sign change of the exponent), calls scaling "wall-free, for now". The paper's "wall" (the class) is a different notion; cite [1] for the small-exponent argument only, as §2.4 does.
- **[14] Heimersheim & Turner** — "whose explanation is that a normalized sublayer input makes an existing feature hard to cancel"; the source labels it their "current favored explanation" with partial evidence. "Whose favoured explanation is".
- **[9] Mitrophanov** — abstract only; the explicit inequality was not seen. The paper proves its own, so the citation only needs to show the type exists; acceptable, but Seneta's book (already [8]) has perturbation bounds in Ch. 4 and would be a safer "standard" pointer.
- **[7] Dobrushin** — metadata only, Part II not seen; acceptable for an eponym when [8] supplies the definition.

**Record out of step with the paper text** (housekeeping; a referee handed the file would notice): [9] quotes "classical", paper says "standard"; [14] quotes "GPT-2-class models … technical report", paper says "GPT-2 XL … technical note"; [16]/[17] quote "non-normal, dissipative structure", paper says "non-normal structure" (correctly — [16] says nothing on dissipation); [27] quotes "energy-based, constrained", paper says "energy-based".

**Abstract/landing-page reads that are adequate for the claim made:** [11], [13], [19], [20], [21], [22], [30]–[36]. All are used for abstract-level statements.

**Missing citations a referee would ask for** (textbook facts deliberately uncited are not listed):

- Layer normalization (Ba, Kiros & Hinton 2016) at §3 "Layer normalization maps a vector to a fixed norm, ‖LN(x)‖ = √d".
- The non-normality index ‖JJᵀ − JᵀJ‖_F/‖J‖_F² is Henrici's departure from normality (Henrici 1962; Trefethen & Embree, *Spectra and Pseudospectra*, 2005). A JSTAT referee will expect one of these at Table 1 / §3.
- The parallel attention+MLP form of eq. (4) "of the Pythia models" — point to [31] or GPT-NeoX.
- Optional: an Arrhenius/Kramers reference at "the form of an activation law" (§4.2); a refereed companion to [14] for residual-norm growth.

---

## 6. Exposition

Ranked by how likely a reader is to be misled.

1. **Abstract vs body on the central negative.** "Carry none of it readably past the window" (abstract) against "survives about one window after its text is gone" (§4.3). Pick the second.
2. **§6 vs §2.4 on whether training moves δ.** "A forgetting coefficient it does not touch" vs "a property of the trained kernel, which training may move, but not by lowering ε".
3. **§4.2, garbled clause:** "the two ingredients that [6] retains and normalization excludes" reads as "normalization excludes the two ingredients". Presumably "that [6] retains while excluding normalization".
4. **"Surface" used before definition.** First appears in the Fig. 4 caption and §4.3 ("surface at 0.70–0.78"); defined only operationally in §5.1 and Appendix C. One clause at first use: "a surface template changes wording and commits to nothing".
5. **The probe is never described in the main text.** The reader learns only from the Fig. 4 caption that recovery means P(own) > P(other); Appendix C gives "binary argmax". One sentence in §4.3: what the probe line is, what is scored, and that chance is 0.5 by construction.
6. **"Window hop" defined only implicitly.** State once: one hop = W generated tokens, after which the context is the last W tokens.
7. **Abstract length.** ~330 words in one paragraph; longer than JSTAT abstracts usually run and it carries numbers the body carries better.
8. **§4.2, same-sentence inconsistency:** "five significant digits" and "(ratio 1.0000–1.0003)" (E5).
9. **"Attained" (§2.2) vs "approached" (abstract)** for the Tε bound (E9).
10. **Symbol reuse.** g is the gain (§2.1) and g_l the angular amplification (§4.3); h is a context (§2.2) and the binary entropy (Appendix C, Fano paragraph); T is a step count (§2.2), a run length (§4.2, T = 400) and a filler position (Exp 1). The g and h clashes are the ones that cost a reader time.
11. **§4.3 opening count.** "Five experiments and two controls" — the scale arm and the ambiguity arm of Exp 1′ are extra arms; say so, since the ambiguity numbers appear later without a home.
12. **Appendix B, "angular tolerance 0.05".** The code (`toy_v2.py`, `n_clusters`) uses chord distance 0.05 between unit vectors, which is the angle to this precision; say "chord".
13. **Fig. C1 "the fixed-text ambiguity index"** is defined in the "Indices" paragraph two pages after the figure.
14. **Table 1 "N = 12" and Table B1b "N = 12; N = 8 at d = 128"** — consistent with the files; fine.
15. **Prop. 3 proof** — the weighted-sum phrase (E8).
16. **§4.3 depth** — the sentence beginning "A fitted ratio above one is not the exponential class" is a long chain; split after "by construction".

Figures and tables: Fig. 4 (a–c) and Fig. 5 (a–b) agree with the files and captions; Table 1, B1a, B1b, B2, B3, B4 and the three Appendix C tables agree with the files (see §7). No figure/table mismatch found.

---

## 7. Numbers checked

Match codes: ✓ equal to the stated precision; ≈ rounds correctly but worth a word; ✗ mismatch. "derived" = computed from the listed keys.

### Trained models (§4.3, Appendix C)

| # | Text value | File | Key | File value | Match |
|---|---|---|---|---|---|
| 1 | a_N gpt2 15.5 | exp4_gpt2.json | a.median[-1] | 15.457 | ✓ |
| 2 | a_N pythia-160m 74.9 | exp4_pythia-160m.json | a.median[-1] | 74.940 | ✓ |
| 3 | a_N pythia-410m 58.6 | exp4_pythia-410m.json | a.median[-1] | 58.573 | ✓ |
| 4 | a_N gpt2-xl 43.2 | exp4_gpt2-xl.json | a.median[-1] | 43.166 | ✓ |
| 5 | a_N openai-gpt 2.77; "2.8-fold" | exp4_openai-gpt.json | a.median[-1] | 2.768 | ✓ |
| 6 | R1 met, 5.6–27× | derived | #1,#2 / #5 | 5.58, 27.07 | ✓ |
| 7 | "15–75-fold by the last block" | derived | #1–#4 | 15.5–74.9 | ✓ |
| 8 | g_N 0.144, 0.324, 0.732, 0.064, 0.292 | exp4_*.json | g.median[-1] | 0.1437, 0.3236, 0.7317, 0.0642, 0.2916 | ✓ |
| 9 | R2 spread 5.1 (four), 11.4 (five) | derived | #8 | 0.7317/0.1437 = 5.09; /0.0642 = 11.4 | ✓ |
| 10 | g_11 = 1.04 (pythia-160m), no other model crosses 1 | exp4_*.json | g.median | 1.0371; max elsewhere 0.77 | ✓ |
| 11 | carrier 101.6, 178.7, 73.7, 565.8, 8.3; "74–566-fold", "8-fold" | depth_carrier.json | by_model.*.carrier_growth_xN_over_x0 | 101.6, 178.7, 73.7, 565.8, 8.3 | ✓ |
| 12 | r_N 0.15, 0.42, 0.80, 0.08, 0.34; "0.08–0.8" | depth_carrier.json | by_model.*.relative_amplification_r_N | 0.152, 0.419, 0.795, 0.076, 0.335 | ✓ |
| 13 | from block 1: 0.30, 0.59, 1.37, 0.16, 0.43 | depth_carrier.json | by_model.*.relative_amplification_from_block1 | 1.67, 5.48, 13.82, 1.17, 1.47 | ✗ (different quantity; paper's values recomputed from exp4 a.median[1] and exp2 norm_by_layer: 0.301, 0.589, 1.371, 0.164, 0.429 — not in any file) |
| 14 | ‖x_0‖ 4.7, 0.70, 0.72, 1.5, 2.3 | exp2_*.json | norm_by_layer[0] | 4.726, 0.700, 0.722, 1.446, 2.337 | ✓ |
| 15 | ‖x_1‖ 52, 9.2, 13, 22, 10 | exp2_*.json | norm_by_layer[1] | 51.75, 9.15, 12.56, 22.22, 10.24 | ✓ |
| 16 | first block multiplies by 4–17 | derived | #15/#14 | 10.95, 13.07, 17.39, 15.36, 4.38 | ✓ |
| 17 | gpt2 increments 5.6, 4.4, 5.0, 5.1, 6.9, 9.0, 13.9, 20.4, 32.7, 69.5, 256; "5.6 at block 2 … 70 at block 11 … 256" | depth_carrier.json | by_model.gpt2.increment_by_block[1:] | 5.58, 4.42, 4.99, 5.07, 6.94, 8.99, 13.88, 20.41, 32.71, 69.54, 256.0 | ✓ |
| 18 | token identity < 0.05 by l/N ≈ 0.25–0.5 (pre-LN), ≈ 0.9 (post-LN) | exp4_*.json | token_identity | first l/N < 0.05: 0.083, 0.25, 0.333, 0.083; 0.833 | ✗ |
| 19 | Exp 2 ratios 1.149, 1.111, 1.057, 1.059, 0.9895; "1.06–1.15" | exp2_*.json | decision.per_layer_ratio | 1.1487, 1.1113, 1.0572, 1.0591, 0.98949 | ✓ |
| 20 | misses band by 0.0005; median raw ratio 1.007 | exp2_openai-gpt.json | decision; middle_layer_raw_ratio.median | 0.99 − 0.98949 = 0.00051; 1.0070 | ✓ |
| 21 | exponential beats linear by AIC in every model | exp2_*.json | fits.exponential.nonlinear_raw_fit.aic vs fits.linear.aic | 57.0/66.7; −1.4/2.7; 68.4/84.0; 285/413; 12.434/12.440 | ≈ (openai-gpt Δ = 0.006) |
| 22 | Exp 3 table, 12 cells | exp3_gpt2.json | table.{1,6,11}.* | 0.0985, 0.1121, 0.1039, 0.0868; 0.3887, 0.4225, 0.1222, 0.1287; 0.4069, 0.3063, 0.5333, 0.6691 | ✓ |
| 23 | pattern-only 0.10–0.41, never lowest | exp3_gpt2.json | prediction_checks.*.P1 | false, false, false | ✓ |
| 24 | Exp 1 table, 7 rows × 5 | exp1_*.json | {commitment,surface}.tv.median[0,7,63,255]; reference.unrelated.median | all 21 values match to the stated 3 d.p.; slopes −0.541, −0.567, −0.574, −0.538, −0.557, −0.582 | ✓ |
| 25 | unrelated slope −0.58 to −0.63; TV 0.02–0.03 | exp1_*.json | derived from reference.unrelated.median over T ∈ [8,256] | −0.618, −0.580, −0.626; 0.020, 0.027, 0.027 | ✓ |
| 26 | in-window recovery 0.956–0.961 | exp1_*.json | decision.R3.accuracy | 0.96125, 0.95875, 0.95625 | ✓ |
| 27 | T^{−0.55±0.03} | exp1_*.json | #24 slopes | mean −0.56, range ±0.02 | ≈ |
| 28 | Exp 1′ table, 5 rows × 8 accuracies | exp1b_*.json | classes.{commitment,surface}.accuracy | all 40 values match | ✓ |
| 29 | ranges 0.91–0.98; 0.55–0.61; 0.50–0.61; 0.48–0.54; 0.48–0.53 | exp1b_*.json | classes.commitment.accuracy | 0.9125–0.975; 0.55–0.6125; 0.5–0.6125; 0.475–0.5375; 0.475–0.525 | ✓ |
| 30 | own/other at k = 10: 0.16/0.06, 0.11/0.05, 0.17/0.06, 0.17/0.03, 0.14/0.05; "11–17%", "3–6%" | exp1b_*.json | classes.commitment.{own,other}_mention[-1] | 0.1625/0.0625, 0.1125/0.05, 0.175/0.0625, 0.175/0.025, 0.1375/0.05 | ≈ (0.175 → 17.5%) |
| 31 | R1′/R2′/R3′ no/no/yes ×5 | exp1b_*.json | decision.{R1,R2,R3}.met | false/false/true ×5 | ✓ |
| 32 | s.e. 0.056 and 0.071 | fano_bound.json; derived | per_model_se_at_chance; 0.5/√50 | 0.0559; 0.0707 | ✓ |
| 33 | k = 1 z per model 0.9, 1.6, 2.0, 1.8, 2.0 | derived | (#28 − 0.5)/0.0559 | 0.89, 1.57, 2.01, 1.79, 2.01 | ✓ |
| 34 | pooled 0.593 (0.59), n = 400, z = 3.7 | cluster_se.json | k=1.accuracy, n, z_iid | 0.5925, 400, 3.7 | ✓ |
| 35 | 3.1 with templates as units; six of eight | cluster_se.json | k=1.cluster_template.{z, clusters_above_chance} | 3.06, 6 (G = 8) | ✓ |
| 36 | pooled z at k = 2, 5, 10: 2.1, −0.2, 0.3 | cluster_se.json | k=*.z_iid | 2.1, −0.2, 0.3 | ✓ |
| 37 | every cell within 1 s.e. of chance from k = 5 | exp1b_*.json | classes.commitment.accuracy[3:] | max |acc − 0.5| = 0.0375 < 0.056 | ✓ |
| 38 | scale arm A_1 0.088, 0.113, 0.100, 0.113; within 0.04 by k = 5 | exp1b_scale.json | sizes.*.A_k | 0.0875, 0.1125, 0.1, 0.1125; |A_5| ≤ 0.0375, |A_10| ≤ 0.025 | ✓ |
| 39 | Fano per model 0.57–0.83 (k = 0), 0.007–0.037 (k = 1) | fano_bound.json | range_over_models | 0.5719–0.8313; 0.0072–0.0368 | ✓ |
| 40 | Fano pooled 0.71, 0.025, 0.008, 0.000, 0.000 | fano_bound.json | pooled_over_models.*.fano_bits_lower_bound | 0.7136, 0.0248, 0.008, 0.0001, 0.0002 | ✓ |
| 41 | first-mentioned reading kept 65–87%, second 24–55% | exp1b_ambiguity_*.json | by_version.X_A.own_frac; X_B.own_frac | 0.65–0.870; 0.235–0.545 | ✓ |
| 42 | lexical index 1.0 in all but one cell (0.75) | exp1b_ambiguity_*.json | by_kind.lexical.*.c_median | all 1.0 except gpt2 X_B k=10 = 0.75 | ✓ (median) |
| 43 | referential 0.2–0.5 | exp1b_ambiguity_*.json | by_kind.referential.*.c_median | 0.19–0.69 | ✗ |
| 44 | Exp 1″ table, 5 runs × 11 | exp1c_comparison.json (all_pairs); exp1c_*.json | accuracy, wilson95[-1], surface.accuracy[-1], own/other_mention[-1], topic_persistence[0,-1], degenerate | all match (k = 0: 0.9125, 0.9812, 0.9625 from the run files) | ✓ (three half-down roundings, E11) |
| 45 | nucleus − pure max 0.10 (gpt2, k = 5), 0.05, 0.05; within 1.3 s.e. | exp1c_comparison.json | models.*.pairs_0_4.differences.nucleus-pure.commitment; reading_inputs.max_abs_diff | 0.10 (z 1.27), 0.05, 0.05 | ✓ |
| 46 | temperature 0.7 − pure at most +0.11 (gpt2, k=1), +0.10 (pythia-160m) | exp1c_comparison.json | …differences.lowtemp-pure.commitment | 0.1125; 0.10 (k = 1 and 5) | ✓ |
| 47 | pure topic 0.25–0.34 (k=1), 0.04–0.05 (k=10) | exp1c_comparison.json | …arms.pure.commitment.topic_persistence | 0.325, 0.25, 0.338; 0.037, 0.037, 0.05 | ✓ |
| 48 | nucleus topic 36–43%; temp 0.7 54–68%; loops 29–58% | exp1c_comparison.json | …all_pairs.arms.{nucleus,lowtemp}.commitment.topic_persistence[0], degenerate | 0.3625, 0.425, 0.362; 0.537, 0.675; 47/160 = 29.4%, 93/160 = 58.1% | ✓ |
| 49 | k = 10 commitment 0.49–0.54; Wilson within [0.42, 0.61] | exp1c_comparison.json | …all_pairs.arms.*.commitment.accuracy[-1], wilson95[-1] | 0.494–0.537; lower min 0.417, upper max 0.613 | ✓ (after rounding) |
| 50 | restated 29, 26, 29 → 0.90, 0.92, 0.83; rest 0.58, 0.54, 0.55 | exp1c_conditional.json | by_run.*_nucleus.1.{restated,not_restated} | 29/0.897, 26/0.923, 29/0.828; 0.58, 0.537, 0.55 | ✓ |
| 51 | pooled 0.88±0.04 (84); 0.56±0.05 (100); 0.55±0.03 (296); not-restated 0.556 (396), 2.2 s.e. | exp1c_conditional.json | pooled_nucleus_k1.* | 0.881±0.035 (84); 0.56±0.05 (100); 0.554±0.029 (296); 0.556 (396) z 2.2 | ✓ |
| 52 | not-restated at k = 10 0.47–0.54 in every run | exp1c_conditional.json | by_run.*.10.not_restated.acc | 0.516, 0.492, 0.536, 0.487, 0.474 | ✓ |
| 53 | temp 0.7 restated 24–39%, recovery 0.89–1.00 | exp1c_conditional.json | by_run.*_lowtemp.1.restated | 38/160 = 23.8%, 63/160 = 39.4%; 1.0, 0.889 | ✓ |
| 54 | §5.3 restatement 9–18%, 16–18%, 24–39% by first hop | exp1b_*.json; exp1c_comparison.json | own_mention[k=1] | pure 0.0875–0.175; nucleus 0.163–0.181; lowtemp 0.237, 0.394 | ✓ |
| 55 | Exp 1‴ table, 6 runs × 11 | exp1d_comparison.json (all_pairs.W256); exp1d_*.json | as #44 | all match (k = 0 from run files) | ✓ (one half-down rounding) |
| 56 | W256 − W64 pure (rounded) +0.02/+0.05/+0.08/−0.06; 0.00/−0.05/+0.05/+0.04; +0.06/0.00/−0.05/−0.05 | exp1d_comparison.json | models.*.pure.reading_inputs.diff_commitment_pairs_0_4_rounded | identical | ✓ |
| 57 | nucleus diffs; one of 0.12 at 1.6 s.e. | exp1d_comparison.json | models.*.nucleus.reading_inputs…; pairs_0_4.difference_W256_minus_W64 | identical; −0.125, z −1.59 | ✓ |
| 58 | per-model maxima 0.08, 0.05, 0.06 | exp1d_comparison.json | models.*.pure.reading_inputs.max_abs_diff | 0.08, 0.05, 0.06 | ✓ |
| 59 | R3′ exception pythia-410m nucleus pairs 0–4, surface 0.38 | exp1d_comparison.json | models.pythia-410m.nucleus.pairs_0_4.W256.surface.accuracy[-1] | 0.38 | ✓ |
| 60 | W256 restated split pure 0.76, 0.82, 0.85 / nucleus 0.80, 0.69, 0.73; not restated 0.55, 0.53, 0.59 / 0.57, 0.50, 0.56 | exp1c_conditional.json | W256_by_run.*.1.{restated,not_restated}.acc | 0.76, 0.821, 0.846; 0.8, 0.692, 0.733; 0.548, 0.53, 0.59; 0.569, 0.496, 0.562 | ✓ |
| 61 | pooled pure 0.81±0.04 (79) vs 0.56±0.03 (401); 0.54±0.05 / 0.56±0.03 | exp1c_conditional.json | W256_pooled_pure_k1.* | 0.81±0.044 (79); 0.556±0.025 (401); 0.538±0.046; 0.563±0.029 | ✓ |
| 62 | other restated 0.07–0.15 (W=256) vs 0.03–0.06 (W=64) | exp1d_comparison.json | all_pairs.{W256,W64}.commitment.other_mention[-1] | 0.075–0.15; 0.031–0.0625 | ✓ |
| 63 | W256 commitment k = 10 0.47–0.54 | exp1d_comparison.json | all_pairs.W256.commitment.accuracy[-1] | 0.469–0.537 | ✓ |
| 64 | abstract one-hop 0.54–0.64 (pure and nucleus, W 64 and 256) | exp1b/exp1c/exp1d | accuracy[k=1] | 0.544–0.6375 | ✓ |
| 65 | Exp 1′ n: 130 trajectories, 80 commitment, 50 surface | exp1b_*.json | len(trajectories), classes.*.n | 130; 80; 50 | ✓ |

### Toy and Markov (§2, §4.1–4.2, Tables 1, B1–B4, seed-0 run)

| # | Text value | File | Key | File value | Match |
|---|---|---|---|---|---|
| T1 | e(10) = 0.096, e(50) = 0.39 at ε = 0.01 | toy_markov_output.json | a_nonmixing_eps0.01.e(T=10), e(T=50) | 0.0956, 0.3935 | ✓ |
| T2 | e(10,50,100,400) = 0.096, 0.39, 0.62, 0.76 / 0.049, 0.22, 0.39, 0.77 | toy_markov_output.json | a_nonmixing_eps{0.01,0.005}.* | 0.0956, 0.3935, 0.619, 0.7556 / 0.0489, 0.2216, 0.3927, 0.7743 | ✓ |
| T3 | mixing δ ≈ 0.63 (0.636; 0.625); e(400) = 0.0047 (0.0020); bound 0.027 (0.013) | toy_markov_output.json | b_mixing_eps*.{dobrushin_delta, e(T=400), bound} | 0.6356, 0.6246; 0.00474, 0.00195; 0.0274, 0.0133 | ✓ |
| T4 | halving ε halves the plateau | toy_markov_output.json | b_mixing_eps*.e(T=400) | ratio 0.41 | ✗ (≈0.4) |
| T5 | conserved sector: δ_within 0.69, δ 1; e(400) = 0.0040, peak 0.0055; mass 0.362544 | toy_markov_output.json | c_conserved_sector_mixing_within.* | 0.6916, 1.0; 0.00404, 0.00546; 0.362544 ×3 | ✓ |
| T6 | leak: e(50) = 0.087, e(400) = 0.137; mass 0.363 → 0.500; 34× | toy_markov_output.json | c_prime_model_breaks_conservation.* | 0.0874, 0.1374; 0.499957; 0.1374/0.00404 = 34.0 | ✓ |
| T7 | (U) fitted rate 0.998; (I) 1.000 | toy_v2_output.json | growth.U_beta1.0.log_slope; I_beta1.0.final_mean_norm | 0.9979; 1.0 | ✓ |
| T8 | consensus at t ≈ 6 and 24 (β = 1, 3) | toy_v2_output.json | clustering_I.beta{1,3}.t_single_cluster | 6.0, 24.0 | ✓ |
| T9 | β = 6, 9: 3–4 clusters by t ≲ 10, then 2–3 to T = 400 | toy_v2_output.json | clustering_I.beta{6,9}.cluster_count_trace_sampled | 32,3,3,3,3,2,2… ; 32,4,4,3,3,… | ✓ |
| T10 | consensus eigenvalue −1.000, two zero modes, nn 0.000, propagator 1.000 for β = 0.5, 2, 8 | toy_v2_output.json | consensus_I.beta*.* | −1.0; 2; 0.0; 1.0 | ✓ |
| T11 | ‖F‖ ~ 10⁻¹⁶ at the antipode | toy_v2_output.json | antipodal_saddle_I.*.residual_|F| | 2.8e−17 – 3.2e−16 | ✓ |
| T12 | λ_u numeric = (6) to five s.f., β 0.5–4 | toy_v2_output.json | antipodal_saddle_I.*.ratio | 1.0 (six digits) at d = 3 | ✓ |
| T13 | ratio 1.0000–1.0003 across sweep | toy_v2_dsweep_output.json | B_saddle.*.ratio (max per cell) | 1.0, 1.0, 1.0001, 1.0001, 1.0, 1.0, 1.0001, 1.0003 | ✓ (but "five s.f." ✗, E5) |
| T14 | unstable subspace d − 1: 2, 7, 31, 127 | toy_v2_dsweep_output.json | B_saddle.*.n_unstable(>1e-6) | 2, 7, 31, 127 | ✓ |
| T15 | merge times 22, 126, 855 vs 19, 128, 931; β = 4 predicted 6.9×10³, no merge | toy_v2_output.json | metastable_lifetime_I.* | 22.07, 126.19, 854.66; 19.317, 128.019, 931.232; 6866, null | ✓ |
| T16 | two-clock ratio 4, 2×10², 8×10⁴, 3×10⁷ at β = 1, 3, 6, 9 | derived | 1/[2σ(−2β)] | 4.19, 202, 8.1×10⁴, 3.3×10⁷ | ✓ |
| T17 | Table 1, 24 cells (mean ± s.d.) | toy_v2_runs_output.json | A_nonnormality_N12.{plateau,random}_beta*.* | all 24 match to the stated precision | ✓ |
| T18 | plateau idealised max 0.0125; mask min 0.042 | toy_v2_runs_output.json | …plateau_beta0.5.V=I,nomask.max; plateau_beta5.0.V=I,mask.min | 0.0125; 0.0417 | ✓ |
| T19 | Table B3, 12 mean/max pairs | toy_v2_runs_output.json | B_robustness_Nr10_eps0.001.* | 199731/372186, 8.03/15.7, 0.79/1.97, 6.6e6/3.3e7, 17.5/26.5, 8.05/67.0; angular 2.37/4.86, 1.23/3.15, 0.89/2.23, 13.6/60.8, 1.53/2.61, 5.88/46.6 | ✓ |
| T20 | within factor 3 at β = 1; (I) max 47 = 18× (C), within 1.3 of (U) 61 | derived | #T19 | 2.37/0.89 = 2.66; 46.6/2.61 = 17.9; 60.8/46.6 = 1.30 | ✓ |
| T21 | Table B1a, 8 rows: (U) rates, (C) slopes, saddle ratio, unstable dirs | toy_v2_dsweep_output.json | A_growth.*.{U.log_slope_2nd_half, C.lin_slope_2nd_half}; B_saddle | all 40 values match | ✓ |
| T22 | (C) slope 0.52–0.98; (U) 0.998–1.000 | toy_v2_dsweep_output.json | A_growth.*.C.lin_slope_2nd_half; U.log_slope_2nd_half | 0.5239–0.9751; 0.9975–0.9998 | ✓ |
| T23 | Table B1b, 4 rows (no mask, mask, ratio, mean |cos|) | toy_v2_dsweep_output.json | C_nonnormality_random_configs.*; D_clustering_I.*.mean_|cos|_t0 | d=3: 0.0209–0.0402, 0.176–0.273, 4.4–13.1, 0.506; d=8: 0.0153–0.022, 0.115–0.167, 5.6–10.9, 0.295; d=32: 0.005–0.0123, 0.076–0.094, 7.2–18.7, 0.144; d=128: 0.0013–0.0041, 0.048–0.052, 12.8–36.6, 0.070 (N = 8) | ✓ |
| T24 | saddle asymmetry ≤ 6×10⁻⁸ | toy_v2_dsweep_output.json | B_saddle.*.asymmetry_|J-JT|/|J| | max 5.36×10⁻⁸ | ✓ |
| T25 | Table B2, 10 rows | toy_v2_cluster_N_output.json | d*_beta*.* | all cells match; t_cons medians 70.5 → 71, 20.5 → 21 | ✓ |
| T26 | A_ii = 0.995 at d = 128, β = 9; mean |cos| 0.07 vs 0.51 | toy_v2_cluster_N_output.json; toy_v2_dsweep_output.json | d128_beta9.0.mean_self_attention_A_ii_t0; D_clustering_I.*.mean_|cos|_t0 | 0.9948; 0.0701, 0.5062 | ✓ |
| T27 | d = 128, β = 9: 31–32 clusters to t ≈ 50, consensus 140–226 | toy_v2_cluster_N_output.json | d128_beta9.0.clusters_t50, t_consensus_range | [31, 32]; [140, 226] | ✓ |
| T28 | "every β = 6 run at exactly two clusters at t = 400" | toy_v2_cluster_N_output.json | d{3,8,32,128}_beta6.0.clusters_t400 | [2,2], [2,2], 1, 1 | ✗ (scope, E6) |
| T29 | Table B4, 7 rows | toy_v2_plateau_eig_output.json | plateaus[] | counts 6/5/3/5/5/5/1, λ ranges, λτ ranges, censored bounds all match | ✓ |
| T30 | 30 plateaus; 17 ended > 5 units, λτ 2.3–5.0; 12 censored ≤ 0.85; excluded 0.11 | toy_v2_plateau_eig_output.json | plateaus[] | 30; 18 ended of which one λτ = 0.114; 2.288–5.022; 12, max 0.846 | ✓ |
| T31 | two-cluster plateaus 139°–178°, 7/25–15/17, 1.4–29× faster than (6) | toy_v2_plateau_eig_output.json | plateaus[k_clusters=2].{centroid_angle_deg, cluster_sizes, lambda_max/eq6_two_cluster} | 138.7–178.3; [7,25]–[15,17]; 1.38–28.9 | ✓ |
| T32 | escape-mode growth 10–150 | derived | e^{2.288}, e^{5.022} | 9.9, 152 | ✓ |
| T33 | Fig. 2c β grid 0.25–4 ("β ∈ [0.25, 9]") | toy_v2_fig.py | betas = linspace(0.25, 4, 16) | ✓ | ✓ |
| T34 | §4.1 n = 32, d = 3, g = 1, seed 0; Δt 5×10⁻³ / 10⁻²; T = 12 / 400; φ₀ = 10⁻² | toy_v2.py, toy_v2_runs.py | integrate(…, dt=0.005/0.01), T=12.0/400.0, phi0 = 1e-2, seed 0 | ✓ | ✓ |

### check_math.py and cluster_se.py (read, not run)

`check_math.py` tests exactly the statements in Appendix A: Prop. 1 bounds and both equality cases (including that "parallel but unequal" does *not* attain the (U) bound, which justifies "equal" rather than "parallel"), the unnormalized-projector caveat, Prop. 2 (bound, contraction property, submultiplicativity), Prop. 3 (bound, exact label law, δ(Q) = 1), all four cases of the Remark, the two-cluster reduction, the antipodal linearization and the consensus linearization. Nothing in the paper's analytic claims is outside its coverage. `cluster_se.py` computes what the paper says it does: balanced clusters (each template contributes 50 trajectories), equal-weight cluster means, se = s.d./√G, with G = 8, 40, 40 — see J3 on the reference distribution for G = 8.
