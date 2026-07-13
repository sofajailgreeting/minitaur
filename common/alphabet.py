"""
Alphabet utilities for handling Potnia Unicode symbols and metadata.

Responsibilities:
- Loading Potnia alphabet metadata from JSON/YAML
- Normalization helpers
- Validation & filtering utilities
- Symbol-level tokenization

This file is designed so that the project can proceed even before the
full corpus of SIGLA inscriptions is available.
"""

from __future__ import annotations
import json
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional


class PotniaAlphabet:
    """
    Interface to the Potnia Unicode alphabet and symbol metadata.

    Expected JSON/YAML format (example):
    {
        "symbols": [
            {
                "char": "𝍖",
                "name": "potnia-symbol-01",
                "category": "ideogram",
                "phonetic": "na",
                "variants": ["𝍗"]
            },
            ...
        ]
    }
    """

    def __init__(self, metadata_path: Optional[str] = None):
        self.symbols: Dict[str, dict] = {}
        self.variant_map: Dict[str, str] = {}
        self._loaded = False

        if metadata_path:
            self.load_metadata(metadata_path)

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------
    @staticmethod
    def _is_aegean_glyph(value) -> bool:
        """True if value is a single real Unicode codepoint in the Aegean
        scripts range (Linear B U+10000+ / Linear A U+10600-1077F), as
        opposed to a placeholder like the "?" sentinel used for unmapped
        signs in linear_a.yaml.
        """
        return isinstance(value, str) and len(value) == 1 and ord(value) >= 0x10000

    def load_metadata(self, metadata_path: str) -> None:
        """Load Potnia alphabet metadata from YAML/JSON.

        Supports two schemas:
        - {"symbols": [{"char": ..., "variants": [...]}, ...]} (structured form)
        - {"mappings": {label: glyph, ...}} (the actual data/raw/potnia_unicode
          format: a flat phonetic-label -> Unicode-glyph table, where several
          labels may map to the same glyph, e.g. "pu"/"pu2"/"pu₂" -> \U00010086).
        """
        path = Path(metadata_path)
        if not path.exists():
            raise FileNotFoundError(f"Alphabet metadata file not found: {metadata_path}")

        if path.suffix.lower() == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
        elif path.suffix.lower() in (".yml", ".yaml"):
            import yaml
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        else:
            raise ValueError("Metadata file must be JSON or YAML.")

        if isinstance(data, dict) and "mappings" in data:
            for label, glyph in data["mappings"].items():
                if not self._is_aegean_glyph(glyph):
                    # Drops placeholder entries like "*72": "?" that have no
                    # real assigned Unicode codepoint yet.
                    continue
                entry = self.symbols.setdefault(glyph, {"char": glyph, "labels": []})
                entry["labels"].append(label)
                self.variant_map[label] = glyph
        else:
            for entry in data.get("symbols", []):
                char = entry["char"]
                self.symbols[char] = entry

                # Register variants -> canonical
                for var in entry.get("variants", []):
                    self.variant_map[var] = char

        self._loaded = True

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    def is_valid(self, char: str) -> bool:
        """Return True if the character is a Potnia symbol or known variant."""
        return char in self.symbols or char in self.variant_map

    def canonicalize_char(self, char: str) -> str:
        """Return canonical symbol for a character, resolving variants."""
        return self.variant_map.get(char, char)

    # ------------------------------------------------------------------
    # Normalization
    # ------------------------------------------------------------------
    @staticmethod
    def normalize_unicode(text: str) -> str:
        """Normalize Unicode text to NFC canonical form."""
        return unicodedata.normalize("NFC", text)

    def normalize_text(self, text: str) -> str:
        """Map all variant characters to canonical Potnia characters."""
        normalized = []
        for ch in self.normalize_unicode(text):
            normalized.append(self.canonicalize_char(ch))
        return "".join(normalized)

    # ------------------------------------------------------------------
    # Tokenization
    # ------------------------------------------------------------------
    def split_into_symbols(self, text: str) -> List[str]:
        """Split text into Potnia symbols only, dropping others."""
        return [self.canonicalize_char(ch) for ch in text if self.is_valid(ch)]

    def filter_non_potnia(self, text: str) -> str:
        """Return a version of text containing only Potnia symbols."""
        return "".join(ch for ch in text if self.is_valid(ch))

    # ------------------------------------------------------------------
    # Metadata access
    # ------------------------------------------------------------------
    def get_symbol(self, char: str) -> Optional[dict]:
        """Return metadata for a symbol or its canonicalized version."""
        char = self.canonicalize_char(char)
        return self.symbols.get(char)

    def all_symbols(self) -> List[str]:
        return list(self.symbols.keys())

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------
    def vocab(self) -> Dict[str, int]:
        """Return a mapping symbol -> index (fixed order)."""
        return {char: i for i, char in enumerate(self.all_symbols())}


# Singleton accessor
_alphabet_instance: Optional[PotniaAlphabet] = None


def get_alphabet(metadata_path: Optional[str] = None) -> PotniaAlphabet:
    """Return a shared PotniaAlphabet instance (lazy-loaded)."""
    global _alphabet_instance

    if _alphabet_instance is None:
        if not metadata_path:
            raise ValueError(
                "get_alphabet() must be given a metadata_path on first initialization."
            )
        _alphabet_instance = PotniaAlphabet(metadata_path)

    return _alphabet_instance


SIGN_UNK = "<SIGN_UNK>"


def extract_symbol(sign_raw: list, alphabet: PotniaAlphabet) -> str:
    """Canonical sign extraction, shared by every notebook that builds
    training/eval text from a raw sign tuple (as produced by notebook 01's
    ``walk()``: ``[class, index, [[label, variant_flag], ...], [refs], ...]``).

    Returns the real Unicode glyph for the sign's first listed phonetic
    reading (via ``alphabet.canonicalize_char``), or SIGN_UNK if the sign
    has no recoverable/registered glyph. This must be used in place of
    returning the raw Latin transliteration label (e.g. "ta", "ku") --
    those strings already exist in mT5's stock vocabulary with pretrained
    multilingual embeddings, so text built from them never exercises the
    tokenizer's extended Linear A tokens at all.
    """
    syllables = sign_raw[2] if len(sign_raw) > 2 else None
    if not syllables or not isinstance(syllables, list):
        return SIGN_UNK
    first = syllables[0]
    if not isinstance(first, list) or not first:
        return SIGN_UNK
    label = first[0]
    canon = alphabet.canonicalize_char(str(label))
    return canon if canon in alphabet.symbols else SIGN_UNK