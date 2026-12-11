#!/usr/bin/env python3
"""Write data/text/<sha256>.json for every registry document: each page's blocks with their positions, and its normal form.

Output is named by the source's fingerprint, so a changed source gives a new file.
"""
import html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pycharak.text import normalize

OUT = ROOT / "data/text"
THIN = 20  # pages with fewer words have no usable text layer (a scan or a cover); listed, not read


class Visible(HTMLParser):
    """Text of an HTML page outside script/style/nav, one block per table row or paragraph."""
    SKIP = {"script", "style", "nav", "header", "footer", "noscript"}
    BREAK = {"tr", "p", "li", "h1", "h2", "h3", "h4", "div", "br"}

    def __init__(self):
        super().__init__()
        self.depth, self.blocks, self.cur = 0, [], []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1
        elif tag in self.BREAK:
            self.flush()
        elif tag in ("td", "th"):
            self.cur.append(" | ")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.depth = max(0, self.depth - 1)
        elif tag in self.BREAK:
            self.flush()

    def handle_data(self, data):
        if not self.depth:
            self.cur.append(data)

    def flush(self):
        text = normalize(html.unescape("".join(self.cur)))
        if text.strip(" |"):
            self.blocks.append({"bbox": None, "text": text})
        self.cur = []


def pdf_pages(path: Path) -> list[dict]:
    pages = []
    with pymupdf.open(path) as pdf:
        for n, page in enumerate(pdf, 1):
            blocks = [{"bbox": [round(v, 1) for v in b[:4]], "text": b[4]}
                      for b in page.get_text("blocks", sort=True) if b[6] == 0 and b[4].strip()]
            pages.append({"n": n, "blocks": blocks})
    return pages


def html_pages(path: Path) -> list[dict]:
    p = Visible()
    p.feed(path.read_text(encoding="utf-8", errors="replace"))
    p.flush()
    return [{"n": 1, "blocks": p.blocks}]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    thin = []
    for doc in json.loads((ROOT / "data/registry.json").read_text()):
        dest = OUT / f"{doc['sha256']}.json"
        if dest.exists():
            continue
        path = ROOT / doc["path"]
        pages = pdf_pages(path) if path.read_bytes()[:5] == b"%PDF-" else html_pages(path)
        for p in pages:
            p["text"] = normalize(" ".join(b["text"] for b in p["blocks"]))
            p["words"] = len(p["text"].split())
            if p["words"] < THIN:
                thin.append(f"{doc['path']} p{p['n']}")
        dest.write_text(json.dumps({"sha256": doc["sha256"], "path": doc["path"], "pages": pages}, ensure_ascii=False))
    (ROOT / "data/thin_pages.txt").write_text("\n".join(sorted(thin)) + "\n") if thin else None
    print(f"{len(list(OUT.glob('*.json')))} documents in data/text; {len(thin)} new thin pages listed in data/thin_pages.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
