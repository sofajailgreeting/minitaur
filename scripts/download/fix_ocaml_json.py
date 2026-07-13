import re
import sys

in_path = "sigla_documents.json"
out_path = "sigla_documents_fixed.json"

float_fix = re.compile(r'(?<![\d])(\d+)\.(?!\d)')

with open(in_path, "r", encoding="utf-8") as f:
    text = f.read()

text = float_fix.sub(r"\1.0", text)

with open(out_path, "w", encoding="utf-8") as f:
    f.write(text)

print("Fixed floats → sigla_documents_fixed.json")