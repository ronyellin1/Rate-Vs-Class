# IDE task — Experiment 1″ (exp1c): is the leak the model's dynamics or a sampling artifact?

*For the IDE agent. Written 2026-10-31 by Claude (paper coordinator); every design decision below was taken by R. Yellin Bergovoy on 2026-10-31 and is final. Same rules as before (`experiments/trained-models/README.md` §0): pre-registered, a "no" is a result, every number traceable, pinned environment, no edits to `manuscript/`, small commits. Exp 1, 1′ (exp1b), 2, 3, 4 are **not** rerun; this is a new experiment, `exp1c`, alongside them, plus one reporting addition to exp1b (§6).*

---

## 1. Why this experiment exists

Exp 1′ generated each model's own continuation by **pure sampling** (temperature 1, no truncation) and found that a commitment is recovered at 0.91–0.98 while it is in the window and at 0.55–0.61 one window-hop after it leaves, chance by five hops. The objection a reader will raise: pure sampling from GPT-2-small / Pythia-160m drifts off-topic within a few hundred tokens, so the probe may be measuring the topic persistence of unconstrained sampling, not the model's dynamics. Exp 1″ answers it by repeating Exp 1′'s main arm with the decoding that practitioners use, everything else identical, and by measuring drift directly.

**Pre-registered reading, stated now, judged after:**
- If the nucleus-sampling commitment curve is within ±0.10 of the pure-sampling curve at every $k \ge 1$ (per model) and R1′/R2′ (§5) still fail, the leak is the dynamics, not the sampler — the paper's §4.3 stands and says so.
- If commitment accuracy at $k = 10$ reaches ≥ 0.65 under nucleus sampling (R2′ met) in either model, the pure-sampling result was partly drift; §4.3 is rewritten to report both decoders and the hypothesis test is the nucleus one.
- Anything in between is reported as measured, both curves in the figure.

## 2. Design

Everything is Exp 1′ (`IDE-TASK-exp1b-sliding-window.md` §2–§4) except the items listed here. Reuse the exp1b script; add a `--decoding` switch; do not touch the exp1b code paths.

- **Models:** `gpt2`, `EleutherAI/pythia-160m` (required). `pythia-410m` if the two required runs are pushed and time allows.
- **Decoding arm A (required): nucleus.** `do_sample=True, temperature=1.0, top_k=0, top_p=0.9`, no repetition penalty. Everything else as exp1b: $W = 64$, 10 window hops, probe at $k \in \{0, 1, 2, 5, 10\}$, probe = `window + "\n\n" + probe`, same seed rule (`sha256(model_id|template|pair|context|decoding)[:8]`, decoding string included so the two arms are not seed-identical by accident), BOS on the initial context only.
- **Decoding arm B (optional, after A is pushed): low temperature.** `temperature=0.7, top_k=0, top_p=1.0`. Same everything.
- **Templates and pairs:** the eight commitment templates C1–C8 and the five probe-able surface templates S1, S3, S5, S6, S8, as in exp1b — but with **all 10 slot-value pairs per template** (pairs 0–9 of `pairs/templates.json`), × 2 contexts = 20 contexts per template; 160 commitment + 100 surface trajectories per model per arm. (exp1b used pairs 0–4; the extra pairs halve the standard error, §6.) No ambiguity arm, no scale arm.
- **Comparison set:** every comparison with exp1b in §4 is made twice — on pairs 0–4 only (the exact exp1b contexts) and on all 10 pairs — and both are reported.

## 3. Readouts (per model, per arm, per class, per $k$)

Readouts 1–5 of exp1b §4 unchanged (label recovery; bias reference; own/other re-mention over the generated text up to hop $k$; TV between the A and B probe distributions; per-template breakdown). Two additions:

6. **Topic persistence (drift, measured directly).** For each trajectory and hop $k \ge 1$: does the *current window* (the 64 tokens the probe sees, not the whole generated text) contain at least one content word of the prefix, as a whole word, case-insensitive? Content words = the prefix's words minus a fixed stop-list (articles, prepositions, pronouns, auxiliaries, conjunctions, numerals written as digits excluded from the stop-list — they are content) committed in the script before the run. Report the fraction per class per $k$, for both arms, and recompute it from the stored exp1b generated texts so the pure-sampling arm has the same readout.
7. **Degeneracy** as in exp1b (`degenerate = true` when any 16-gram repeats more than 3 times), per arm — nucleus and low temperature are expected to loop more often; report the count and keep the trajectories.

## 4. Comparison with exp1b (the point of the experiment)

For each model, each $k \in \{1, 2, 5, 10\}$, on pairs 0–4 and on all pairs:
- commitment accuracy: pure (exp1b, stored) vs nucleus vs low-temperature, with the 95 % Wilson interval of each (§6);
- the difference nucleus − pure, with its standard error $\sqrt{p_1(1-p_1)/n_1 + p_2(1-p_2)/n_2}$;
- own-mention and other-mention rates side by side;
- topic persistence side by side.

## 5. Decision rules (pre-registered, final)

R1′, R2′, R3′ of exp1b §5, unchanged, applied to each arm separately and reported met / not met per model with the numbers. Plus the pre-registered reading of §1, which is a comparison, not a rule: the ±0.10 band is on commitment accuracy at each $k \ge 1$, pairs 0–4, nucleus vs pure. Do not change $W$, the horizons, the template list, the thresholds or the band after the first run.

## 6. Reporting addition to Exp 1′ (no rerun)

Add to `report.py`, for **exp1b and exp1c alike**: for every accuracy cell, the number of trajectories $n$ and the 95 % Wilson interval; for every scale-arm level $A_k$ the same interval. Regenerate `results.md` so the existing Exp 1′ tables carry $n$ and intervals (the numbers themselves do not change; exp1b JSONs are not rewritten — the intervals are computed in the report). The paper will quote accuracies to two decimals with the interval.

## 7. Outputs

- `results/exp1c_<model>_<arm>.json` (arm ∈ {`nucleus`, `lowtemp`}): the exp1b schema plus `decoding` (the exact generate kwargs), `topic_persistence` arrays, Wilson intervals, per-trajectory seeds, the generated texts, environment block.
- `results/exp1c_comparison.json`: the §4 tables.
- `figs/exp1c_decoding.{pdf,png}`: (a) commitment accuracy vs $k$, pure vs nucleus (vs low-temperature if run), one panel per model, 95 % intervals as error bars, chance at 0.5; (b) own- and other-mention vs $k$, by arm; (c) topic persistence vs $k$, by arm and class.
- `results.md` regenerated with an **Experiment 1″** section (rule table per arm, the §4 comparison tables, per-template breakdown, deviations) and the Exp 1′ tables now carrying $n$ and intervals.

## 8. Implementation notes

- 260 trajectories × 640 tokens per model per arm ≈ 2.5–4 h on the 6-thread CPU used for exp1b (gpt2, pythia-160m). Run arm A on both models first and push before anything else.
- Store the full generated text per trajectory, as in exp1b.
- Choices this file leaves open go into the script and are committed **before** the run.

## 9. Commits

1. `exp1c: decoding switch, topic-persistence readout, Wilson intervals in report.py` — push.
2. `exp1c: nucleus arm gpt2, pythia-160m + results JSON + comparison + fig` — push.
3. `exp1c: low-temperature arm` (optional) — push.
4. `exp1c: pythia-410m nucleus` (optional) — push.
5. `docs: results.md (Exp 1″ section; Exp 1′ tables with n and intervals) and handoff updated` — push.

## 10. What comes back

`results.md` (Exp 1″ section and the updated Exp 1′ tables), the JSONs, the figure, and the handoff note: rules met / not met per arm with the numbers, the §4 comparison, anything that deviated from this file and why. No interpretation — the paper text is written from these by the coordinator and Ron.
