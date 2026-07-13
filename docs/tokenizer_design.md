# Tokenizer Design

## Vocabulary extension mechanism

Notebook `02_tokenizer_extension.ipynb` extends the stock `google/mt5-base`
SentencePiece tokenizer with Linear A/Potnia glyphs via
`tokenizer.add_tokens(linear_a_chars)`, then resizes the model's embedding
matrix with `model.resize_token_embeddings(len(tokenizer))`. Both the
tokenizer and the resized model are saved to `outputs/phase2/` and must be
loaded from there (not re-downloaded from `google/mt5-base`) by every
downstream notebook — reloading the plain base checkpoint silently
discards the extension and was the root cause of the adapter never
learning anything about Linear A signs (see `data_sources.md` for the
broader history).

**Concrete numbers:** 410 single-codepoint Aegean glyphs (U+10000 and
above) were extracted from `linear_a.yaml` and registered as new tokens,
plus the `<SIGN_UNK>` special token described below — vocabulary size
went from 250,100 to 250,511. Of those 410 registered glyphs, only the 50
that actually occur in the 310-document `linear_a_corpus.jsonl` (built by
phase 1) are ever exercised by training or downstream analysis; the
remaining ~360 have embeddings (initialized from a distribution matching
the existing embedding matrix's mean/covariance, per the standard
Hugging Face vocabulary-resize behavior) but never receive a training
signal from this corpus. This is expected — `linear_a.yaml` catalogs the
full known Linear A sign inventory, not just the subset attested in
SigLA's currently-digitized documents — but it means any embedding for
one of the unattested 360 glyphs should be treated as uninitialized/
untrained, not as a learned representation.

`linear_a_chars` is built from `data/raw/potnia_unicode/linear_a.yaml`'s
`mappings` table (label → Unicode glyph), filtered to real single-codepoint
Aegean glyphs (`ord(v) >= 0x10000`) so the placeholder sentinel value
(`"*72": "?"`) isn't added as if it were a distinct sign — `?` is already
an ordinary token in mT5's stock vocabulary.

A dedicated `<SIGN_UNK>` special token is registered for signs with no
recoverable phonetic reading, instead of leaving the literal string
`"<UNK>"` in training text, which SentencePiece would otherwise fragment
into junk sub-tokens (`▁`, `<`, `UNK`, `>`).

## Shared Linear B codepoint convention (not a bug)

Linear A has its own dedicated Unicode block (U+10600–U+1077F, added in
Unicode 7.0, 2014), but that block **only** contains signs unique to
Linear A (numerals, fractions, vase shapes, ligatures, complex signs —
the `A3xx`/`A5xx`/`A7xx`/`A8xx` catalog numbers in `linear_a.yaml`).
Unicode deliberately does **not** duplicate codepoints for the ~60 basic
syllabograms and logograms that are visually and historically identical
between Linear A and Linear B (`a`, `da`, `ka`, `AB01`, etc.) — those
legitimately reuse the pre-existing Linear B Syllabary/Ideograms block
(U+10000+). `linear_a.yaml` reflects this correctly, with explicit
section headers separating "Syllabograms Common to Linear A and Linear B"
from "Syllabograms Unique to Linear A". If you're auditing this file and
it looks like Linear A signs are being mapped to "the wrong script's"
codepoints, they aren't — this is standard Unicode unification practice,
not mislabeling.

## Canonical sign extraction

`common/alphabet.py::extract_symbol` (and `PotniaAlphabet`,
which loads the `mappings` yaml schema) is the single shared function used
by every notebook that needs to turn a raw sign tuple into a real glyph.
Several distinct phonetic labels can denote the same glyph (e.g. `pu2` and
`pu₂` are just two ways of writing the same sign, and both canonicalize to
the same Unicode codepoint) — that collapse is the corpus's normalization
step; there is no separate "signs_norm" file.

`data/interim/tokenizer_input.txt` is intentionally left unused/empty: the
tokenizer is built directly from `linear_a.yaml`'s sign inventory, not
trained from a raw corpus text file.
