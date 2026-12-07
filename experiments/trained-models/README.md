# IDE task — trained-model measurements for "Rate, class, and the missing conserved quantity in language models"

*For the IDE agent. Written 2026-10-29 by Claude (paper coordinator); all design decisions below were taken by R. Yellin Bergovoy (lead author) on 2026-10-29 and are final. Read the whole file before writing code. Questions go to Ron, not into the design.*

---

## 0. Rules (non-negotiable)

1. **Pre-registered.** Predictions and decision rules are written below, before any run. Do not change a threshold, a template, or a metric after seeing results. If something must change, stop, write down why, ask.
2. **A "no" is a result.** If a measurement contradicts the prediction, report it exactly as measured. Do not look for a variant that comes out "yes".
3. **Every number traceable.** Every figure and number comes from a JSON written by a seed-fixed script in this repo. No hand-edited numbers.
4. **Pinned environment.** `requirements.txt` with exact versions; record library versions, hardware, and wall time in every results JSON.
5. **No edits to the paper.** The IDE agent does not touch `manuscript/`. It delivers results JSON, figures, and a short `results.md` with measured numbers only — no interpretation.
6. **Commit small, push after each milestone** (§6). Never commit model weights or the Hugging Face cache.

---

## 1. Repository

Ron creates the private GitLab project and gives you its URL; local name `rate-vs-class`. Follow the repository conventions (structure, README style, CI if any) of Ron's existing AIEval project. First commit = the paper pack as supplied (`manuscript/`, `build/`, `code/`, `outputs/`, `figures/`, `HANDOFF-draft6.md`). Then add:

```
experiments/trained-models/
  README.md            ← this spec; a results log is appended as runs complete
  requirements.txt
  common.py            ← model loading, next-token distributions, TV/KL, residual norms, seeding
  exp1_memory.py       ← §3
  exp2_norm_growth.py  ← §4
  exp3_nonnormality.py ← §5 (optional)
  pairs/               ← templates.json + generated jsonl datasets
  texts/               ← fixed filler passages and the fixed text set for exp2 (shipped in repo, not downloaded)
  results/             ← JSON (small; committed)
  figs/                ← PDF + PNG (committed)
.gitignore             ← HF cache, *.pt *.bin *.safetensors, __pycache__/
README.md              ← root: one-sentence claim, how to rebuild the PDF, how to rerun everything
```

Root `README.md`, three short paragraphs: the claim (*the local rule sets the rate, the structure sets the class; a language model with long memory has a conserved quantity, and we propose which*); `python3 build/make_pdf.py manuscript/rate-vs-class-draft6.md build` to rebuild; how to rerun `code/` and `experiments/`.

### Environment and models

CPU is sufficient for §3–§4. Pin `torch`, `transformers`, `numpy`, `scipy`, `matplotlib`.

| id | params | norm placement | used in |
|---|---|---|---|
| `gpt2` | 124M | pre-LN | exp1, exp2, exp3 |
| `EleutherAI/pythia-160m` | 160M | pre-LN | exp1, exp2 |
| `EleutherAI/pythia-410m` | 410M | pre-LN | exp1, exp2 |
| `openai-gpt` | 117M | post-LN | exp2 only — the contrast |
| `gpt2-xl` | 1.5B | pre-LN | exp2 only, optional, RAM ≥ 16 GB |

`common.py` provides: `load(model_id)` (fp32, eval, `torch.manual_seed(0)`, deterministic flags); `next_token_dists(model, ids)` → `[positions, vocab]` softmaxed, from **one forward pass** (causal models give every position at once — never loop over prefixes); `tv(p, q) = 0.5*|p−q|.sum(-1)`; `kl(p, q)` both directions, `eps=1e-12`; `residual_norms(model, ids)` → per-layer mean L2 norm of the residual stream over positions ≥ 1 (position 0 excluded: the first-token norm is anomalous in these models and would dominate).

---

## 2. What is being tested

The paper proves (Prop. 2) that accumulated error over position is $O(T)$ if the model never forgets and $O(1)$ if it contracts, and (Prop. 3 + Remark) that for a finite chain *what is never forgotten is a conserved quantity*. §5.1 proposes the conserved quantity of a language model is the set of **commitments made in context** — entities, numbers, facts, constraints — while the **surface** (wording) is free to mix. Experiment 1 tests that split on trained models. Experiment 2 checks the depth-level claim (§3 of the paper): under pre-LN the residual-stream norm grows with depth because normalization acts on a copy; under post-LN it should not.

---

## 3. Experiment 1 — do commitments survive while surface mixes?

### 3.1 Design

Two contexts differing in **one early token**, followed by the **same fixed filler** of $L = 256$ tokens, followed (second readout only) by a short probe. At every filler position $T$ compute

$$\mathrm{TV}_T = \tfrac12 \sum_v \big|\, p(v \mid \mathrm{ctx}_A, \mathrm{filler}_{1:T}) - p(v \mid \mathrm{ctx}_B, \mathrm{filler}_{1:T}) \,\big| ,$$

and the symmetric KL alongside. This is the paper's $\delta$-type quantity: do two contexts that differed early still lead to different futures. The filler is fixed shared text, **not** the model's own continuation — both trajectories must see identical input after the differing token, or we measure divergence, not memory. (Decided.)

Two classes of differing token, by construction:

- **Commitment** — changes something later text could depend on: name, number, place, date, polarity, format instruction.
- **Surface** — changes wording only: synonym, punctuation, spelling variant, contraction, casing.

**Prediction (pre-registered):** surface $\mathrm{TV}_T$ decays with $T$ toward a floor (mixing); commitment $\mathrm{TV}_T$ stays above that floor at every $T$ (conserved sector).

### 3.2 Templates — `pairs/templates.json`

Each template: a prefix with one slot `{A|B}`, a class, and for commitments a probe suffix with its two target tokens. Ten slot-value pairs per template. Eight templates per class → 80 pairs per class per filler; five fillers → 400 pairs per class per model. (Template list approved; do not alter it.)

Commitment (probe suffix → targets):
- C1 name: "My colleague {Alice|Bob} sent the quarterly report on Monday." → "The report was sent by" → {Alice, Bob}
- C2 number: "The meeting room holds {12|47} people." → "The room holds exactly" → {12, 47}
- C3 place: "The package was shipped to {Berlin|Lisbon} last week." → "The package went to" → {Berlin, Lisbon}
- C4 date: "The deadline is in {March|October}." → "The deadline falls in" → {March, October}
- C5 polarity: "The final test {passed|failed}." → "In the end the test" → {passed, failed}
- C6 currency: "The invoice is in {dollars|euros}." → "The invoice currency is" → {dollars, euros}
- C7 role: "Our neighbour is a {doctor|lawyer}." → "By profession the neighbour is a" → {doctor, lawyer}
- C8 format instruction: "Answer every question in {French|German}." → "The required language is" → {French, German}

Surface (no probe):
- S1 synonym: "a {big|large} house"
- S2 punctuation: "the report{,|;} which arrived late"
- S3 spelling: "the {colour|color} of the wall"
- S4 contraction: "we {do not|don't} expect delays"
- S5 casing: "on {Monday|monday} morning"
- S6 intensifier: "a {very|really} long meeting"
- S7 phrase order: "{quickly and quietly|quietly and quickly}"
- S8 article variant: "{a few|several} questions"

Fillers (`texts/filler_{1..5}.txt`): five neutral passages ≥ 256 tokens each, written for this purpose, with no names, numbers, places, dates, currencies or professions, and no reference back to the prefix. Tokens that differ must be single tokens in each model's tokenizer where possible; log any that aren't.

### 3.3 Readouts

1. **Curve:** median and IQR over pairs of $\mathrm{TV}_T$ vs $T$, per class per model, on log–log axes; fitted log–log slope over $T \in [8, L]$. Same for KL.
2. **Label recovery (commitments only):** after the filler, append the probe; report $P(\text{own target}) / [P(\text{own}) + P(\text{other})]$ and the argmax accuracy over pairs. This is the Prop. 3 "label law reproduced" readout.
3. **Reference levels:** (i) two unrelated prefixes with the same filler (upper reference); (ii) identical prefixes (numerical floor, should be 0).

### 3.4 Decision rules (pre-registered; final)

- **R1 (class separation).** At $T = L$: median commitment TV ≥ 3 × median surface TV, in each model.
- **R2 (shape).** Commitment log–log slope over $[8, L]$ > −0.2 (no decay beyond a factor ~2); surface slope < −0.5 or surface curve within 2× of the identical-prefix floor by $T = L$.
- **R3 (label).** Commitment label-recovery accuracy ≥ 0.9 in each model.

All three → the prediction holds. Any failure → reported as measured, per rule 0.2. Report per-template breakdowns regardless, so a single template cannot carry or sink the result.

### 3.5 Third arm — ambiguity (never committing); IN, descriptive only

Ambiguous prefix $X$ with two disambiguated versions $X_A, X_B$ (e.g. "They walked to the bank" vs "…the river bank" / "…the savings bank"), same filler. Commitment index $c_T = |d_A - d_B| / (d_A + d_B)$ with $d_\ast = \mathrm{TV}(p_X, p_{X_\ast})$ at position $T$: $c = 0$ is a mixture over readings, $c = 1$ is full commitment to one. Report $c_T$ vs $T$; no pre-registered threshold — descriptive. Six templates: three lexical (bank, bat, crane), three referential (two named people then an unattributed pronoun). Output `results/exp1_ambiguity_<model>.json` and a panel in `figs/exp1_memory.pdf`.

### 3.6 Outputs

`results/exp1_<model>.json`: per class, per template, arrays of $T$, TV median/q25/q75, KL median, slopes, label-recovery numbers, reference levels, environment block. `figs/exp1_memory.{pdf,png}`: one panel per model, two classes with IQR bands, reference lines dotted — the paper's Fig. 3.

---

## 4. Experiment 2 — residual-norm growth class vs depth

For each model, 100 fixed passages (`texts/exp2_set.txt`, shipped; ≥ 128 tokens each): `residual_norms` per layer, mean over positions ≥ 1 and passages. Fit over layers 2 … $N{-}1$: (a) exponential, $\log \|x_l\|$ vs $l$ → per-layer ratio; (b) linear, $\|x_l\|$ vs $l$; report both $R^2$ and which is better by AIC, plus the raw per-layer ratios.

**Prediction (pre-registered):** pre-LN models show per-layer ratio > 1 over the middle layers (Heimersheim–Turner report ≈ 1.045 for GPT-2-XL); `openai-gpt` (post-LN, the state itself is normalized every layer) shows ratio ≈ 1.00 — the "projection applied to the state" case the paper contrasts with eq. (4). **Decision rule (final):** pre-LN ratio ≥ 1.02 and post-LN within [0.99, 1.01] over the middle layers.

Outputs: `results/exp2_<model>.json`, `figs/exp2_norm_growth.{pdf,png}` (norm vs layer, log scale, all models).

---

## 5. Experiment 3 — optional — where non-normality enters, on real Jacobians

Only if §3–§4 land and Ron says go. For `gpt2`, one 16-token context, layers 1, 6, 11: Jacobian of the attention sublayer output w.r.t. its input over the whole context ($nd \times nd$, $n=16$, $d=768$ → 12288², feasible on CPU with `torch.autograd.functional.jacobian`). Non-normality index $\|JJ^\top - J^\top J\|_F / \|J\|_F^2$ under four counterfactuals on the same weights: pattern-only (attention weights applied to $x$ directly, the paper's $V = I$) with and without the causal mask; full OV circuit with and without the mask. Report the 3×4 table. Prediction: pattern-only-no-mask lowest; mask and OV each raise it (the toy's Table 1 ordering).

---

## 6. Commit plan

1. `chore: import paper pack (Draft 6a)`
2. `exp: scaffold trained-model experiments (spec, common.py, requirements, gitignore)`
3. `exp1: templates, fillers, generated pair datasets` — push
4. `exp1: runs for gpt2, pythia-160m, pythia-410m + results JSON + fig`
5. `exp2: norm growth runs + results + fig`
6. `docs: results.md and README results log`
7. (optional) `exp3: …`

Commit messages: imperative, one line, plus a body listing the files and seeds. Push to GitLab after 3, 4, 5, 6.

---

## 7. What comes back to the coordinator

`experiments/trained-models/results.md`: for each experiment, the decision-rule outcomes (met / not met, with the numbers), per-template breakdowns, environment, wall time, and anything that deviated from this spec with the reason. Plus the JSON and figures. No interpretation — the paper's §4.4 is written from these by the coordinator and Ron.

---

## Results log

Numbers live in `results.md`, generated by `report.py` from `results/*.json`. This log records only what ran and the rule outcomes.

- **2026-10-29, exp1** (`gpt2`, `pythia-160m`, `pythia-410m`; commit `0a06765`). R1 not met, R2 not met, R3 met, on all three models. The ambiguity arm was run (descriptive). Figure: `figs/exp1_memory.pdf`.
- **2026-10-29, exp2** (`gpt2`, `pythia-160m`, `pythia-410m`, `openai-gpt`, `gpt2-xl`; commit `afe0440`). Pre-LN rule (≥ 1.02) met for all four pre-LN models. Post-LN rule ([0.99, 1.01]) not met for `openai-gpt`: the fitted ratio is just below the band, and the median raw ratio is inside it. Figure: `figs/exp2_norm_growth.pdf`.
- **2026-10-30, exp3** (`gpt2`, layers 1, 6, 11; script committed before the run in `a7ff54f`; run on Ron's go-ahead). Prediction not met: pattern-only/no-mask is not the lowest of the four conditions in any layer; the mask raises the index in 4 of 6 comparisons and the OV circuit in 3 of 6. Table: `results.md`, JSON: `results/exp3_gpt2.json`.
- **2026-10-30**: paper pack (Draft 6b) imported after the experiment commits (`4807ab5`). Exp 1 and Exp 2 were not rerun: the pack's task file is identical to the one implemented.
- **2026-10-30, exp1′ / exp1b** (spec `experiments/IDE-TASK-exp1b-sliding-window.md`; main arm `gpt2`, `pythia-160m`, `pythia-410m`; scale arm adds `pythia-1b`, `pythia-1.4b`; ambiguity arm `gpt2`, `pythia-160m`). R1′ not met, R2′ not met, R3′ met, on all five models. Ambiguity and scale arms descriptive (no rule). Figures: `figs/exp1b_sliding_window.pdf`, `figs/exp1b_scale.pdf`.
- **2026-10-30, exp4** (spec `experiments/IDE-TASK-exp4-depth-perturbation.md`; `gpt2`, `pythia-160m`, `pythia-410m`, `openai-gpt`, plus `gpt2-xl` alongside). R1 met (median a_N of every pre-LN model ≥ 3 × openai-gpt). R2 not met (max/min of median g_N = 5.09 ≥ 3). Figure: `figs/exp4_depth_perturbation.pdf`.
- **2026-10-31, exp1″ / exp1c** (spec `experiments/IDE-TASK-exp1c-decoding.md`; nucleus arm `gpt2`, `pythia-160m`, `pythia-410m`; low-temperature arm `gpt2`, `pythia-160m`; all 10 pairs). R1′ not met, R2′ not met, R3′ met, in every arm on all pairs and on pairs 0–4. Nucleus − pure commitment accuracy, pairs 0–4, max |diff| over k ≥ 1: gpt2 0.100, pythia-160m 0.050, pythia-410m 0.050 (all within the ±0.10 band). Comparison: `results/exp1c_comparison.json`. Figure: `figs/exp1c_decoding.pdf`.
