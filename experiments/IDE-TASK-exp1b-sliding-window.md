# IDE task — Experiment 1′ (exp1b): does a commitment survive the model's own dynamics?

*For the IDE agent. Written 2026-10-30 by Claude (paper coordinator); every design decision below was taken by R. Yellin Bergovoy on 2026-10-30 and is final. Same rules as the first task file (`experiments/trained-models/README.md` §0): pre-registered, a "no" is a result, every number traceable, pinned environment, no edits to `manuscript/`, small commits. Exp 1, 2, 3 are **not** rerun; this is a new experiment, `exp1b`, alongside them.*

---

## 1. Why this experiment exists

Exp 1 measured two things that do not test the paper's hypothesis: the influence of an early token on the next word of a *fixed* passage (which decays for every token, commitment or not — even unrelated prefixes fall to TV ≈ 0.02), and recovery of a value that was still inside the attention window (which is copying). The paper's Props. 2–3 are about the model's **own iterated kernel** on a **finite window**: the chain's state is the window, and a commitment survives only if the model's own generated text carries it from one window to the next. Exp 1′ measures exactly that.

**Hypothesis under test (paper §5.1):** commitments made in context (names, numbers, places, dates, polarity, currency, role, format instruction) are carried forward by the model's own generation after the original statement has left the window; surface choices (a synonym, a spelling, a casing) are not.

## 2. Design

- **Models:** `gpt2`, `EleutherAI/pythia-160m` for the main arm and the ambiguity arm; `pythia-410m`, `pythia-1b`, `pythia-1.4b` for the scale arm (§3c), which reuses the main-arm runs for 160m. CPU, fp32, deterministic flags, as before.
- **Templates and pairs:** reuse `pairs/templates.json` — all eight commitment templates C1–C8 with their probes and targets; the five probe-able surface templates listed in §3 (S2, S4, S7 are excluded: punctuation, contraction and word order cannot be probed). **5 slot-value pairs per template** (pairs 0–4 of the existing file) × 2 contexts (A, B) = 10 contexts per template; 16 templates → 160 contexts per model, **one trajectory each**.
- **Window:** $W = 64$ tokens.
- **Generation = the model's own kernel:** pure sampling, temperature 1.0, no top-k, no top-p, no repetition penalty; `torch.manual_seed(s)` before each trajectory with `s = sha256(model_id|template|pair|context)[:8]` as an integer, recorded in the JSON. Context $= \langle\text{BOS}\rangle + \text{prefix}$ (no filler, no probe). Loop for 10 windows: generate exactly 64 new tokens from the current window; append to the running `generated` text; set `window = last 64 tokens of (prefix + generated)`. After window hop $k$ the window contains only generated text (the prefix has left at $k = 1$).
- **Horizons:** probe at $k \in \{0, 1, 2, 5, 10\}$. $k = 0$ is the prefix alone with the probe (in-window copying; should reproduce Exp 1's ≈ 0.96 for commitments and shows whether surface choices are copied too). For $k \ge 1$ the probe is applied to `window + "\n\n" + probe`; the next-token distribution at the probe's last position gives $P(\text{own})$ and $P(\text{other})$ for the template's two targets.

## 3. Surface templates with probes (approved list)

| id | prefix slot | probe | targets |
|---|---|---|---|
| S1 | "a {big\|large} house" | "The house was" | big / large |
| S3 | "the {colour\|color} of the wall" | "The wall's" | colour / color |
| S5 | "on {Monday\|monday} morning" | "It happened on" | Monday / monday |
| S6 | "a {very\|really} long meeting" | "It was a" | very / really |
| S8 | "{a few\|several} questions" | "They asked" | a / several |

Targets are the first token of `" " + value`; check single-token status in each tokenizer and log any that are not (as in Exp 1). Commitment probes and targets are unchanged from `templates.json`.

## 3b. Ambiguity arm (descriptive; failure mode (b) under the model's own dynamics)

Same sliding-window procedure, applied to the six ambiguity templates already in `pairs/templates.json` (A1–A3 lexical, A4–A6 referential), each in three versions: the ambiguous text $X$ and the two disambiguated texts $X_A$, $X_B$. **5 trajectories per text** (seeds as in §2, version included in the hash) → 18 texts × 5 = 90 trajectories per model. Question: does the model's own continuation *commit* to one reading (absorption), and do the disambiguated versions *stay* committed (conservation)?

Readouts per text version and hop $k \in \{1, 2, 5, 10\}$, on the generated text up to hop $k$ (all of it):

- **Lexical (A1–A3) — sense-word counts**, whole words, case-insensitive. A1: sense A {river, water, shore, stream, fish, boat, bridge, mud}, sense B {money, account, cash, loan, deposit, teller, savings, interest}. A2: sense A {wooden, baseball, swing, hit, ball, player, pitch, game}, sense B {flying, wings, cave, night, fly, animal, nocturnal, echo}. A3: sense A {construction, steel, lifting, site, operator, cable, tower, load}, sense B {bird, wading, feathers, wings, marsh, flew, nest, legs}. Commitment index $c_k = |n_A - n_B| / (n_A + n_B)$; report the fraction of trajectories with $n_A + n_B = 0$ separately (undefined, not zero), and which side.
- **Referential (A4–A6) — probe** on `window + "\n\n" + probe`: A4 "The one who finished work was" → {Anna, Maria}; A5 "The one who was late was" → {John, Peter}; A6 "The one who arrived was" → {Lucy, Emma}. $c_k = |P(A) - P(B)| / (P(A) + P(B))$, and which side.
- For $X_A$ / $X_B$ also report whether the committed side is the *own* reading (conservation of a resolved reading).

No decision rule. Output `results/exp1b_ambiguity_<model>.json`; third panel of the figure: median $c_k$ vs $k$ for $X$, $X_A$, $X_B$.

## 3c. Scale arm — rate versus class on real models (pre-registered, descriptive)

The paper's claim is that scaling improves the rate and does not change the class. Run the commitment/surface procedure of §2 unchanged on the Pythia suite, which shares data and architecture and differs only in size: `EleutherAI/pythia-160m`, `pythia-410m`, `pythia-1b`, `pythia-1.4b` (fp32; 1b and 1.4b are overnight CPU runs, ≈ 4–6 GB RAM; run them last, after everything else is pushed). Same seeds, templates, $W$, horizons.

Readout per size: $A_k$ = commitment accuracy − 0.5 at $k \in \{1, 2, 5, 10\}$; its **level** $A_1$ and its **shape**, the least-squares slope of $\log A_k$ against $\log k$ over the $k$ with $A_k > 0.02$ (report the number of points used). Surface $A_k$ alongside.

Pre-registered reading of the outcome — stated now, judged after: the paper predicts the level rises with size and the shape does not change (slopes within ±0.3 of each other across the four sizes). If the slope flattens systematically with size — commitments surviving *more windows*, not just more often — that is a change of class under scaling and the paper must report it. No met/not-met rule; the slopes and levels are reported as measured.

Output `results/exp1b_scale.json` (per size: $A_k$, slope, points used, surface $A_k$) and `figs/exp1b_scale.{pdf,png}`: $A_k$ vs $k$, log–log, one line per size.

## 4. Readouts (per model, per class, per $k$)

1. **Label recovery:** binary accuracy, $P(\text{own}) > P(\text{other})$, over all contexts of the class (both A and B of every pair, so chance is exactly 0.5 by construction); also the mean and median of $P(\text{own})/[P(\text{own})+P(\text{other})]$.
2. **Bias reference:** the same probes with no prefix and no generated text (BOS + probe), reported as $P(A)/[P(A)+P(B)]$ per pair — the model's prior preference, for the reader; it does not enter the rules.
3. **Mechanism — re-mention:** for each trajectory and each $k \ge 1$, whether the generated text up to hop $k$ (all of it, not just the window) contains the own slot value as a whole word, case-insensitive (`own_mention`), and whether it contains the *other* value (`other_mention` — a contradiction). Report both rates per class per $k$.
4. **Separation of the two contexts' probe distributions:** $\mathrm{TV}$ between the probe-position distributions of context A and context B of the same pair, per $k$ — if the label is gone, this goes to 0.
5. Per-template breakdown of 1 and 3.

## 5. Decision rules (pre-registered, final)

- **R1′ (class separation):** at every $k \in \{1, 2, 5, 10\}$, commitment accuracy − surface accuracy ≥ 0.15 (absolute), in each model.
- **R2′ (survival):** commitment accuracy at $k = 10$ ≥ 0.65.
- **R3′ (surface mixes):** surface accuracy within $[0.40, 0.60]$ for every $k \ge 2$.

Hypothesis holds if R1′–R3′ all hold. Null: both classes sit at chance from $k = 1$. Report every rule per model as met / not met with the numbers; a failure is a finding. Do not change $W$, the temperature, the horizons, the template list or the thresholds after the first run.

## 6. Outputs

- `results/exp1b_<model>.json`: per class and template, arrays over $k$ of accuracy, mean/median preference, own/other mention rates, TV; the bias reference; per-trajectory seeds; the generated texts themselves (for the record — they are small); environment block (versions, hardware, wall time).
- `figs/exp1b_sliding_window.{pdf,png}`: panel (a) accuracy vs $k$ (x positions 0, 1, 2, 5, 10; log-x for $k \ge 1$ with $k = 0$ at the left), commitment vs surface, one line per model, chance line at 0.5; panel (b) own-mention and other-mention rates vs $k$ for commitments; panel (c) ambiguity index $c_k$ vs $k$ for $X$, $X_A$, $X_B$ (§3b). Scale figure separate (§3c).
- `results.md` regenerated by `report.py` with an **Experiment 1′** section: the rule table, the curve table, per-template breakdown, deviations.

## 7. Implementation notes

- Generate with the model's `generate(input_ids=window, max_new_tokens=64, do_sample=True, temperature=1.0, top_k=0, top_p=1.0, pad_token_id=eos)`; slide; repeat. 160 + 90 trajectories × 640 tokens per model, ≈ 1.5–2.5 h on the 6-thread CPU used before for gpt2 and pythia-160m; pythia-410m ≈ 3×; pythia-1b / 1.4b overnight (commitment/surface only, no ambiguity arm needed).
- A window that ends mid-word is fine; the probe follows `"\n\n"`.
- If a generated trajectory degenerates into a repeated token loop, keep it (it is the model's kernel) and flag `degenerate = true` when any 16-gram repeats more than 3 times; report the count per class.
- Choices the spec leaves open go into the script and are committed **before** the run, as with Exp 3.

## 8. Commits

1. `exp1b: scaffold sliding-window experiment (script, surface probes, ambiguity arm, scale arm, report section)` — push.
2. `exp1b: runs for gpt2, pythia-160m (main + ambiguity) + results JSON + fig` — push.
3. `exp1b: scale arm pythia-410m` — push.
4. `exp1b: scale arm pythia-1b, pythia-1.4b` (overnight) — push.
5. `docs: results.md and handoff updated` — push.

## 9. What comes back

`results.md` (Exp 1′ section), the JSONs, the figure, and the handoff note: rules met / not met with numbers, per-template breakdown, anything that deviated from this file and why. No interpretation — §4.4 is written from these by the coordinator and Ron.
