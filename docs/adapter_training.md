# Adapter Training

## What actually ran

`notebooks/03_adapters_training.ipynb` scaffolds two possible paths: a
Pfeiffer/Houlsby-style adapter via `adapter-transformers`/AdapterHub, and
a LoRA adapter via PEFT. In this environment, `adapter-transformers` was
not importable (`No module named 'transformers.adapters'`), so **only the
PEFT/LoRA path actually produced a trained artifact** —
`outputs/phase3/lora/linear_a_lora/`. The adapter-style notes below are
kept as background for anyone who wants to revisit the AdapterHub path,
but they describe an option that was not exercised in this project's
saved results.

Standard targets for seq2seq Transformer adapters, for reference:

- **Pfeiffer style** (PEFT's default) — small bottleneck adapters inside
  the feed-forward modules; lower memory footprint, works well for
  multilingual models.
- **Houlsby style** — adapters in both attention and feed-forward
  modules; higher capacity, better suited to harder tasks, at higher
  memory cost.

## What was trained

- Base model: `google/mt5-base` (583.0M parameters), loaded with phase
  2's extended tokenizer and resized embeddings (vocab 250,511).
- LoRA config: rank `r=8`, `lora_alpha=32`, target modules `["q","k","v","o"]`
  (all four attention projections, not the feed-forward layers),
  `lora_dropout=0.05`, no bias adaptation, `task_type=SEQ_2_SEQ_LM`.
- Trainable parameters: 1,769,472 of 584,783,616 total (**0.30%**) — this
  is a genuinely small adapter, consistent with LoRA's design intent, but
  worth stating plainly since it bounds how much the base model's
  behavior can shift.
- Training objective: T5-style span-corruption denoising, custom
  implemented (`corrupt_spans`) — contiguous spans covering ~15% of
  tokens (`noise_density=0.15`, `mean_span_length=3`) are replaced with
  mT5 sentinel tokens (`<extra_id_N>`); labels are the masked span content.
  Applied to space-joined **Unicode sign glyphs**, deliberately not the
  Latin transliteration labels — those already exist in mT5's stock
  vocabulary with pretrained embeddings and training on them wouldn't
  exercise the newly added Linear A tokens at all.
- Split: document-level, `doc_id % 3 == 0` → held out. **204 training
  documents, 106 held out**, out of 310 total.
- Hyperparameters: batch size 8, 3 epochs, learning rate 5e-4, max input
  length 128, max target length 64, CPU-only (no GPU was available in
  this environment).
- Steps: 26 per epoch (⌈204/8⌉) × 3 epochs = **78 total optimizer steps**,
  matching the three saved checkpoints (`checkpoint-26`, `checkpoint-52`,
  `checkpoint-78`).

## Training result

Eval loss decreased monotonically across all three epochs: **25.99 →
22.64 → 21.91**. This is a significant decrease, but the absolute
values are still high, and that's expected: a ~200-document corpus
against a 250,511-token vocabulary is a small amount of data for a
denoising objective at this scale, and this training run should be read
as "the adapter learned something from the available signal," not as "the
adapter converged to a well-calibrated language model of Linear A."

The notebook's own post-training sanity check generates a continuation
for the prompt `"𐀀 𐀁 𐀂 𐀃"` (`<extra_id_0>.`) and computes cosine
similarity between the adapted and base model's encoder hidden states on
that prompt (0.998). The notebook itself labels this "a smoke test that
the adapter loads and runs end-to-end, not a quality evaluation" — it
confirms the adapter is wired correctly, not that it produces good
output. Actual downstream evaluation of what the adapter learned happens
in phases 4–10; see `results.md` and `pseudo_translation.md`.
