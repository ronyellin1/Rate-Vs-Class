# Citation justification — “Rate, class, and the missing conserved quantity in language models” (Draft 8v, 2026-11-13; [42]–[48] added 2026-12-03/04; [49] added 2026-12-12; [2], [5], [11], [44], [46], [47] to version of record and [38] to its ICLR venue, 2026-12-17)

For a co-author or a referee. One entry per reference: the sentence(s) in the paper that cite it, the source, where in the source the cited claim comes from, and why it is cited. “Read” records what was read in the coordinating chat; nothing remains to be filled; every reference was read at the level its claim requires. The working audit with its actions is `reference-audit.md`.

## [1] P. V. Coveney, S. Succi, "The wall confronting large language models," arXiv:2507.19703 (2025).

**Cited in the paper for:**
- *§1* — “why it meets a wall — the small-exponent argument of [1], the argument from physics of [2]”; “argues intractability from the smallness of the scaling exponents [1]”
- *§2.4* — “the small-exponent argument of [1]”

**Taken from (in the source):** §3 of [1]: the Kaplan et al. fits recast as error ∝ (N/N_c)^(−α), α_P = 0.075, α_D = 0.095, α_C = 0.05, “simply too small to be sustainable”; §4 defines a wall as a sign change of the exponent and calls scaling “wall-free, for now”.

**Why it is cited:** Framing. The paper's thesis — scaling improves the rate within a class and the wall is the class — is stated against the existing scaling-exponent argument; [1] is that argument's current statement.

**Read:** Full text read 2026-11-07 (v2): error ∝ (N/N_c)^(−α), α ≈ 0.05–0.1 from the Kaplan fits, “simply too small to be sustainable”; by their own definition (a sign change of the exponent) scaling is “wall-free, for now”; proposed mechanism: non-Gaussian fluctuations. The phrase “reliability wall” does not occur.

## [2] P. V. Coveney, R. Highfield, "AI needs physics more than physics needs AI," *Front. Phys.* **13**, 1731777 (2026), doi:10.3389/fphy.2025.1731777; arXiv:2512.16344.

**Cited in the paper for:**
- *§1* — “the argument from physics of [2]”
- *§5.3* — “the argument from empirical failure that conservation laws belong in architectures [2]”

**Taken from (in the source):** Full text: the argument that conservation laws and physical structure must be built into architectures, made from the empirical failures of scaled models.

**Why it is cited:** Framing and §5.3 context: an independent route (empirical) to the conclusion the paper reaches from the class argument.

**Read:** Full text read.

## [3] E. T. Jaynes, "Information theory and statistical mechanics," Phys. Rev. 106, 620–630 (1957).

**Cited in the paper for:**
- *§1, eq. (1)* — softmax = Boltzmann distribution with the score as minus the energy: “the maximum-entropy distribution under a single constraint, on the mean score [3]”

**Taken from (in the source):** Jaynes 1957, p. 623: eq. (2-4), p_i = e^(−λ−μ f(x_i)), is the distribution of maximum entropy (2-3) under the single constraint (2-1) on the mean of f; §3: with only ⟨E⟩ known, the maximum-entropy probabilities are “a special case of (2-10), which we recognize as the Boltzmann distribution.”

**Why it is cited:** Definition. Eq. (1) identifies softmax with the Boltzmann distribution (score = minus energy, β = inverse temperature); the max-ent characterisation is what makes the identification exact rather than an analogy.

**Read:** Full text read 2026-11-07 (PDF from Ron): p. 623, eq. (2-4) p_i = e^(−λ−μ f(x_i)) maximises the entropy under the mean constraint (2-1); §3: with only ⟨E⟩ known, the max-ent probabilities are “a special case of (2-10), which we recognize as the Boltzmann distribution.”

## [4] L. P. Kadanoff, P. C. Martin, "Hydrodynamic equations and correlation functions," Ann. Phys. 24, 419–469 (1963).

**Cited in the paper for:**
- *§1* — conserved densities are the slow variables; “one transport equation for each conservation law [4]”
- *§2.3* — the label is the slow mode, “as a conserved density is in [4]”

**Taken from (in the source):** Kadanoff & Martin 1963, reprint: conservation laws as the origin of the hydrodynamic (slow) modes; “one transport equation connected with each differential conservation law”.

**Why it is cited:** Mechanism. The paper's third level (physics) rests on the fact that conserved densities are the slow variables; §2.3 uses it exactly: the label is the one quantity with no relaxation rate.

**Read:** Reprint read: conservation laws as the origin of the hydrodynamic (slow) modes; “one transport equation connected with each differential conservation law.”

## [5] B. Geshkovski, C. Letrouit, Y. Polyanskiy, P. Rigollet, "A mathematical perspective on Transformers," *Bull. Amer. Math. Soc.* **62**(3), 427–479 (2025), doi:10.1090/bull/1863; arXiv:2312.10794 (v5).

**Cited in the paper for:**
- *§1* — “the interacting-particle model of a transformer [5]”
- *§2.1* — projector I − xxᵀ for unit tokens “as in [5]”
- *§3* — depth as time [13, 5]; “the analysis of [5] instead places the state on the sphere and projects the flow”
- *§4.1* — the model used: tokens in ℝᵈ, softmax(β⟨zᵢ,zⱼ⟩)
- *§4.2* — “the two-timescale metastability posed in [5] and proved in [48]”
- *App. A* — “which is why [5] and the code keep tokens on the sphere”
- *App. A and §4.2* (added 2026-12-18) — “This is the equiangular equation of [5, Theorem 6.8 and eq. (6.9), numbering of the arXiv version] at n = 2, derived there for orthogonal initial tokens, γ(0) = 0, so that γ = cos θ stays in [0, 1); here the same symmetry argument is continued to γ < 0, and the equation is used at the antipodal fixed point γ = −1, which that case does not reach.” Source: Theorem 6.8 and eq. (6.9), §6.2 of arXiv v5, read 2026-12-18 — the ODE for the common cosine of n pairwise orthogonal initial tokens; nothing at the antipode. The form of the reduction is theirs; its use at γ = −1, eq. (6), the lifetime law and the merge times are paper 1's.

**Taken from (in the source):** Full text (arXiv v5; version of record Bull. Amer. Math. Soc. 62(3), 427–479, identified 2026-12-17 via the Crossref record of DOI 10.1090/bull/1863; numbering below is arXiv v5's): the interacting-particle model with A_ij = softmax_j(β⟨z_i,z_j⟩), Q=K=V=I; the sphere as an explicit modelling assumption; metastability as Open Problem 1.

**Why it is cited:** Method. §4 computes the paper's minimal model on their system; §2.1 and App. A use their projector and their reason for the sphere; §4.2 names the metastability they list as open.

**Read:** Full text read. Sphere constraint is an explicit modelling assumption; metastability is their Open Problem 1; Q=K=V=I, no MLP/multi-head; no d-vs-n discussion in the abstract.

## [6] H. Li, "Transient reserves, sink dampers, and the failure of eigenvalue reasoning in the attention propagator," arXiv:2607.09279 (2026).

**Cited in the paper for:**
- *§1* — “the closest prior work measures the non-normal transient of trained transformers [6]”
- *§3* — the relevant operator is the propagator, not the spectrum — “also the conclusion of measurements on trained models [6]”
- *§3* — “eigenvalue-based predictions … are wrong by factors of 10⁷ to 10¹¹ [6]”
- *§4.2* — “Of the two, [6] retains the mask (its propagator is the causal attention pattern) and excludes the value map together with normalization”

**Taken from (in the source):** Full text: pseudospectral radius and Kreiss constant of the deflated causal attention propagator; eigenvalue heuristic off by 2.9×10⁷ (GPT-2), 7.4×10⁶ (Pythia-410m), 1.3×10¹¹ (Llama-3-8B); normalization, OV and MLP excluded.

**Why it is cited:** Closest prior work. It measures the non-normal transient on trained models and reaches the same operator-level conclusion (propagator, not spectrum); §4.2 contrasts what it retains (mask, value map) with what normalization excludes.

**Read:** Full text read. Eigenvalue heuristic off by 2.9×10⁷ (GPT-2), 7.4×10⁶ (Pythia-410m), 1.3×10¹¹ (Llama-3-8B); normalization, OV and MLP excluded; no Lyapunov or boundedness argument.

## [7] R. L. Dobrushin, "Central limit theorem for nonstationary Markov chains. I," Teor. Veroyatnost. i Primenen. 1(1), 72–89 (1956); "II," ibid. 1(4) (1956) [English: Theory Probab. Appl. 1(1), 65–80, doi:10.1137/1101006; 1(4), 329–383, doi:10.1137/1101029].

**Cited in the paper for:**
- *§2.2* — “the Dobrushin coefficient of the model's kernel [7, 8]”
- *App. A* — “the defining property of the Dobrushin coefficient [7, 8]”

**Taken from (in the source):** Dobrushin 1956 I–II (English: Theory Probab. Appl. 1(1), 65–80; 1(4), 329–383). Metadata read; the coefficient is attributed to this paper by [8].

**Why it is cited:** Attribution. The Dobrushin coefficient carries his name; the definition and properties used come from [8].

**Read:** Metadata pages read (Part II pages not seen); attribution of the coefficient to this paper taken from [8].

## [8] E. Seneta, "Markov and the creation of Markov chains," in Markov Anniversary Meeting (MAM 2006), eds. A. N. Langville, W. J. Stewart (Boson Books, 2006); and E. Seneta, Non-negative Matrices and Markov Chains, 2nd ed., Springer Series in Statistics (Springer, 1981/2006), doi:10.1007/0-387-32792-4, Definition 4.3 and Theorem 4.7.

**Cited in the paper for:**
- *§2.2* — Dobrushin coefficient [7, 8]
- *App. A* — defining property TV(νQ) ≤ δ(Q)TV(ν) and submultiplicativity [7, 8]
- *App. A, Remark* — finite chain with a single aperiodic closed class converges to one stationary law from every start [8, Theorem 4.7]

**Taken from (in the source):** Seneta, MAM 2006 chapter, full text: τ₁(P) = ½ max_{i,j} Σ_k |p_ik − p_jk|; the characterisation as the supremum of ‖δᵀP‖₁ over zero-sum unit δ; submultiplicativity; attribution to Dobrushin. Seneta's book, p. 127: Definition 4.3 (regular = essential indices form a single aperiodic essential class) and Theorem 4.7 (for a regular chain P^k → 1v′ elementwise, v′ the unique stationary distribution, geometrically fast); Exercise 4.9, p. 134: regularity is also necessary.

**Why it is cited:** Definition and proof ingredients. §2.2 defines δ(Q); App. A uses the contraction property and submultiplicativity in Prop. 2 and the convergence theorem in the Remark.

**Read:** Full text read: τ₁(P) = ½ maxᵢⱼ Σₖ|pᵢₖ − pⱼₖ|, its characterisation as the supremum of ‖δᵀP‖₁ over zero-sum unit δ, submultiplicativity, attribution to Dobrushin [7]. Book read 2026-11-07 (PDF from Ron): Definition 4.3 (p. 127), regular = single essential class, aperiodic; Theorem 4.7 (p. 127), P^k → 1v′ for a regular chain, geometrically fast; Exercise 4.9 (p. 134), regularity is also necessary.

## [9] A. Yu. Mitrophanov, "Sensitivity and convergence of uniformly ergodic Markov chains," J. Appl. Probab. 42(4), 1003–1014 (2005), doi:10.1017/S0021900200001066.

**Cited in the paper for:**
- *§2.2* — “Bounds of this form are standard [9]; we state the simplest”

**Taken from (in the source):** Mitrophanov 2005, abstract: perturbation bounds for uniformly ergodic chains “in terms of the ergodicity coefficient of the iterated transition kernel”.

**Why it is cited:** Placement. Prop. 2 is a bound of a standard type; [9] shows the type exists in the literature. The paper proves its own simplest case in App. A.

**Read:** Abstract read: perturbation bounds “in terms of the ergodicity coefficient of the iterated transition kernel.” Explicit inequalities not seen; cited for the type of bound only.

## [10] P. W. Anderson, "More is different," Science 177, 393–396 (1972).

**Cited in the paper for:**
- *§2.4* — “the levels-of-description argument [10, 11]”

**Taken from (in the source):** Anderson 1972, p. 393: “at each level of complexity entirely new properties appear”; “the ability to reduce everything to simple fundamental laws does not imply the ability to start from those laws and reconstruct the universe.”

**Why it is cited:** Framing of §2.4: the summed loss is global in form but imposes nothing at the sequence level — a levels-of-description statement.

**Read:** Full text read 2026-11-07 (PDF from Ron): p. 393 — “at each level of complexity entirely new properties appear”; “the ability to reduce everything to simple fundamental laws does not imply the ability to start from those laws and reconstruct the universe.”

## [11] D. C. Krakauer, M. Mitchell, J. W. Krakauer, "Large language models and emergence: a complex systems perspective," *Phil. Trans. R. Soc. A* **384**, 20250014 (2026), doi:10.1098/rsta.2025.0014; arXiv:2506.11135.

**Cited in the paper for:**
- *§2.4* — “the levels-of-description argument [10, 11]”

**Taken from (in the source):** Krakauer, Krakauer & Mitchell 2025, abstract: emergence as “more is different” — new higher-level properties with simpler effective variables — applied to the question whether LLMs have emergent intelligence.

**Why it is cited:** Same role as [10], for the LLM literature: the levels argument stated for language models.

**Read:** Abstract read 2026-11-07: emergence as “more is different” (new higher-level properties with simpler effective variables), intelligence as “less is more”; reviews claims of emergent capabilities in LLMs and ways to quantify emergence. arXiv v1 (2025-06-10), no journal-ref.

## [12] S. Ross, J. A. Bagnell, "Efficient reductions for imitation learning," Proc. AISTATS, PMLR 9, 661–668 (2010).

**Cited in the paper for:**
- *§2.2* — self-generated contexts need not be training contexts [12] (average vs supremum)
- *§2.4* — “expected from compounding error in imitation learning [12]”

**Taken from (in the source):** Ross & Bagnell 2010, full text: Theorem 2.1, J(π̂) ≤ J(π*) + εT², tight; the learner “influences the future test inputs (states) upon which it will be tested” and after an error “could end up in new states that were not visited by π*”.

**Why it is cited:** Mechanism at the position level. §2.2: the per-step error is controlled on average over training contexts while the bound needs a supremum over the contexts a model generates for itself; §2.4: compounding error as the reason the model's own mixing time is an empirical question.

**Read:** Full text read 2026-11-07: Theorem 2.1, J(π̂) ≤ J(π*) + εT², tight; the learner “influences the future test inputs (states) upon which it will be tested”; after an error it “could end up in new states that were not visited by π*”.

## [13] R. T. Q. Chen, Y. Rubanova, J. Bettencourt, D. Duvenaud, "Neural ordinary differential equations," Advances in Neural Information Processing Systems 31 (NeurIPS 2018); arXiv:1806.07366.

**Cited in the paper for:**
- *§3* — residual block as the forward-Euler step of a flow with depth as time [13, 5]

**Taken from (in the source):** NeurIPS 2018 proceedings page and arXiv abstract: residual blocks as Euler steps of an ODE; depth as continuous time.

**Why it is cited:** Definition. §3's statement of the residual stream as a flow with depth as time.

**Read:** Proceedings page and arXiv abstract read.

## [14] S. Heimersheim, A. M. Turner, "Residual stream norms grow exponentially over the forward pass," AI Alignment Forum, 7 May 2023.

**Cited in the paper for:**
- *§3* — “roughly 1.045 per layer in GPT-2 XL by one technical note [14], whose favoured explanation is that a normalized sublayer input makes an existing feature hard to cancel and easy to overshadow”
- *§4.3* — “GPT-2 XL at 1.059 against the 1.045 of [14]”

**Taken from (in the source):** The post (AI Alignment Forum, 7 May 2023): “average per-layer growth rate of about 1.045 in GPT2-XL”; the LayerNorm explanation given as the authors' “current favored explanation”, with partial evidence.

**Why it is cited:** Prior measurement, unrefereed and labelled so. §3 reports its number and its hypothesised mechanism; §4.3 compares the paper's own measurement (1.059 for GPT-2 XL) with it.

**Read:** ⚠ Technical report, not refereed. GPT2-XL growth ≈ 1.045/layer over layers 5–41; some Pythia models decrease; mechanism is the authors' hypothesis.

## [15] L. N. Trefethen, A. E. Trefethen, S. C. Reddy, T. A. Driscoll, "Hydrodynamic stability without eigenvalues," Science 261, 578–584 (1993).

**Cited in the paper for:**
- *§3* — “the mechanism of transition to turbulence in shear flows with no unstable eigenvalue [15]”

**Taken from (in the source):** Trefethen, Trefethen, Reddy & Driscoll 1993, abstract p. 578: perturbations “amplified by factors on the order of 10^5 by a linear mechanism even though all the eigenmodes decay monotonically”; Poiseuille transition observed at R ≈ 1000 against the eigenvalue prediction 5772, Couette at R ≈ 350 against eigenvalue stability for all R; the pseudospectrum, eq. (7), as the operator-level reason.

**Why it is cited:** Mechanism. §3's claim that a finite-depth network lives in the transient, where the propagator and not the spectrum decides growth; [15] is the origin of that statement in fluid dynamics.

**Read:** Full text read 2026-11-07 (PDF from Ron): abstract p. 578 — perturbations “amplified by factors on the order of 10^5 by a linear mechanism even though all the eigenmodes decay monotonically”; Poiseuille transition at R ≈ 1000 vs eigenvalue prediction 5772; Couette at R ≈ 350 vs eigenvalue stability for all R; pseudospectra defined (eq. 7).

## [16] G. Kerg, K. Goyette, M. Puelma Touzel, G. Gidel, E. Vorontsov, Y. Bengio, G. Lajoie, "Non-normal recurrent neural network (nnRNN)," NeurIPS 2019; arXiv:1905.12080.

**Cited in the paper for:**
- *§3* — non-normal transient growth “exploited in recurrent networks [16, 17]”
- *§5.2* — unitary/orthogonal networks “proved too rigid and were extended with non-normal structure [16, 17] — a transient, the mechanism of §3, not a landscape”

**Taken from (in the source):** Kerg et al. 2019, full text: orthogonal/unitary recurrence “limited in their expressivity since they are restricted to isometric transformations”; the Schur form split into normal and non-normal parts; “transient dynamics have known computational advantages”; nnRNN “a first step toward a solution to this expressivity problem”.

**Why it is cited:** Instance (§3, §5.2): non-normal transients used on purpose in recurrent networks; the unitary construction found too restrictive and extended with non-normal structure.

**Read:** Full text read 2026-11-07 (arXiv:1905.12080): orthogonal/unitary recurrence “limited in their expressivity since they are restricted to isometric transformations”; Schur form split into normal and non-normal parts; “transient dynamics have known computational advantages”, used on PTB; nnRNN is “a first step toward a solution to this expressivity problem”. No pseudospectra; nothing on dissipation.

## [17] A. E. Orhan, X. Pitkow, "Improved memory in recurrent neural networks with sequential non-normal dynamics," Proc. ICLR 2020; arXiv:1905.13715.

**Cited in the paper for:**
- *§3* — exploited in recurrent networks [16, 17]
- *§5.2* — “extended with non-normal structure [16, 17] — a transient, the mechanism of §3, not a landscape”

**Taken from (in the source):** Orhan & Pitkow 2020, full text: “the crucial property that enables extensive memory in non-normal networks is transient amplification”; orthogonal networks “highly suboptimal” for memory under noise.

**Why it is cited:** Same role as [16], with memory as the measured quantity.

**Read:** Full text read 2026-11-07: “the crucial property that enables extensive memory in non-normal networks is transient amplification”; orthogonal networks “highly suboptimal” for memory under noise; gains do not carry to LSTMs (Table 3). ICLR 2020 page read (iclr.cc, OpenReview ryx1wRNFvB): this paper.

## [18] J. Fernando, G. Guitchounts, "Dynamics of the transformer residual stream: coupling spectral geometry to network topology," arXiv:2605.14258 (2026).

**Cited in the paper for:**
- *§3* — “by per-layer Jacobians, the early layers of the residual stream are strongly non-normal [18]”

**Taken from (in the source):** Fernando & Guitchounts 2026, main text (partial): per-layer Jacobians of the residual stream; early layers strongly non-normal.

**Why it is cited:** Evidence that the non-normality §3 assumes is present in trained transformers' early layers.

**Read:** Main text read (partial). Per-layer Jacobians; non-normal early layers; no stability or conservation analysis.

## [19] T. Scholak, N. Schucher, D. Bahdanau, "PICARD: Parsing incrementally for constrained auto-regressive decoding from language models," Proc. EMNLP 2021, 9895–9901, doi:10.18653/v1/2021.emnlp-main.779; arXiv:2109.05093.

**Cited in the paper for:**
- *§5.1* — “PICARD rejects inadmissible tokens at each step so that the output stays inside a target formal language [19]”

**Taken from (in the source):** PICARD, arXiv page and Anthology page: “rejecting inadmissible tokens at each decoding step”; improved validity claimed, not a formal guarantee.

**Why it is cited:** Instance of Prop. 3 in operation (§5.1): a parser state as an exactly conserved label imposed at decoding, the model's distribution reweighted within the sector.

**Read:** arXiv page read (“Accepted to EMNLP 2021”): “rejecting inadmissible tokens at each decoding step”; the abstract claims improved validity, not a formal guarantee.

## [20] S. Geng, M. Josifoski, M. Peyrard, R. West, "Grammar-constrained decoding for structured NLP tasks without finetuning," Proc. EMNLP 2023 (main), ACL Anthology 2023.emnlp-main.674; arXiv:2305.13971.

**Cited in the paper for:**
- *§5.1* — “grammar-constrained decoding guarantees a given grammar without fine-tuning [20]”

**Taken from (in the source):** Geng et al. 2023, abstract and Anthology listing: “guaranteeing that the output follows a given structure” without fine-tuning.

**Why it is cited:** Same role as [19], with the guarantee stated by the authors.

**Read:** arXiv abstract and Anthology listing read: “guaranteeing that the output follows a given structure.”

## [21] B. Z. Li, M. Nye, J. Andreas, "Implicit representations of meaning in neural language models," Proc. ACL-IJCNLP 2021, 1813–1827, doi:10.18653/v1/2021.acl-long.143.

**Cited in the paper for:**
- *§5.1* — “pretrained transformers carry linearly readable representations of entity states that update as a discourse proceeds [21]”

**Taken from (in the source):** Li, Nye & Andreas 2021, Anthology page: BART and T5 carry linearly readable representations of entity states that update across a discourse.

**Why it is cited:** Instance of a learned, approximately conserved label (§5.1): entity state carried in the representation.

**Read:** Anthology page read: BART and T5 carry linearly readable representations of entity states that update across a discourse.

## [22] N. Kim, S. Schuster, "Entity tracking in language models," Proc. ACL 2023, 3835–3855, doi:10.18653/v1/2023.acl-long.213.

**Cited in the paper for:**
- *§5.1* — “among the models tested in [22] only those pretrained on large amounts of code tracked entity state through a sequence of operations”

**Taken from (in the source):** Kim & Schuster 2023, Anthology page: among the models tested, only GPT-3.5 (code-pretrained) tracked entity state through operation sequences; Flan-T5 and GPT-3 did not; fine-tuned T5 can.

**Why it is cited:** The limit of [21]'s instance: tracking is present only in some models — a quasi-conserved quantity with no guarantee against leak.

**Read:** Anthology page read: among the models tested, only GPT-3.5 (code-pretrained) tracked entity state through operation sequences; Flan-T5 and GPT-3 did not; finetuned T5 can.

## [23] M. Arjovsky, A. Shah, Y. Bengio, "Unitary evolution recurrent neural networks," ICML 2016; arXiv:1511.06464.

**Cited in the paper for:**
- *§5.2* — “Unitary recurrent networks make the recurrent matrix norm-preserving by construction [23] — an invariant.”

**Taken from (in the source):** Arjovsky, Shah & Bengio 2016, full text: “orthogonal matrices have the property that they preserve norm” (§2); the unitary recurrent matrix is norm-preserving; the modReLU can rescale.

**Why it is cited:** Instance of an invariant imposed by construction (§5.2): a norm-preserving recurrent map.

**Read:** Full text read 2026-11-07: “orthogonal matrices have the property that they preserve norm” (§2); the unitary recurrent matrix is norm-preserving; the modReLU nonlinearity can rescale, so the full update is not exactly norm-preserving. Expressivity is not discussed as a limit.

## [24] H. Ramsauer et al., "Hopfield networks is all you need," Proc. ICLR 2021; arXiv:2008.02217 (v3).

**Cited in the paper for:**
- *§5.2* — “an energy bounded below and decreasing under the update, one step of which equals transformer attention [24]”

**Taken from (in the source):** Ramsauer et al. 2021, full text: energy bounded by an explicit quadratic norm term; global convergence; one update step equals transformer attention.

**Why it is cited:** Instance of a landscape imposed by hand (§5.2): attention as one step of an energy-decreasing update.

**Read:** Full text read. Energy bounded by an explicit quadratic norm term; global convergence; one update equals transformer attention.

## [25] B. Hoover et al., "Energy Transformer," NeurIPS 2023, doi:10.52202/075280-1197; arXiv:2302.07253.

**Cited in the paper for:**
- *§5.2* — “the Energy Transformer minimises an engineered token energy [25]”

**Taken from (in the source):** Hoover et al. 2023, full text: energy = attention term + Hopfield term (eqs. 3, 5); token updates are its negative gradient (eq. 6); “engineered for the problem of interest”.

**Why it is cited:** Same role as [24]: an engineered token energy minimised by the forward pass.

**Read:** Full text read 2026-11-07: energy = attention term + Hopfield term (eqs. 3, 5); token updates are its negative gradient (eq. 6); “engineered for the problem of interest”; energy decrease shown conditionally, fixed point asserted.

## [26] M. Sclar, Y. Choi, Y. Tsvetkov, A. Suhr, "Quantifying language models' sensitivity to spurious features in prompt design," ICLR 2024; arXiv:2310.11324.

**Cited in the paper for:**
- *§5.3* — “the swings of up to tens of points under meaning-preserving changes of prompt format [26]”

**Taken from (in the source):** Sclar et al. 2024, full text: “meaning-preserving design choices: prompt formatting”; “up to 76 accuracy points” of variation; median spreads ~6–10 points.

**Why it is cited:** Limit stated in §5.3: an invariant does not by itself remove input sensitivity to meaning-preserving changes — that is a landscape question.

**Read:** Full text read 2026-11-07: “meaning-preserving design choices: prompt formatting”; “up to 76 accuracy points” (LLaMA-2-13B); median spreads ~6–10 points; models LLaMA-2 7B/13B/70B, Falcon-7B, GPT-3.5.

## [27] A. Dawid, Y. LeCun, "Introduction to latent variable energy-based models: a path toward autonomous machine intelligence," J. Stat. Mech. 2024, 104011 (2024), doi:10.1088/1742-5468/ad292b; arXiv:2306.02572.

**Cited in the paper for:**
- *§5.3* — “an energy-based world-model programme [27]”

**Taken from (in the source):** Dawid & LeCun 2024, abstract (arXiv copy): energy-based and latent-variable models combined in H-JEPA as the core of LeCun's architecture for autonomous intelligence on learned world models.

**Why it is cited:** §5.3: an independent programme reaching a related conclusion (energy-based world models) from other premises; a JSTAT paper.

**Read:** 2026-11-07: Crossref metadata confirmed — “Introduction to latent variable energy-based models: a path toward autonomous machine intelligence”, J. Stat. Mech. 2024(10), 104011. Abstract read on the arXiv version (2306.02572): energy-based and latent-variable models combined in H-JEPA as the core of LeCun's proposed architecture for autonomous intelligence, built on learned world models. The IOP page is closed to this chat.

## [28] D. Kunin, J. Sagastuy-Brena, S. Ganguli, D. L. K. Yamins, H. Tanaka, "Neural mechanics: symmetry and broken conservation laws in deep learning dynamics," Proc. ICLR 2021; arXiv:2012.04728.

**Cited in the paper for:**
- *§5.3* — “a Noether treatment of training dynamics in the continuous-time limit [28]”

**Taken from (in the source):** Kunin et al. 2021, ICLR page; abstract not yet recorded. Cited as: symmetries of the loss give conservation laws of gradient-flow training, broken at finite learning rate.

**Why it is cited:** §5.3: a Noether treatment of training dynamics — related in method, different in object (training, not inference).

**Read:** Abstract read 2026-11-07: architectural symmetries give conservation laws in the continuous-time limit of SGD, “analogous to Noether's theorem”; finite learning rates “can actually break these symmetry induced conservation laws”. Training, not inference.

## [29] B. J. Hoskins, M. E. McIntyre, A. W. Robertson, "On the use and significance of isentropic potential vorticity maps," Q. J. R. Meteorol. Soc. 111, 877–946 (1985).

**Cited in the paper for:**
- *§5.1* — PV conserved following each parcel in adiabatic, frictionless flow; invertibility under a balance condition; heating and friction break the conservation

**Taken from (in the source):** Hoskins, McIntyre & Robertson 1985, full text: Ertel's theorem — PV conserved following the motion for adiabatic, frictionless flow; under a suitable balance condition the PV distribution determines the other fields (invertibility). The symmetry origin of PV conservation is disputed (Charron & Zadra) and is not cited.

**Why it is cited:** The physical analogue in §5.1: conservation following the state (Prop. 3) and the long-run state as a function of the label alone (Corollary), with heating and friction as the leak.

**Read:** Full text read: Ertel's theorem for adiabatic, frictionless motion; PV “under a suitable balance condition” suffices to deduce the other fields (invertibility). NOT cited for a symmetry origin of PV conservation (disputed; Charron & Zadra, arXiv:1802.06115, abstract read).

## [30] A. Radford, J. Wu, R. Child, D. Luan, D. Amodei, I. Sutskever, "Language models are unsupervised multitask learners," OpenAI technical report (2019).

**Cited in the paper for:**
- *§4.3* — “GPT-2 small and XL [30]”

**Taken from (in the source):** GPT-2 report, first page: four models, ~117M to 1.5B parameters; the largest is GPT-2.

**Why it is cited:** Model source for §4.3 (GPT-2 small and XL).

**Read:** First page read: four models from ~117M to 1.5B parameters; the largest is GPT-2.

## [31] S. Biderman, H. Schoelkopf, Q. Anthony et al., "Pythia: a suite for analyzing large language models across training and scaling," Proc. ICML 2023, PMLR 202, 2397–2430; arXiv:2304.01373.

**Cited in the paper for:**
- *§4.3* — “the Pythia suite at 160m, 410m, 1b and 1.4b [31] — same data, same order, same architecture, only size differs”

**Taken from (in the source):** Biderman et al. 2023, PMLR page and abstract: 16 models, 70M–12B, “all trained on public data seen in the exact same order”.

**Why it is cited:** Model source for §4.3's scale arm: same data and order, only size differs — what makes the size comparison clean.

**Read:** Abstract read: 16 models, 70M–12B, “trained on public data seen in the exact same order.”

## [32] A. Radford, K. Narasimhan, T. Salimans, I. Sutskever, "Improving language understanding by generative pre-training," OpenAI (2018).

**Cited in the paper for:**
- *§4.3* — “GPT-1 as distributed [32], whose residual stream is renormalized after every block (post-LN)”
- *App. C* — “The GPT-1 post-LN placement is a property of the distributed model, not stated in [32].”

**Taken from (in the source):** GPT-1 report, first page: 12-layer decoder-only transformer; LayerNorm placement not stated — post-LN is a property of the distributed model (openai-gpt), noted in App. C.

**Why it is cited:** Model source for §4.3's post-LN contrast.

**Read:** First page read: 12-layer decoder-only transformer; the paper does not state the LayerNorm placement — post-LN is a property of the distributed model (openai-gpt).

## [33] A. Vaswani et al., "Attention is all you need," Advances in Neural Information Processing Systems 30 (NIPS 2017); arXiv:1706.03762.

**Cited in the paper for:**
- *§1, eq. (1)* — “in attention [33], the dot product of a query with a key”

**Taken from (in the source):** Vaswani et al. 2017, abstract: the Transformer, “based solely on attention mechanisms”.

**Why it is cited:** Definition: the architecture whose attention eq. (1) describes and whose block eq. (4) describes.

**Read:** arXiv page read 2026-11-07: the Transformer, “based solely on attention mechanisms”. NeurIPS proceedings page read 2026-11-07: Advances in Neural Information Processing Systems 30 (NIPS 2017).

## [34] R. Xiong et al., "On layer normalization in the Transformer architecture," Proc. ICML 2020; arXiv:2002.04745.

**Cited in the paper for:**
- *§3* — “Layer normalization [37] maps a vector to a fixed norm … and the pre-norm update [34] is”

**Taken from (in the source):** Xiong et al. 2020, abstract: the post-LN (original) and pre-LN placements of layer normalization; “the location of layer normalization matters”.

**Why it is cited:** The pre-/post-LN distinction that the depth experiment (§4.3, Exp 4) contrasts.

**Read:** arXiv page read 2026-11-07 (“Published on ICML 2020”): post-LN vs pre-LN placement; “the location of layer normalization matters”; pre-LN gradients well-behaved at initialization.

## [35] A. Holtzman, J. Buys, L. Du, M. Forbes, Y. Choi, "The curious case of neural text degeneration," Proc. ICLR 2020; arXiv:1904.09751.

**Cited in the paper for:**
- *§4.3* — “repeated with nucleus sampling [35]”

**Taken from (in the source):** Holtzman et al. 2020, abstract: nucleus sampling, “dynamic nucleus of the probability distribution”, truncating the tail.

**Why it is cited:** The decoder used as the control in §4.3 (Exp 1″).

**Read:** arXiv page read 2026-11-07: introduces nucleus sampling, “dynamic nucleus of the probability distribution”, truncating the tail. ICLR 2020 page read 2026-11-07 (iclr.cc/virtual/2020/poster/1428).

## [36] J. Kaplan et al., "Scaling laws for neural language models," arXiv:2001.08361 (2020).

**Cited in the paper for:**
- *§2.2* — “scaling reduces it, as a power law in model size, data and compute [36]”

**Taken from (in the source):** Kaplan et al. 2020, abstract: “the loss scales as a power-law with model size, dataset size, and the amount of compute used for training”.

**Why it is cited:** The scaling-law statement behind “scaling reduces ε” (§2.2) and the paper's use of the word scaling.

**Read:** arXiv page read 2026-11-07: “the loss scales as a power-law with model size, dataset size, and the amount of compute used for training”; exponent values not in the abstract.

## [37] J. L. Ba, J. R. Kiros, G. E. Hinton, "Layer normalization," arXiv:1607.06450 (2016).

**Cited in the paper for:**
- *§3* — “Layer normalization [37] maps a vector to a fixed norm”

**Taken from (in the source):** Ba, Kiros & Hinton 2016, abstract: statistics from the summed inputs within a layer, one case at a time.

**Why it is cited:** Definition: the normalization whose fixed-norm property §3 uses.

**Read:** arXiv page read 2026-11-07: normalization statistics from the summed inputs within a layer for a single case; “performs exactly the same computation at training and test times”; no venue on the page.

## [38] M. Ranzato, S. Chopra, M. Auli, W. Zaremba, "Sequence level training with recurrent neural networks," *Proc. ICLR 2016* (conference track); arXiv:1511.06732 (v7).

**Cited in the paper for:**
- *§2.2* — “the mismatch between next-word training and whole-sequence generation that makes generation brittle [38]”

**Taken from (in the source):** Ranzato et al. 2016, abstract: next-word training against whole-sequence generation; “this discrepancy makes generation brittle, as errors may accumulate along the way”.

**Why it is cited:** §2.2: the language-model statement of the training/generation mismatch behind the average-versus-supremum gap.

**Read:** arXiv page read 2026-11-07: next-word training vs whole-sequence generation — “This discrepancy makes generation brittle, as errors may accumulate along the way”; sequence-level training proposed; no venue on the page; “exposure bias” not in the abstract.

## [39] W. E, "A proposal on machine learning via dynamical systems," Commun. Math. Stat. 5, 1–11 (2017), doi:10.1007/s40304-017-0103-z.

**Cited in the paper for:**
- *§3* — “the forward-Euler step of a flow ẋ = f(x, t) with depth as time [39–41, 13, 5]”

**Taken from (in the source):** E 2017, abstract: continuous dynamical systems as models of the nonlinear functions of machine learning; the connection with deep learning.

**Why it is cited:** §3: the dynamical-systems view of a deep network, which eq. (3) adopts; one of the three works that precede [13].

**Read:** Abstract read 2026-11-11 (Springer page; volume and pages from Crossref): “using continuous dynamical systems to model general high-dimensional nonlinear functions used in machine learning … the connection with deep learning”.

## [40] E. Haber, L. Ruthotto, "Stable architectures for deep neural networks," Inverse Problems 34, 014004 (2018), doi:10.1088/1361-6420/aa9a90; arXiv:1705.03341.

**Cited in the paper for:**
- *§3* — “the forward-Euler step of a flow ẋ = f(x, t) with depth as time [39–41, 13, 5]”

**Taken from (in the source):** Haber & Ruthotto 2018, abstract: deep learning as parameter estimation of a nonlinear dynamical system; gradient stability as stability of the discrete ODE.

**Why it is cited:** §3: the residual network as a discretised ODE; precedes [13].

**Read:** Abstract read 2026-11-11 (arXiv page; journal, volume and article number from Crossref): “interpretation of deep learning as a parameter estimation problem of nonlinear dynamical systems”; exploding/vanishing gradients related to “the stability of the discrete ODE”.

## [41] Y. Lu, A. Zhong, Q. Li, B. Dong, “Beyond finite layer neural networks: bridging deep architectures and numerical differential equations,” Proc. 35th ICML, PMLR 80, 3276–3285 (2018).

**Cited in the paper for:**
- *§3* — “the forward-Euler step of a flow ẋ = f(x, t) with depth as time [39–41, 13, 5]”

**Taken from (in the source):** Lu et al. 2018, abstract: ResNet and related architectures as numerical discretisations of differential equations.

**Why it is cited:** §3: the most direct statement that a residual block is a discretisation step; precedes [13].

**Read:** Abstract read 2026-11-11 (PMLR page): ResNet and related networks “can be interpreted as different numerical discretizations of differential equations”.

## [42] P. Cao, X. Zhang, J. Tang, X. Li, S. Li, Q. Pei, "Separating stream stability from long-term recall in language models," arXiv:2609.07282 (2026).

**Cited in the paper for:**
- *§5.3* — “The same separation is measured on a fixed stream in [42]: under attention-sink streaming, generation stays stable over inputs of 128K tokens while a binding that has left the cache is recalled at chance from two cache-lengths on, and a recurrent state or a retrieval store extends the horizon of access — which [42] distinguishes from the horizon of stability; doubling the cache, they report, moves the loss in tokens and not in windows, as §4.3 finds at W = 256. The test of §4.3 differs in that the stream is the model’s own continuation, so the store includes its own restatement.”

**Taken from (in the source):** Cao et al. 2026, §2.1 (the three horizons), §4.1–4.3 and Tables 1–3 (recall inside and outside the cache; recurrent and retrieval variants), §4.5 and Table 3 (cache 2W: 91% at lag 2W against 26%; “doubling W shifts the recall cliff from 1W to 2W in absolute tokens while leaving the cliff at approximately one normalized cache window” — hence “they report”), abstract (128K-token streams).

**Why it is cited:** Prior work (September 2026) measuring the same separation — stable generation is not retained content; nothing outside the cache is recovered — on a fixed stream. The sentence places it and states the difference: paper 1’s test is the model’s own continuation, where the model’s restatement is part of the store. Their numbers are not quoted because their tables and text disagree in places and the model is unnamed.

**Read:** Abstract read 2026-12-03 (arXiv page: v1, cs.CL, submitted 7 Sep 2026, no venue) and full text (PDF, page extraction): three horizons — stability (excess loss bounded), access (a past token can still change the output), utility; one unnamed pretrained decoder, W = 2,048, 500 examples per lag, lags 0.25W–8W, four-way recall, chance 25%; in-cache 97–98%, window-only and attention-sink 26% at 2W / 25% at 8W, recurrent 70% / 46%, sink + retrieval 89% / 78%. Table/text mismatches (25 vs 26 at 2W; Table 2 recurrent horizon 2W at a ≥75% threshold vs 70% in text). Fixed stream; own continuation never stated.

*Finding:* Proposed by the paper-2 planning chat 2026-12-03 as prior work close to the “storage, not memory” finding; approved by Ron the same day. Cited for the separation of horizons, not for its numbers.

## [43] H. W. Lin, M. Tegmark, "Criticality in formal languages and statistical physics," *Entropy* **19**, 299 (2017); arXiv:1606.06737.

**Cited in the paper for:**
- *§2.3* — “The two-point mutual information of a Markov chain has the same structure [43]: for an irreducible aperiodic chain it decays exponentially at a rate set by the second eigenvalue, and for a reducible chain it is a decaying part plus the constant H(Z), Z the class label — the converse Remark, in the mutual-information measure.”

**Taken from (in the source):** Sec. II, Theorem 1; Appendix B.2, eq. (B8); Appendix B.3; Theorem 2.

**Why it is cited:** The mutual-information form of the converse Remark (closed classes or period ≥ 2 ⇔ the coefficient stays 1): a constant floor H(Z) from the class label and an exponentially decaying remainder. §2.3 already uses I(ℓ; X_T); the sentence names the published counterpart and keeps our statement as ours.

**Read:** arXiv page (v3; DOI 10.3390/e19070299; published title differs from the arXiv v1 title) and PDF, 2026-12-03: Sec. II Theorem 1 — irreducible aperiodic chain, two-point mutual information decays exponentially with timescale log(1/|λ2|); App. B.2 eq. (B8) I(X,Y) = I(X,Y|Z) + H(Z), Z the partition label (“topological order”); B.3 periodic case, same form; Theorem 2 / B.6 hidden Markov models. Footnote: “Published in Entropy, 19, 299 (2017)”.

*Finding:* The converse Remark of §2.3 in the mutual-information measure; cited as the counterpart, not as the source. Proposed by the paper-2 chat; approved by Ron 2026-12-03.


## [44] T. He, J. Zhang, Z. Zhou, J. Glass, "Exposure bias versus self-recovery: are distortions really incremental for autoregressive text generation?," *Proc. EMNLP 2021*, 5087–5102, doi:10.18653/v1/2021.emnlp-main.415; arXiv:1905.10617.

**Cited in the paper for:**
- *§2.4* — “Measured on the quality of the text, the mismatch is small and does not grow with the length of the prefix, and generation recovers from a corrupted prefix within a few tens of tokens [44]: the surface mixes, as §2.2 says it must on a finite window. What §4.3 measures is whether a stated fact survives that mixing.”

**Taken from (in the source):** Abstract; §4 (Table 1); §6.2 (Fig. 3); §8.

**Why it is cited:** §2.4 cites [38] for the train/generate mismatch; this paper reports the mismatch small on text-quality measures and not growing with prefix length, with recovery from a corrupted prefix. In the terms of §2.2 that is δ_W < 1 — the surface relaxes — and it is consistent with, not against, the measurement of §4.3, which asks what survives the relaxation. Pre-empting the objection costs one sentence.

**Read:** arXiv page (v10, 6 Sep 2021; PDF marked “Preprint”) and PDF, 2026-12-03 (version of record EMNLP 2021, ACL Anthology 2021.emnlp-main.415, seen 2026-12-17; section numbers below are those of arXiv v10): Transformer-XL (16 layers) on half of WikiText-103 and a 3-layer LSTM; EB-M (BLEU/NIST/METEOR ratio, data vs model prefixes), EB-C (TV/JS of next-word distributions); prefixes 20–60 tokens (to 100–120), generations of 20; abstract and §8: distortion “limited”, “does not seem to be incremental”, gap “not enlarged as prefix length grows”; §4 Table 1 and §6.2 Fig. 3: shuffled or random prefixes still give coherent text, EB-M_gap falls as the generated gap grows (“self-recovery”). No metric measures retention of a specific fact.

*Finding:* The objection a referee would raise against §2.2/§2.4, turned into what it is: the surface mixing of a finite-window chain. Raised by the paper-2 chat; approved by Ron 2026-12-03.


## [45] J. Kim, B. Lee, C. Park, Y. Oh, B. Kim, T. Yoo, S. Shin, D. Han, J. Shin, K. M. Yoo, "Peri-LN: Revisiting normalization layer in the Transformer architecture," *Proc. ICML 2025*, PMLR 267; arXiv:2502.02732.

**Cited in the paper for:**
- *§5.3* — “for the growth of the state itself that comparison exists at 400M–3.2B parameters [45], hidden-state magnitude growing with depth under pre-LN and flat under post-LN over five seeds, though at a much worse post-LN loss, so not at matched loss; what remains is the perturbation followed through depth with the readout separated from the norm”

**Taken from (in the source):** §4.1–4.2, Table 1; §5.1, Fig. 6 (Figs 14–15); §3.2.

**Why it is cited:** Paper 1 promised a placement-toggled training run “which would attribute the state-bound effect to the placement alone”. For the state’s growth that run exists (same architecture, placement toggled, five seeds, 400M–3.2B). Citing it narrows the promise to the measurement not in the literature — the perturbation followed through depth with angle separated from norm — and records that their comparison is not at matched loss.

**Read:** arXiv page (v3, 6 Jun 2025) and PDF (header: Proceedings of the 42nd ICML, PMLR 267, 2025), 2026-12-03: Post-, Pre-, Peri-LN at 400M / 1.5B / 3.2B on 30B tokens, five seeds (§4.1, Tables 1–4; Post-LN at a lower learning rate, §4.2, App. E.1); §5.1 Fig. 6 (Figs 14–15): pre-LN hidden-state magnitude and variance “grow exponentially after the residual addition”, post-LN “maintains stable hidden state magnitudes and variances”; Table 1 C4 loss Post-LN 7.46 / 5.38 / 4.43 vs Pre-LN 3.43 / 3.29 / 3.20; §3.2 cites prior work for linear variance growth under pre-LN at initialization; no theorem on variance growth.

*Finding:* The controlled placement comparison for the growth of the state exists at scale; the §5.3 promise is narrowed to what it does not contain — the perturbation through depth with the readout separated from the norm. Proposed by the paper-2 chat; approved by Ron 2026-12-03.

## [46] N. Karagodin, Y. Polyanskiy, P. Rigollet, "Clustering in causal attention masking," *Advances in Neural Information Processing Systems* **37** (NeurIPS 2024), doi:10.52202/079017-3673; arXiv:2411.04990.

**Cited in the paper for:**
- *§4.2* — “For the causally masked flow with V = I, [46] prove convergence of almost every start to the first token’s position, for any Q, K and β, and note that the collapse is seldom seen numerically because clustered states persist; their proof identifies the antipodal two-cluster state as unstable, with d − 1 positive eigenvalues given by the attention weight between antipodal points. Eq. (6) below is that eigenvalue in closed form for the unmasked flow, with its lifetime law and the measured merge times.”

**Taken from (in the source):** §1; §2; Theorem 4.1 and its proof (App. B.2); §5–6.

**Why it is cited:** §4.2 reports the two-timescale metastability posed in [5] and proved in [48], and gives the antipodal saddle’s escape rate in closed form. The nearest published treatment of the masked flow proves the collapse, observes the persistence, and finds the antipodal state unstable with d − 1 positive eigenvalues equal to the cross weight — the same object. Naming it places eq. (6) correctly: the closed form and the lifetime law are the addition.

**Read:** arXiv page (v2, 10 Nov 2024) and PDF, 2026-12-03 (version of record NeurIPS 2024, proceedings page seen 2026-12-17; the frozen-token theorem is 5.1 in the proceedings version per the paper-2 chat, 5.2 in arXiv v2 as cited below): §2 model (sphere, causal mask, softmax with β, V = I in Thm 4.1); Theorem 4.1 / App. B.2 — almost every start converges to x_1(0) for any Q, K, β; §1 “seldom observed numerically”, §5 clusters persist to t = 500 (Fig. 2); no lifetime or escape-rate formula (§6: “falls short of proving meta-stable clustering”); App. B.2: d − 1 real positive eigenvalues w(ξ, −ξ) at the antipodal configuration; §5.2 / Thm 5.2 frozen tokens, β ≳ log N.

*Finding:* The published treatment of the causal-mask flow, from the group of [5]; its instability argument at the antipodal state is the qualitative form of eq. (6) and of the d − 1 unstable directions. Paper 1 adds the closed form, the lifetime law and the measured merge times. Proposed by the paper-2 chat; approved by Ron 2026-12-04.


## [47] C. Altafini, "Multistability of self-attention dynamics in Transformers," *IEEE Trans. Automat. Control* **71**(10), 6582–6595 (2026), doi:10.1109/TAC.2026.3687461; arXiv:2511.11553 (lemma numbering cited follows the arXiv version).

**Cited in the paper for:**
- *§4.2* — “That is for the flow of eq. (2), whose value map is the identity; with a symmetric value map that has a simple dominant direction, the two-cluster state aligned with it can be asymptotically stable [47], a case not treated here.”

- *§4.2, after eq. (6)* — “At g = 1, 2σ(−2β) = 1 − tanh β: the identity-value, equal-cluster case of the two-cluster spectrum in [47, Lemma 10], stated there for a value map with a simple dominant eigenvalue; the formula holds for the identity (`altafini_check.py`).”

**Taken from (in the source):** Assumption 1 (§4); Theorem 2 and Lemma 10 (§5.2); Lemma 4 (§4.2). Lemma 10’s special case checked directly (`code/altafini_check.py`, 2026-12-04): λ_j − λ_k tanh β is a tangent-Jacobian eigenvalue at the equal-cluster state for diagonal V, and at V = I it is 2σ(−2β) with multiplicity d − 1.

**Why it is cited:** §4.2 says a few-cluster state is a saddle. That is proved and measured for eq. (2) with the identity value map; this paper shows the two-cluster state can be asymptotically stable when the value map has a simple dominant direction. Without the clause a reader who knows it would read the saddle statement as general.

**Read:** arXiv page (v1, 14 Nov 2025, cs.LG) and PDF, 2026-12-03 (version of record IEEE Trans. Automat. Control 71(10), 6582–6595, IEEE Xplore page seen 2026-12-17; journal text paywalled, not read; lemma numbers are those of arXiv v1): §2 eq. (1) (unit tokens, tangent projection, general Q, K, no mask); Assumption 1 (V symmetric, simple positive dominant eigenvalue; V = I excluded); equilibrium classes §4.1/§5.1; Theorem 2 and Lemma 10 (bipartite consensus asymptotically stable under conditions on group sizes and spectrum); Examples 1(c), 3; Lemma 4 (uniform attention: bipartite states unstable; eigenvalues vanish for equal groups, not addressed).

*Finding:* Closes a gap: paper 1’s “a saddle” holds for V = I; with a dominant value direction the aligned two-cluster state can be stable. The clause states the condition. Proposed by the paper-2 chat; approved by Ron 2026-12-04.

## [48] B. Geshkovski, H. Koubbi, Y. Polyanskiy, P. Rigollet, "Dynamic metastability in the self-attention model," arXiv:2410.06833 (2024).

**Cited in the paper for:**
- *§4.2* — “the two-timescale metastability posed in [5] and proved in [48]: tokens that start in k separated caps stay in them for a time at least (ε/n)e^{(1−α)β}, α the largest inner product between distinct caps, so for two opposite clusters the exponent is 2β — the exponent of the lifetime law below; the rate itself and the merge times are not in it.”

**Taken from (in the source):** §1; Theorem 1.2; §6.

**Why it is cited:** §4.2 called the two-timescale metastability an open problem of [5]; it was proved in October 2024 by the same group. The sentence now says so, states the bound, and marks the agreement of its exponent with the lifetime law — and what the bound does not contain.

**Read:** arXiv page (v1, 9 Oct 2024; no venue) and PDF, 2026-12-04: §1 model (unit sphere, softmax of β⟨x_i,x_j⟩, no Q/K/V, no mask); Theorem 1.2 — (β, ε)-separated start in k caps, γ(β) = 1 − α − 8ε − β^{-1} log(2n²/ε) > 0: tokens stay in their enlarged caps until T₂ ≥ (ε/n)e^{(1−α)β}, within 2e^{−λβ} of each other after T₁; bounds only, no eigenvalue or exact rate, no antipodal analysis; §6 saddle-to-saddle dynamics, staircase energy (Thm 6.4); conjecture credited to [5], Problem 1.

*Finding:* Corrects paper 1: the metastability [5] posed is proved, with a lifetime bound whose exponent for two opposite clusters is the 2β of eq. (6). The exact rate, the equality form of the lifetime law and the measured merge times remain paper 1’s. Proposed by the paper-2 chat; approved by Ron 2026-12-04.

## [49] S. Raju, P. Netrapalli, "A model of errors in transformers," arXiv:2601.14175 (2026); ICML 2026.

**Cited in the paper for:**
- *§2.2* — “An independent description of error on deterministic, repetitive tasks — list reversal, arithmetic, Tower of Hanoi, each held within one context — was fitted by Raju and Netrapalli [49]: accuracy falls with task length c as an incomplete-gamma function of a per-token noise rate r, which sets the length at which errors appear, and an exponent q, which alone sets the power-law tail (a ∝ c^{−q} at their α = 1; their eq. (29)). The split is the one made here, and the regime is the first branch above: their fixed attention parameters carry an early key error into every later step (their Appendix A.3), so the written output is a state that is never forgotten and the error accumulates without saturating, at any exponent of c. Whether q is structural in our sense is open; on their fits it varies with model and prompt (0.24–13.9), so we make no class claim, and the test is the one of §4.3 — a scale sweep within one architecture family at fixed task and prompt.”

**Taken from (in the source):** eq. (1); eq. (29) for the tail (their §2.5 sentence says c^{−2αq}, the equation gives c^{−αq}; checked in `code/raju_tail_check.py`, slope = −αq for nine (q, α) pairs); assumptions [A1]–[A4]; §2.2; Table 2; Appendix A.2–A.4; §4.

**Why it is cited:** The only other two-parameter description of error accumulation in trained models that separates a rate from an exponent the rate does not touch; it is refereed (ICML 2026) and was brought to us by its author after the posting. The paragraph states what maps (r ↔ ε; their accumulation ↔ the Tε branch of Prop. 2, with their Appendix A.3 as the mechanism — fixed attention parameters, an early key error never forgotten within the window) and what does not: q is not shown to be structural, since on their own fits it ranges from 0.24 to 13.9 across models and prompts and they state that both parameters vary with prompt and model. The sentence therefore makes no class claim and names the test that would decide it — the scale sweep of §4.3, since by their Appendix A.2 temperature is not a rate knob in their model.

**Read:** arXiv page (v2, 13 Nov 2026; no venue on the page), ICML 2026 page (poster, 7 Jul 2026) and PDF, 2026-12-12 — see the audit row.

*Finding:* Strengthens paper 1 without changing it: an independent, refereed measurement shows the rate/exponent split within one window, in the regime Prop. 2 calls the accumulating branch. Brought by S. Raju by email 2026-12-12; approved by Ron 2026-12-12.

