"""Write results.md from results/*.json. Every number in it comes from those files.

    python report.py
"""

import json

from common import HERE, RESULTS, SHORT, model_revision, wilson
from exp1_memory import EXP1_MODELS
from exp2_norm_growth import MODELS as EXP2_MODELS

NOTES = """\
## Deviations from the spec and implementation choices

All of these were fixed before any measurement was run.

- **Paper pack imported late.** The pack (Draft 6b) arrived after Exp 1 and Exp 2 had run, so it was imported as commit `chore: import paper pack (Draft 6b)` after the experiment commits instead of as commit 1. Its task file is identical to the one implemented. The experiments do not depend on the pack and were not rerun.
- **Repository visibility.** The GitLab project `rony/paper-rate` is `internal`, not private.
- **Slot-value pairs.** The spec gives one example pair per template. The other nine were authored for this run (pair 0 is the spec's example), see `pairs/templates.json`. They were chosen so that every commitment slot value and probe target is a single token in both the gpt2 and the pythia tokenizer. The C6 currencies are therefore the 10 pairs of {dollars, euros, pounds, marks, bitcoin}, the only currencies that are single tokens in both. The multi-token differences that remain are in S4 (contractions), S5 (lowercase/upper-case weekday names), S7 (word order) and S8 (multi-word quantifiers). They are inherent to those templates and are logged in `pairs/token_check.json`.
- **Context layout.** Each context is `[<|endoftext|>] + prefix + " " + filler[:256 tokens]`. The BOS token keeps the differing token off position 0, which is anomalous in these models. Commitment contexts then get `"\\n\\n" + probe`, and since the models are causal the probe does not change the filler-position distributions. Prefix, filler and probe are tokenized separately and concatenated. T is the filler index, so prefixes of different token length are aligned on T.
- **Label recovery.** The target is the first token of `" " + value`, and all targets are single tokens. R3 uses binary argmax: P(own) > P(other), counted over both contexts of every pair (800 contexts per model). Full-vocabulary top-1 accuracy is reported alongside and is not used for the decision.
- **KL.** `kl_ab = KL(p_A||p_B)`, `kl_ba = KL(p_B||p_A)`, symmetric = their sum; eps = 1e-12. Distributions are softmaxed in float64 from float32 logits.
- **Slopes.** These are least-squares slopes of log(median TV) against log T over T in [8, 256], fitted on the median-over-pairs curve.
- **Reference levels.** Unrelated prefixes: the pair-0 A-context of each of the 16 templates against that of the next template in the list (C1–C2, …, S8–C1), × 5 fillers = 80 pairs. Floor: each of those 80 A-contexts run twice in separate forward passes.
- **Fillers.** Written for this run and checked automatically (`exp1_memory.check_fillers`) for digits, number, date and season words, capitalised words after mid-sentence positions, and every content word of every prefix, probe and slot value.
- **Exp 2 passages.** 100 passages from five public-domain Project Gutenberg books, 20 each, built by `texts/make_exp2_set.py` with sources and sha256 in `texts/exp2_sources.json`. Each passage is truncated to its first 128 tokens in the model's tokenizer.
- **Exp 2 residual stream.** Read with forward hooks on the transformer blocks. HF's last `hidden_states` entry has the final LayerNorm applied for gpt2 and pythia, so it is not the residual stream. Checked: hook outputs equal `hidden_states[l]` for every l < N.
- **Exp 2 decision statistic.** exp(slope) of log‖x_l‖ against l, least squares over layers 2 … N−1 (layer 0 = embeddings). The median raw per-layer ratio inside that range is reported alongside.
- **Exp 3 (run on Ron's go-ahead, 2026-10-30).** Choices the spec leaves open, committed in `exp3_nonnormality.py` before the run: context = first 16 gpt2 tokens of exp2 passage 0, no BOS; layers = HF block indices 1, 6, 11 (0-based; 11 is the last block); x = residual stream entering the block, f = attention sublayer output before the residual add; pattern-only = each head's pattern (from ln_1(x) via the block's own Q, K) applied to x's 64-dim slice for that head, i.e. W_V = W_O = I with no value or output bias; mask off = full bidirectional attention over the 16 positions; float64 throughout. The spec's prediction is checked per layer as P1 (pattern-only/no-mask lowest), P2 (mask raises the index for both V settings) and P3 (OV raises it for both mask settings).
- **Exp 1′ (exp1b) context count.** The spec's §2 says "16 templates → 160 contexts", but its own list is 8 commitment + 5 surface templates (S2, S4, S7 excluded) = 13 templates × 5 pairs × 2 contexts = 130 contexts per model. The explicit list was followed: 130.
- **Exp 1′ choices** (committed in `exp1b_sliding_window.py` before the first run): windows after the first carry no BOS, so generation and probe see exactly the 64-token window; EOS does not stop generation (`generation_config.eos_token_id = None`), so a sampled EOS stays as an ordinary token and every hop is exactly 64 tokens; `generate` builds no logits processor with these settings (checked), so sampling is the model's softmax; the probe is `window + encode("\\n\\n" + probe)` as in Exp 1; re-mention is a whole-word, case-insensitive regex, so for S5 (casing pairs) the own and other rates are identical by construction, and for S8 the value "a" matches any article.
- **Exp 1′ / Exp 4 threads and pauses.** The exp1b main runs for gpt2, pythia-160m and pythia-410m ran concurrently with 3 torch threads each, and Exp 4 for the four rule models ran with 1 thread alongside them. The machine overheated, so pythia-410m was paused (SIGSTOP) for about 20 minutes and then resumed (SIGCONT) with its process and RNG state intact. A first gpt2-xl Exp 4 start was stopped before it wrote anything and was rerun from scratch. Everything after that (ambiguity arm, Exp 4 gpt2-xl, pythia-1b, pythia-1.4b) ran one job at a time with 2 threads at nice 10. The thread count is recorded in each JSON.
- **Exp 1′ surface probes** are stored in `pairs/surface_probes.json`; `templates.json` is unchanged.
- **Exp 1′ spec revision.** The spec was revised on 2026-10-30 (ambiguity arm §3b, scale arm §3c with pythia-1b/1.4b) while the main-arm runs for gpt2, pythia-160m and pythia-410m were already in progress. The main-arm procedure is identical in both versions, and the main-arm function was not modified, so those runs stand; the scale arm reuses them. The ambiguity and scale code was committed before its own runs.
- **Exp 1′ ambiguity choices** (in the script docstring, committed before the run): seed key `model|template|i|version`; lexical counts are total whole-word occurrences in the generated text only; referential sides by the larger probe probability; median c_k over trajectories with c defined.
- **Exp 1′ scale choices:** slope over k with A_k > 0.02, None with fewer than two points; the log–log figure draws only A_k > 0.
- **Exp 1′ intervals.** n and the 95 % Wilson interval on every Exp 1′ accuracy, and on the scale-arm A_k (interval of the accuracy minus 0.5), are computed in `report.py` (spec exp1c §6); the exp1b JSONs are unchanged.
- **Exp 1″ (exp1c) choices** (in `exp1c_decoding.py`, committed before the first run): the `--decoding` switch lives in a new script that imports exp1b's helpers, so the exp1b code paths are unchanged; `generate` was checked to build only TopPLogitsWarper (nucleus) or only TemperatureLogitsWarper (lowtemp); topic persistence uses `re.findall(r"\\w+")` on the prefix minus a fixed stop-list (articles, prepositions, pronouns incl. demonstratives, auxiliaries incl. modals, conjunctions; case-insensitive, so C4 "May" is dropped while "deadline" remains); the window is the 64 tokens the probe sees; rules are reported on all 10 pairs and on pairs 0–4; in the "all pairs" comparison the pure arm keeps its pairs 0–4; the figure plots each arm on all its pairs.
- **Exp 1″ deviations**: (1) after the nucleus runs, the ±0.10 band check was changed to round the difference to 9 decimals before comparing, because gpt2 nucleus − pure at k = 5 is exactly 8/80 = 0.10 and sat on the edge in floating point; the band itself is unchanged (commit `b2be177`). (2) Runs used 2 CPU threads at `nice 10` instead of the 6 threads of exp1b, to keep the machine cool; this changes wall time only. (3) All five arms (nucleus gpt2, pythia-160m, pythia-410m; lowtemp gpt2, pythia-160m) were run, including both optional items.
- **Exp 4 choices** (in `exp4_depth_perturbation.py`, committed before the run): Pythia's x_0 is the token embedding alone, since it has no additive position embedding (rotary); δ is drawn over all positions but every readout, and the ‖δ‖_F that normalises a_l, is over positions ≥ 1 (position 0 is the BOS in gpt2/pythia, with an anomalous residual norm; openai-gpt drops position 0 too for the same convention); openai-gpt has no BOS, so its contexts are 64 tokens and the others 65; angles by 2·atan2(‖u−v‖, ‖u+v‖) in float64 from float32 states; R2 uses the four named models, with gpt2-xl alongside only.
"""


def load(name):
    p = RESULTS / name
    return json.loads(p.read_text()) if p.exists() else None


def f(x, nd=4):
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "met" if x else "**not met**"
    return f"{x:.{nd}g}" if abs(x) < 1e-3 and x != 0 else f"{x:.{nd}f}"


def ci(p, n, nd=2):
    lo, hi = wilson(p, n)
    return f"{p:.{nd}f} [{lo:.{nd}f}, {hi:.{nd}f}]"


def exp1_section(lines):
    lines.append("## Experiment 1 — commitment vs surface (spec §3)\n")
    rows = [(m, load(f"exp1_{SHORT[m]}.json")) for m in EXP1_MODELS]
    rows = [(m, r) for m, r in rows if r]
    lines.append("### Decision rules (§3.4)\n")
    lines.append("| model | R1: commit TV_L | surface TV_L | ratio (≥ 3) | R1 | R2: commit slope (> −0.2) | surface slope (< −0.5) | floor TV_L | surface ≤ 2×floor | R2 | R3: label acc (≥ 0.9) | R3 | all |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for m, r in rows:
        d = r["decision"]
        lines.append(
            f"| {SHORT[m]} | {f(d['R1']['commitment_tv_L'])} | {f(d['R1']['surface_tv_L'])} | {f(d['R1']['ratio'], 3)} | {f(d['R1']['met'])} "
            f"| {f(d['R2']['commitment_slope'], 3)} | {f(d['R2']['surface_slope'], 3)} | {f(d['R2']['floor_tv_L'])} "
            f"| {d['R2']['surface_within_2x_floor']} | {f(d['R2']['met'])} | {f(d['R3']['accuracy'], 3)} | {f(d['R3']['met'])} | {f(d['all_met'])} |")
    lines.append("")
    lines.append("### Curves and reference levels\n")
    lines.append("| model | class | TV T=1 | TV T=8 | TV T=64 | TV T=256 (q25 / median / q75) | sym-KL T=256 | sym-KL slope |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for m, r in rows:
        for cls in ("commitment", "surface"):
            b = r[cls]
            med = b["tv"]["median"]
            lines.append(f"| {SHORT[m]} | {cls} | {f(med[0])} | {f(med[7])} | {f(med[63])} | "
                         f"{f(b['tv_at_L']['q25'])} / {f(b['tv_at_L']['median'])} / {f(b['tv_at_L']['q75'])} | "
                         f"{f(b['kl_sym_median'][-1])} | {f(b['kl_sym_slope_loglog'], 3)} |")
        u, fl = r["reference"]["unrelated"], r["reference"]["identical_floor"]
        lines.append(f"| {SHORT[m]} | unrelated prefixes | {f(u['median'][0])} | {f(u['median'][7])} | {f(u['median'][63])} | "
                     f"{f(u['q25'][-1])} / {f(u['median'][-1])} / {f(u['q75'][-1])} | | |")
        lines.append(f"| {SHORT[m]} | identical prefixes (floor) | | | | max over all T and pairs: {f(fl['max'])} | | |")
    lines.append("")
    lines.append("### Label recovery (commitments)\n")
    lines.append("| model | contexts | binary argmax acc | mean P(own)/[P(own)+P(other)] | median | full-vocab top-1 acc |")
    lines.append("|---|---|---|---|---|---|")
    for m, r in rows:
        lb = r["commitment"]["label"]
        lines.append(f"| {SHORT[m]} | {lb['n_contexts']} | {f(lb['binary_argmax_accuracy'], 3)} | {f(lb['ratio_mean'], 3)} | "
                     f"{f(lb['ratio_median'], 3)} | {f(lb['full_vocab_top1_accuracy'], 3)} |")
    lines.append("")
    lines.append("### Per-template breakdown\n")
    lines.append("TV at T = 256 (median over 10 pairs × 5 fillers), log–log slope of the template's median curve over [8, 256], and label accuracy for commitments.\n")
    header = "| template | kind | " + " | ".join(f"{SHORT[m]} TV_L | slope | acc" for m, _ in rows) + " |"
    lines.append(header)
    lines.append("|---|---|" + "---|---|---|" * len(rows))
    kinds = {}
    for m, r in rows:
        for cls in ("commitment", "surface"):
            for tid in r[cls]["per_template"]:
                kinds[tid] = cls
    for tid in sorted(kinds, key=lambda t: (t[0] != "C", t)):
        cls = kinds[tid]
        cells = []
        for m, r in rows:
            b = r[cls]["per_template"][tid]
            acc = f(b["label"]["binary_argmax_accuracy"], 3) if "label" in b else ""
            cells.append(f"{f(b['tv_at_L']['median'])} | {f(b['tv_slope_loglog'], 3)} | {acc}")
        lines.append(f"| {tid} | {cls} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("### Ambiguity arm (§3.5, descriptive)\n")
    lines.append("c_T median (q25–q75) over 30 triples (6 templates × 5 fillers).\n")
    lines.append("| model | T=1 | T=8 | T=64 | T=256 | lexical c_256 | referential c_256 |")
    lines.append("|---|---|---|---|---|---|---|")
    for m in EXP1_MODELS:
        a = load(f"exp1_ambiguity_{SHORT[m]}.json")
        if not a:
            continue
        c = a["c"]
        cell = lambda i: f"{f(c['median'][i], 3)} ({f(c['q25'][i], 3)}–{f(c['q75'][i], 3)})"
        lines.append(f"| {SHORT[m]} | {cell(0)} | {cell(7)} | {cell(63)} | {cell(-1)} | "
                     f"{f(a['per_kind']['lexical']['c_at_L_median'], 3)} | {f(a['per_kind']['referential']['c_at_L_median'], 3)} |")
    lines.append("")
    lines.append("| template | kind | " + " | ".join(f"{SHORT[m]} c_256" for m in EXP1_MODELS) + " |")
    lines.append("|---|---|" + "---|" * len(EXP1_MODELS))
    amb = {m: load(f"exp1_ambiguity_{SHORT[m]}.json") for m in EXP1_MODELS}
    first = next((a for a in amb.values() if a), None)
    if first:
        for tid, t in first["per_template"].items():
            lines.append(f"| {tid} | {t['kind']} | " + " | ".join(
                f(amb[m]["per_template"][tid]["c_at_L_median"], 3) if amb[m] else "—" for m in EXP1_MODELS) + " |")
    lines.append("")
    lines.append("Figure: `figs/exp1_memory.pdf`.\n")


def exp2_section(lines):
    lines.append("## Experiment 2 — residual-norm growth (spec §4)\n")
    lines.append("| model | placement | layers | fitted per-layer ratio (2…N−1) | rule | outcome | median raw ratio (mid) | R² exp (log) | R² exp (raw) | R² linear | better by AIC |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for m, placement in EXP2_MODELS.items():
        r = load(f"exp2_{SHORT[m]}.json")
        if not r:
            lines.append(f"| {SHORT[m]} | {placement} | not run | | | | | | | | |")
            continue
        fx = r["fits"]
        lines.append(f"| {SHORT[m]} | {placement} | {r['n_layers']} | {f(r['decision']['per_layer_ratio'])} | {r['decision']['rule']} | "
                     f"{f(r['decision']['met'])} | {f(r['middle_layer_raw_ratio']['median'])} | {f(fx['exponential']['r2_log'], 3)} | "
                     f"{f(fx['exponential']['r2_raw'], 3)} | {f(fx['linear']['r2_raw'], 3)} | {fx['better_by_aic']} |")
    lines.append("")
    lines.append("Raw per-layer ratios ‖x_l‖/‖x_{l−1}‖ for l = 1 … N:\n")
    for m in EXP2_MODELS:
        r = load(f"exp2_{SHORT[m]}.json")
        if r:
            lines.append(f"- {SHORT[m]}: " + ", ".join(f"{x:.3f}" for x in r["raw_per_layer_ratios"]))
    lines.append("\nFigure: `figs/exp2_norm_growth.pdf`.\n")


def exp1b_section(lines):
    from exp1b_sliding_window import EXP1B_MODELS, K_PROBE
    runs = [(m, r) for m in EXP1B_MODELS if (r := load(f"exp1b_{SHORT[m]}.json")) is not None]
    if not runs:
        return
    lines.append("## Experiment 1′ — commitment survival under the model's own sliding-window dynamics (exp1b)\n")
    lines.append("Spec: `experiments/IDE-TASK-exp1b-sliding-window.md`. W = 64, 10 hops, pure sampling; probes at k = "
                 + ", ".join(map(str, K_PROBE)) + ". Accuracy = P(own) > P(other) over both contexts of every pair (chance 0.5).\n")
    lines.append("### Decision rules (§5)\n")
    rule_table(lines, [(SHORT[m], r["decision"], r["classes"]) for m, r in runs])
    lines.append("\n### Curves over k\n")
    lines.append("Accuracy cells: value [95 % Wilson interval], n = trajectories in the class.\n")
    lines.append("| model | class | n | " + " | ".join(f"acc k={k}" for k in K_PROBE) + " | " + " | ".join(f"pref mean k={k}" for k in K_PROBE)
                 + " | own-mention k=1/2/5/10 | other-mention k=1/2/5/10 | TV(A,B) median k=" + "/".join(map(str, K_PROBE)) + " | degenerate |")
    lines.append("|---|---|---|" + "---|" * (2 * len(K_PROBE)) + "---|---|---|---|")
    for m, r in runs:
        for cls, b in r["classes"].items():
            lines.append(f"| {SHORT[m]} | {cls} | {b['n']} | " + " | ".join(ci(x, b["n"], 3) for x in b["accuracy"]) + " | "
                         + " | ".join(f"{x:.3f}" for x in b["pref_mean"]) + " | "
                         + "/".join(f"{x:.2f}" for x in b["own_mention"][1:]) + " | "
                         + "/".join(f"{x:.2f}" for x in b["other_mention"][1:]) + " | "
                         + "/".join(f"{x:.3g}" for x in b["tv_median"]) + f" | {b['degenerate']} |")
    lines.append("\n### Per-template breakdown\n")
    lines.append("Accuracy at k = " + "/".join(map(str, K_PROBE)) + " with the 95 % Wilson interval (n = 10 trajectories per template); own-/other-mention at k = 10.\n")
    lines.append("| template | class | " + " | ".join(f"{SHORT[m]} acc" for m, _ in runs) + " | "
                 + " | ".join(f"{SHORT[m]} own/other k=10" for m, _ in runs) + " |")
    lines.append("|---|---|" + "---|" * (2 * len(runs)))
    for tid in runs[0][1]["by_template"]:
        bt = [r["by_template"][tid] for _, r in runs]
        lines.append(f"| {tid} | {bt[0]['class']} | " + " | ".join("<br>".join(ci(x, b["n"]) for x in b["accuracy"]) for b in bt) + " | "
                     + " | ".join(f"{b['own_mention'][-1]:.1f}/{b['other_mention'][-1]:.1f}" for b in bt) + " |")
    lines.append("\n### Bias reference (BOS + probe, no prefix)\n")
    lines.append("P(A)/[P(A)+P(B)] per pair, A = the first value of the pair in `templates.json`. For the reader; not used by the rules.\n")
    lines.append("| template | " + " | ".join(SHORT[m] for m, _ in runs) + " |")
    lines.append("|---|" + "---|" * len(runs))
    for tid in runs[0][1]["by_template"]:
        lines.append(f"| {tid} | " + " | ".join(", ".join(f"{x['pref_a']:.2f}" for x in r["bias_reference"] if x["template"] == tid)
                                              for _, r in runs) + " |")
    mt = {SHORT[m]: sorted({x["value"] for x in r["multi_token_values"]}) for m, r in runs}
    lines.append("\nMulti-token slot values (scored on their first token): "
                 + "; ".join(f"{k}: {', '.join(v)}" for k, v in mt.items()) + ".\n")
    lines.append("Figure: `figs/exp1b_sliding_window.pdf`.\n")
    exp1b_ambiguity_section(lines)
    exp1b_scale_section(lines)


def rule_table(lines, rows):
    """rows: (label, decision, classes) -> the R1′–R3′ table, accuracies with n and Wilson intervals."""
    lines.append("| run | R1′: commit − surface acc at k = 1, 2, 5, 10 (≥ 0.15) | R1′ | R2′: commit acc k=10 (≥ 0.65), n, 95 % CI | R2′ | R3′: surface acc k = 2, 5, 10 (in [0.40, 0.60]), n, 95 % CI | R3′ | all |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for label, d, cls in rows:
        nc, ns = cls["commitment"]["n"], cls["surface"]["n"]
        lines.append(f"| {label} | " + ", ".join(f"{v:.3f}" for v in d["R1"]["diff_by_k"].values()) + f" | {f(d['R1']['met'])} | "
                     f"{ci(d['R2']['value'], nc, 3)}, n = {nc} | {f(d['R2']['met'])} | "
                     + "; ".join(ci(v, ns, 3) for v in d["R3"]["values"].values())
                     + f", n = {ns} | {f(d['R3']['met'])} | {f(d['all_met'])} |")


def exp1c_section(lines):
    from exp1c_decoding import DECODINGS, MODELS
    from exp1b_sliding_window import K_PROBE
    runs = [(m, a, r) for m in MODELS for a in DECODINGS if (r := load(f"exp1c_{SHORT[m]}_{a}.json")) is not None]
    if not runs:
        return
    lines.append("## Experiment 1″ — decoding: dynamics or sampling artifact? (exp1c)\n")
    lines.append("Spec: `experiments/IDE-TASK-exp1c-decoding.md`. Exp 1′ main arm with the decoder switched, all 10 pairs per template "
                 "(160 commitment + 100 surface trajectories per model per arm). Arms: "
                 + "; ".join(f"{a} = " + ", ".join(f"{k} {v}" for k, v in kw.items() if k != "do_sample") for a, kw in DECODINGS.items())
                 + ". Pure = the stored Exp 1′ runs (pairs 0–4 only).\n")
    lines.append("### Decision rules (exp1b §5, unchanged), per arm\n")
    lines.append("On all 10 pairs (the arm's design) and, below it, on pairs 0–4 (the exp1b contexts).\n")
    rule_table(lines, [(f"{SHORT[m]} {a}, pairs 0–9", r["decision"], r["classes"]) for m, a, r in runs]
               + [(f"{SHORT[m]} {a}, pairs 0–4", r["decision_pairs_0_4"], r["classes_pairs_0_4"]) for m, a, r in runs])
    lines.append("\n### Curves over k (all 10 pairs)\n")
    lines.append("| run | class | n | " + " | ".join(f"acc k={k} [95 % CI]" for k in K_PROBE)
                 + " | own-mention k=1/2/5/10 | other-mention k=1/2/5/10 | topic persistence k=1/2/5/10 | TV(A,B) median k=" + "/".join(map(str, K_PROBE)) + " | degenerate |")
    lines.append("|---|---|---|" + "---|" * len(K_PROBE) + "---|---|---|---|---|")
    for m, a, r in runs:
        for cls, b in r["classes"].items():
            lines.append(f"| {SHORT[m]} {a} | {cls} | {b['n']} | " + " | ".join(ci(x, b["n"], 3) for x in b["accuracy"]) + " | "
                         + "/".join(f"{x:.2f}" for x in b["own_mention"][1:]) + " | "
                         + "/".join(f"{x:.2f}" for x in b["other_mention"][1:]) + " | "
                         + "/".join(f"{x:.2f}" for x in b["topic_persistence"][1:]) + " | "
                         + "/".join(f"{x:.3g}" for x in b["tv_median"]) + f" | {b['degenerate']} |")
    comp = load("exp1c_comparison.json")
    if comp is not None:
        lines.append("\n### Comparison with Exp 1′ (§4)\n")
        lines.append("Commitment accuracy at k = 1/2/5/10 with 95 % Wilson intervals; difference arm − pure ± its standard error. "
                     "On \"all pairs\" the pure arm still has only pairs 0–4 (n = 80 commitment, 50 surface).\n")
        for sub, title in (("pairs_0_4", "pairs 0–4 (exact exp1b contexts)"), ("all_pairs", "all pairs")):
            lines.append(f"**{title}**\n")
            lines.append("| model | arm | class | n | accuracy k=1/2/5/10 [95 % CI] | arm − pure ± SE | own-mention | other-mention | topic persistence | degenerate |")
            lines.append("|---|---|---|---|---|---|---|---|---|---|")
            for m, mr in comp["models"].items():
                for arm, st in mr[sub]["arms"].items():
                    for cls, c in st.items():
                        d = mr[sub]["differences"].get(f"{arm}-pure", {}).get(cls)
                        lines.append(f"| {m} | {arm} | {cls} | {c['n']} | " + "<br>".join(ci(p, c["n"]) for p in c["accuracy"]) + " | "
                                     + ("—" if d is None else "<br>".join(f"{x['diff']:+.3f} ± {x['se']:.3f}" for x in d)) + " | "
                                     + "/".join(f"{x:.2f}" for x in c["own_mention"]) + " | " + "/".join(f"{x:.2f}" for x in c["other_mention"])
                                     + " | " + "/".join(f"{x:.2f}" for x in c["topic_persistence"]) + f" | {c['degenerate']} |")
            lines.append("")
        lines.append("**Inputs to the §1 reading** (a comparison, not a rule; judged by the coordinator): band ±0.10 on commitment accuracy, nucleus − pure, every k ≥ 1, pairs 0–4.\n")
        lines.append("| model | max abs(nucleus − pure) | within ±0.10 at every k | nucleus R1′ met (0–9 / 0–4) | nucleus R2′ met (0–9 / 0–4) | nucleus commit acc k=10 (0–9) |")
        lines.append("|---|---|---|---|---|---|")
        for m, mr in comp["models"].items():
            x = mr["reading_inputs"]
            if x:
                lines.append(f"| {m} | {x['max_abs_diff_commitment_k_ge_1_pairs_0_4']:.3f} | {'yes' if x['within_band_every_k'] else 'no'} | "
                             f"{f(x['nucleus_R1_met'])} / {f(x['nucleus_R1_met_pairs_0_4'])} | {f(x['nucleus_R2_met'])} / {f(x['nucleus_R2_met_pairs_0_4'])} | "
                             f"{x['nucleus_R2_value']:.3f} |")
    lines.append("\n### Per-template breakdown (all 10 pairs)\n")
    lines.append("Accuracy at k = " + "/".join(map(str, K_PROBE)) + " with the 95 % Wilson interval (n = 20 trajectories per template); topic persistence at k = 1/2/5/10.\n")
    lines.append("| template | class | " + " | ".join(f"{SHORT[m]} {a} acc" for m, a, _ in runs) + " | "
                 + " | ".join(f"{SHORT[m]} {a} topic" for m, a, _ in runs) + " |")
    lines.append("|---|---|" + "---|" * (2 * len(runs)))
    for tid in runs[0][2]["by_template"]:
        bt = [r["by_template"][tid] for _, _, r in runs]
        lines.append(f"| {tid} | {bt[0]['class']} | " + " | ".join("<br>".join(ci(x, b["n"]) for x in b["accuracy"]) for b in bt) + " | "
                     + " | ".join("/".join(f"{x:.2f}" for x in b["topic_persistence"][1:]) for b in bt) + " |")
    lines.append("\nFigure: `figs/exp1c_decoding.pdf`.\n")


def _fs(x, nd=2):
    return "—" if x is None else f"{x:.{nd}f}"


def exp1b_ambiguity_section(lines):
    from exp1b_sliding_window import AMB_K, MAIN_MODELS
    runs = [(m, r) for m in MAIN_MODELS if (r := load(f"exp1b_ambiguity_{SHORT[m]}.json")) is not None]
    if not runs:
        return
    lines.append("### Ambiguity arm (§3b, descriptive)\n")
    lines.append(f"5 trajectories per text, 6 templates × 3 versions = 90 per model. c_k median over trajectories with c defined; "
                 f"k = {'/'.join(map(str, AMB_K))}. Undefined = no sense word (lexical). Own = committed side matches the disambiguation (X_A → A, X_B → B).\n")
    lines.append("| model | kind | version | c_k median | undefined frac | side A frac | side B frac | own frac |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for m, r in runs:
        for kind, vs in [("all", r["by_version"])] + list(r["by_kind"].items()):
            for v, s in vs.items():
                lines.append(f"| {SHORT[m]} | {kind} | {v} | " + "/".join(_fs(x) for x in s["c_median"]) + " | "
                             + "/".join(_fs(x) for x in s["undefined_frac"]) + " | " + "/".join(_fs(x) for x in s["side_A_frac"])
                             + " | " + "/".join(_fs(x) for x in s["side_B_frac"]) + " | " + "/".join(_fs(x) for x in s["own_frac"]) + " |")
    lines.append("\nPer template, c_k median at k = 10 (X / X_A / X_B):\n")
    lines.append("| template | " + " | ".join(SHORT[m] for m, _ in runs) + " |")
    lines.append("|---|" + "---|" * len(runs))
    for tid in runs[0][1]["by_template"]:
        lines.append(f"| {tid} | " + " | ".join(" / ".join(_fs(r["by_template"][tid][v]["c_median"][-1]) for v in ("X", "X_A", "X_B"))
                                              for _, r in runs) + " |")
    lines.append("\nDegenerate trajectories (any 16-gram > 3 times): "
                 + "; ".join(f"{SHORT[m]}: " + ", ".join(f"{v} {s['degenerate']}" for v, s in r["by_version"].items()) for m, r in runs) + ".\n")


def exp1b_scale_section(lines):
    r = load("exp1b_scale.json")
    if r is None:
        return
    lines.append("### Scale arm (§3c, descriptive)\n")
    lines.append(f"A_k = commitment accuracy − 0.5 at k = {'/'.join(map(str, r['k']))}; slope of log A_k vs log k over the k with A_k > {r['min_A_for_fit']}. "
                 "The spec's stated reading (judged by the coordinator, not here): level rises with size, slopes within ±0.3 of each other.\n")
    lines.append("A_k cells: value [95 % Wilson interval of the accuracy, minus 0.5]; n = commitment trajectories.\n")
    lines.append("| size | params | n | A_k | level A_1 | slope | points used (k) | surface A_k |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for name, s in r["sizes"].items():
        n = load(f"exp1b_{name}.json")["classes"]["commitment"]["n"]
        cells = []
        for a in s["A_k"]:
            lo, hi = wilson(a + 0.5, n)
            cells.append(f"{a:+.3f} [{lo - 0.5:+.3f}, {hi - 0.5:+.3f}]")
        lines.append(f"| {name} | {s['n_params']:,} | {n} | " + "<br>".join(cells) + f" | {s['level_A1']:+.3f} | "
                     f"{_fs(s['slope'], 3)} | {s['points_used']} ({', '.join(map(str, s['k_used']))}) | "
                     + "/".join(f"{x:+.3f}" for x in s["surface_A_k"]) + " |")
    lines.append(f"\nSlope spread (max − min over sizes with a slope): {_fs(r['slope_spread'], 3)}. Figure: `figs/exp1b_scale.pdf`.\n")


def exp4_section(lines):
    from exp4_depth_perturbation import MODELS, REL_DEPTHS, decide
    runs = [(m, r) for m in MODELS if (r := load(f"exp4_{SHORT[m]}.json")) is not None]
    if not runs:
        return
    lines.append("## Experiment 4 — invariant vs landscape along depth (exp4)\n")
    lines.append("Spec: `experiments/IDE-TASK-exp4-depth-perturbation.md`. δ added once to x_0, ‖δ‖_F = 1e-3 × mean token norm; "
                 "50 contexts × 20 draws = 1,000 perturbed passes per model. Readouts over positions ≥ 1.\n")
    d = decide()
    if d is not None:
        lines.append("### Decision rules (§4, at l = N)\n")
        lines.append("| rule | numbers | outcome |")
        lines.append("|---|---|---|")
        lines.append("| R1: median a_N of every pre-LN model ≥ 3 × openai-gpt | a_N: " + ", ".join(f"{k} {v:.3g}" for k, v in d["R1"]["a_N"].items())
                     + "; ratios to openai-gpt: " + ", ".join(f"{k} {v:.2f}" for k, v in d["R1"]["ratio_to_openai_gpt"].items())
                     + f" | {f(d['R1']['met'])} |")
        lines.append("| R2: max/min median g_N across the four models < 3 | g_N: " + ", ".join(f"{k} {v:.3g}" for k, v in d["R2"]["g_N"].items())
                     + f"; max/min = {d['R2']['max_over_min']:.2f}; most angularly robust: {d['R2']['most_angularly_robust']} | {f(d['R2']['met'])} |")
        lines.append("")
    lines.append("### Per-layer values at relative depth l/N = " + ", ".join(map(str, REL_DEPTHS)) + "\n")
    lines.append("Nearest layer to each l/N. a = median (q25–q75); g = median; θ̄ and max-θ medians in radians; identity = token-identity fraction (unperturbed).\n")
    lines.append("| model | l/N | layer | a_l | g_l | θ̄_l | max θ_l | identity |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for m, r in runs:
        N = r["n_layers"]
        for rd in REL_DEPTHS:
            l = int(round(rd * N))
            lines.append(f"| {SHORT[m]} | {rd} | {l} | {r['a']['median'][l]:.3g} ({r['a']['q25'][l]:.3g}–{r['a']['q75'][l]:.3g}) | "
                         f"{r['g']['median'][l]:.3g} | {r['theta_mean']['median'][l]:.3g} | {r['theta_max_median'][l]:.3g} | "
                         f"{r['token_identity'][l]:.3f} |")
    lines.append("\nToken identity at layer 0 / N: " + "; ".join(f"{SHORT[m]} {r['token_identity'][0]:.3f} / {r['token_identity'][-1]:.3f}" for m, r in runs)
                 + ". Figure: `figs/exp4_depth_perturbation.pdf`.\n")


def exp3_section(lines):
    r = load("exp3_gpt2.json")
    if r is None:
        return
    names = list(r["conditions"])
    lines.append("## Experiment 3 — non-normality of real attention Jacobians (spec §5)\n")
    lines.append(f"gpt2, {len(r['context_tokens'])}-token context {json.dumps(r['context_text'])}; "
                 f"J is {r['jacobian_shape'][0]} × {r['jacobian_shape'][1]}; index {r['index']}.\n")
    lines.append("| layer | " + " | ".join(names) + " |")
    lines.append("|---|" + "---|" * len(names))
    for layer, row in r["table"].items():
        lines.append(f"| {layer} | " + " | ".join(f(row[n]["index"]) for n in names) + " |")
    lines.append("\n‖J‖_F:\n")
    lines.append("| layer | " + " | ".join(names) + " |")
    lines.append("|---|" + "---|" * len(names))
    for layer, row in r["table"].items():
        lines.append(f"| {layer} | " + " | ".join(f"{row[n]['jacobian_fro_norm']:.4g}" for n in names) + " |")
    lines.append("\n### Prediction checks\n")
    lines.append("| layer | P1: pattern-only/no-mask lowest | P2: mask raises (pattern-only) | P2: mask raises (full OV) | P3: OV raises (no mask) | P3: OV raises (mask) |")
    lines.append("|---|---|---|---|---|---|")
    for layer, c in r["prediction_checks"].items():
        cells = [c["P1_pattern_only_no_mask_lowest"], c["P2_mask_raises"]["pattern_only"], c["P2_mask_raises"]["full_ov"],
                 c["P3_ov_raises"]["no_mask"], c["P3_ov_raises"]["mask"]]
        lines.append(f"| {layer} | " + " | ".join("yes" if x else "**no**" for x in cells) + " |")
    s = r["sanity_full_ov_mask_vs_hf_max_abs_diff"]
    lines.append("\nSanity: the reimplemented full-OV/mask sublayer (float64) against HF's attention module (float32), "
                 "max |difference| per layer: " + ", ".join(f"{k}: {v:.2g}" for k, v in s.items()) + ".\n")


def env_section(lines):
    lines.append("## Environment and wall time\n")
    lines.append("| result file | model revision | python | torch | transformers | numpy | platform | threads | wall time (s) |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    envs = [(p.name, e) for p in sorted(RESULTS.glob("exp*.json")) if (e := json.loads(p.read_text()).get("environment"))]
    for name, e in envs:
        rev = e.get("model_revision") or model_revision(e["model_id"])
        lines.append(f"| {name} | {(rev or '')[:10]} | {e['python']} | {e['torch']} | {e['transformers']} | "
                     f"{e['numpy']} | {e['platform']} | {e['torch_threads']} | {e.get('wall_time_s')} |")
    ram = next((e.get("ram_bytes") for _, e in envs), None)
    lines.append(f"\nCPU only. Models run in fp32 (Exp 3 casts the studied block to float64). RAM: {ram / 2**30:.0f} GiB. Seed 0, deterministic algorithms on. "
                 "Model revisions missing from a JSON (transformers 5 dropped `config._commit_hash`) are resolved from the local HF cache when this report is written. "
                 "The wall time of an exp1 run covers the main run; the ambiguity file's wall time is cumulative from the start of the same run. "
                 "`exp1b_scale.json` is computed from the exp1b JSONs and has no environment block of its own. "
                 "The exp1b pythia-410m wall time includes about 20 minutes during which the process was paused (SIGSTOP) to cool the machine.\n" if ram else "")


def main():
    lines = ["# Results — trained-model measurements\n",
             "Generated by `report.py` from `results/*.json`. Measured numbers only, no interpretation. "
             "The rules being tested are the pre-registered ones in `README.md` §3.4, §4 and §5.\n"]
    exp1_section(lines)
    exp1b_section(lines)
    exp1c_section(lines)
    exp2_section(lines)
    exp3_section(lines)
    exp4_section(lines)
    env_section(lines)
    lines.append(NOTES)
    (HERE / "results.md").write_text("\n".join(lines))
    print("wrote results.md")


if __name__ == "__main__":
    main()
