# Major Limitations

First, it has to be acknowledged that this is not an actual decipherment
of Linear A — simply a unique approach to guessing at structure, applied
with as much rigor as I could manage. True decipherment will not be
achieved until we have an archaeological breakthrough (a bilingual text,
most likely), which is not guaranteed and which no amount of modeling on
the existing corpus can substitute for.

Second, there is a data size problem, and it isn't a hunch — the project's
own tests confirm it directly. The corpus this pipeline works from is
310 documents and 3,649 sign occurrences (see `results.md`), of which
nearly 22% have no recoverable phonetic reading at all. Every hypothesis
this project generated about Linear A's internal structure was tested
against a shuffled-order control built specifically to break it, and none
of them survived:

- Phase 4's role-classification scheme agreed with itself run on
  shuffled sign order 75% of the time.
- Phase 8's structural context vectors were 99.6% similar whether built
  from real or fully shuffled sign order — higher, not lower, than the
  similarity produced by direct noise injection into the same vectors.
- Phase 10's tests of the model's fine-tuned adapter — translation-style
  generation, and substitution of signs within vs. across a hypothesized
  functional class — showed no measurable dependence on real sign order
  either.

I don't read this as a failure of the general approach so much as
confirmation that a few hundred short administrative texts is not enough
data for a modern transformer, however parameter-efficiently adapted, to
recover structure that isn't already visible to a human reading the
inscriptions directly. With future discoveries, the corpus could grow —
and if it does, this pipeline (and its built-in negative controls) is
ready to be rerun against a larger corpus to see if the answer changes.
But as it stands, the honest conclusion is that this method, on this
corpus, did not find evidence of structure beyond chance.

Third, this relies on certain linguistic assumptions to use the adapter
framework at all (see `adapter_training.md`) — linguistic assumptions
that I'm not sure should be made. At its core, I initially approached the
project with the assumption that these people are still humans like you
and me, so there has to be something in common with our languages.
Linguistics is far more complicated than that, but I hoped the use of
artificial intelligence might help bridge the gap and identify something
we were missing. The negative results described above are consistent
with that hope not (yet) being borne out — I guess only time, and more
data, will tell.
