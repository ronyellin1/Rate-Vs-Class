"""Experiment 1'' (exp1c): is the leak the model's dynamics or a sampling artifact?

    python exp1c_decoding.py run --model gpt2 --decoding nucleus   # results/exp1c_<model>_<arm>.json
    python exp1c_decoding.py compare                               # results/exp1c_comparison.json
    python exp1c_decoding.py plot                                  # figs/exp1c_decoding.{pdf,png}

Spec: experiments/IDE-TASK-exp1c-decoding.md. Exp 1' main arm (exp1b_sliding_window.py) with
the decoder switched and all 10 slot-value pairs per template. The exp1b helpers (mentions,
degenerate, aggregate, decide, the rule constants) are imported unchanged; exp1b's own code
paths are not modified.

Fixed before the run (choices the spec leaves open):
- The --decoding switch lives in this script, not in exp1b_sliding_window.py, so the exp1b
  code paths stay byte-identical. Arms: nucleus = temperature 1.0, top_k 0, top_p 0.9;
  lowtemp = temperature 0.7, top_k 0, top_p 1.0. No repetition penalty. Everything else is
  exp1b's trajectory: W = 64, 10 hops, BOS on the initial context only, EOS does not stop
  generation, probe = window + encode("\\n\\n" + probe), targets = first token of " " + value.
- Seed: int(sha256(f"{model_id}|{template}|{pair}|{context}|{decoding}").hexdigest()[:8], 16).
- Window after hop k >= 1 = generated[64(k-1) : 64k] (every hop adds exactly 64 tokens), the
  same tokens the probe sees.
- Topic persistence at hop k >= 1: the decoded window contains at least one content word of
  the prefix, whole word, case-insensitive. Words of the prefix = re.findall(r"\\w+"); content
  words = those not in STOP_WORDS below (case-insensitive). Digits are content. The prefix
  includes the trajectory's own slot value, so it counts as a content word unless it is a stop
  word itself (S8 "the", "these", "those"; C4 "May" is dropped as the modal "may"; "deadline"
  remains). The pure arm's persistence is recomputed by `compare` from the stored exp1b
  generated ids with the same function.
- Decision rules R1'-R3' (exp1b constants, unchanged) are evaluated per arm on all 10 pairs
  (the arm's design, stored as "decision") and on pairs 0-4 ("decision_pairs_0_4").
- Comparison (spec §4): the pure arm exists only on pairs 0-4. On "pairs_0_4" every arm is
  restricted to pairs 0-4; on "all_pairs" nucleus and lowtemp use pairs 0-9 and pure its
  pairs 0-4 (its n is reported). Differences arm - pure with SE sqrt(p1q1/n1 + p2q2/n2).
  The §1 band check: |nucleus - pure| <= 0.10 on commitment accuracy at every k >= 1, pairs 0-4.
- Wilson 95 % intervals (common.wilson, z = 1.96) on every accuracy.
- Figure: arms on their available pairs (pure 0-4, others 0-9), n in the legend.
"""

import argparse
import hashlib
import json
import re
import time

import numpy as np
import torch

from common import FIGS, PAIRS, RESULTS, SHORT, bos_id, encode, environment, load, next_token_dists, tv, wilson, write_json
from exp1b_sliding_window import (HOPS, K_PROBE, PROBE_JOIN, SURFACE_IDS, W, aggregate, decide, degenerate,
                                  mentions)

N_PAIRS = 10
DECODINGS = {
    "nucleus": {"do_sample": True, "temperature": 1.0, "top_k": 0, "top_p": 0.9},
    "lowtemp": {"do_sample": True, "temperature": 0.7, "top_k": 0, "top_p": 1.0},
}
MODELS = ["gpt2", "EleutherAI/pythia-160m", "EleutherAI/pythia-410m"]
ARMS = ["pure", "nucleus", "lowtemp"]
SUBSETS = {"pairs_0_4": range(0, 5), "all_pairs": range(0, N_PAIRS)}
BAND = 0.10

STOP_WORDS = set("""
a an the
in on at to of by for with from into onto over under about after before between during through
than via per up down out off within without across along around behind beyond near toward towards upon
i me my mine we us our ours you your yours he him his she her hers it its they them their theirs
this that these those who whom whose which what
is are was were be been being am has have had do does did will would shall should can could may might must
and or but nor so yet if because although though while whereas
""".split())


def contexts():
    """260 records: exp1b's contexts() with all 10 pairs per template."""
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


def seed_for(model_id, r, decoding):
    key = f"{model_id}|{r['template']}|{r['pair']}|{r['context']}|{decoding}"
    return int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)


def content_words(prefix):
    return sorted({w.lower() for w in re.findall(r"\w+", prefix) if w.lower() not in STOP_WORDS})


def topic_persistence(tok, prefix, generated):
    """{k: bool} for k >= 1 in K_PROBE: the window after hop k contains a content word of the prefix."""
    words = content_words(prefix)
    out = {}
    for k in K_PROBE[1:]:
        text = tok.decode(generated[W * (k - 1):W * k])
        out[k] = any(mentions(text, w) for w in words)
    return out


def trajectory(model, tok, r, seed, gen_kwargs):
    """exp1b.trajectory with the generate kwargs passed in."""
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
                             max_new_tokens=W, pad_token_id=bos, **gen_kwargs)
        new = out[0, len(window):].tolist()
        assert len(new) == W, f"hop {k} gave {len(new)} tokens"
        generated += new
        window = (prefix_ids + generated)[-W:]
        assert window == generated[W * (k - 1):W * k]
        if k in K_PROBE:
            probes[k] = read(window)
    text_by_k = {k: tok.decode(generated[:W * k]) for k in K_PROBE if k > 0}
    topic = topic_persistence(tok, r["prefix"], generated)
    per_k = {}
    for k in K_PROBE:
        q = probes[k]
        own, oth = float(q[t_own]), float(q[t_oth])
        row = {"p_own": own, "p_other": oth, "pref": own / (own + oth) if own + oth > 0 else 0.5, "correct": own > oth}
        if k > 0:
            row.update(own_mention=mentions(text_by_k[k], r["own"]), other_mention=mentions(text_by_k[k], r["other"]),
                       topic=topic[k])
        per_k[k] = row
    return probes, per_k, generated


def summarize(rows):
    """exp1b.aggregate plus Wilson intervals and topic persistence."""
    agg = aggregate(rows)
    agg["accuracy_wilson95"] = [wilson(p, agg["n"]) for p in agg["accuracy"]]
    agg["topic_persistence"] = [None] + [float(np.mean([r["per_k"][k]["topic"] for r in rows])) for k in K_PROBE[1:]]
    return agg


def blocks_for(trajs, tv_rows, pairs):
    blocks, by_template = {}, {}
    for cls in ("commitment", "surface"):
        rows = [t for t in trajs if t["class"] == cls and t["pair"] in pairs]
        blocks[cls] = summarize(rows)
        tvs = np.array([x["tv"] for x in tv_rows if x["class"] == cls and x["pair"] in pairs])
        blocks[cls]["tv_median"] = np.median(tvs, 0)
        blocks[cls]["tv_mean"] = tvs.mean(0)
        for tid in dict.fromkeys(t["template"] for t in rows):
            by_template[tid] = summarize([t for t in rows if t["template"] == tid])
            by_template[tid]["class"] = cls
            by_template[tid]["tv_median"] = np.median([x["tv"] for x in tv_rows if x["template"] == tid and x["pair"] in pairs], 0)
    return blocks, by_template


def cmd_run(args):
    t0 = time.time()
    gen_kwargs = DECODINGS[args.decoding]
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
        seed = seed_for(args.model, r, args.decoding)
        probes, per_k, generated = trajectory(model, tok, r, seed, gen_kwargs)
        probe_dists[(r["template"], r["pair"], r["context"])] = probes
        trajs.append({**r, "seed": seed, "content_words": content_words(r["prefix"]), "per_k": per_k,
                      "degenerate": degenerate(generated), "generated_ids": generated, "generated_text": tok.decode(generated)})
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

    blocks, by_template = blocks_for(trajs, tv_rows, SUBSETS["all_pairs"])
    blocks04, by_template04 = blocks_for(trajs, tv_rows, SUBSETS["pairs_0_4"])
    res = {
        "model": args.model, "arm": args.decoding, "W": W, "hops": HOPS, "k": K_PROBE, "n_pairs_per_template": N_PAIRS,
        "decoding": {**gen_kwargs, "repetition_penalty": 1.0, "eos_stops_generation": False},
        "probe_join": PROBE_JOIN, "bos_on_initial_context_only": True, "stop_words": sorted(STOP_WORDS),
        "decision": decide(blocks),
        "decision_pairs_0_4": decide(blocks04),
        "classes": blocks,
        "classes_pairs_0_4": blocks04,
        "by_template": by_template,
        "by_template_pairs_0_4": by_template04,
        "tv_by_pair": tv_rows,
        "bias_reference": bias,
        "multi_token_values": [{"template": t, "value": v, "ids": list(ids)} for t, v, ids in multi_token],
        "trajectories": trajs,
        "environment": environment(args.model, model, time.time() - t0),
    }
    write_json(RESULTS / f"exp1c_{SHORT[args.model]}_{args.decoding}.json", res)
    print(json.dumps({"model": args.model, "arm": args.decoding, "decision": res["decision"],
                      "accuracy": {c: b["accuracy"] for c, b in blocks.items()},
                      "topic": {c: b["topic_persistence"] for c, b in blocks.items()}}, indent=1, default=str))


# ---------------------------------------------------------------- comparison (§4)
def arm_rows(model_id, arm):
    """Trajectory records of one arm with per_k keyed by int k and topic set, or None if not run."""
    from transformers import AutoTokenizer

    name = f"exp1b_{SHORT[model_id]}.json" if arm == "pure" else f"exp1c_{SHORT[model_id]}_{arm}.json"
    p = RESULTS / name
    if not p.exists():
        return None
    trajs = json.loads(p.read_text())["trajectories"]
    tok = AutoTokenizer.from_pretrained(model_id) if arm == "pure" else None
    for t in trajs:
        t["per_k"] = {int(k): v for k, v in t["per_k"].items()}
        if arm == "pure":
            topic = topic_persistence(tok, t["prefix"], t["generated_ids"])
            for k, v in topic.items():
                t["per_k"][k]["topic"] = v
    return trajs


def class_stats(rows):
    ks = K_PROBE[1:]
    n = len(rows)
    acc = [float(np.mean([r["per_k"][k]["correct"] for r in rows])) for k in ks]
    return {"n": n, "k": ks, "accuracy": acc, "wilson95": [wilson(p, n) for p in acc],
            "own_mention": [float(np.mean([r["per_k"][k]["own_mention"] for r in rows])) for k in ks],
            "other_mention": [float(np.mean([r["per_k"][k]["other_mention"] for r in rows])) for k in ks],
            "topic_persistence": [float(np.mean([r["per_k"][k]["topic"] for r in rows])) for k in ks],
            "degenerate": int(sum(r["degenerate"] for r in rows))}


def diff(a, b):
    out = []
    for p1, p2 in zip(a["accuracy"], b["accuracy"]):
        out.append({"diff": p1 - p2, "se": float(np.sqrt(p1 * (1 - p1) / a["n"] + p2 * (1 - p2) / b["n"]))})
    return out


def cmd_compare(_args):
    res = {"k": K_PROBE[1:], "band": BAND, "note": "pure arm (exp1b) exists on pairs 0-4 only; on all_pairs it keeps n = its pairs 0-4",
           "models": {}}
    for m in MODELS:
        arms = {a: rows for a in ARMS if (rows := arm_rows(m, a)) is not None}
        if "pure" not in arms or len(arms) < 2:
            continue
        mres = {}
        for sub, pairs in SUBSETS.items():
            srows = {a: [t for t in rows if t["pair"] in pairs] for a, rows in arms.items()}
            stats = {a: {cls: class_stats([t for t in rows if t["class"] == cls]) for cls in ("commitment", "surface")}
                     for a, rows in srows.items()}
            diffs = {f"{a}-pure": {cls: diff(stats[a][cls], stats["pure"][cls]) for cls in ("commitment", "surface")}
                     for a in stats if a != "pure"}
            mres[sub] = {"arms": stats, "differences": diffs}
        reading = {}
        if "nucleus" in arms:
            d = mres["pairs_0_4"]["differences"]["nucleus-pure"]["commitment"]
            rn = json.loads((RESULTS / f"exp1c_{SHORT[m]}_nucleus.json").read_text())
            # Rounded before comparing: a difference of exactly 0.10 (8/80) sits on the band edge.
            reading = {"max_abs_diff_commitment_k_ge_1_pairs_0_4": round(max(abs(x["diff"]) for x in d), 9),
                       "within_band_every_k": all(round(abs(x["diff"]), 9) <= BAND for x in d),
                       "nucleus_R1_met": rn["decision"]["R1"]["met"], "nucleus_R2_met": rn["decision"]["R2"]["met"],
                       "nucleus_R2_value": rn["decision"]["R2"]["value"],
                       "nucleus_R1_met_pairs_0_4": rn["decision_pairs_0_4"]["R1"]["met"],
                       "nucleus_R2_met_pairs_0_4": rn["decision_pairs_0_4"]["R2"]["met"]}
        mres["reading_inputs"] = reading
        res["models"][SHORT[m]] = mres
    write_json(RESULTS / "exp1c_comparison.json", res)
    print(json.dumps({m: r["reading_inputs"] for m, r in res["models"].items()}, indent=1))


def _x(k):
    return 1.0 + 3.0 * np.log10(k)


def cmd_plot(_args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    comp = json.loads((RESULTS / "exp1c_comparison.json").read_text())["models"]
    models = list(comp)
    color = {"pure": "#7f7f7f", "nucleus": "#1f77b4", "lowtemp": "#d62728"}
    ks = K_PROBE[1:]
    xs = np.array([_x(k) for k in ks])
    fig, axs = plt.subplots(3, len(models), figsize=(5 * len(models), 11), squeeze=False)
    for j, m in enumerate(models):
        arms = comp[m]["all_pairs"]["arms"]
        off = {a: (i - (len(arms) - 1) / 2) * 0.06 for i, a in enumerate(arms)}
        a_ax, b_ax, c_ax = axs[0, j], axs[1, j], axs[2, j]
        for arm, st in arms.items():
            c = st["commitment"]
            lo = [p - w[0] for p, w in zip(c["accuracy"], c["wilson95"])]
            hi = [w[1] - p for p, w in zip(c["accuracy"], c["wilson95"])]
            a_ax.errorbar(xs + off[arm], c["accuracy"], yerr=[lo, hi], fmt="o-", color=color[arm], capsize=3,
                          label=f"{arm} (n = {c['n']})")
            b_ax.plot(xs, c["own_mention"], "o-", color=color[arm], label=f"{arm} own value")
            b_ax.plot(xs, c["other_mention"], "x:", color=color[arm], label=f"{arm} other value")
            for cls, style in (("commitment", "o-"), ("surface", "s--")):
                c_ax.plot(xs, st[cls]["topic_persistence"], style, color=color[arm], label=f"{arm} {cls}")
        a_ax.axhline(0.5, color="gray", lw=0.8, ls=":")
        a_ax.set_title(f"(a) {m}: commitment accuracy, 95 % Wilson")
        a_ax.set_ylabel("P(own) > P(other)")
        b_ax.set_title(f"(b) {m}: commitment value re-mentioned")
        b_ax.set_ylabel("fraction of trajectories")
        c_ax.set_title(f"(c) {m}: topic persistence in the window")
        c_ax.set_ylabel("window holds a prefix content word")
        for ax in (a_ax, b_ax, c_ax):
            ax.set_ylim(0, 1.02)
            ax.set_xticks(xs)
            ax.set_xticklabels([str(k) for k in ks])
            ax.set_xlabel("window hops k (W = 64; log scale)")
            ax.legend(fontsize=7)
    fig.tight_layout()
    FIGS.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIGS / f"exp1c_decoding.{ext}", dpi=150)
    print("wrote figs/exp1c_decoding.pdf/.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True, choices=MODELS)
    r.add_argument("--decoding", required=True, choices=list(DECODINGS))
    r.set_defaults(fn=cmd_run)
    sub.add_parser("compare").set_defaults(fn=cmd_compare)
    sub.add_parser("plot").set_defaults(fn=cmd_plot)
    args = ap.parse_args()
    torch.set_grad_enabled(False)
    args.fn(args)


if __name__ == "__main__":
    main()
