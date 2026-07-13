# Data Sources

## SigLA corpus acquisition chain

The SigLA database (https://sigla.phis.me) serves its corpus as an OCaml
`Marshal`-serialized blob embedded in a JS file, not as a normal API/JSON
export. The extraction chain, all under `scripts/download/`, runs in this
order:

1. `scrape_sigla.py` — fetches `database.js` and saves it raw.
2. `ocaml_extraction.py` — regex-extracts the `data`/`signs` variables out
   of the JS, decoding JS string escapes into raw bytes
   (`sigla_data.bin`, `sigla_signs.bin`).
3. `decode_blob.py` — decodes a second layer of decimal byte escapes into
   true binary OCaml Marshal format (`sigla_data.marshal`,
   `sigla_signs.marshal`).
4. `dump_to_json.ml` (compiled to `dump_to_json.exe`) — loads the Marshal
   blob via `Marshal.from_channel` and dumps it to `sigla_documents_full.json`,
   since only OCaml can deserialize its own `Marshal` format.
5. `fix_ocaml_json.py` / `normalize_ocaml_json.py` — patch up invalid JSON
   syntax the OCaml dumper produces (e.g. floats printed as `6.` instead
   of `6.0`).

These intermediate artifacts (`sigla_data.bin`, `*.marshal`,
`sigla_documents*.json`) are checked into `scripts/download/` as cached
fetch/decode results, not build artifacts to regenerate on every run.

### Known-fixed history: the sharing bug

`dump_to_json.ml`'s `dump_safe` function used to guard against infinite
recursion on cyclic OCaml structures with a single **global** "already
dumped" table, keyed on physical equality. The SigLA data is a DAG with
heavy *benign* structural sharing (repeated sign-catalog objects, repeated
empty-cell placeholders) — not cycles. The global table treated any second
reference to a shared value **anywhere in the entire 321-document corpus**
as if it were a cycle, and collapsed it to the literal string `"<shared>"`.
This destroyed the vast majority of the corpus: of 46,479 list nodes in
the old dump, 25,094 were `"<shared>"`, and only 168 real sign occurrences
survived across 79 of 321 documents.

The fix scopes cycle detection to the active recursion path only (a set of
ancestors currently being unfolded, not everything ever seen), so genuine
cycles still collapse (to `"<cycle>"`) but shared-but-acyclic data is
dumped in full. After the fix, the same corpus yields 3,176 sign
occurrences across 308 of 321 documents (96%), and per-document
archaeological metadata (site, period, object type) recovers from 0/321 to
321/321 documents, across 13 real excavation sites.

(This 3,176 figure is measured at the raw JSON-dump stage, immediately
after the fix. The final `signs_raw.csv`/`linear_a_corpus.jsonl` counts —
3,649 sign occurrences across 310 documents with ≥1 sign — differ
slightly because of the additional normalization/dedup steps notebook 01
applies on top of this raw dump; see `results.md`'s Phase 1 section for
those final numbers.)

## Local data layout

- `data/raw/` — original scraped/sourced material: `sigla/` (compiled dump
  outputs), `potnia_unicode/linear_a.yaml` (sign inventory), `external/linear_b.yaml`
  (a comparison sign inventory only — **not** a tokenized Linear B corpus;
  there is nothing here to build cross-script structural comparisons from,
  see `docs/architecture.md`'s notes on phase 7).
- `data/processed/documents.csv` — one row per inscription, with recovered
  metadata (site, period, object_type, source_url).
- `data/processed/signs_raw.csv` — one row per sign occurrence, with
  `sign_class`, `sign_index`, `label` (phonetic reading), and `sign_glyph`
  (canonical Unicode glyph, or `<SIGN_UNK>` if unresolved).
- `data/processed/linear_a_corpus.jsonl` — the canonical corpus artifact:
  one JSON record per document (id, metadata, ordered list of
  `sign_glyph`s). This is what notebooks 03/04/05 and the 10-series
  notebooks all read from, so there is a single source of truth for
  "what text does this document consist of."
