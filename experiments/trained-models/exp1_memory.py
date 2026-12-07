"""Experiment 1 (spec §3): do commitments survive while surface mixes?

    python exp1_memory.py generate               # pairs/*.jsonl + pairs/token_check.json
    python exp1_memory.py run --model gpt2       # results/exp1_<model>.json, exp1_ambiguity_<model>.json
    python exp1_memory.py plot                   # figs/exp1_memory.{pdf,png}

Every context is [BOS] + prefix + filler[:L] (+ "\\n\\n" + probe for commitments). The filler
is fixed shared text, so both members of a pair see identical input after the differing token.
TV_T compares p(. | ctx_A, filler_1:T) with p(. | ctx_B, filler_1:T), aligned on the filler
index T, so prefixes of different token length still line up.
"""

import argparse
import json
import re
import time

import numpy as np
import torch

from common import (
    FIGS, PAIRS, RESULTS, SHORT, TEXTS, bos_id, encode, environment, kl, load,
    next_token_dists, tv, write_json,
)

L = 256
N_FILLERS = 5
SLOPE_T_MIN = 8
PROBE_JOIN = "\n\n"
EXP1_MODELS = ["gpt2", "EleutherAI/pythia-160m", "EleutherAI/pythia-410m"]

# Decision rules (spec §3.4, pre-registered; do not edit).
R1_RATIO = 3.0
R2_COMMIT_SLOPE_MIN = -0.2
R2_SURFACE_SLOPE_MAX = -0.5
R2_FLOOR_FACTOR = 2.0
R3_ACC = 0.9


def templates():
    return json.loads((PAIRS / "templates.json").read_text())


def filler_text(i):
    return (TEXTS / f"filler_{i}.txt").read_text().strip()


# ---------------------------------------------------------------- generate

FILLER_BANNED = (
    r"\d",
    r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|"
    r"hundred|thousand|million|billion|billions|millions|first|second|third|once|twice|half|dozen)\b",
    r"\b(january|february|march|april|may|june|july|august|september|october|november|"
    r"december|monday|tuesday|wednesday|thursday|friday|saturday|sunday|spring|summer|"
    r"autumn|winter|today|tomorrow|yesterday|week|weeks|year|years|month|months)\b",
)
STOPWORDS = set(
    "a an the and or of to in on at by for with from is are was were be been it its this that "
    "these those there here as we he she they our my his her their every after when because "
    "which do not did will would should could must might need can end last some many few"
    .split()
)


def _slot_words(t):
    words = set()
    for cls in ("commitment", "surface"):
        for tpl in t[cls]:
            text = tpl["prefix"] + " " + tpl.get("probe", "")
            for a, b in tpl["pairs"]:
                text += f" {a} {b}"
            words |= set(re.findall(r"[a-z']+", text.lower()))
    for tpl in t["ambiguity"]:
        words |= set(re.findall(r"[a-z']+", " ".join([tpl["x"], tpl["x_a"], tpl["x_b"]]).lower()))
    return words - STOPWORDS


def check_fillers(t):
    """Fillers must carry no names/numbers/dates and no word from any prefix, probe or slot."""
    banned_words = _slot_words(t)
    problems = {}
    for i in range(1, N_FILLERS + 1):
        text = filler_text(i).lower()
        hits = sorted({m.group(0) for pat in FILLER_BANNED for m in re.finditer(pat, text)})
        hits += sorted(w for w in set(re.findall(r"[a-z']+", text)) if w in banned_words)
        names = re.findall(r"(?<![.!?]\s)(?<!^)\b[A-Z][a-z]+", filler_text(i))
        hits += [f"capitalised:{n}" for n in sorted(set(names))]
        if hits:
            problems[f"filler_{i}"] = hits
    return problems


def build_pairs(t):
    """Model-independent pair records, written to pairs/*.jsonl."""
    out = {"commitment": [], "surface": [], "ambiguity": [], "reference": []}
    for cls in ("commitment", "surface"):
        for tpl in t[cls]:
            for j, (a, b) in enumerate(tpl["pairs"]):
                for f in range(1, N_FILLERS + 1):
                    rec = {
                        "id": f"{tpl['id']}-{j}-f{f}", "class": cls, "template": tpl["id"],
                        "kind": tpl["kind"], "pair": j, "filler": f,
                        "a": tpl["prefix"].replace("{slot}", a),
                        "b": tpl["prefix"].replace("{slot}", b),
                        "slot_a": a, "slot_b": b,
                    }
                    if cls == "commitment":
                        rec.update(probe=tpl["probe"], target_a=a, target_b=b)
                    out[cls].append(rec)
    for tpl in t["ambiguity"]:
        for f in range(1, N_FILLERS + 1):
            out["ambiguity"].append({
                "id": f"{tpl['id']}-f{f}", "template": tpl["id"], "kind": tpl["kind"], "filler": f,
                "x": tpl["x"], "x_a": tpl["x_a"], "x_b": tpl["x_b"],
            })
    order = t["commitment"] + t["surface"]
    for k, tpl in enumerate(order):
        nxt = order[(k + 1) % len(order)]
        for f in range(1, N_FILLERS + 1):
            out["reference"].append({
                "id": f"{tpl['id']}x{nxt['id']}-f{f}", "filler": f,
                "a": tpl["prefix"].replace("{slot}", tpl["pairs"][0][0]),
                "b": nxt["prefix"].replace("{slot}", nxt["pairs"][0][0]),
            })
    return out


def _diff_span(x, y):
    i = 0
    while i < min(len(x), len(y)) and x[i] == y[i]:
        i += 1
    k = 0
    while k < min(len(x), len(y)) - i and x[-1 - k] == y[-1 - k]:
        k += 1
    return x[i:len(x) - k], y[i:len(y) - k]


def token_check(pairs, tok_ids):
    """Per tokenizer: differing spans that are not single tokens, targets, filler lengths."""
    from transformers import AutoTokenizer

    report = {}
    for mid in tok_ids:
        tok = AutoTokenizer.from_pretrained(mid)
        multi = []
        for cls in ("commitment", "surface"):
            seen = set()
            for r in pairs[cls]:
                key = (r["template"], r["pair"])
                if key in seen:
                    continue
                seen.add(key)
                da, db = _diff_span(encode(tok, r["a"]), encode(tok, r["b"]))
                if len(da) != 1 or len(db) != 1:
                    multi.append({"template": r["template"], "pair": r["pair"],
                                  "a": tok.convert_ids_to_tokens(da), "b": tok.convert_ids_to_tokens(db)})
        targets = []
        seen = set()
        for r in pairs["commitment"]:
            key = (r["template"], r["pair"])
            if key in seen:
                continue
            seen.add(key)
            ta, tb = encode(tok, " " + r["target_a"]), encode(tok, " " + r["target_b"])
            if len(ta) != 1 or len(tb) != 1 or ta[0] == tb[0]:
                targets.append({"template": r["template"], "pair": r["pair"],
                                "a": tok.convert_ids_to_tokens(ta), "b": tok.convert_ids_to_tokens(tb),
                                "first_tokens_distinct": ta[0] != tb[0]})
        fillers = {f"filler_{i}": len(encode(tok, " " + filler_text(i))) for i in range(1, N_FILLERS + 1)}
        report[mid] = {"non_single_token_differences": multi, "non_single_token_targets": targets,
                       "filler_tokens": fillers, "filler_min_ok": min(fillers.values()) >= L}
    return report


def cmd_generate(_args):
    t = templates()
    problems = check_fillers(t)
    if problems:
        raise SystemExit(f"filler check failed: {json.dumps(problems, indent=1)}")
    pairs = build_pairs(t)
    for name, recs in pairs.items():
        (PAIRS / f"pairs_{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    report = token_check(pairs, ["gpt2", "EleutherAI/pythia-160m"])
    report["_doc"] = ("pythia-160m and pythia-410m share one tokenizer. Differences that are not "
                      "single tokens are kept (spec: 'where possible; log any that aren't').")
    write_json(PAIRS / "token_check.json", report)
    for name, recs in pairs.items():
        print(f"{name}: {len(recs)}")
    for mid in ("gpt2", "EleutherAI/pythia-160m"):
        r = report[mid]
        print(f"{mid}: {len(r['non_single_token_differences'])} multi-token differences, "
              f"{len(r['non_single_token_targets'])} multi-token targets, fillers {r['filler_tokens']}")


# ---------------------------------------------------------------- run

def load_pairs(name):
    return [json.loads(l) for l in (PAIRS / f"pairs_{name}.jsonl").read_text().splitlines()]


class Contexts:
    def __init__(self, model, tok):
        self.model, self.tok = model, tok
        self.bos = bos_id(tok)
        self.fillers = {i: encode(tok, " " + filler_text(i))[:L] for i in range(1, N_FILLERS + 1)}
        assert all(len(f) == L for f in self.fillers.values()), "a filler is shorter than L tokens"

    def run(self, prefix, filler, probe=None):
        """Filler-position dists [L, V] and, with a probe, the probe dist [V]."""
        head = [self.bos] + encode(self.tok, prefix)
        ids = head + self.fillers[filler]
        if probe is not None:
            ids = ids + encode(self.tok, PROBE_JOIN + probe)
        d = next_token_dists(self.model, ids)
        start = len(head)
        return d[start:start + L], (d[-1] if probe is not None else None)


def pair_curves(pa, pb):
    kab, kba = kl(pa, pb), kl(pb, pa)
    return tv(pa, pb).numpy(), kab.numpy(), kba.numpy()


def summarise(curves):
    a = np.asarray(curves)
    return {"median": np.median(a, 0), "q25": np.quantile(a, 0.25, 0), "q75": np.quantile(a, 0.75, 0)}


def loglog_slope(y, t_min=SLOPE_T_MIN):
    t = np.arange(1, L + 1)
    m = (t >= t_min) & (np.asarray(y) > 0)
    if m.sum() < 2:
        return None
    return float(np.polyfit(np.log(t[m]), np.log(np.asarray(y)[m]), 1)[0])


def class_block(recs):
    tvs = np.array([r["tv"] for r in recs])
    sym = np.array([r["kl_ab"] + r["kl_ba"] for r in recs])
    s = summarise(tvs)
    block = {
        "n_pairs": len(recs),
        "tv": s,
        "tv_at_L": {k: float(v[-1]) for k, v in s.items()},
        "tv_slope_loglog": loglog_slope(s["median"]),
        "kl_sym_median": np.median(sym, 0),
        "kl_ab_median": np.median([r["kl_ab"] for r in recs], 0),
        "kl_ba_median": np.median([r["kl_ba"] for r in recs], 0),
        "kl_sym_slope_loglog": loglog_slope(np.median(sym, 0)),
    }
    if "label" in recs[0]:
        ratios = [x["ratio"] for r in recs for x in r["label"]]
        block["label"] = {
            "n_contexts": len(ratios),
            "binary_argmax_accuracy": float(np.mean([x["own"] > x["other"] for r in recs for x in r["label"]])),
            "ratio_mean": float(np.mean(ratios)),
            "ratio_median": float(np.median(ratios)),
            "full_vocab_top1_accuracy": float(np.mean([x["top1_is_own"] for r in recs for x in r["label"]])),
        }
    return block


def cmd_run(args):
    t0 = time.time()
    model, tok = load(args.model)
    ctx = Contexts(model, tok)
    per_pair = {"commitment": [], "surface": []}

    for cls in ("commitment", "surface"):
        recs = load_pairs(cls)
        for n, r in enumerate(recs):
            probe = r.get("probe")
            fa, qa = ctx.run(r["a"], r["filler"], probe)
            fb, qb = ctx.run(r["b"], r["filler"], probe)
            tv_c, kab, kba = pair_curves(fa, fb)
            out = {"id": r["id"], "template": r["template"], "tv": tv_c, "kl_ab": kab, "kl_ba": kba}
            if probe is not None:
                ta = encode(tok, " " + r["target_a"])[0]
                tb = encode(tok, " " + r["target_b"])[0]
                out["label"] = [
                    {"own": float(q[own]), "other": float(q[oth]),
                     "ratio": float(q[own] / (q[own] + q[oth])), "top1_is_own": int(q.argmax()) == own}
                    for q, own, oth in ((qa, ta, tb), (qb, tb, ta))
                ]
            per_pair[cls].append(out)
            if (n + 1) % 50 == 0:
                print(f"{cls} {n + 1}/{len(recs)}  {time.time() - t0:.0f}s", flush=True)

    unrelated, floor = [], []
    for r in load_pairs("reference"):
        fa, _ = ctx.run(r["a"], r["filler"])
        fb, _ = ctx.run(r["b"], r["filler"])
        fa2, _ = ctx.run(r["a"], r["filler"])
        unrelated.append(pair_curves(fa, fb)[0])
        floor.append(pair_curves(fa, fa2)[0])

    res = {"model": args.model, "L": L, "T": np.arange(1, L + 1), "slope_T_range": [SLOPE_T_MIN, L]}
    for cls, recs in per_pair.items():
        block = class_block(recs)
        block["per_template"] = {}
        for tid in sorted({r["template"] for r in recs}):
            block["per_template"][tid] = class_block([r for r in recs if r["template"] == tid])
        res[cls] = block
    res["reference"] = {
        "unrelated": {**summarise(unrelated), "n_pairs": len(unrelated)},
        "identical_floor": {**summarise(floor), "n_pairs": len(floor), "max": float(np.max(floor))},
    }
    res["decision"] = decide(res)
    res["implementation"] = {
        "bos_prepended": True, "filler_leading_space": True, "probe_join": PROBE_JOIN,
        "target_token": "first token of ' ' + target",
        "kl": "kl_ab = KL(p_A || p_B), kl_ba = KL(p_B || p_A), sym = kl_ab + kl_ba; eps = 1e-12",
        "slope": "least-squares slope of log(median curve) vs log(T) over T in [8, L]",
        "R3_accuracy": "binary argmax: P(own target) > P(other target), over both contexts of every pair",
    }
    res["environment"] = environment(args.model, model, time.time() - t0)
    write_json(RESULTS / f"exp1_{SHORT[args.model]}.json", res)

    write_json(RESULTS / f"exp1_ambiguity_{SHORT[args.model]}.json", run_ambiguity(ctx, args.model, t0))
    print(json.dumps(res["decision"], indent=1))


def decide(res):
    c, s = res["commitment"], res["surface"]
    floor_L = res["reference"]["identical_floor"]["median"][-1]
    r1 = c["tv_at_L"]["median"] >= R1_RATIO * s["tv_at_L"]["median"]
    surf_slope_ok = s["tv_slope_loglog"] is not None and s["tv_slope_loglog"] < R2_SURFACE_SLOPE_MAX
    surf_floor_ok = s["tv_at_L"]["median"] <= R2_FLOOR_FACTOR * floor_L
    r2 = (c["tv_slope_loglog"] is not None and c["tv_slope_loglog"] > R2_COMMIT_SLOPE_MIN) and (
        surf_slope_ok or surf_floor_ok)
    r3 = c["label"]["binary_argmax_accuracy"] >= R3_ACC
    return {
        "R1": {"met": bool(r1), "commitment_tv_L": c["tv_at_L"]["median"],
               "surface_tv_L": s["tv_at_L"]["median"],
               "ratio": c["tv_at_L"]["median"] / s["tv_at_L"]["median"] if s["tv_at_L"]["median"] > 0 else None,
               "threshold": R1_RATIO},
        "R2": {"met": bool(r2), "commitment_slope": c["tv_slope_loglog"], "commitment_slope_min": R2_COMMIT_SLOPE_MIN,
               "surface_slope": s["tv_slope_loglog"], "surface_slope_max": R2_SURFACE_SLOPE_MAX,
               "surface_slope_ok": bool(surf_slope_ok), "surface_tv_L": s["tv_at_L"]["median"],
               "floor_tv_L": floor_L, "surface_within_2x_floor": bool(surf_floor_ok)},
        "R3": {"met": bool(r3), "accuracy": c["label"]["binary_argmax_accuracy"], "threshold": R3_ACC},
        "all_met": bool(r1 and r2 and r3),
    }


def run_ambiguity(ctx, model_id, t0):
    rows = []
    for r in load_pairs("ambiguity"):
        px, _ = ctx.run(r["x"], r["filler"])
        pa, _ = ctx.run(r["x_a"], r["filler"])
        pb, _ = ctx.run(r["x_b"], r["filler"])
        da, db = tv(px, pa).numpy(), tv(px, pb).numpy()
        c = np.abs(da - db) / np.maximum(da + db, 1e-300)
        rows.append({"id": r["id"], "template": r["template"], "kind": r["kind"], "c": c, "d_a": da, "d_b": db})
    out = {"model": model_id, "L": L, "T": np.arange(1, L + 1), "n_triples": len(rows),
           "c": summarise([r["c"] for r in rows]),
           "d_a_median": np.median([r["d_a"] for r in rows], 0),
           "d_b_median": np.median([r["d_b"] for r in rows], 0),
           "per_template": {}, "per_kind": {}}
    for tid in sorted({r["template"] for r in rows}):
        sub = [r for r in rows if r["template"] == tid]
        out["per_template"][tid] = {"kind": sub[0]["kind"], "c": summarise([r["c"] for r in sub]),
                                    "c_at_L_median": float(np.median([r["c"][-1] for r in sub]))}
    for kind in ("lexical", "referential"):
        sub = [r for r in rows if r["kind"] == kind]
        out["per_kind"][kind] = {"c": summarise([r["c"] for r in sub]),
                                 "c_at_L_median": float(np.median([r["c"][-1] for r in sub]))}
    out["definition"] = "c_T = |d_A - d_B| / (d_A + d_B), d_* = TV(p_X, p_X*) at filler position T; descriptive only"
    out["environment"] = environment(model_id, ctx.model, time.time() - t0)
    return out


# ---------------------------------------------------------------- plot

def cmd_plot(_args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    present = [m for m in EXP1_MODELS if (RESULTS / f"exp1_{SHORT[m]}.json").exists()]
    fig, axes = plt.subplots(1, len(present) + 1, figsize=(4.2 * (len(present) + 1), 3.8))
    colors = {"commitment": "#c0392b", "surface": "#2471a3"}
    for ax, m in zip(axes, present):
        r = json.loads((RESULTS / f"exp1_{SHORT[m]}.json").read_text())
        T = np.array(r["T"])
        for cls in ("commitment", "surface"):
            s = r[cls]["tv"]
            ax.plot(T, s["median"], color=colors[cls], label=f"{cls} (slope {r[cls]['tv_slope_loglog']:.2f})")
            ax.fill_between(T, s["q25"], s["q75"], color=colors[cls], alpha=0.2, lw=0)
        ax.plot(T, r["reference"]["unrelated"]["median"], ":", color="0.3", label="unrelated prefixes")
        fl = np.array(r["reference"]["identical_floor"]["median"])
        if (fl > 0).any():
            ax.plot(T, fl, ":", color="0.6", label="identical prefixes")
        else:
            ax.text(0.03, 0.03, "identical-prefix floor = 0", transform=ax.transAxes, fontsize=7, color="0.4")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_title(SHORT[m])
        ax.set_xlabel("filler position T")
        ax.legend(fontsize=7, loc="upper right")
    axes[0].set_ylabel(r"TV$_T$ (median, IQR band)")

    ax = axes[-1]
    for m in present:
        p = RESULTS / f"exp1_ambiguity_{SHORT[m]}.json"
        if p.exists():
            a = json.loads(p.read_text())
            ax.plot(a["T"], a["c"]["median"], label=SHORT[m])
            ax.fill_between(a["T"], a["c"]["q25"], a["c"]["q75"], alpha=0.15, lw=0)
    ax.set_xscale("log")
    ax.set_ylim(0, 1)
    ax.set_title("ambiguity: commitment index")
    ax.set_xlabel("filler position T")
    ax.set_ylabel(r"$c_T$ (median, IQR band)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    FIGS.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIGS / f"exp1_memory.{ext}", dpi=150)
    print(f"wrote figs/exp1_memory.pdf/.png for {present}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("generate").set_defaults(fn=cmd_generate)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True, choices=EXP1_MODELS)
    r.set_defaults(fn=cmd_run)
    sub.add_parser("plot").set_defaults(fn=cmd_plot)
    args = ap.parse_args()
    torch.set_grad_enabled(False)
    args.fn(args)


if __name__ == "__main__":
    main()
