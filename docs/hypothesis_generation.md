# Hypothesis Generation, Testing, and Synthesis

This covers `notebooks/06_meaning_hypothesis_generation.ipynb` through
`09_synthesis_selection_explanation.ipynb` — the chain that turns phase
5's structural context vectors into candidate "meaning" hypotheses about
Linear A signs, tests them, and produces a final ranked, annotated
output. Every notebook in this chain is explicit in its own markdown that
the hypotheses it produces are heuristic and non-semantic: they are
statements about *distributional* behavior (does this sign behave
consistently across contexts, does it cluster with other signs), not
claims about what any sign means or how it should be read.

## Phase 6 — generating hypotheses

Three heuristics are applied to phase 5's per-token context vectors and
pairwise similarity matrix:

- **`functional_class`** — greedily groups tokens whose pairwise
  structural similarity is ≥ 0.9 into one hypothesis ("these signs
  exhibit near-identical structural context"). Any resulting group
  covering more than 50% of the vocabulary is rejected as a degenerate,
  uninformative similarity space rather than a genuine grouping — this
  guard fired twice.
- **`boundary_marker`** — flags any single token whose `boundary_score`
  is below 0.3 ("this sign shows strong positional asymmetry").
- **`polyfunctional_symbol`** — flags any single token whose positional
  variance is above 0.5 ("this sign appears in diverse structural
  positions").

Each hypothesis gets a `confidence` score: the mean, per token, of
`positional_variance + (1 - boundary_score)`, plus (for `functional_class`
hypotheses only) the mean pairwise similarity within the group.

**On this corpus:** 51 `boundary_marker` hypotheses were generated (one
per real token, since `boundary_score` is 0 for essentially every token —
see `embeddings_analysis.md` on why), 1 `functional_class` hypothesis
survived (13 tokens, after 2 larger candidate groups were rejected by the
mega-cluster guard), and 0 `polyfunctional_symbol` hypotheses — no
token's positional variance came anywhere near the 0.5 threshold (the
observed maximum is roughly 0.03). That last category exists in the code
and is worth documenting precisely because it never fires: it is not a
finding of "no polyfunctional signs," it is an artifact of a threshold
calibrated for a larger, more varied embedding space than this corpus
produces.

Confidence scores across all 52 surviving hypotheses span a narrow range
(1.000–1.085) — this score should be read as a weak ranking signal, not
a measure of how likely a hypothesis is to be true.

## Phase 7 — testing generalization and metadata correlation

Two of the three planned tests actually run:

1. **Generalization** — does a hypothesis's context vector look similar
   when computed from the held-out document split instead of the
   training split? Mean cosine similarity across all 52 hypotheses is
   0.895 (median 0.953); the one `functional_class` hypothesis
   generalizes comparatively weakly (0.730, bottom quartile). Because
   phase 5's underlying similarity matrix is itself heavily saturated
   near 1.0 for most token pairs (see `embeddings_analysis.md`), high
   generalization scores here are partly a property of the input's
   geometry and should not be read as strong independent confirmation.
2. **Archaeological metadata alignment** — for the 51 single-token
   `boundary_marker` hypotheses, this metric is structurally trivial (one
   token can only carry one modal site/period/object-type tuple). The
   one informative case is the 13-token `functional_class` hypothesis,
   whose members collectively map to only 2 distinct metadata
   combinations — low diversity by this metric, though with only one
   data point this isn't a statistical result on its own.

The third planned test — **cross-script comparison against Linear B** —
is explicitly marked `not_run` in the output. `data/raw/external/linear_b.yaml`
is a sign inventory (label → glyph), not a tokenized corpus of Linear B
sign sequences, so there is nothing to build a comparable structural
profile from. The comparison code exists in the notebook (commented out)
along with a note on what data it would need; this is a documented gap,
not a silently skipped test.

## Phase 8 — the robustness check, and why it matters most

Phase 8 is an internal noise-sensitivity check on phase 5's context
vectors, not an archaeological-alignment step (despite an earlier working
title suggesting otherwise). It runs three checks: perturbing context
vectors with random feature dropout, shuffling which vector is assigned
to which token, and — the important one — rebuilding context vectors
entirely from a version of the corpus with sign order genuinely shuffled
within each document.

The result of that last check (`real_vs_shuffled_sequence_delta = 0.996`)
is **higher** than the similarity produced by the two direct-perturbation
baselines (0.596 and 0.899). The notebook's own comment states plainly
that if this number isn't meaningfully lower than the perturbation
baselines, the structural signal isn't shown to be sensitive to real sign
order — and it isn't. This is the single most important caveat on
everything in phases 6, 7, and 9, because it means the context vectors
those phases build hypotheses from don't demonstrably encode real sign
order to begin with. Full numbers are in `results.md`.

## Phase 9 — synthesis

Phase 9 ranks the 52 hypotheses that survived phase 6 (by normalized
confidence, tied-broken by phase 7's generalization score) and attaches a
plain-language annotation to each. Two things are worth being precise
about, because the output JSON's key names could otherwise mislead a
reader:

- The output field is named `accepted_hypotheses`, but **phase 9 performs
  no additional filtering** — every hypothesis that reached it is
  included. The only actual rejection anywhere in this chain happened
  earlier, in phase 6's mega-cluster guard (2 hypotheses).
- Every record — `boundary_marker` and the one `functional_class` alike —
  is given the identical claim string, `"Distributional equivalence
  class"`. This is a template default, not a type-specific semantic
  claim; treat `claim` as boilerplate, not as evidence the two hypothesis
  types were evaluated as making the same kind of statement.

Every record also carries the same limitations triplet, in the project's
own words: **"No external semantic grounding," "No archaeological
metadata," "No phonetic value assumed."** This is the pipeline's own
standing caveat on its output, and it's worth taking at face value.

## Where this leaves the hypotheses

Phases 6–9 produce a ranked list of structurally-motivated candidates,
none of which is a semantic or phonetic claim. Phase 8's robustness
check, run on the same context vectors these hypotheses are built from,
does not show those vectors are sensitive to real sign order. Phase 10
(see `pseudo_translation.md`) then tries to test the strongest of these
hypotheses (the one `functional_class` grouping) more directly, using the
fine-tuned adapter — and finds the same thing: no result that survives a
proper shuffled or cross-class control. See `results.md` for the
complete numeric record.
