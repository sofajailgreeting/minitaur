# Results

This is the quantitative record of what each notebook phase actually
produced, in `notebooks/outputs/phaseN/`. It exists so that `abstract.md`
can make plain-language claims that trace back to specific numbers here,
and so that no claim in this project's documentation outruns what is
actually in the output JSON files.

Two things are true about this project's results at the same time, and
both need to be held together:

1. The data-acquisition and modeling **infrastructure** (phases 1–3) is a
   real, verifiable engineering result — a corrected, working extraction
   pipeline and a genuinely vocabulary-extended, adapter-fine-tuned model.
2. Every **hypothesis test that included a proper negative control**
   (phases 4, 8, and the entire phase-10 series) came back negative or
   inconclusive. This project builds hypotheses about Linear A structure
   from phases 4–9, then spends phases 8 and 10 trying to break them — and
   they break. That is reported here in full, not summarized away.

## Phase 1 — corpus

- 321 documents recovered from the SigLA dump; 310 have ≥1 sign and make
  it into `linear_a_corpus.jsonl` (11 are empty).
- 3,649 sign occurrences across those 310 documents, of which 795 (21.8%)
  have no recoverable phonetic reading and are mapped to `<SIGN_UNK>`
  rather than dropped.
- 3,106 sign occurrences are `AB`-class (shared with Linear B), 543 are
  `A`-class (Linear-A-specific).
- 50 distinct resolved sign glyphs occur in the corpus (plus `<SIGN_UNK>`).
- Metadata recovered for all 321 documents: 13 excavation sites (Haghia
  Triada 170, Khania 79, Phaistos 23, Zakros 19, Knossos 11, and 8 smaller
  sites), object types (Tablet 175, Nodule 79, Roundel 55, and 6 rarer
  types), and period (LM IB dominates at 269/321; see `data_sources.md`
  for the extraction-bug fix that made this recovery possible).

## Phase 2 — tokenizer

- 410 single-codepoint Aegean glyphs (U+10000+) extracted from
  `linear_a.yaml` and registered as new tokens on top of `google/mt5-base`'s
  stock SentencePiece vocabulary, plus one `<SIGN_UNK>` special token.
- Vocabulary size: 250,100 → 250,511.
- Of the 410 registered glyphs, only the 50 that actually appear in the
  310-document corpus (see Phase 1) are ever exercised in training or
  analysis — the remaining ~360 have embeddings but no training signal
  behind them.

## Phase 3 — adapter training

- LoRA via PEFT (the adapter-transformers/AdapterHub code path in the
  notebook did not run in this environment; PEFT is what actually
  produced the saved artifact): rank 8, alpha 32, target modules `q/k/v/o`,
  dropout 0.05, no bias adaptation.
- 1,769,472 trainable parameters out of 584,783,616 total (0.30%).
- Training objective: T5-style span-corruption denoising over
  space-joined Unicode sign sequences (not the Latin transliteration
  labels, which already have pretrained embeddings and wouldn't exercise
  the new tokens).
- Split: 204 training documents, 106 held out (`doc_id % 3`).
- 3 epochs, batch size 8, CPU-only → 78 total optimizer steps.
- Eval loss: 25.99 (epoch 1) → 22.64 (epoch 2) → 21.91 (epoch 3), monotonic
  but still a high absolute value, consistent with a ~200-document corpus
  against a 250k-token vocabulary — this is not enough data to expect a
  fully converged denoising objective, and it isn't claimed to be one.
- The notebook's own sanity check (cosine similarity of 0.998 between
  adapted- and base-model encoder states on a toy prompt) is explicitly
  logged as "a smoke test that the adapter loads and runs end-to-end, not
  a quality evaluation."

## Phase 4 — structural analysis

- Encoder hidden states extracted for a 100-document sample (train) and a
  100-document sample (held out), capped for tractability.
- Four probes computed per token: positional variance, boundary shift,
  context diversity, frequency. KMeans clustering with *k* chosen by
  silhouette sweep: **k=5** on train (silhouette 0.554), **k=6** on held
  out (silhouette 0.540) — the fact that the best *k* itself is not stable
  across splits is a first hint that the clustering structure is soft.
- **Boundary shift is inert on this corpus.** No token in either sampled
  split ever occurred as both a sequence-initial and a sequence-final
  token, so `boundary_similarity` was computed for zero tokens and every
  `boundary_shift` value in the output is exactly 0. Downstream phases
  (5–9) inherit this as `boundary_score`, and it is 0 for all 52–53
  tokens throughout the rest of the pipeline. This is a real constraint of
  a 310-document corpus, not a bug to patch away without more data.
- **Built-in negative control, and it fails to pass:** the notebook reruns
  its own role-classification heuristic on a copy of the corpus with sign
  order shuffled within each document (fixed seed). Real-order and
  shuffled-order role assignments agree on **75.0%** of tokens. The
  notebook's own printed verdict: *"the threshold-based roles ... are not
  clearly sensitive to real sign order/context and should not be treated
  as evidence of real structure without further support."* This number is
  carried forward into every downstream phase's output as
  `shuffled_control`.

## Phase 5 — structural context vectors

- Per-token 4D context vector (`cluster_id`, `positional_variance`,
  `boundary_score`, `window_entropy`) and a full pairwise cosine-similarity
  matrix over 52 train-split tokens.
- Because `boundary_score` is uniformly 0 (see Phase 4) and the remaining
  three dimensions carry limited relative magnitude, the similarity matrix
  is heavily saturated: dozens of distinct token pairs tie at exactly
  1.000000 similarity, and the entire bottom of the ranking is just the
  `</s>` end-of-sequence token (similarity ≈0.51 to everything, because it
  alone has a different cluster id and higher variance/entropy). In
  practice, this matrix mostly encodes "is this `</s>`?" rather than
  fine-grained distinctions among the 50 real glyphs — a direct input
  quality constraint on phase 6, which builds hypotheses from it.

## Phase 6 — meaning-hypothesis generation

Three heuristics, applied to phase 5's vectors:

| Hypothesis type | Rule | Count generated | Notes |
|---|---|---|---|
| `functional_class` | pairwise similarity ≥ 0.9, greedily grouped | 1 kept (2 rejected) | Rejected ones covered >50% of vocabulary — a degenerate, uninformative similarity space, not a genuine grouping. |
| `boundary_marker` | `boundary_score` < 0.3 | 51 | Fires on essentially every token, because `boundary_score` is uniformly 0 (Phase 4) — this threshold is not discriminating anything. |
| `polyfunctional_symbol` | `positional_variance` > 0.5 | 0 | Defined in code, never fires on this corpus/model — no token's positional variance came close to 0.5 (max ≈0.03). |

- 52 hypotheses survive to the output file. Confidence scores range only
  1.000–1.085 — a narrow, weakly discriminative band, not a
  high-confidence/low-confidence spread.
- The single surviving `functional_class` hypothesis groups 13 tokens
  (including the SentencePiece space marker `▁`), at confidence 1.085 —
  the nominal "top" result of this phase, but see Phase 7/8 for how it
  fares under testing.

## Phase 7 — generalization and metadata tests

- **Generalization to held-out data:** mean cosine similarity between a
  hypothesis's train-split and held-out-split context vectors, averaged
  1.000–1.085 → 0.895 mean across 52 hypotheses (median 0.953). One
  hypothesis (`boundary_marker` on a rare token) scores −1.0 (fully
  anti-correlated). The one `functional_class` hypothesis generalizes
  comparatively weakly, at 0.730 — bottom quartile of the batch. Given
  Phase 5's saturated similarity matrix, high generalization scores here
  are expected from the input's geometry and shouldn't be read as strong
  independent confirmation.
- **Archaeological metadata alignment:** for 51 of the 52 hypotheses
  (single-token `boundary_marker`s), this metric is structurally trivial —
  a single token can only carry one modal (site, period, object type)
  tuple. The one informative data point is the `functional_class`
  hypothesis's 13 tokens mapping to only 2 distinct metadata tuples.
- **Cross-script (Linear B) comparison: not run.** `data/raw/external/linear_b.yaml`
  is a sign inventory, not a tokenized corpus of Linear B sequences, so
  there is nothing to build a comparison structural profile from. The
  comparison code exists but is commented out; the output JSON records
  the reason explicitly rather than silently omitting the test.

## Phase 8 — internal robustness / noise-sensitivity check

This is the project's own stress test of the phase 5 context vectors, not
an archaeological-alignment check. The full numeric output:

| Check | Score | Meaning |
|---|---|---|
| `ablation_score` | 0.596 | Mean cosine similarity to originals after randomly zeroing 30% of context vectors. |
| `shuffle_score` | 0.899 | Mean cosine similarity to originals after shuffling which vector belongs to which token — i.e. even mismatched token↔vector pairings look ~0.90 similar. |
| `real_vs_shuffled_sequence_delta` | **0.996** | Cosine similarity between context vectors built from real sign order vs. vectors rebuilt from genuinely shuffled sign sequences. |

The notebook sets its own bar for interpreting the last number: it should
be *meaningfully lower* than the two perturbation baselines above if the
structural signal is genuinely sensitive to real sign order. It is not —
0.996 is higher than both 0.596 and 0.899. By the project's own stated
criterion, **the phase 5 structural vectors are not shown to be sensitive
to real sign order**, at least through the one order-dependent channel
(`window_entropy`) this control isolates. This is the single most
important caveat on everything built in phases 6, 7, and 9.

## Phase 9 — synthesis

- All 52 hypotheses that reached this phase are carried into
  `accepted_hypotheses` — phase 9 ranks and annotates, it does not filter
  or reject. (The only actual rejection anywhere in phases 6–9 is the
  mega-cluster guard back in Phase 6, which discarded 2 hypotheses.)
- Every record is given the same fixed claim string, regardless of
  hypothesis type: `"Distributional equivalence class"`. This is a
  template artifact of the synthesis step, not a type-specific semantic
  claim — a `boundary_marker` hypothesis and the `functional_class`
  hypothesis receive identical wording.
- Every record carries the same limitations triplet, stated by the
  project itself: **"No external semantic grounding," "No archaeological
  metadata," "No phonetic value assumed."** This is the project's own
  standing caveat on phase 9's output and is repeated here deliberately.
- Phase 8's robustness numbers are passed through into the output file
  unchanged but are not used to filter or re-rank individual hypotheses.

## Phase 10 series — pseudo-translation and semantic-anchoring probes

See `pseudo_translation.md` for the full write-up. In summary: every
sub-experiment in this series that includes a real-vs-shuffled or
within-vs-cross-class comparison returns a negative or non-supportive
result for the hypothesis it tests, and one variant (10B′) produced no
valid comparison at all due to a class-assignment implementation detail
rather than a genuine null result.

| Notebook | Tests | Result |
|---|---|---|
| 10A | Raw-glyph continuation (adapter) | No formal control; output is incoherent multilingual text, low self-consistency (mean candidate overlap 0.11). |
| 10A′ | English-forced translation prompt + shuffled control (adapter) | **Negative.** Real-input output diversity (0.983) vs. shuffled-input (0.977) — not meaningfully different by the notebook's own 1.2× threshold. |
| 10B | Full-sequence within/cross-class substitution (adapter) | **Negative (wrong direction).** Mean within-class delta (−1.35) worse than mean cross-class delta (−1.10); n=11, high variance. |
| 10B′ | Masked-span within/cross-class substitution (adapter) | **Degenerate.** 0 of 735 trials produced a usable within-class comparison (class-assignment artifact, anticipated in the notebook's own markdown); not a valid test either way. |
| 10C | Structural-anchor classification + frame-likelihood real-vs-shuffled (vanilla mT5, no adapter) | **Negative for order/semantic signal.** High classification AUCs (0.93–0.997) reflect near-tautological features (labels derived from the same sign-count vectors used to predict them); frame-likelihood deltas are comparable between real and shuffled order, with shuffled scoring higher in 3 of 5 frames. |

## Bottom line

Nothing in this pipeline's own testing — the phase 4 shuffled-role check,
the phase 8 shuffled-sequence check, or any of the phase 10 real-vs-shuffled
or within/cross-class comparisons — found a structural or semantic effect
that survived its own negative control. That is a genuine result: on a
310-document corpus, this combination of methods (mT5 + LoRA + KMeans
clustering + distributional heuristics) does not detect linguistic
structure in Linear A beyond what a shuffled, order-scrambled version of
the same corpus also produces. See `abstract.md` for what that does and
does not mean, and `limitations.md` for why corpus size is the most
likely explanation.
