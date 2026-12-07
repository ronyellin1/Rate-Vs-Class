# IDE task — Experiment 1‴ (exp1d): does the per-hop leak depend on the window length?

*For the IDE agent. Written 2026-11-05 by Claude (paper coordinator); every design decision below was taken by R. Yellin Bergovoy on 2026-11-05 and is final. Same rules as before (`experiments/trained-models/README.md` §0): pre-registered, a "no" is a result, every number traceable, pinned environment, no edits to `manuscript/`, small commits. Exp 1, 1′ (exp1b), 1″ (exp1c), 2, 3, 4 are **not** rerun; this is a new experiment, `exp1d`, alongside them.*

---

## 1. Why this experiment exists

Exp 1′ and 1″ used one window length, $W = 64$, and counted the probe horizon in window hops so that the mechanism — the commitment is copied while its text is in the window, the window slides, the model rarely restates the value, the probe falls to chance — is stated without reference to $W$. The paper then says that a longer window moves the hop at which the label is lost and does not change the per-hop leak. That is a design argument, not a measurement. Exp 1‴ measures it: the same procedure at $W = 256$.

**Pre-registered reading, stated now, judged after:**
- If the commitment curve at $W = 256$ lies within $\pm 0.10$ of the $W = 64$ curve at every hop $k \ge 1$ (per model, pure sampling, shared pairs) and the rules of §5 still fail, the per-hop leak is independent of the window length over this range; in tokens, a longer window delays the loss by the ratio of window lengths and nothing else — the paper's sentence stands as measured.
- If the $W = 256$ curve is higher by more than $0.10$ at $k = 1$ or $k = 2$, the window length changes the per-hop leak, and the paper's §4.3 and §5.3 are reworded to say so, with the measured dependence.
- If it is lower by more than $0.10$, the longer continuation drifts faster than it hops; the topic readout (§3) decides whether that is drift, and it is reported as measured.

## 2. Design

Everything is Exp 1′ (`IDE-TASK-exp1b-sliding-window.md` §2–§4) with the exceptions listed here. Reuse the exp1b/exp1c script; add a `--window` switch; do not touch the existing code paths or results.

- **Window:** $W = 256$ tokens. Generation per hop: exactly 256 new tokens from the current window; after each hop the window is the last 256 tokens of (prefix + generated). The prefix leaves the window at hop 1, as before.
- **Horizons:** probe at $k \in \{0, 1, 2, 5, 10\}$ window hops, as before — in tokens, $0$, $256$, $512$, $1280$, $2560$ after the prefix left.
- **Models:** `gpt2`, `EleutherAI/pythia-160m` (required). `pythia-410m` if the required runs are pushed and time allows.
- **Decoding, arm A (required): pure sampling**, exactly as Exp 1′ (temperature 1, no truncation), for comparability with the $W = 64$ reference. **Arm B (optional, after A is pushed): nucleus** top-$p$ $0.9$ as Exp 1″, for comparability with its $W = 64$ reference.
- **Seeds:** the Exp 1′ rule with the window length and the decoder name in the hash (`sha256(model_id|template|pair|context|decoding|W)[:8]`).
- **Templates and pairs:** the eight commitment templates C1–C8 and the five probe-able surface templates S1, S3, S5, S6, S8; all 10 slot pairs × 2 contexts: 160 commitment and 100 surface trajectories per model per arm. Comparisons with the $W = 64$ references are made on pairs 0–4 (shared with exp1b) and on all pairs (shared with exp1c), both reported.
- No ambiguity arm, no scale arm.

## 3. Readouts (per model, per arm, per class, per $k$)

Readouts 1–5 of exp1b §4 unchanged (label recovery with 95 % Wilson intervals; bias reference; own/other re-mention over the generated text up to hop $k$; TV between the A and B probe distributions; per-template breakdown), plus:

6. **Topic persistence** as in exp1c (the current window contains a content word of the prefix; same stop-list, same code path).
7. **Degeneracy** as in exp1b/exp1c (16-token sequence repeating more than three times), per arm; keep all trajectories.
8. **Token-horizon view:** the same accuracies plotted against tokens since the prefix left ($kW$), for $W = 64$ (from the stored exp1b / exp1c results) and $W = 256$ on one axis. No new rule; it is the "moves the hop" statement made visible.
9. **Conditional recovery** as in exp1c (`exp1c_conditional.py` extended to read exp1d files): recovery given the own value restated by hop $k$ vs not, and given the window on/off the subject. Descriptive.

## 4. Comparison with the $W = 64$ references

For each model, each $k \in \{1, 2, 5, 10\}$:
- commitment accuracy at $W = 256$ vs $W = 64$ (pure vs exp1b on pairs 0–4 and all pairs; nucleus vs exp1c if arm B is run), each with its Wilson interval, the difference and its standard error $\sqrt{p_1(1-p_1)/n_1 + p_2(1-p_2)/n_2}$;
- own-mention, other-mention and topic persistence side by side;
- the restated / not-restated split side by side.

## 5. Decision rules (pre-registered, final)

R1′, R2′, R3′ of exp1b §5 unchanged, applied at $W = 256$ and reported met / not met per model and arm with the numbers. The pre-registered reading of §1 is a comparison, not a rule: the $\pm 0.10$ band is on commitment accuracy at each $k \ge 1$, pairs 0–4, $W = 256$ pure vs $W = 64$ pure; round the difference to two decimals before comparing (the exp1c convention). Do not change $W$, the horizons, the template list, the thresholds or the band after the first run.

## 6. Outputs

- `results/exp1d_<model>_W256_<arm>.json` (arm ∈ {`pure`, `nucleus`}): the exp1c schema plus `W`, `tokens_since_exit` per $k$, topic persistence, Wilson intervals, per-trajectory seeds and records (per-$k$ correct / own_mention / other_mention / topic as in exp1c), the generated texts, environment block.
- `results/exp1d_comparison.json`: the §4 tables.
- `figs/exp1d_window.{pdf,png}`: (a) commitment accuracy vs hops $k$, $W = 64$ and $W = 256$, one panel per model, 95 % intervals, chance line; (b) the same vs tokens since the prefix left, log-$x$; (c) own/other re-mention vs $k$ by $W$; (d) topic persistence vs $k$ by $W$ and class.
- `results.md` regenerated with an **Experiment 1‴** section (rule table, §4 comparison, per-template breakdown, conditional split, deviations).

## 7. Implementation notes

- Per trajectory 10 hops × 256 tokens = 2,560 generated tokens; 260 trajectories per model per arm ≈ 0.67 M tokens — about four times Exp 1″'s per-model cost, ≈ 10–16 h on the 6-thread CPU for gpt2 and pythia-160m. Run arm A on gpt2 first, push, then pythia-160m; arm B and pythia-410m only after both are pushed.
- The probe follows `"\n\n"` after the 256-token window, as before; a window that ends mid-word is fine.
- Memory: a 256-token context on CPU is well within the limits used so far; no change to batch handling is needed.
- Choices this file leaves open go into the script and are committed **before** the run.

## 8. Commits

1. `exp1d: window switch, token-horizon readout, comparison against exp1b/exp1c` — push.
2. `exp1d: W=256 pure, gpt2 + results JSON + fig` — push.
3. `exp1d: W=256 pure, pythia-160m` — push.
4. `exp1d: nucleus arm` (optional) — push.
5. `exp1d: pythia-410m` (optional) — push.
6. `docs: results.md (Exp 1‴ section) and handoff updated` — push.

## 9. What comes back

`results.md` (Exp 1‴ section), the JSONs, the figure, and the handoff note: rules met / not met per model and arm with the numbers, the §4 comparison, the conditional split, anything that deviated from this file and why. No interpretation — the paper text is written from these by the coordinator and Ron.
