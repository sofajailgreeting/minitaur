# Embeddings Analysis

`notebooks/04_structural_analysis.ipynb` is where sign embeddings are
extracted and probed for structural (not semantic) patterns.

## Extraction

Text is built by joining each document's canonical Unicode sign glyphs
(from `linear_a_corpus.jsonl`) and passed through the extended tokenizer
(`outputs/phase2/tokenizer_linear_a`) and the phase-3 LoRA-adapted model.
The encoder's last hidden state (`output_hidden_states=True`,
`hidden_states[-1]`) gives one vector per token position. These are
flattened across all documents into a single `(n_token_occurrences, hidden_dim)`
matrix, tagged with which token string and sequence position each vector
came from.

## Structural probes

Four probes are computed per token type (aggregating across all its
occurrences):

- **Positional variance** — mean variance of a token's embedding across
  its occurrences. Low = position-stable (candidate affix/marker); high =
  polyfunctional.
- **Boundary shift** — `1 - cosine_similarity` between a token's mean
  embedding when it appears at the start vs. end of a sequence. High =
  the token's role shifts at sequence boundaries.
- **Context diversity** — count of distinct (left-neighbor, right-neighbor)
  pairs a token appears in. High = grammatical-glue-like; low = formulaic.
- **Frequency** — raw occurrence count.

A KMeans clustering over the raw embedding vectors assigns each token
occurrence a cluster id; *k* is chosen by silhouette-score sweep (2–11)
rather than a fixed value, since an uncalibrated k has no basis for
picking one clustering over another. In practice the selected *k*
differs between splits — 5 on the 100-document train sample (silhouette
0.554), 6 on the 100-document held-out sample (silhouette 0.540) — which
is itself a signal that the clustering isn't landing on a single stable
structure.

All four probes plus the cluster assignment are written to
`phase4_structural_hypotheses.json`, keyed by token string. Notebook 05
reads this file directly by these nested keys (`positional_variance`,
`boundary_shift`, `context_diversity`, `frequency`, `cluster`) to build
per-token context vectors and a pairwise cosine-similarity matrix
(`phase5_structural_context.json`) — the two notebooks must agree on both
the key names and the token vocabulary (both now come from the same
extended tokenizer applied to the same canonical glyph corpus) for this
handoff to produce anything meaningful.

### Boundary shift is inert on this corpus

No token in either the train or held-out 100-document sample ever
occurred as both a sequence-initial and a sequence-final token, so the
notebook's `boundary_similarity` computation had zero tokens to compare
and every `boundary_shift` value in the output is exactly `0`. This
propagates downstream as `boundary_score` in phase 5, and stays `0` for
every token through phases 5–9 — the `boundary_marker` hypothesis type in
phase 6 (`boundary_score < 0.3`) consequently fires on nearly every
token, not because those tokens share a genuine positional property, but
because the feature that would distinguish them never had data to
compute from. This is a corpus-size effect (there just aren't enough
occurrences of most tokens to see them in both positions in a 100-document
sample), not a code defect, and it should be treated as a known gap
rather than patched by adjusting the threshold.

### Built-in negative control

The notebook reruns its own rule-based role-classification heuristic
(`assign_role` — thresholds on frequency, positional variance, context
diversity, boundary shift) on a copy of the corpus with each document's
sign order shuffled (fixed seed). Real-order and shuffled-order role
assignments agree on 75.0% of tokens, and the notebook prints its own
verdict directly: *"the threshold-based roles ... are not clearly
sensitive to real sign order/context and should not be treated as
evidence of real structure without further support."* This number
(`shuffled_control`) is carried forward into every downstream phase's
output through phase 9. See `results.md` for the full numeric trail,
including the Phase 8 section, which describes a more direct and more
damaging version of this same check run on the phase 5 context vectors
themselves.

## What this is not

None of this analysis assigns or infers *meaning* — it only characterizes
distributional/positional behavior in embedding space, which is itself
downstream of the phase-3 adapter's training quality. Meaning hypotheses
are a separate, explicitly speculative step (`06_meaning_hypothesis_generation.ipynb`
onward) built on top of these structural features, not part of this phase.
