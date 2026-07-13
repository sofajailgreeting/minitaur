# Architecture

Minitaur's Linear A analysis is a sequential chain of notebooks under
`notebooks/`, each reading the previous phase's JSON artifact and writing
its own. There is no orchestration layer; phases are run by hand, in
order, and the JSON files in `notebooks/` are the interface between them.

| Phase | Notebook | Reads | Writes | Purpose |
|---|---|---|---|---|
| 1 | `01_data_ingestion_normalization` | `scripts/download/sigla_documents_full.json` | `data/processed/documents.csv`, `signs_raw.csv`, `linear_a_corpus.jsonl` | Parse the raw SigLA dump into documents + normalized sign sequences (real Unicode glyphs, deduplicated variants). |
| 2 | `02_tokenizer_extension` | `data/raw/potnia_unicode/linear_a.yaml` | `outputs/phase2/tokenizer_linear_a/`, `outputs/phase2/model_linear_a/` | Extend mT5's tokenizer with Linear A glyphs and resize the model's embeddings. |
| 3 | `03_adapters_training` | `linear_a_corpus.jsonl`, phase 2 tokenizer/model | `outputs/phase3/lora/linear_a_lora/` | Fine-tune a LoRA adapter on the extended-vocab model using a span-corruption denoising objective. |
| 4 | `04_structural_analysis` | `linear_a_corpus.jsonl`, phase 2/3 model | `phase4_structural_hypotheses.json` | Extract encoder hidden states; compute per-token positional variance, boundary shift, context diversity, frequency, and cluster assignment. |
| 5 | `05_structural_context_conditioning` | `phase4_structural_hypotheses.json`, `linear_a_corpus.jsonl` | `phase5_structural_context.json` | Build numeric context vectors per token (cluster id, positional variance, boundary score, window entropy) and a pairwise structural similarity matrix. |
| 6 | `06_meaning_hypothesis_generation` | `phase5_structural_context.json` | `phase6_meaning_hypotheses.json` | Propose and score speculative "functional class" / "boundary marker" / "polyfunctional" hypotheses from the structural similarity data. |
| 7 | `07_hypothesis_testing_and_generalization` | `phase5`, `phase6` | `phase7_hypothesis_tests.json` | Test hypothesis generalization to held-out tokens and correlate with real archaeological metadata (site/period/object type). Cross-script comparison against Linear B is explicitly marked `not_run` — there's no tokenized Linear B corpus in this repo, only a sign inventory. |
| 8 | `08_robustness_and_constraint` | `phase5`, `phase6`, `phase7` | `phase8_contextual_robustness.json` | An **internal** robustness/noise-sensitivity check (not archaeological alignment, despite the notebook's original title) — perturbs phase 5's context vectors, and separately rebuilds them from genuinely shuffled sign sequences as a real negative control. |
| 9 | `09_synthesis_selection_explanation` | `phase6`, `phase7`, `phase8` | `phase9_synthesis.json` | Ranks and annotates the hypotheses that survived phase 6 with a plain-language claim and a standing limitations note; despite the output key being named `accepted_hypotheses`, this phase performs no additional filtering of its own (the only rejection anywhere in phases 6–9 happens inside phase 6's mega-cluster guard). This is a one-way step — later phases (10A/10B) test its output but don't feed back into it. |
| 10A/10A′ | `*_adapter_guided_pseudo_translation` | `linear_a_corpus.jsonl`, trained adapter | `phase10A*.json` | Speculative pseudo-translation generation. 10A′ adds the shuffled-input negative control with an explicit real-vs-shuffled diversity comparison — result: `"pass": false"`, no detectable diversity difference. Most speculative output in the pipeline — see `pseudo_translation.md`. |
| 10B/10B′ | `*_functional_class_substitution_decoding` | `phase9_synthesis.json`, trained adapter | `phase10B*.json` | Tests phase 6/9's "functional class" hypothesis by substituting tokens within vs. across classes and comparing sequence log-probability deltas. 10B's own data falsifies the hypothesis (wrong-direction delta, n=11); 10B′'s run produced zero valid within-class comparisons due to a class-assignment edge case, so it is inconclusive rather than falsifying. See `pseudo_translation.md`. |
| 10C | `10C_semantic_anchoring_via_weak_supervision` | `linear_a_corpus.jsonl`, `phase9_synthesis.json` | `outputs/phase10C/phase10C_semantic_anchoring.json` | Probes the **vanilla, unmodified** mT5 model's (no adapter, no extended vocab) reaction to real Linear A glyph sequences under different semantic-frame prompts, with a real-vs-shuffled control, as a check on whether "meaning" signal is anything beyond mT5's pretrained multilingual priors. |

For the actual quantitative output of every phase (counts, scores, exact
JSON contents), see `results.md`. For a detailed walkthrough of the phase
10 series specifically, see `pseudo_translation.md`.

## Data flow summary

`linear_a_corpus.jsonl` (built once, in phase 1) is the single canonical
source of document text for every downstream notebook — phases 3, 4, 5,
and the entire 10-series all read from it rather than each re-parsing
`signs_raw.csv` independently. This matters because re-parsing
independently in each notebook previously produced several *different*,
incompatible extractions of the same underlying data (Latin transliteration
labels in some notebooks, raw sign tuples in others), which is what caused
the phase4/phase5 vocabulary mismatch documented in `embeddings_analysis.md`.
