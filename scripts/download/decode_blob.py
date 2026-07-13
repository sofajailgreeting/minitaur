from pathlib import Path

def decode_decimal_escapes(src_path, dst_path):
    text = Path(src_path).read_text(encoding="utf-8")

    out = bytearray()
    i = 0
    n = len(text)

    while i < n:
        if text[i] == "\\":
            j = i + 1
            digits = ""
            # read 1–3 decimal digits
            while j < n and len(digits) < 3 and text[j].isdigit():
                digits += text[j]
                j += 1
            if not digits:
                raise ValueError(f"Invalid escape at position {i}")
            value = int(digits, 10)
            if value > 255:
                raise ValueError(f"Byte value out of range: {value}")
            out.append(value)
            i = j
        else:
            # ignore any stray characters (shouldn't happen)
            i += 1

    Path(dst_path).write_bytes(out)
    print(f"{src_path}: decoded {len(out)} bytes → {dst_path}")

if __name__ == "__main__":
    decode_decimal_escapes("sigla_data.bin", "sigla_data.marshal")
    decode_decimal_escapes("sigla_signs.bin", "sigla_signs.marshal")