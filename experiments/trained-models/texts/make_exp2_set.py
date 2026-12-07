"""Build texts/exp2_set.txt: 100 fixed passages (one per line) for experiment 2.

Run once; the output is committed and the experiments never download anything.
Sources are public-domain Project Gutenberg books, fetched by hand into --src:

    curl -sL -o <src>/pg<N>.txt https://www.gutenberg.org/cache/epub/<N>/pg<N>.txt

Within each book's body (between the START/END markers, after the first 5%),
consecutive paragraphs are joined until a passage has >= MIN_WORDS words, then
PER_BOOK passages are taken evenly spaced. Every passage is checked to be
>= 128 tokens in every exp2 tokenizer. Sources and their sha256 go to
texts/exp2_sources.json.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

BOOKS = {
    1342: "Pride and Prejudice (Austen)",
    2701: "Moby Dick (Melville)",
    98: "A Tale of Two Cities (Dickens)",
    1661: "The Adventures of Sherlock Holmes (Doyle)",
    1228: "On the Origin of Species (Darwin)",
}
PER_BOOK = 20
MIN_WORDS = 160
SKIP_FRACTION = 0.05
MIN_TOKENS = 128
TOKENIZERS = ["gpt2", "EleutherAI/pythia-160m", "openai-gpt"]
HERE = Path(__file__).resolve().parent


def body(text):
    start = re.search(r"\*\*\* ?START OF.*?\*\*\*", text)
    end = re.search(r"\*\*\* ?END OF", text)
    return text[start.end():end.start()]


def passages(text):
    paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", body(text).replace("\r", ""))]
    paras = [p for p in paras if len(p.split()) >= 8 and not p.isupper() and "_" not in p[:3]]
    paras = paras[int(len(paras) * SKIP_FRACTION):]
    out, cur = [], []
    for p in paras:
        cur.append(p)
        if sum(len(x.split()) for x in cur) >= MIN_WORDS:
            out.append(" ".join(cur))
            cur = []
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="directory holding pg<N>.txt")
    args = ap.parse_args()
    from transformers import AutoTokenizer

    toks = {m: AutoTokenizer.from_pretrained(m) for m in TOKENIZERS}
    chosen, sources = [], []
    for n, title in BOOKS.items():
        raw = (Path(args.src) / f"pg{n}.txt").read_bytes()
        cands = passages(raw.decode("utf-8-sig"))
        step = len(cands) / PER_BOOK
        picked = [cands[int(i * step)] for i in range(PER_BOOK)]
        chosen += picked
        sources.append({"gutenberg_id": n, "title": title,
                        "url": f"https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt",
                        "sha256": hashlib.sha256(raw).hexdigest(), "candidates": len(cands), "taken": PER_BOOK})
    lengths = {m: [len(t(p, add_special_tokens=False)["input_ids"]) for p in chosen] for m, t in toks.items()}
    for m, ls in lengths.items():
        assert min(ls) >= MIN_TOKENS, f"{m}: a passage has {min(ls)} tokens"
    (HERE / "exp2_set.txt").write_text("\n".join(chosen) + "\n")
    (HERE / "exp2_sources.json").write_text(json.dumps({
        "sources": sources, "per_book": PER_BOOK, "min_words": MIN_WORDS, "skip_fraction": SKIP_FRACTION,
        "n_passages": len(chosen), "min_tokens": {m: min(ls) for m, ls in lengths.items()},
    }, indent=1) + "\n")
    print(f"{len(chosen)} passages; min tokens {({m: min(ls) for m, ls in lengths.items()})}")


if __name__ == "__main__":
    main()
