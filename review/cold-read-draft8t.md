# Cold referee report — "Rate, class, and the missing conserved quantity in language models"

Manuscript read: `build/rate-vs-class-draft6_pdf.md` (header says "Draft 8 — 7 November 2026"), all sections, appendices and reference list. Result files read: `outputs/trained-models/*.json` (exp1, exp1b, exp1c_comparison, exp1c_conditional, exp1d_comparison, exp2, exp3, exp4, cluster_se, depth_carrier, fano_bound), `outputs/trained-models/results.md`, `outputs/*.json` (toy), `code/check_math.py`, `code/cluster_se.py`, `code/depth_carrier.py`, `review/citation-justification.md`. Nothing was run.

Referee for JSTAT; cross-list cs.LG / cond-mat.stat-mech. Items are ranked by severity within each section.

---

## (1) Summary verdict

**Major revision.** The mathematics (Propositions 1–3, Corollary, Remark, eq. (6), the two reductions) is elementary and, as far as I can check, correct; the numbers trace to the result files with one substantive exception (§4.2 robustness, item E1) and a handful of rounding-level issues. What decides the verdict is the gap between what is proved or measured and what the abstract, §2.4, §4.3 and §6 claim:

1. **The position-level "class" argument contradicts itself and is weaker than stated.** §2.2 proves $|\delta(Q)-\delta(P)|\le 2\varepsilon$ for the supremum $\varepsilon$; §2.4 then says the class is a property "which training may move, but not by lowering $\varepsilon$". Both cannot stand. The dichotomy is also one-directional ($\delta<1\Rightarrow$ bounded; $\delta=1\not\Rightarrow$ accumulation — Proposition 3 is the counter-example the paper itself supplies), and on the finite window the paper concedes every model is contracting, so the "class" is a mixing time compared with a horizon, i.e. a rate. The abstract, §1 and §6 still say "class". (Items E2, O1, J1.)
2. **The depth-level claim on trained models is asserted structurally while the measurement that bears on it is withheld.** `exp2_*.json` compares exponential and linear fits and the exponential wins by AIC in every pre-LN model (GPT-2 57.0 vs 66.7; Pythia-160m −1.4 vs 2.7; Pythia-410m 68.4 vs 84.0; GPT-2 XL 285 vs 413; GPT-2 XL's raw per-layer ratios sit at 1.04–1.09 over layers 7–44, 1.04–1.06 over layers 7–28). The paper reports only the fitted ratio and then argues the growth curve cannot tell (U) from (C). That may be right, but a reader must be shown the comparison, and the abstract's sentence "the normalization scheme ... decides whether activations grow exponentially, linearly or not at all" is then supported only by the toy with constant gain. (O2, J2.)
3. **The hypothesis test does not separate "no slow clock on the value" from "no slow clock on the subject".** Topic persistence falls to 1–5 % by $k=10$ at $W=64$ and 3–13 % at $W=256$ in every pure/nucleus run (results.md Exp 1″/1‴ tables); the value is lost on the same clock. The on-topic-not-restated cells that would separate the two have $n=1$–$10$ per run at $k\ge5$ for $W=64$ and $8$–$16$ for $W=256$ (`exp1c_conditional.json`). The claim in §4.3 and §6 that "what is missing is not slowness but a slow clock on the *value*" is therefore not established by this design. (J3.)
4. **Negative pre-registered outcomes are moved out of the main text or relabelled.** Exp 1's rules R1 and R2 fail in all three models (results.md §Exp 1) and appear only in Appendix C; the main text reframes the experiment as "an influence measurement". Exp 3 is called "descriptive, no pre-registered rule", but results.md checks the spec's predictions P1–P3 and P1 fails at every layer. The temperature-0.7 arm is said in §5.3 to give "the same result" while Pythia-160m at $T=0.7$ is $0.613$ at $k=5$ ($n=160$, 2.9 s.e. above chance) and $0.644$ at $k=2$, within $0.006$ of the R2′ level of $0.65$ (R2′ itself applies at $k=10$). (O3–O5.)
5. **One attribution is contradicted by the authors' own audit**: §4.2 says [6] "retains" the value map; `citation-justification.md` records for [6] "normalization, OV and MLP excluded". (C1.)

None of this requires re-running the toy or the trained-model measurements; it requires re-scoping the claims (abstract, §1, §2.2–2.4, §4.3 last paragraph, §5.1, §6), disclosing the withheld comparisons, and either adding a control that holds the subject while testing the value or dropping the value-specific inference. With those changes the paper is publishable at JSTAT.

---

## (2) Errors (with file/key evidence)

**E1 (numerical, §4.2 "Robustness").** "the (U) figure is the carrier's own growth, $e^{gt}$ against a final norm of $4\times10^4$, so relative to the stream it is about 5." True only at $\beta=1$: `toy_v2_runs_output.json` `B_robustness_Nr10_eps0.001.U_beta1.0.abs_amplification_T12_mean` = 199 732 against `toy_v2_output.json` `growth.U_beta1.0.final_mean_norm` = 37 960 (ratio 5.3). At $\beta=5$: `U_beta5.0.abs_amplification_T12_mean` = 6 645 654 against `growth.U_beta5.0.final_mean_norm` = 55 078 — ratio **121** (max: $3.3\times10^7/5.5\times10^4\approx600$). Both runs are integrated to $t=12$ (`toy_v2.py` line 107; Table B3 header). The sentence is written for "$\beta=1,5$" and is wrong by a factor of ~25 at $\beta=5$, where the perturbation grows two orders of magnitude *faster* than the stream — a genuine sensitivity, which undercuts the "not a sensitivity" reading given for (U).

**E2 (logic, §2.2 vs §2.4).** §2.2: "by the triangle inequality $|\delta(Q)-\delta(P)|\le2\varepsilon$ for the supremum $\varepsilon$". (The inequality is correct: $\mathrm{TV}(Q_h,Q_{h'})\le\mathrm{TV}(Q_h,P_h)+\mathrm{TV}(P_h,P_{h'})+\mathrm{TV}(P_{h'},Q_{h'})\le\delta(P)+2\varepsilon$, and symmetrically.) §2.4: the class is "a property of the trained kernel, which training may move, but not by lowering $\varepsilon$." These contradict: lowering the supremum $\varepsilon$ pins $\delta(Q)$ to $\delta(P)$, and likewise $|\delta(Q^W)-\delta(P^W)|\le 2W\varepsilon$. The defensible statement is: the objective lowers the *average* $\varepsilon$ on training contexts; its grip on $\delta_W(Q)$ is at most $2W\varepsilon_{\sup}$, which at any realistic per-token error is vacuous (with $W=64$ it exceeds 1 for $\varepsilon_{\sup}>0.008$). Say that; it is stronger and consistent.

**E3 (attribution, §4.2).** "a value map rotates what is written relative to what is read — the two ingredients that [6] retains while excluding normalization." `review/citation-justification.md` [6], "Read": "normalization, OV and MLP excluded". [6]'s propagator is the deflated causal attention pattern; it does not retain the value map. Either the sentence or the audit is wrong; the audit was read in full.

**E4 (wording that is false as written, Table 1 caption).** "Plateau states are configurations reached by the (I) flow at $\beta=9$ after $t=60$ ... which is a fixed point of the $\beta=9$ flow only." A plateau state is not a fixed point of any flow; Table B4 shows every plateau has a positive escape eigenvalue and the flow leaves it. Say "near a saddle of the $\beta=9$ flow".

**E5 (precision, §4.3 "Decoding control").** "every 95 % Wilson confidence interval within $[0.42, 0.61]$". The intervals are $[0.417,0.570]$, $[0.430,0.583]$, $[0.460,0.613]$, $[0.454,0.607]$, $[0.460,0.613]$ (results.md, Exp 1″ decision-rules table, R2′ column). True only after rounding to two decimals; write $[0.41,0.62]$ or state the rounding.

**E6 (number range, §3).** "eigenvalue-based predictions ... are wrong by seven to eleven orders of magnitude [6]". The audit records $2.9\times10^7$, $7.4\times10^6$ and $1.3\times10^{11}$; $7.4\times10^6$ is 6.9 orders. Write "$10^7$ to $10^{11}$" or "six to eleven".

**E7 (inconsistent pooling, §5.3).** "what the decoder changes is how often the model restates the value — 9–18 %, 16–18 %, 24–39 % by the first hop". The pure range reaches 18 % only by including $W=256$ (`exp1c_conditional.json` `W256_by_run.pythia-160m_pure.1.restated.n` = 28/160 = 17.5 %); the nucleus range excludes $W=256$, where it reaches 24 % (`W256_by_run.pythia-160m_nucleus.1.restated.n` = 39/160). At $W=64$ alone the pure figure is 9–17 % (own-mention $k=1$, results.md Exp 1′ curves: 0.09, 0.09, 0.12, 0.17, 0.10). Use one run set for all three ranges.

**E8 (gap in the Remark's application, §2.3).** "A language model with a finite window and vocabulary has a single closed class (§2.2), so what it conserves it conserves on a horizon." The Remark's converse needs the single closed class to be *aperiodic*. It is (a window returns to itself in $W$ and in $W+1$ steps), but the paper never says so.

**E9 (eq. (4) for Pythia).** Pythia applies two different LayerNorms (input LN for attention, post-attention LN for the MLP) to the same $x_l$ in parallel; eq. (4) writes one $\mathrm{LN}$. Harmless for the argument, but "written in the parallel form of the Pythia models [31]" invites the check.

**E10 (wording, Appendix A, Prop. 2).** "$\mathrm{TV}(\nu Q)\le\delta(Q)\mathrm{TV}(\nu)$ (the defining property of the Dobrushin coefficient)". §2.2 defines $\delta$ as the row supremum; the contraction is its characterisation (a theorem in [8]), not its definition.

**E11 (rounding ties, Table B2, Exp 1″ table).** $t_{\rm cons}$ "71" and "21" are medians 70.5 and 20.5 (`toy_v2_cluster_N_output.json` `d3_beta3.0.t_consensus_median`, `d32_beta6.0.t_consensus_median`); topic $k=1$ for Pythia-160m nucleus is printed 0.43 in the paper and 0.42 in results.md (value 0.425, `exp1c_comparison.json` `models.pythia-160m.all_pairs.arms.nucleus.commitment.topic_persistence[0]`). State the rounding convention or print three decimals.

**E12 (figure order).** Fig. 5 is discussed in the text (§4.3 "Depth") before Fig. 4 ("The hypothesis"). Journals number figures in order of first citation.

---

## (3) Overstatements

**O1 (abstract, §1, §2.2, §6 — the position-level dichotomy).** Abstract: error "bounded by $T\varepsilon$, approached when nothing is forgotten, and by $\varepsilon/(1-\delta)$ when every context is forgotten". §1: how much the model forgets "decides whether it accumulates at all". §2.2: "the property that makes it useful puts it in the accumulating class". What is proved: $\delta<1\Rightarrow e(T)\le\varepsilon/(1-\delta)$. What is not proved: that $\delta=1$ (or $\delta_W$ near 1) implies accumulation — Proposition 3 gives $\delta=1$ with $O(1)$ error, and "approached" rests on one 8-state deterministic cycle (`toy_markov_output.json`, where the log–log slope over $[5,60]$ is 0.885, not 1). State the dichotomy as one-directional and the accumulating case as "permitted, and realised by a kernel that never forgets". The §2.2 sentence should carry its own qualifier ("unless the memory is a conserved sector, §2.3") rather than leaving it to the next subsection.

**O2 (abstract, §2.1, §4.3 — the depth class on trained models).** "Over depth, the normalization scheme of a residual network decides whether activations grow exponentially, linearly or not at all." On the trained pre-LN models the measured profile is exponential by the authors' own model comparison (`exp2_gpt2-xl.json` `fits.better_by_aic` = "exponential", `r2_log` 0.985 vs `linear.r2_raw` 0.806; same key in all four pre-LN files), and the paper's explanation — class (C) with a layer-dependent gain — is a structural statement about scale-invariance of the write, not a measurement; for a fixed-depth network "class" has no asymptotic content once $g_l$ varies. The Exp 2 pre-registered rule (fitted ratio $\ge1.02$) tests precisely the statistic the paper then declares uninformative. Report the AIC comparison, say the abstract sentence holds for the flow with constant gain, and say plainly that on trained models the growth curve is consistent with either reading.

**O3 (§4.3 "Position", abstract — Exp 1's negative result).** The pre-registered rules of Exp 1 (commitment TV $\ge3\times$ surface at $T=256$; commitment slope $>-0.2$) fail in all three models (results.md Exp 1 decision table: ratios 0.815, 0.402, 0.687; slopes −0.54 to −0.57). The main text gives the slope and reframes the experiment as "an influence measurement ... not the accumulated error of §2.2"; the failure is stated only in Appendix C. A pre-registered prediction that failed is a result of the paper and belongs in §4.3 and the abstract (which omits Exp 1 entirely).

**O4 (§4.3, Appendix C — Exp 3 "descriptive").** "the fifth experiment (the non-normality decomposition) is descriptive" / "descriptive, no pre-registered rule". results.md Exp 3 contains a "Prediction checks" table for the spec's predictions P1–P3; P1 (pattern-only/no-mask lowest) is "no" at layers 1, 6 and 11; P2 and P3 are mixed. The paper's "does not carry over" is the right conclusion, but the predictions were written down and checked; say so.

**O5 (§5.3 — "three decoders with the same result").** At temperature 0.7, Pythia-160m is 0.694, 0.644, 0.613, 0.537 at $k=1,2,5,10$ (results.md Exp 1″ curves, $n=160$; $k=5$ is 2.9 s.e. above chance; lowtemp − pure on all pairs is $+0.138\pm0.068$ at $k=5$). The main text reports only $k=10$ ("recovers no more at $k=10$") and the pairs-0–4 differences ("at most +0.11, +0.10"). The abstract wisely restricts the chance-by-ten-hops claim to pure and nucleus; §5.3 should not extend it.

**O6 (abstract, §6 — "none of it readably beyond one window-hop").** Pooled $k=2$ is 0.5525, $n=400$: 2.1 s.e. i.i.d., 2.46 by template, 2.72 by template×model (`cluster_se.json` `k=2`). The Fano bound at $k=2$ is 0.008 bit (`fano_bound.json` `pooled_over_models.2`). "Beyond one hop" should be "beyond one to two hops" or "at chance from five hops".

**O7 (§5.1 vs §6).** §5.1: "Proposition 3 and its converse say that a model with long memory ... already has one on the horizon of its memory". §6: the horizon version is "a picture we do not prove". The theorems cover exact non-forgetting only; §5.1 should carry §6's qualifier.

**O8 (§4.3, Depth — "Proposition 1's statement about the state, with the perturbation as a tracer").** Proposition 1 bounds norms; it says nothing about perturbations. The observation that $a_N\|x_0\|/\|x_N\|<1$ is a measurement (`depth_carrier.json` `relative_amplification_r_N`), not a corollary.

**O9 (§2.4).** "This is the precise content of the levels-of-description argument [10, 11]". [10] and [11] supply the general framing (new properties at each level); the statement that "the summed loss ... imposes no conserved quantity at the level of the sequence" is the authors' own and should not be presented as the content of [10, 11].

---

## (4) Judgment items

**J1 (D — strength of the position-level class claim).** Not at the strength the propositions support; see O1 and E2. Concretely: (i) the only theorem is an upper bound; (ii) on the finite window the paper itself derives $\delta_W<1$ for every model, so the object is a mixing time versus a horizon — a continuous quantity; (iii) the inequality $|\delta-\delta_P|\le2\varepsilon$ means the loss *does* reach the class in the supremum, and the thesis survives only because the loss controls an average over training contexts. The paper should say that the "wall" at this level is the gap between average and supremum error — distribution shift on self-generated contexts — and cite that as the mechanism, rather than "class". Note also that Proposition 2 is standard and the paper says so; the novelty claimed is the "division of labour", which is the part that needs the rewrite.

**J2 (D — depth level on trained models).** See O2. Two further points. (a) "later blocks write bigger" is inferred from $\|x_{l+1}\|-\|x_l\|$ (`depth_carrier.json` `increment_by_block`), which is a lower bound on $\|f_l\|$ and grows with alignment as well as with write size; a write of constant norm orthogonal to the stream gives an increment $\approx\|f\|^2/2\|x\|$ that *falls* with depth. The inference needs $\|f_l\|$ itself. (b) GPT-2 XL's raw per-layer ratio is 1.039–1.087 from layer 7 to layer 44, and 1.039–1.072 from layer 7 to layer 32 (`exp2_gpt2-xl.json` `raw_per_layer_ratios`): a near-constant ratio over 38 layers is an exponential profile, whatever the mechanism. The honest statement is that training has arranged $g_l\propto\|x_l\|$ even though the forward map cannot read $\|x_l\|$; that is interesting and should be said, not absorbed.

**J3 (D — what the hypothesis test measures).** The paper does say what it measures: recovery of the committed value from the window $k$ hops after it left, under the model's own generation, with no state outside the window, so the only carrier is the generated text. Good. The inference drawn — "The dynamics do have slow modes — a sense once produced is kept, the subject is kept for a while — so what is missing is not slowness but a slow clock on the *value*" — is not supported: topic persistence for commitments is 0.25–0.34 at $k=1$ and 0.04–0.05 at $k=10$ (pure, results.md Exp 1″ §"Topic persistence"), and recovery excess over chance is 0.05–0.11 at $k=1$ and $\approx0$ at $k=10$; the value and the subject leave on the same clock. The cells that could separate them (on-topic, not restated) have $n=100$ pooled at $k=1$ (acc 0.56) and, at $k\ge5$, $n=1$–$10$ per run at $W=64$ and $8$–$16$ at $W=256$ (`exp1c_conditional.json` `by_run.*.{5,10}.on_topic_not_restated.n`, `W256_by_run.*`). "A sense once produced is kept" rests on lexical $c_k=1.0$ with 47–73 % of trajectories undefined (no sense word at all; results.md ambiguity arm). Either add a control that holds the subject in the window (e.g. a fixed on-topic continuation with the value removed, or conditioning generation on the subject) or restate the conclusion as: the value is not re-encoded once the text that stated it, and usually the subject with it, has left the window.

**J4 (hypothesis test — design ceiling).** With $W=64$ generated tokens per hop at temperature 1 from 160M–1.4B models, the $k=1$ window is text generated while the commitment was visible, and the $k\ge2$ windows are text generated from drifted text. Chance by $k=5$ is close to a foregone conclusion of the design; the paper should say what outcome would have *passed* R2′ (0.65 at $k=10$) in mechanistic terms — a model that restates the value in ≥ 30 % of windows ten hops out — and whether any present model of any size is expected to do that under free sampling. As it stands, "present models carry none of it ... that is the baseline" is correct but the baseline is partly a property of the sampler and horizon.

**J5 (pre-registration and reinterpretation).** Three of four rule-bearing experiments ended with a rule not met (Exp 1 R1/R2; Exp 2 post-LN band by 0.0005; Exp 4 R2), and in each case the paper supplies a reading under which the failure supports the thesis ("influence not accumulated error"; "a fitted ratio above one is not the exponential class"; "not met ... by a different reading than the one registered"). Each reading is arguable; together they weaken the point of pre-registering. A short table in §4.3 (rule, outcome, the registered reading, the post-hoc reading) would let the reader see this at once.

**J6 (Fano bound presentation).** The bound uses the sample accuracy; at $k=1$ per model the accuracies are 0.9–2.0 s.e. above chance, so "0.007–0.037 bit" is noise-dominated (the paper says "within the sampling noise" — good). The pooled 0.025 bit is fine. But the probe is a *binary* comparison between the two slot values, so the bound is on information about $\ell$ *given the pair* — the label alphabet is two by construction. Say so where $H(\ell)=1$ bit is asserted.

**J7 (statistics of the one-hop trace).** The cluster s.e. by template ($G=8$) is the right unit; the paper reports both and the template-clustered $z=3.06$, $p\approx0.018$ on 7 d.f. (consistent with `cluster_se.json` `k=1.cluster_template`). Fine. One caveat worth a sentence: with $G=8$ the between-cluster s.d. is itself poorly estimated.

**J8 (depth experiment, one post-LN model).** The paper says so (§4.3 "Two limits"). But R1 was pre-registered as "every pre-LN $\ge3\times$ the post-LN one" with a single post-LN model trained on different data with a different tokenizer; the rule tests architecture confounded with everything else. The §5.3 toggled-placement experiment is the right fix; until then R1 "met" should not be in the abstract as a finding about normalization.

**J9 (toy: Table 1 construction).** Plateau configurations are formed at $\beta=9$ and the Jacobian is then evaluated at $\beta=0.5$ and $2$, where the configuration is nothing in particular. The "plateau" rows at $\beta\ne9$ measure non-normality at an arbitrary clustered configuration; the $\beta$-dependence down the column is therefore hard to interpret. Say this, or evaluate at $\beta=9$ only.

---

## (5) Citation findings

**C1 ([6], §4.2) — contradicts the audit.** See E3. Fix the sentence to "the mask, which [6] retains, and the value map, which it does not" or correct the audit.

**C2 ([36], §2.2) — claim exceeds the source.** "The objective controls $\varepsilon$, and scaling reduces it, as a power law in model size, data and compute [36]." The audit records the abstract only: "the loss scales as a power-law". [36] says nothing about $\varepsilon$ (a supremum TV); the paper's own next sentence (Pinsker, average KL) is the bridge, and it yields only that the *average* TV falls at most as a power law with half the loss exponent. Write "scaling reduces the loss as a power law [36], hence the average per-step error".

**C3 ([9], §2.2) — supported at abstract level only.** "Bounds of this form are standard [9]". Audit: "Explicit inequalities not seen; cited for the type of bound only." A referee will ask for the theorem. Cite [9] to the specific result that bounds the perturbed distribution by the ergodicity coefficient of the iterated kernel, or cite the corresponding perturbation bound in Seneta's book (already [8]); the audit as it stands does not confirm that either source contains the inequality in the form of Proposition 2.

**C4 ([10, 11], §2.4) — overattribution.** See O9.

**C5 ([13], §3) — acceptable but incomplete.** Residual block = Euler step with depth as time predates [13] (Haber & Ruthotto 2017; E 2017; Lu et al. 2018); [13]'s own introduction credits them. A referee in this community will ask.

**C6 ([7]) — attribution via [8].** Audit: "Part II pages not seen; attribution ... taken from [8]". Acceptable since [8] is co-cited, but App. A cites "[7, 8]" for the contraction property; cite [8] alone for the property and [7] for the name.

**C7 ([14], §3, §4.3) — a discrepancy the paper should mention.** Audit: "[14] ... some Pythia models decrease". The paper measures 1.111 and 1.057 for Pythia-160m/410m and compares only the GPT-2 XL number. One clause noting the disagreement with [14] on Pythia is due.

**C8 ([21], [22], [19], [20], [27], [28], [30]–[37]) — abstract/landing-page level.** Each sentence in the paper stays within what the audit records. No action, except that [19]'s "keep the output inside a target formal language" is the abstract's claim; the audit notes PICARD claims improved validity, not a guarantee — the paper's "conserved exactly in the second" handles this correctly.

**C9 (missing citations a referee would ask for).**
- The §2.2 point that self-generated contexts are off the training distribution is the exposure-bias literature (Bengio et al. 2015 scheduled sampling; Ranzato et al. 2016), not only [12].
- The §4.3 observation that pure sampling drifts and loops at low temperature is the content of [35]; cite it there, not only for the decoder's name.
- The hydrodynamic "conserved densities are the slow modes" statement is also standard in Forster's or Chaikin–Lubensky's textbooks; [4] suffices for JSTAT, but [4] is cited for a sentence ("one transport equation for each conservation law") the audit confirms, so no change.
- No prior work on contraction/Dobrushin bounds for autoregressive LMs is cited or disclaimed. The paper claims "neither [1] nor [6] supplies the class argument"; a referee will ask whether any 2024–26 "LLM as Markov chain" or error-compounding paper does. Position against them or state that a search found none.
- Per the authors' stated policy, no citation is demanded for Pinsker, Fano, Wilson or the commutator measure of non-normality.

---

## (6) Exposition

**X1 (§2.2).** "at $\delta=1$ the class depends on whether the error is confined to a conserved sector (§2.3): the bound $T\varepsilon$ is approached by a kernel that never forgets (Fig. 1a), and the error is $O(1)$ when it does." "When it does" has no clear antecedent (forgets? is confined?). Rewrite.

**X2 (undefined terms).** "full OV" (Appendix C, Exp 3 table) is never expanded; "pre-LN" is used in §3 before the abbreviation is introduced (only "pre-norm" is); "IQR" in Fig. C1 vs "interquartile range" in Fig. 5; "Wilson" interval unnamed in the main text until the decoding paragraph.

**X3 (§4.3, first paragraph).** "Five experiments, two controls (decoder, window length) and two extra arms of the own-dynamics test (size, ambiguity), grouped as depth, position and the hypothesis test; four experiments and both controls carry pre-registered rules..." — unreadable on first pass; a four-row table would replace it.

**X4 (§4.3).** "In the number of §2.3, Fano's inequality turns the accuracies into ..." — "In the number of" is not English; "In the units of §2.3".

**X5 (Fig. 2 caption).** Contains a repository path (`outputs/toy_v2_output.json`); fine for the pack, not for the typeset paper.

**X6 (§4.2 "Robustness").** The sentence containing "$e^{gt}$ against a final norm of $4\times10^4$" is internally confusing ($e^{12}=1.6\times10^5$, not $4\times10^4$; the $4\times10^4$ is the mean token norm at $t=12$ from a start at norm 1). Give the three numbers explicitly: amplification, final mean norm, ratio — per $\beta$ (see E1).

**X7 (§2.1).** "(C) is the pre-norm arrangement" — it is a model of it (unit-norm summands); the real pre-LN write is bounded independently of $\|x\|$ but not by $g$. Say "models".

**X8 (abstract).** "by $\varepsilon/(1-\delta)$ when every context is forgotten at rate $1-\delta$" — $\delta$ is a supremum; "every context is partly forgotten in one step" (as §2.2 says) is the accurate gloss.

**X9 (§4.3 Depth).** "Pythia 160m alone crosses 1 at one interior layer, $\gamma_{11}=1.04$" — correct (`exp4_pythia-160m.json` `g.median[11]` = 1.037) but it follows $\gamma_9=0.83$, $\gamma_{10}=0.97$: the angle grows over the last third of the network and only the final block contracts it. Worth a clause, since "the direction contracts" is in the abstract.

**X10 (Table B2 note).** "Rows for $d=8,32,128$ at $\beta\le3$ omitted (all 6/6, $t_{\rm cons}=6$–14)" — medians are 6–8.5, ranges to 14; say "ranges".

**X11 (Appendix C, Exp 1′).** "$n=80$ commitment and 50 surface trajectories per cell ... binomial standard error at chance 0.056 and 0.071" — good; the main text's "the standard error is 0.06" should say "per model, at chance".

**X12 (title page).** Header says "Draft 8"; file is draft6; the fig. 4 caption cites `fig4_trained_models.py`. Housekeeping before submission.

---

## (7) Numbers checked

Legend: ✓ matches the file at the printed precision; ≈ matches after a rounding convention worth stating; ✗ mismatch (see Errors). File paths relative to `outputs/`.

### Trained models (§4.3, Appendix C) — 92 distinct numbers

| # | Paper statement | File / key | Status |
|---|---|---|---|
| 1 | $a_N$ = 15.5, 74.9, 58.6, 43.2, 2.77 | `trained-models/exp4_*.json` `a.median[-1]`; results.md Exp 4 | ✓ |
| 2 | R1 ratios 5.6–27× | 15.457/2.768 = 5.58; 74.94/2.768 = 27.07 | ✓ |
| 3 | $\gamma_N$ = 0.144, 0.324, 0.732, 0.064, 0.292 | `exp4_*.json` `g.median[-1]` (gpt2-xl 0.0642) | ✓ |
| 4 | spread 5.1 (four models), 11.4 (five) | 0.732/0.144 = 5.08; 0.732/0.0642 = 11.4 | ✓ |
| 5 | $\gamma_{11}$ = 1.04, Pythia-160m only interior >1 | `exp4_pythia-160m.json` `g.median[11]` = 1.037; all other interior < 1 | ✓ |
| 6 | carrier growth 101.6, 178.7, 73.7, 565.8, 8.3 | `depth_carrier.json` `carrier_growth_xN_over_x0` | ✓ |
| 7 | $r_N$ = 0.15, 0.42, 0.80, 0.08, 0.34 | `relative_amplification_r_N` 0.152, 0.419, 0.795, 0.076, 0.335 | ✓ |
| 8 | from block 1: 0.30, 0.59, 1.37, 0.16, 0.43 | `relative_deviation_ratio_from_block1` | ✓ |
| 9 | first block ×4–17 | $\|x_1\|/\|x_0\|$ = 10.9, 13.1, 17.4, 15.3, 4.4 | ✓ |
| 10 | $\|x_0\|$ = 4.7, 0.70, 0.72, 1.5, 2.3; $\|x_1\|$ = 52, 9.2, 13, 22, 10 | `norm_by_layer[0]`, `[1]` | ✓ |
| 11 | GPT-2 increments blocks 2–12: 5.6, 4.4, 5.0, 5.1, 6.9, 9.0, 13.9, 20.4, 32.7, 69.5, 256 | `depth_carrier.json` gpt2 `increment_by_block[1:]` | ✓ |
| 12 | increments relative to stream 0.08 → 1.1 | 4.42/57.33 = 0.077; 256/224.28 = 1.14 | ≈ (block 2 is 0.11; min is block 3) |
| 13 | identity < 0.05 by $l/N\approx$ 0.08–0.33 (pre-LN), 0.8 (post-LN) | `exp4_*.json` `token_identity`: first < 0.05 at rel. depth 0.083, 0.25, 0.333, 0.083; 0.833 | ✓ |
| 14 | fitted ratios 1.149, 1.111, 1.057, 1.059; post-LN 0.9895; median raw 1.007 | `exp2_*.json` `decision.per_layer_ratio`; `middle_layer_raw_ratio.median` | ✓ |
| 15 | GPT-2 XL 1.059 vs 1.045 of [14] | `exp2_gpt2-xl.json` 1.0591 | ✓ |
| 16 | Exp 3 indices 0.099/0.112/0.104/0.087; 0.389/0.423/0.122/0.129; 0.407/0.306/0.533/0.669 | results.md Exp 3 table | ✓ |
| 17 | pattern-only 0.10–0.41, never lowest | 0.0985, 0.3887, 0.4069; P1 "no" ×3 | ✓ |
| 18 | Exp 1 TV table (21 values) and slopes −0.54/−0.57/−0.57/−0.54/−0.56/−0.58 | results.md Exp 1 "Curves"; `exp1_*.json` `*/tv_slope_loglog` | ✓ |
| 19 | $T^{-0.56\pm0.02}$ | mean of six slopes −0.560, range −0.538 to −0.582 | ✓ |
| 20 | unrelated prefixes slope −0.58 to −0.63, TV 0.02–0.03 | `exp1_*.json` `reference.unrelated.median` refit over [8,256]: −0.618, −0.580, −0.626; T=256: 0.0204, 0.0266, 0.0265 | ✓ |
| 21 | in-window label recovery 0.956–0.961 | `exp1_*.json` `commitment/label/binary_argmax_accuracy` | ✓ |
| 22 | Exp 1′ table: 25 commitment accuracies, 15 surface, 10 mention rates | results.md Exp 1′ "Curves over k" | ✓ |
| 23 | $k=1$: 0.55–0.61; $k=2$: 0.50–0.61; $k=5$: 0.48–0.54; $k=10$: 0.48–0.53 | same | ✓ |
| 24 | own 11–17 %, other 3–6 % at $k=10$ | own-mention 0.16, 0.11, 0.17, 0.17, 0.14; other 0.06, 0.05, 0.06, 0.03, 0.05 | ✓ |
| 25 | per-model z 0.9, 1.6, 2.0, 1.8, 2.0; s.e. 0.056, 0.071 | $(acc-0.5)/0.0559$; $\sqrt{0.25/80}$, $\sqrt{0.25/50}$ | ✓ |
| 26 | pooled 0.59 ($n=400$), $z=3.7$; template-clustered 3.1, 6/8 above chance, $p\approx0.02$ (7 d.f.) | `cluster_se.json` `k=1`: 0.5925, 3.7, 3.06, 6; $2\,t_7(3.06)=0.018$ | ✓ |
| 27 | pooled $k=2$ 2.1; $k=5$ −0.2; $k=10$ 0.3 | `cluster_se.json` `z_iid` | ✓ |
| 28 | scale arm $A_1$ = 0.088, 0.113, 0.100, 0.113; within 0.04 by $k=5$ | results.md scale arm | ✓ |
| 29 | ambiguity: first reading 65–87 %, second 24–55 %; lexical 1.0 (one cell 0.75); referential 0.2–0.7 | results.md ambiguity arm, own frac X_A/X_B; c_k | ✓ (whether X_A is "first-mentioned" is not checkable from the listed files) |
| 30 | Fano: 0.57–0.83 (k=0); 0.007–0.037 (k=1); pooled 0.71, 0.025, 0.008, 0.000, 0.000 | `fano_bound.json` `range_over_models`, `pooled_over_models` | ✓ |
| 31 | Exp 1″ table (5 runs × 11 numbers) | results.md Exp 1″ "Curves"/rules | ✓ except topic 0.43 vs 0.42 (value 0.425, E11) |
| 32 | largest nucleus−pure gap 0.10 (gpt2, k=5), 0.05, 0.05; within 1.3 s.e. | results.md "Inputs to the §1 reading"; 0.100/0.079 = 1.27 | ✓ |
| 33 | lowtemp − pure at most +0.11, +0.10 | pairs 0–4: +0.112, +0.100 | ✓ (all pairs: +0.138 at k=5, O5) |
| 34 | commitment k=10 0.49–0.54; CIs within [0.42, 0.61] | 0.494–0.537; CIs 0.417–0.613 | ✗ precision (E5) |
| 35 | topic nucleus 36–43 % vs pure 25–34 %; lowtemp 54–68 %; loops 29–58 % | 0.3625, 0.425, 0.3625; 0.325, 0.25, 0.3375; 0.5375, 0.675; 47/160, 93/160 | ✓ |
| 36 | restated 16–18 % (29, 26, 29 of 160); 0.90, 0.92, 0.83; not 0.58, 0.54, 0.55 | `exp1c_conditional.json` `by_run.*_nucleus.1` | ✓ |
| 37 | pooled 0.88±0.04 (84); 0.56±0.05 (100); 0.55±0.03 (296); not-restated 0.556, n=396, 2.2 s.e. | `pooled_nucleus_k1` | ✓ |
| 38 | lowtemp restated 24–39 %, recovery 0.89–1.00 | 38/160, 63/160; 1.00, 0.889 | ✓ |
| 39 | k=10 not-restated 0.47–0.54 | `by_run.*.10.not_restated.acc` 0.516, 0.492, 0.536, 0.487, 0.474 | ✓ |
| 40 | Exp 1‴ table (6 runs × 11 numbers) | results.md Exp 1‴ "Curves"/rules | ✓ |
| 41 | W256−W64 pure: +0.02/+0.05/+0.08/−0.06; 0.00/−0.05/+0.05/+0.04; +0.06/0.00/−0.05/−0.05 | results.md "Inputs to the §1 reading" (W=256) | ✓ |
| 42 | nucleus: −0.05/+0.01/−0.01/0.00; −0.06/−0.12/−0.02/+0.01; +0.02/−0.04/+0.06/−0.02; 0.12 = 1.6 s.e. | same; −0.125 ± 0.078 | ✓ |
| 43 | largest pure difference 0.08 (0.08, 0.05, 0.06) | same | ✓ |
| 44 | R3′ exception pythia-410m nucleus pairs 0–4, surface 0.38 | rules table, 0.380 | ✓ |
| 45 | restated pure 0.76, 0.82, 0.85; nucleus 0.80, 0.69, 0.73; not 0.55, 0.53, 0.59; 0.57, 0.50, 0.56 | `W256_by_run.*.1` | ✓ |
| 46 | pooled pure 0.81±0.04 (79) vs 0.56±0.03 (401); on/off 0.54±0.05, 0.56±0.03 | `W256_pooled_pure_k1` | ✓ |
| 47 | other restated 0.07–0.15 vs 0.03–0.06 | W256 other-mention k=10: 0.15, 0.11, 0.12, 0.10, 0.11, 0.07; W64: 0.06, 0.05, 0.06, 0.03, 0.04, 0.05 | ✓ |
| 48 | §5.3 restatement 9–18 %, 16–18 %, 24–39 % | mixed run sets | ✗ consistency (E7) |
| 49 | 130 trajectories = 13 × 5 × 2; 160 + 100 per run | Appendix C arithmetic | ✓ |
| 50 | Exp 3 Jacobian 12288 × 12288 | 16 × 768 | ✓ |

### Toy model (§2.2–2.3, §4.2, Appendix B) — 61 distinct numbers

| # | Paper statement | File / key | Status |
|---|---|---|---|
| 1 | $e(10,50,100,400)$ = 0.096, 0.39, 0.62, 0.76 ($\varepsilon=0.01$); 0.049, 0.22, 0.39, 0.77 (0.005) | `toy_markov_output.json` `a_nonmixing_eps*` | ✓ |
| 2 | mixing $\delta$ = 0.636 (0.625); $e(400)$ = 0.0047 (0.0020); bound 0.027 (0.013) | `b_mixing_eps*` 0.6356, 0.6246, 0.00474, 0.00195, 0.0274, 0.0133 | ✓ |
| 3 | conserved: within-sector $\delta$ 0.69, whole 1; $e(400)$ 0.0040, peak 0.0055; mass 0.362544 | `c_conserved_sector_mixing_within` | ✓ |
| 4 | leak: $e(50)$ 0.087, $e(400)$ 0.137; mass 0.500; ×34 | `c_prime_model_breaks_conservation`; 0.1374/0.00404 = 34.0 | ✓ |
| 5 | (U) rate 0.998; (I) 1.000; consensus $t\approx6$, 24 | `toy_v2_output.json` `growth.U_beta1.0.log_slope` 0.9979; `clustering_I.beta1.0/3.0.t_single_cluster` | ✓ |
| 6 | $\beta=6,9$: 3–4 clusters by $t\lesssim10$, then 2–3 | `cluster_count_trace_sampled` (3,3,…,2 / 4,4,3,…) | ✓ |
| 7 | consensus eigenvalue −1.000, two zero modes, non-normality 0, propagator 1.000, $\beta=0.5,2,8$ | `consensus_I.*` | ✓ |
| 8 | $\|F\|\sim10^{-16}$ at antipode | `antipodal_saddle_I.*.residual_|F|` 2.8e-17–3.2e-16 | ✓ |
| 9 | eq. (6) to six digits at $d=3$; unstable dim 2 | `lambda_u_numeric` = `lambda_u_analytic` (0.537883, 0.238406, 0.035972, 0.004945, 0.000671) | ✓ |
| 10 | merge 22, 126, 855 vs 19, 128, 931; $\beta=4$ predicted $6.9\times10^3$ | `metastable_lifetime_I` 22.07, 126.19, 854.66; 19.317, 128.019, 931.232; 6866 | ✓ |
| 11 | clock ratio 4, $2\times10^2$, $8\times10^4$, $3\times10^7$ | $1/[2\sigma(-2\beta)]$ = 4.19, 202, 8.1e4, 3.3e7 | ✓ |
| 12 | Table B1a: 16 (U) rates, 16 (C) slopes, 8 ratios, 8 unstable dims | `toy_v2_dsweep_output.json` `A_growth`, `B_saddle` | ✓ |
| 13 | (U) 0.998–1.000; (C) 0.52–0.98; ratio 1.0000–1.0003; asymmetry ≤ 6e-8 | same; max asymmetry 5.36e-8 | ✓ |
| 14 | Table B1b: mean $|\cos|$ 0.51, 0.30, 0.14, 0.07; no-mask and mask ranges; ratios 4–13, 6–11, 7–19, 13–37 | `C_nonnormality_random_configs`, `D_clustering_I.*.mean_|cos|_t0` | ✓ |
| 15 | $A_{ii}$ = 0.995 at $d=128$, $\beta=9$; consensus 140–226; 31–32 clusters to $t\approx50$ | `toy_v2_cluster_N_output.json` `d128_beta9.0` | ✓ |
| 16 | Table B2: 10 rows (medians, ranges, consensus counts, $t_{\rm cons}$, $A_{ii}$) | same file | ✓ (71, 21 are 70.5, 20.5 — E11) |
| 17 | every $\beta=6$ run at $d=3,8$ at exactly 2 clusters at $t=400$ | `d3_beta6.0`, `d8_beta6.0` `clusters_t400` min=max=2 | ✓ |
| 18 | Table 1: 24 cells mean ± s.d. | `toy_v2_runs_output.json` `A_nonnormality_N12` | ✓ |
| 19 | idealised plateau max 0.0125; mask min 0.042 | `plateau_beta0.5.V=I,nomask.max`; `plateau_beta5.0.V=I,mask.min` 0.0417 | ✓ |
| 20 | Table B3: 12 cells | `B_robustness_Nr10_eps0.001` | ✓ |
| 21 | (U) $2\times10^5$–$7\times10^6$; (C) 8–18; (I) 0.8–8; angular within ×3 at $\beta=1$; (I) max 47 = 18× (C), (U) 61 within 1.3× | means/maxes; 2.37/0.89 = 2.66; 46.6/2.61 = 17.9; 60.8/46.6 = 1.30 | ✓ |
| 22 | (U) relative to stream "about 5" | 2.0e5/3.8e4 = 5.3 at $\beta=1$; 6.6e6/5.5e4 = 121 at $\beta=5$ | ✗ (E1) |
| 23 | Table B4: 7 rows (counts, $\lambda$ ranges, $\lambda\tau$ ranges, censored bounds) | `toy_v2_plateau_eig_output.json` `plateaus` (30 entries: 18 ended, 12 censored) | ✓ |
| 24 | 17 ended > 5 units: 2.3–5.0 (growth 10–150); 12 censored ≤ 0.85; excluded 0.11 | 2.29–5.02; $e^{2.29}$ = 9.9, $e^{5.02}$ = 151; max 0.846; one at 0.11 | ✓ |
| 25 | two-cluster plateaus 139°–178°, sizes 7/25 to 15/17, 1.4–29× eq. (6) | `centroid_angle_deg` 138.7–178.3; `cluster_sizes`; ratio 1.38–28.9; `eq6_two_cluster` 1.2288e-5 = $2\sigma(-12)$ | ✓ |

Totals: 92 trained-model numbers (2 mismatches, both minor: E5, E7), 61 toy numbers (1 substantive mismatch: E1; 2 rounding ties: E11).
