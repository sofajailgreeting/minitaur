import re

def decode_js_escaped_string(s):
    out = bytearray()
    i = 0

    while i < len(s):
        if s[i] != "\\":
            out.append(ord(s[i]))
            i += 1
            continue

        # We have a backslash
        i += 1

        # Common escapes
        if s[i] == "n":
            out.append(10)
            i += 1
        elif s[i] == "t":
            out.append(9)
            i += 1
        elif s[i] == "r":
            out.append(13)
            i += 1
        elif s[i] in ['\\', '"', "'"]:
            out.append(ord(s[i]))
            i += 1
        else:
            # Octal escape: 1–3 digits
            octal_digits = ""
            for _ in range(3):
                if i < len(s) and s[i] in "01234567":
                    octal_digits += s[i]
                    i += 1
                else:
                    break

            if not octal_digits:
                raise ValueError("Invalid escape sequence")

            out.append(int(octal_digits, 8))

    return bytes(out)

def extract_blob(js_path, var_name, out_path):
    with open(js_path, encoding="utf-8") as f:
        js = f.read()

    pattern = rf'var\s+{var_name}\s*=\s*\'"(.*?)\''
    match = re.search(pattern, js, re.S)

    if not match:
        raise RuntimeError(f"{var_name} not found")

    escaped = match.group(1)
    raw = decode_js_escaped_string(escaped)

    with open(out_path, "wb") as f:
        f.write(raw)

    print(f"{var_name}: extracted {len(raw)} bytes → {out_path}")


extract_blob("database.js", "data",  "sigla_data.bin")
extract_blob("database.js", "signs", "sigla_signs.bin")
