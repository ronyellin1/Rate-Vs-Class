# IDE task — Experiment 4 (exp4): invariant vs landscape along depth, on trained models

*For the IDE agent. Written 2026-10-30 by Claude (paper coordinator); all design decisions were taken by R. Yellin Bergovoy on 2026-10-30 and are final. Same rules as the first task file (`experiments/trained-models/README.md` §0): pre-registered, a "no" is a result, every number traceable, pinned environment, no edits to `manuscript/`, small commits. Nothing else is rerun; `exp4` is a new experiment alongside exp1, exp1b, exp2, exp3.*

---

## 1. What is being tested

The paper's §3 separates two structures a flow can have: an **invariant** (a conserved quantity that bounds the state) and a **landscape** (the dissipative structure that decides what happens to a perturbation). On the toy model (paper Table B3) a conserved norm bounds the *state's* perturbation response by orders of magnitude but does **not** bound the *angular* response — the direction a normalized readout uses — because that is decided by the landscape. Exp 4 repeats that measurement on trained transformers, using the one architectural contrast available: pre-LN models (gpt2, pythia), whose residual stream is never normalized and grows with depth (Exp 2), against post-LN openai-gpt, whose state is renormalized after every block (a projection acting as a bound).

## 2. Design

- **Models:** `gpt2`, `EleutherAI/pythia-160m`, `EleutherAI/pythia-410m`, `openai-gpt`; `gpt2-xl` optional.
- **Contexts:** the first 50 passages of `texts/exp2_set.txt`, each truncated to 64 tokens in the model's tokenizer. BOS prepended for gpt2/pythia as in Exp 1; openai-gpt has no BOS — note it.
- **Perturbation:** $x_0$ = the input to block 0 (token + position embeddings, read with the same hooks as Exp 2). Draw $\delta \sim \mathcal N(0, I)$ over all positions and dimensions, scale to $\|\delta\|_F = 10^{-3} \cdot \overline{\|x_0^{(i)}\|}$ (mean token norm of that context), add, run the forward pass from $x_0 + \delta$. **20 draws per context**, seeded `sha256(model|context_index|draw)[:8]`; 1,000 perturbed passes per model plus 50 unperturbed.
- **Residual stream per layer:** $x_l$ = output of block $l$, $l = 0 \dots N$ (hooks on the blocks; do not use HF's final `hidden_states`, which has the final LayerNorm applied — Exp 2's check applies).

## 3. Readouts (per model, per layer $l$)

1. **Absolute amplification:** $a_l = \|x'_l - x_l\|_F / \|\delta\|_F$.
2. **Angular deviation:** $\theta_l^{(i)} = \angle(x'^{(i)}_l, x^{(i)}_l)$ per token $i$; report the mean over tokens $\bar\theta_l$ and the max; the **angular amplification** $g_l = \bar\theta_l / \bar\theta_0$ (normalised by its layer-0 value), as in Table B3.
3. Median and IQR of $a_l$ and $g_l$ over the 1,000 draws; also the per-layer median of the max-over-tokens angle.
4. **Token identity along depth (descriptive, no rule):** for each position, whether $x_l^{(i)}$ is closest in cosine to its own token's row of the input embedding matrix (excluding position embeddings), among all vocabulary rows; report the fraction per layer. This is a lower bound on decodability and is known to fall in late layers as the stream turns toward predicting the next token; it is reported, not judged.

## 4. Decision rules (pre-registered, final)

Evaluated at the last block $l = N$:

- **R1 (the invariant bounds the state):** median $a_N$ of **every** pre-LN model ≥ 3 × median $a_N$ of openai-gpt.
- **R2 (the landscape decides the readout):** across the four models, $\max(\text{median } g_N) / \min(\text{median } g_N) < 3$ — bounding the state does not buy angular robustness.

Toy prediction: R1 and R2 both hold. If R2 fails with openai-gpt the most angularly robust model, the toy's invariant/landscape split does not carry over to trained networks and the paper says so. Report each rule met / not met with the numbers; a failure is a finding. Do not change the perturbation size, the contexts, the layer convention or the factors after the first run.

## 5. Outputs

- `results/exp4_<model>.json`: per layer, median/q25/q75 of $a_l$, $\bar\theta_l$, $g_l$, max-angle; token-identity fraction; the seeds; environment block (versions, hardware, wall time).
- `figs/exp4_depth_perturbation.{pdf,png}`: (a) median $a_l$ vs relative depth $l/N$, log-y, one line per model, IQR bands; (b) median $g_l$ vs $l/N$; (c) token-identity fraction vs $l/N$.
- `results.md` regenerated with an **Experiment 4** section: rule table, per-layer table at $l/N \in \{0.25, 0.5, 0.75, 1\}$, deviations.

## 6. Implementation notes

- Perturbation is added **once**, at block 0; no re-normalization of the perturbed stream anywhere (that is the point of the pre-LN/post-LN contrast).
- Attention masks are the models' own causal masks; nothing is changed in the networks.
- Compare models at relative depth $l/N$ since $N$ differs (12, 12, 24, 12, 48).
- Choices this file leaves open (e.g. whether the layer-0 angle is computed before or after the position embedding is added — use after, i.e. on $x_0$ itself) go into the script and are committed **before** the run.
- Cost: 1,050 forward passes of a 64-token context per model — minutes for the small models, under half an hour for pythia-410m on the CPU used before.

## 7. Commits

1. `exp4: scaffold depth-perturbation experiment (script, report section)` — push.
2. `exp4: runs for gpt2, pythia-160m, pythia-410m, openai-gpt + results + fig` — push.
3. `exp4: gpt2-xl` (optional) — push.
4. `docs: results.md and handoff updated` — push.

## 8. What comes back

`results.md` (Experiment 4 section), the JSONs, the figure, and the handoff note: R1/R2 met / not met with the numbers, the token-identity curves, anything that deviated from this file and why. No interpretation — §4.4 is written from these by the coordinator and Ron.
