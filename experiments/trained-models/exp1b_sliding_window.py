"""Experiment 1' (exp1b): does a commitment survive the model's own dynamics?

    python exp1b_sliding_window.py run --model gpt2        # results/exp1b_<model>.json (main arm, §2)
    python exp1b_sliding_window.py ambiguity --model gpt2  # results/exp1b_ambiguity_<model>.json (§3b)
    python exp1b_sliding_window.py scale                   # results/exp1b_scale.json, figs/exp1b_scale.* (§3c)
    python exp1b_sliding_window.py plot                    # figs/exp1b_sliding_window.{pdf,png}

Spec: experiments/IDE-TASK-exp1b-sliding-window.md. Each context (BOS + prefix) starts one
trajectory: generate W = 64 tokens by pure sampling, keep the last 64 tokens of
(prefix + generated) as the window, repeat for 10 hops. At hop k in {0, 1, 2, 5, 10} the
probe is appended and P(own) vs P(other) is read at its last position.

Fixed before the run (choices the spec leaves open):
- Windows after the first carry no BOS: generation and the probe both see exactly the
  64-token window. Only the initial context (k = 0) is BOS + prefix.
- EOS does not stop generation (generation_config.eos_token_id = None); a sampled EOS stays
  in the text as an ordinary token, so every hop is exactly 64 tokens.
- "prefix + generated" is taken in tokens: encode(prefix) + generated ids. Since a hop adds
  64 tokens, the window after hop k is generated[64(k-1) : 64k].
- Probe tokens: window + encode("\\n\\n" + probe), as in Exp 1. k = 0: BOS + encode(prefix) +
  encode("\\n\\n" + probe).
- Targets: first token of " " + value. Pairs whose two first tokens coincide would be
  unscorable; none do (asserted). Multi-token values are logged in the JSON.
- Re-mention: whole-word, case-insensitive regex on the decoded generated text up to hop k.
  For S5 (casing pairs) own and other are the same word case-insensitively, so its two rates
  are identical by construction.
- Degenerate: any token 16-gram occurs more than 3 times in the 640 generated tokens.
- Seed: int(sha256(f"{model_id}|{template}|{pair}|{context}").hexdigest()[:8], 16), context
  "A" or "B", set with torch.manual_seed right before the trajectory's first hop.

Ambiguity arm (§3b), fixed before its first run:
- Seed key f"{model_id}|{template}|{i}|{version}", i = trajectory 0..4 in the pair slot and
  version X / X_A / X_B in the context slot.
- Initial context BOS + text; hops, window and EOS handling as in the main arm.
- Lexical: n_A, n_B = total whole-word, case-insensitive occurrences of the spec's sense words
  in the decoded generated text up to hop k (prefix excluded). Side = A / B / tie (n_A = n_B
  > 0, c = 0) / none (n_A + n_B = 0, c undefined).
- Referential: probe at the window after hop k; targets first token of " " + name; side = the
  larger probability.
- Own reading: X_A -> A, X_B -> B; "own" fraction counted over trajectories with side A or B.
- Median c_k per version is over trajectories with c defined, pooled over the six templates;
  per-kind and per-template medians alongside.

Scale arm (§3c): A_k = commitment accuracy - 0.5 at k = 1, 2, 5, 10 from the main-arm JSON of
each Pythia size; slope of log A_k vs log k by least squares over the k with A_k > 0.02, None
when fewer than two such k. The log-log figure draws only points with A_k > 0.

Figure: panels (a)-(b) of exp1b_sliding_window show the main-arm models gpt2 and pythia-160m;
the larger Pythia sizes appear in the scale figure.
"""

import argparse
import hashlib
import json
import re
import time
from collections import Counter

import numpy as np
import torch

from common import FIGS, PAIRS, RESULTS, SHORT, bos_id, encode, environment, load, next_token_dists, tv, write_json

W = 64
HOPS = 10
K_PROBE = [0, 1, 2, 5, 10]
N_PAIRS = 5
PROBE_JOIN = "\n\n"
SURFACE_IDS = ["S1", "S3", "S5", "S6", "S8"]
NGRAM, NGRAM_MAX = 16, 3
MAIN_MODELS = ["gpt2", "EleutherAI/pythia-160m"]
SCALE_MODELS = ["EleutherAI/pythia-160m", "EleutherAI/pythia-410m", "EleutherAI/pythia-1b", "EleutherAI/pythia-1.4b"]
EXP1B_MODELS = ["gpt2", "EleutherAI/pythia-160m", "EleutherAI/pythia-410m", "EleutherAI/pythia-1b", "EleutherAI/pythia-1.4b"]

# Ambiguity arm (spec §3b).
AMB_K = [1, 2, 5, 10]
AMB_TRAJ = 5
SENSE_WORDS = {
    "A1": (["river", "water", "shore", "stream", "fish", "boat", "bridge", "mud"],
           ["money", "account", "cash", "loan", "deposit", "teller", "savings", "interest"]),
    "A2": (["wooden", "baseball", "swing", "hit", "ball", "player", "pitch", "game"],
           ["flying", "wings", "cave", "night", "fly", "animal", "nocturnal", "echo"]),
    "A3": (["construction", "steel", "lifting", "site", "operator", "cable", "tower", "load"],
           ["bird", "wading", "feathers", "wings", "marsh", "flew", "nest", "legs"]),
}
REF_PROBES = {
    "A4": ("The one who finished work was", "Anna", "Maria"),
    "A5": ("The one who was late was", "John", "Peter"),
    "A6": ("The one who arrived was", "Lucy", "Emma"),
}

# Scale arm (spec §3c).
SCALE_K = [1, 2, 5, 10]
SCALE_MIN_A = 0.02

# Decision rules (spec §5, pre-registered; do not edit).
R1_K = [1, 2, 5, 10]
R1_MIN_DIFF = 0.15
R2_K, R2_MIN_ACC = 10, 0.65
R3_K = [2, 5, 10]
R3_BAND = (0.40, 0.60)


def contexts():
    """160 records: (class, template, pair, context, prefix, probe, own, other)."""
    t = json.loads((PAIRS / "templates.json").read_text())
    probes = json.loads((PAIRS / "surface_probes.json").read_text())
    out = []
    for cls, tpls in (("commitment", t["commitment"]), ("surface", [s for s in t["surface"] if s["id"] in SURFACE_IDS])):
        for tpl in tpls:
            probe = tpl["probe"] if cls == "commitment" else probes[tpl["id"]]
            for j, (a, b) in enumerate(tpl["pairs"][:N_PAIRS]):
                for c, own, other in (("A", a, b), ("B", b, a)):
                    out.append({"class": cls, "template": tpl["id"], "kind": tpl["kind"], "pair": j, "context": c,
                                "prefix": tpl["prefix"].replace("{slot}", own), "probe": probe,
                                "own": own, "other": other})
    return out


def seed_for(model_id, r):
    key = f"{model_id}|{r['template']}|{r['pair']}|{r['context']}"
    return int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)


def mentions(text, value):
    return re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", text, re.IGNORECASE) is not None


def degenerate(ids):
    grams = Counter(tuple(ids[i:i + NGRAM]) for i in range(len(ids) - NGRAM + 1))
    return bool(grams) and max(grams.values()) > NGRAM_MAX


def trajectory(model, tok, r, seed):
    bos = bos_id(tok)
    prefix_ids = encode(tok, r["prefix"])
    probe_ids = encode(tok, PROBE_JOIN + r["probe"])
    t_own, t_oth = encode(tok, " " + r["own"])[0], encode(tok, " " + r["other"])[0]
    torch.manual_seed(seed)
    window, generated, probes = [bos] + prefix_ids, [], {}

    def read(ids):
        return next_token_dists(model, ids + probe_ids)[-1]

    probes[0] = read(window)
    for k in range(1, HOPS + 1):
        out = model.generate(input_ids=torch.as_tensor([window]), attention_mask=torch.ones(1, len(window), dtype=torch.long),
                             max_new_tokens=W, do_sample=True, temperature=1.0, top_k=0, top_p=1.0,
                             pad_token_id=bos)
        new = out[0, len(window):].tolist()
        assert len(new) == W, f"hop {k} gave {len(new)} tokens"
        generated += new
        window = (prefix_ids + generated)[-W:]
        if k in K_PROBE:
            probes[k] = read(window)
    text_by_k = {k: tok.decode(generated[:W * k]) for k in K_PROBE if k > 0}
    per_k = {}
    for k in K_PROBE:
        q = probes[k]
        own, oth = float(q[t_own]), float(q[t_oth])
        row = {"p_own": own, "p_other": oth, "pref": own / (own + oth) if own + oth > 0 else 0.5, "correct": own > oth}
        if k > 0:
            row.update(own_mention=mentions(text_by_k[k], r["own"]), other_mention=mentions(text_by_k[k], r["other"]))
        per_k[k] = row
    return probes, per_k, generated


def aggregate(rows):
    """rows: trajectory records of one class (or template) -> arrays over K_PROBE."""
    agg = {"k": K_PROBE, "n": len(rows)}
    agg["accuracy"] = [float(np.mean([r["per_k"][k]["correct"] for r in rows])) for k in K_PROBE]
    agg["pref_mean"] = [float(np.mean([r["per_k"][k]["pref"] for r in rows])) for k in K_PROBE]
    agg["pref_median"] = [float(np.median([r["per_k"][k]["pref"] for r in rows])) for k in K_PROBE]
    agg["own_mention"] = [None] + [float(np.mean([r["per_k"][k]["own_mention"] for r in rows])) for k in K_PROBE[1:]]
    agg["other_mention"] = [None] + [float(np.mean([r["per_k"][k]["other_mention"] for r in rows])) for k in K_PROBE[1:]]
    agg["degenerate"] = int(sum(r["degenerate"] for r in rows))
    return agg


def decide(blocks):
    c, s = blocks["commitment"]["accuracy"], blocks["surface"]["accuracy"]
    i = {k: K_PROBE.index(k) for k in K_PROBE}
    diffs = {k: c[i[k]] - s[i[k]] for k in R1_K}
    r1 = all(d >= R1_MIN_DIFF for d in diffs.values())
    r2 = c[i[R2_K]] >= R2_MIN_ACC
    r3 = all(R3_BAND[0] <= s[i[k]] <= R3_BAND[1] for k in R3_K)
    return {
        "R1": {"rule": f"commit acc - surface acc >= {R1_MIN_DIFF} at k in {R1_K}", "diff_by_k": diffs, "met": r1},
        "R2": {"rule": f"commit acc at k={R2_K} >= {R2_MIN_ACC}", "value": c[i[R2_K]], "met": r2},
        "R3": {"rule": f"surface acc in {list(R3_BAND)} at k in {R3_K}", "values": {k: s[i[k]] for k in R3_K}, "met": r3},
        "all_met": r1 and r2 and r3,
    }


def cmd_run(args):
    t0 = time.time()
    model, tok = load(args.model)
    model.generation_config.eos_token_id = None
    bos = bos_id(tok)
    recs = contexts()
    multi_token = sorted({(r["template"], v, tuple(encode(tok, " " + v))) for r in recs for v in (r["own"], r["other"])
                          if len(encode(tok, " " + v)) > 1})
    for r in recs:
        assert encode(tok, " " + r["own"])[0] != encode(tok, " " + r["other"])[0], r

    trajs, probe_dists = [], {}
    for n, r in enumerate(recs):
        seed = seed_for(args.model, r)
        probes, per_k, generated = trajectory(model, tok, r, seed)
        probe_dists[(r["template"], r["pair"], r["context"])] = probes
        trajs.append({**r, "seed": seed, "per_k": per_k, "degenerate": degenerate(generated),
                      "generated_ids": generated, "generated_text": tok.decode(generated)})
        if (n + 1) % 10 == 0:
            print(f"{n + 1}/{len(recs)}  {time.time() - t0:.0f}s", flush=True)

    tv_rows = []
    for r in recs:
        if r["context"] == "A":
            pa = probe_dists[(r["template"], r["pair"], "A")]
            pb = probe_dists[(r["template"], r["pair"], "B")]
            tv_rows.append({"class": r["class"], "template": r["template"], "pair": r["pair"],
                            "tv": [float(tv(pa[k], pb[k])) for k in K_PROBE]})

    bias = []
    for r in recs:
        if r["context"] == "A":
            q = next_token_dists(model, [bos] + encode(tok, r["probe"]))[-1]
            pa, pb = float(q[encode(tok, " " + r["own"])[0]]), float(q[encode(tok, " " + r["other"])[0]])
            bias.append({"class": r["class"], "template": r["template"], "pair": r["pair"], "a": r["own"], "b": r["other"],
                         "p_a": pa, "p_b": pb, "pref_a": pa / (pa + pb)})

    blocks, by_template = {}, {}
    for cls in ("commitment", "surface"):
        rows = [t for t in trajs if t["class"] == cls]
        blocks[cls] = aggregate(rows)
        tvs = np.array([x["tv"] for x in tv_rows if x["class"] == cls])
        blocks[cls]["tv_median"] = np.median(tvs, 0)
        blocks[cls]["tv_mean"] = tvs.mean(0)
        for tid in dict.fromkeys(t["template"] for t in rows):
            by_template[tid] = aggregate([t for t in rows if t["template"] == tid])
            by_template[tid]["class"] = cls
            by_template[tid]["tv_median"] = np.median([x["tv"] for x in tv_rows if x["template"] == tid], 0)

    res = {
        "model": args.model, "W": W, "hops": HOPS, "k": K_PROBE, "n_pairs_per_template": N_PAIRS,
        "sampling": "pure: temperature 1.0, top_k 0, top_p 1.0, no repetition penalty; EOS does not stop generation",
        "probe_join": PROBE_JOIN, "bos_on_initial_context_only": True,
        "decision": decide(blocks),
        "classes": blocks,
        "by_template": by_template,
        "tv_by_pair": tv_rows,
        "bias_reference": bias,
        "multi_token_values": [{"template": t, "value": v, "ids": list(ids)} for t, v, ids in multi_token],
        "trajectories": trajs,
        "environment": environment(args.model, model, time.time() - t0),
    }
    write_json(RESULTS / f"exp1b_{SHORT[args.model]}.json", res)
    print(json.dumps({"model": args.model, "decision": res["decision"],
                      "accuracy": {c: b["accuracy"] for c, b in blocks.items()}}, indent=1, default=str))


# ---------------------------------------------------------------- ambiguity arm (§3b)
def count_words(text, words):
    return sum(len(re.findall(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text, re.IGNORECASE)) for w in words)


def side_of(a, b):
    if a + b == 0:
        return "none", None
    if a == b:
        return "tie", 0.0
    return ("A" if a > b else "B"), abs(a - b) / (a + b)


def ambiguity_trajectory(model, tok, text, seed, ref=None):
    """Sliding-window generation from BOS + text; referential probe dists at AMB_K if ref."""
    bos = bos_id(tok)
    prefix_ids = encode(tok, text)
    torch.manual_seed(seed)
    window, generated, probes = [bos] + prefix_ids, [], {}
    for k in range(1, HOPS + 1):
        out = model.generate(input_ids=torch.as_tensor([window]), attention_mask=torch.ones(1, len(window), dtype=torch.long),
                             max_new_tokens=W, do_sample=True, temperature=1.0, top_k=0, top_p=1.0,
                             pad_token_id=bos)
        new = out[0, len(window):].tolist()
        assert len(new) == W, f"hop {k} gave {len(new)} tokens"
        generated += new
        window = (prefix_ids + generated)[-W:]
        if ref is not None and k in AMB_K:
            q = next_token_dists(model, window + encode(tok, PROBE_JOIN + ref[0]))[-1]
            probes[k] = (float(q[encode(tok, " " + ref[1])[0]]), float(q[encode(tok, " " + ref[2])[0]]))
    return generated, probes


def cmd_ambiguity(args):
    t0 = time.time()
    model, tok = load(args.model)
    model.generation_config.eos_token_id = None
    t = json.loads((PAIRS / "templates.json").read_text())
    trajs = []
    for tpl in t["ambiguity"]:
        tid, ref = tpl["id"], REF_PROBES.get(tpl["id"])
        for version, key in (("X", "x"), ("X_A", "x_a"), ("X_B", "x_b")):
            for i in range(AMB_TRAJ):
                seed = int(hashlib.sha256(f"{args.model}|{tid}|{i}|{version}".encode()).hexdigest()[:8], 16)
                generated, probes = ambiguity_trajectory(model, tok, tpl[key], seed, ref)
                per_k = {}
                for k in AMB_K:
                    if tpl["kind"] == "lexical":
                        txt = tok.decode(generated[:W * k])
                        a, b = count_words(txt, SENSE_WORDS[tid][0]), count_words(txt, SENSE_WORDS[tid][1])
                    else:
                        a, b = probes[k]
                    side, c = side_of(a, b)
                    per_k[k] = {"n_a" if tpl["kind"] == "lexical" else "p_a": a,
                                "n_b" if tpl["kind"] == "lexical" else "p_b": b, "c": c, "side": side}
                trajs.append({"template": tid, "kind": tpl["kind"], "version": version, "i": i, "text": tpl[key],
                              "seed": seed, "per_k": per_k, "degenerate": degenerate(generated),
                              "generated_ids": generated, "generated_text": tok.decode(generated)})
        print(f"{tid} done  {time.time() - t0:.0f}s", flush=True)

    def summary(rows):
        out = {"n": len(rows)}
        for key in ("c_median", "c_mean", "undefined_frac", "side_A_frac", "side_B_frac", "tie_frac", "own_frac"):
            out[key] = []
        for k in AMB_K:
            cs = [r["per_k"][k]["c"] for r in rows if r["per_k"][k]["c"] is not None]
            sides = [r["per_k"][k]["side"] for r in rows]
            out["c_median"].append(float(np.median(cs)) if cs else None)
            out["c_mean"].append(float(np.mean(cs)) if cs else None)
            out["undefined_frac"].append(sides.count("none") / len(rows))
            out["side_A_frac"].append(sides.count("A") / len(rows))
            out["side_B_frac"].append(sides.count("B") / len(rows))
            out["tie_frac"].append(sides.count("tie") / len(rows))
            own = {"X_A": "A", "X_B": "B"}
            decided = [(r["version"], r["per_k"][k]["side"]) for r in rows if r["version"] in own and r["per_k"][k]["side"] in ("A", "B")]
            out["own_frac"].append(float(np.mean([s == own[v] for v, s in decided])) if decided else None)
        out["degenerate"] = int(sum(r["degenerate"] for r in rows))
        return out

    versions = ("X", "X_A", "X_B")
    res = {
        "model": args.model, "W": W, "hops": HOPS, "k": AMB_K, "trajectories_per_text": AMB_TRAJ,
        "sense_words": SENSE_WORDS, "referential_probes": REF_PROBES,
        "by_version": {v: summary([r for r in trajs if r["version"] == v]) for v in versions},
        "by_kind": {kind: {v: summary([r for r in trajs if r["version"] == v and r["kind"] == kind]) for v in versions}
                    for kind in ("lexical", "referential")},
        "by_template": {tid: {v: summary([r for r in trajs if r["version"] == v and r["template"] == tid]) for v in versions}
                        for tid in dict.fromkeys(r["template"] for r in trajs)},
        "trajectories": trajs,
        "environment": environment(args.model, model, time.time() - t0),
    }
    write_json(RESULTS / f"exp1b_ambiguity_{SHORT[args.model]}.json", res)
    print(json.dumps({v: {"c_median": s["c_median"], "own_frac": s["own_frac"], "undefined": s["undefined_frac"]}
                      for v, s in res["by_version"].items()}, indent=1))


# ---------------------------------------------------------------- scale arm (§3c)
def cmd_scale(_args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    idx = [K_PROBE.index(k) for k in SCALE_K]
    sizes = {}
    for m in SCALE_MODELS:
        p = RESULTS / f"exp1b_{SHORT[m]}.json"
        if not p.exists():
            continue
        r = json.loads(p.read_text())
        A = [r["classes"]["commitment"]["accuracy"][i] - 0.5 for i in idx]
        S = [r["classes"]["surface"]["accuracy"][i] - 0.5 for i in idx]
        use = [(k, a) for k, a in zip(SCALE_K, A) if a > SCALE_MIN_A]
        slope = float(np.polyfit(np.log([k for k, _ in use]), np.log([a for _, a in use]), 1)[0]) if len(use) >= 2 else None
        sizes[SHORT[m]] = {"model": m, "n_params": r["environment"].get("n_params"), "k": SCALE_K, "A_k": A,
                           "level_A1": A[0], "slope": slope, "points_used": len(use), "k_used": [k for k, _ in use],
                           "surface_A_k": S}
    slopes = [s["slope"] for s in sizes.values() if s["slope"] is not None]
    res = {"k": SCALE_K, "min_A_for_fit": SCALE_MIN_A, "sizes": sizes,
           "slope_spread": (max(slopes) - min(slopes)) if len(slopes) >= 2 else None,
           "reading_stated_in_spec": "level rises with size; slopes within ±0.3 of each other across sizes; no met/not-met rule"}
    write_json(RESULTS / "exp1b_scale.json", res)

    fig, ax = plt.subplots(figsize=(5.5, 4))
    for name, s in sizes.items():
        pts = [(k, a) for k, a in zip(SCALE_K, s["A_k"]) if a > 0]
        if pts:
            ax.plot(*zip(*pts), "o-", label=f"{name} (slope {s['slope']:.2f})" if s["slope"] is not None else f"{name} (no slope)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(SCALE_K)
    ax.set_xticklabels([str(k) for k in SCALE_K])
    ax.set_xlabel("window hops k (W = 64)")
    ax.set_ylabel("commitment accuracy − 0.5")
    ax.set_title("Pythia sizes: commitment survival vs hops")
    ax.legend(fontsize=7)
    fig.tight_layout()
    FIGS.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIGS / f"exp1b_scale.{ext}", dpi=150)
    print(json.dumps({n: {"A_k": s["A_k"], "slope": s["slope"], "points": s["points_used"]} for n, s in sizes.items()}, indent=1))


def _x(k):
    return 0.0 if k == 0 else 1.0 + 3.0 * np.log10(k)


def cmd_plot(_args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    runs = [(m, json.loads(p.read_text())) for m in MAIN_MODELS if (p := RESULTS / f"exp1b_{SHORT[m]}.json").exists()]
    colors = dict(zip(MAIN_MODELS, ["#1f77b4", "#d62728"]))
    xs = [_x(k) for k in K_PROBE]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(15, 4))
    vstyle = {"X": "o-", "X_A": "s--", "X_B": "^:"}
    for m in MAIN_MODELS:
        p = RESULTS / f"exp1b_ambiguity_{SHORT[m]}.json"
        if not p.exists():
            continue
        amb = json.loads(p.read_text())
        for v, s in amb["by_version"].items():
            pts = [(_x(k), y) for k, y in zip(AMB_K, s["c_median"]) if y is not None]
            if pts:
                c.plot(*zip(*pts), vstyle[v], color=colors[m], label=f"{SHORT[m]} {v}")
    c.set_ylim(0, 1.02)
    c.set_ylabel("median commitment index c_k")
    c.set_title("(c) ambiguity: X, X_A, X_B")
    c.set_xticks([_x(k) for k in AMB_K])
    c.set_xticklabels([str(k) for k in AMB_K])
    c.set_xlabel("window hops k (log scale)")
    c.legend(fontsize=7)
    for m, r in runs:
        a.plot(xs, r["classes"]["commitment"]["accuracy"], "o-", color=colors[m], label=f"{SHORT[m]} commitment")
        a.plot(xs, r["classes"]["surface"]["accuracy"], "s--", color=colors[m], label=f"{SHORT[m]} surface")
        b.plot(xs[1:], r["classes"]["commitment"]["own_mention"][1:], "o-", color=colors[m], label=f"{SHORT[m]} own value")
        b.plot(xs[1:], r["classes"]["commitment"]["other_mention"][1:], "x:", color=colors[m], label=f"{SHORT[m]} other value")
    a.axhline(0.5, color="gray", lw=0.8, ls=":")
    a.set_ylim(0, 1.02)
    a.set_ylabel("label accuracy  P(own) > P(other)")
    a.set_title("(a) label recovery after k window hops")
    b.set_ylim(0, 1.02)
    b.set_ylabel("fraction of trajectories")
    b.set_title("(b) commitments: value re-mentioned in generated text")
    for ax in (a, b):
        ax.set_xticks(xs)
        ax.set_xticklabels([str(k) for k in K_PROBE])
        ax.set_xlabel("window hops k  (W = 64 tokens; log scale for k ≥ 1)")
        ax.legend(fontsize=7)
    fig.tight_layout()
    FIGS.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIGS / f"exp1b_sliding_window.{ext}", dpi=150)
    print("wrote figs/exp1b_sliding_window.pdf/.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True, choices=EXP1B_MODELS)
    r.set_defaults(fn=cmd_run)
    a = sub.add_parser("ambiguity")
    a.add_argument("--model", required=True, choices=MAIN_MODELS)
    a.set_defaults(fn=cmd_ambiguity)
    sub.add_parser("scale").set_defaults(fn=cmd_scale)
    sub.add_parser("plot").set_defaults(fn=cmd_plot)
    args = ap.parse_args()
    torch.set_grad_enabled(False)
    args.fn(args)


if __name__ == "__main__":
    main()
