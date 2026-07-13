import re
import json

INPUT = "sigla_documents.json"
OUTPUT = "sigla_documents_normalized.json"

with open(INPUT, "r", encoding="utf-8") as f:
    raw = f.read()

# Fix OCaml floats: 6. → 6.0
raw = re.sub(r'(\d+)\.(?!\d)', r'\1.0', raw)

# Fix invalid escapes if any (defensive)
raw = raw.replace("\\'", "'")

obj = json.loads(raw)

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(obj, f, ensure_ascii=False)

print("Normalized JSON written to", OUTPUT)
