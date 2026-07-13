Some thoughts on the future of this work:

**If the corpus grows.** The clearest, most direct next step is simply
more data. Every negative result in this project (see `results.md`,
`limitations.md`) traces back to the same root cause — 310 documents and
3,649 sign occurrences isn't much for a modern transformer to learn from,
however parameter-efficiently adapted. If SigLA or another source
publishes more digitized Linear A inscriptions, this whole pipeline can
be rerun as-is against the larger corpus, and its built-in negative
controls (the phase 4 and phase 8 shuffled-order checks, the phase 10
real-vs-shuffled and within/cross-class comparisons) will say plainly
whether the answer changes.

**Fixable gaps in the current pipeline, if revisited.** A few concrete,
scoped items surfaced during this round of documentation that would be
worth fixing before rerunning on more data, rather than by themselves:
- The `boundary_shift` feature (phase 4) is inert on the current
  corpus — no token appears as both sequence-initial and
  sequence-final in the sampled documents, so it's 0 for every token
  throughout phases 5–9. A larger corpus would likely fix this on its
  own, but it's worth confirming rather than assuming.
- 10B′'s class-to-token assignment can degenerate to zero valid
  within-class comparisons (as it did in the saved run) — the notebook's
  own markdown already flags the cause; adopting 10B's
  prefer-multi-member-class logic would fix it.
- A tokenized Linear B corpus (not just the sign-inventory YAML already
  in this repo) would unblock phase 7's cross-script comparison, which
  is currently `not_run` for lack of data, not lack of code.

**Porting this approach to other unknown languages.** The extraction
pipeline, tokenizer-extension approach, and — maybe most importantly —
the habit of pairing every hypothesis with a shuffled-order or
cross-class control could transfer directly to other small, undeciphered
or under-resourced corpora. The negative results here aren't a dead end
for that idea; they're a demonstration of what the honest baseline looks
like before claiming anything positive.

**Confirming accuracy via archaeological discoveries.** The obvious,
huge ask: an actual bilingual text or other breakthrough that gives an
independent check on any of this. Not something this project can bring
about, but the one thing that would change what's possible here more
than any modeling improvement.

I would love to hear from experts in the field who have had a chance to
review the code. I would love to answer any questions but don't claim to
be a subject matter expert myself. Reach out via minitaur.gh@gmail.com.
