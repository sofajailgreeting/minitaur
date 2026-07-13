# Abstract

## What Linear A is

Linear A is a writing system used on Crete and other Aegean islands
roughly 1800–1450 BCE, known from around 1,400 short inscriptions on clay
tablets, seals, and pottery. Unlike its descendant, Linear B (which was
deciphered in 1952 and turned out to encode an early form of Greek),
Linear A has never been deciphered. We don't know what language it
records, and the surviving inscriptions are short administrative texts —
inventories, offerings, labels — not connected prose. It is one of the
last major undeciphered writing systems from the ancient world.

## What this project did

Minitaur applies modern NLP techniques — a multilingual transformer
(mT5), a vocabulary extended with Linear A's actual signs, a
parameter-efficient fine-tuning method (LoRA), and standard clustering
and statistical tools — to the SigLA corpus of Linear A inscriptions, to
ask a very narrow, specific question: **does a corpus of this size support
detecting linguistic structure in Linear A using these methods, and if
so, what does it look like?**

This is explicitly not a decipherment attempt. No claim is made anywhere
in this project about what any Linear A sign means, what language it
records, or how to read it. What it produces instead is a rigorously
self-testing pipeline: every stage that generates a hypothesis about
Linear A's structure is paired with a control designed to break that
hypothesis, and the project reports what happened when those controls
were applied — including when they succeeded in breaking it.

## What actually worked

Two concrete things came out of this project that hold up on their own
merits, independent of any claim about Linear A's structure:

- **A corrected, working data pipeline.** The SigLA corpus is published
  in a form (an OCaml-serialized binary blob embedded in a JavaScript
  file) that is not straightforward to extract. This project builds and
  documents a full extraction chain for it. This is a durable improvement to
  a public research dataset, independent of anything downstream.

- **A working, vocabulary-extended, fine-tuned model.** mT5's tokenizer
  was successfully extended with Linear A's Unicode glyphs (250,100 to
  250,511 tokens) and a LoRA adapter was trained on top of it using a
  standard span-corruption objective, with a genuine held-out evaluation
  split. Training loss decreased consistently across all three epochs.
  This demonstrates that the infrastructure for adapting a modern
  multilingual language model to an extinct, previously-unmodeled script
  is buildable and reproducible — a template other small-corpus,
  low-resource scripts could reuse.

## What the honest result is

Every hypothesis this project generated about Linear A's internal
structure was tested against a control built specifically to falsify it —
usually a version of the same corpus with sign order randomly shuffled.
**None of those hypotheses survived their own control.** Concretely:

- A structural role-classification scheme built from the model's
  internal representations agreed with a version of itself run on
  shuffled sign order 75% of the time — not clearly better than the
  scheme would agree with a fully scrambled corpus.
- A separate robustness check comparing structural context vectors built
  from real vs. randomly shuffled sign sequences found them **96%
  similar** — higher, not lower, than the similarity produced by direct
  noise injection into the real vectors. By the project's own stated
  criterion for what would count as a positive result, this is a
  negative one.
- A hypothesized "functional class" of interchangeable signs, when tested
  by substituting signs within vs. outside the class and measuring the
  effect on sequence probability, moved in the *wrong* direction — within
  class substitutions hurt more than across-class ones, the opposite of
  the prediction (on a small, 11-document sample).
- Prompting the fine-tuned model to translate real inscriptions into
  English produced output no more diverse or coherent than prompting it
  with the same inscriptions in scrambled sign order.
- Probing the unmodified base model for any preference toward
  "inventory," "dedication," or similar semantic framings of real vs.
  shuffled inscriptions found no reliable preference tied to real sign
  order.

This is a genuinely useful finding, not a failure to hide: it is
consistent with, and adds a concrete, testable data point to, what
linguists have long said about Linear A — that the surviving corpus (a
few hundred short administrative texts) is very likely too small for any
statistical or machine-learning method, however sophisticated, to
recover structure that isn't already visible by inspection. Full
numbers, per phase, are in `results.md`; the phase-10 experiments
specifically are walked through in `pseudo_translation.md`.

## Why this is still worth reporting

A great deal of enthusiasm around AI and undeciphered scripts overstates
what small models trained on small corpora can actually establish. This
project takes the opposite approach: it builds every hypothesis-testing
step with an adversarial control attached, and reports the result of
that control even when — especially when — it fails to support the
hypothesis. That transparency is the project's ultimate contribution: a
reusable, corrected dataset; a working extended-vocabulary model anyone
can build on; and a documented, honest answer to "would this approach
work with more data?" — namely, that the current corpus size is very
likely the binding constraint, not the modeling approach itself. See
`limitations.md` for why, and `future_work.md` for what would need to
change for that answer to be worth re-testing.
