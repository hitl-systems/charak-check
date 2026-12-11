"""The one normal form used to compare text: on pages, in quotes, and in the Lean page values.

Every rule only changes how a character is written, never which word it is, so a quote found in normal form is
the same words as on the page.
"""
import re
import unicodedata

SAME = {
    "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "―": "-", "−": "-",  # dashes
    "‘": "'", "’": "'", "‛": "'", "′": "'",  # single quotes
    "“": '"', "”": '"', "‟": '"', "″": '"',  # double quotes
    "×": "x",  # multiplication sign: "1 x 3"
    "µ": "μ",  # micro sign and Greek mu are the same letter in "µg"
    "≥": ">=", "≤": "<=",  # NFKC keeps these, but tables write ">=" and "≥" for the same thing
    "•": " ", "": " ", "●": " ", "▪": " ",  # bullets
    "­": "",  # soft hyphen
}
SPACE = re.compile(r"\s+")


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = "".join(SAME.get(c, c) for c in text)
    return SPACE.sub(" ", text).strip()


def lean_nat(text: str) -> str:
    """The normal form's UTF-8 bytes read in base 256, last byte lowest, as a Lean literal: `Charak.occurs` works on it."""
    return "0x" + (text.encode("utf-8").hex() or "0")


def locate(page: str, quote: str) -> tuple[int, int] | None:
    """Where `quote` first sits in `page`, both in normal form, as (quote bytes, bytes after it), or None if absent."""
    p, q = page.encode("utf-8"), quote.encode("utf-8")
    at = p.find(q)
    return None if at < 0 or not q else (len(q), len(p) - at - len(q))
