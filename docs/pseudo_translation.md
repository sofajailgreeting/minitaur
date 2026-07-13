# Pseudo-Translation and Semantic-Anchoring Experiments (Phase 10)

This file exists because "pseudo-translation" is the single most
misleading-sounding phase name in this project if read out of context.
**Nothing in phase 10 produces a translation of Linear A.** Each notebook
here takes the phase-3 adapter (or, for 10C, the unmodified base model)
and asks a narrow, falsifiable question about whether its output depends
on genuine Linear A structure — then checks the answer against a
shuffled or randomized control. Every notebook in this series is written
to fail loudly, not to confirm quietly, and that is what happened in every
case that produced a valid comparison.

Read this alongside `results.md`, which has the phase-by-phase numbers
this file explains in prose.

## 10A — adapter-guided free continuation

The corpus's real glyph sequences are fed directly to the LoRA-adapted
model as generation prompts (no translation framing), and 8 candidates
per document are sampled at high temperature. There is no shuffled
control in this notebook — it is a first look, not a test. The output is
what you'd expect from an out-of-distribution prompt to a multilingual
model: fragments of Korean, Thai, Arabic, and Cyrillic mixed with mT5's
sentinel tokens, largely incoherent, and inconsistent with itself
(candidates for the same input agree with each other only 11% of the
time by token overlap). This notebook's role in the pipeline is to
motivate 10A′'s controlled version, not to stand as a result on its own.

## 10A′ — English-forced translation prompt, with a shuffled control

Same setup, but each glyph sequence is wrapped in an explicit
"Translate the following ancient inscription into English" prompt, and a
second batch of prompts is generated from the same documents with sign
order randomized. The test: does real-order input produce more diverse,
less repetitive output than shuffled-order input? (If the model were
picking up on genuine structure, real input should behave less
"grid-locked" than scrambled input.)

**Result: no.** Output diversity was 0.983 for real input and 0.977 for
shuffled input — under the notebook's own 1.2× threshold for a
meaningful difference, and the model's outputs in both conditions mostly
echo fragments of the prompt template itself ("Translate the
following...", random language names) rather than anything tied to the
specific glyphs or their order. The notebook's own verdict, stored in the
output file as `"pass": false`, stands as this notebook's conclusion.

## 10B — full-sequence functional-class substitution

Phase 6/9 hypothesized one 13-token "functional class" — signs claimed
to be distributionally interchangeable. This notebook tests that
directly: take a real sequence, substitute one token for another *within*
the hypothesized class, and separately substitute a token from *outside*
the class, then compare how much each substitution hurts the sequence's
probability under the adapter. If the class hypothesis were correct,
within-class substitutions should hurt less than cross-class ones.

**Result: the opposite.** Across the 11 documents where a valid
comparison could be run, within-class substitution hurt sequence
probability *more* (mean delta −1.35) than cross-class substitution (mean
delta −1.10). The notebook labels this a falsification
(`functional_class_hypothesis_supported: false`) in its own output. The
sample is small (n=11) and noisy (standard deviations roughly 3–4× the
size of the gap between the two means), so this shouldn't be read as a
strong, confident falsification — but it is certainly not a confirmation,
and the direction is wrong.

## 10B′ — masked-span variant

A second attempt at the same test, scoring candidate tokens against a
masked position using mT5's native span-infilling format rather than
rescoring the whole sequence. This variant's own markdown flags a known
risk in how it builds token-to-class assignments (it does not prefer
multi-member classes over singleton ones, unlike 10B) — and that risk
materialized: all 735 sampled trials landed on tokens with no same-class
alternative, so zero within-class comparisons were ever computed
(`n_within: 0`, mean/std both `NaN` in the output). **This run does not
provide evidence either way** — it is a degenerate result caused by a
known implementation detail, not a null finding, and should not be cited
as supporting or refuting anything.

## 10C — semantic-frame anchoring under the vanilla base model

This notebook deliberately does **not** use the LoRA adapter or the
extended tokenizer — it probes plain `google/mt5-base`, to check whether
any apparent "meaning" signal elsewhere in the pipeline could just be
mT5's ordinary multilingual pretraining reacting to Linear A glyphs as if
they were unfamiliar text, independent of anything Linear-A-specific.

Two checks:

1. Can a simple classifier predict surface properties of a document
   (length, sign-repetition density, entropy) from its bag-of-signs
   counts? Yes, very well (AUC 0.93–0.997, permutation-test p≈0.002 for
   all six). This sounds impressive but is close to circular: the labels
   being predicted are themselves near-deterministic functions of the
   same count vectors used to predict them (e.g., "is this document
   long" from a feature set that includes the total sign count). It is
   not evidence of semantic understanding, and this file says so
   explicitly so the number is never quoted out of context.
2. Does the vanilla model prefer certain "semantic frame" prompts
   (inventory list, dedication, ritual offering, etc.) more for real sign
   order than for shuffled sign order? **No** — real and shuffled
   log-likelihood deltas were comparable across all five frames, and in
   three of five (dedication, accounting, label) the *shuffled* version
   scored higher. The notebook's own conclusion: frame preference tracks
   which glyphs are present, not the order they appear in, and "does not
   by itself demonstrate genuine sequential or semantic structure."

## What this phase supports, honestly

Taken together, phase 10 does not find evidence that either the LoRA
adapter or the unmodified base model has picked up genuine Linear A
structure beyond surface sign statistics. Every comparison built with a
proper shuffled or cross-class control returns negative, and the one
positive-looking result (10C's classification AUCs) is a surface-statistic
artifact rather than a semantic one. This is consistent with — not a
surprising departure from — the corpus-size limitation described in
`limitations.md`: 310 documents and roughly 3,600 sign occurrences is a
small fraction of what comparable transformer fine-tuning work typically
uses, and these negative results are the expected consequence of that,
not evidence that the general approach is unsound at a larger scale.
