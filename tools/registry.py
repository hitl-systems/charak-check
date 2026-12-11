#!/usr/bin/env python3
"""Build data/registry.json: one record per distinct file (by sha256), with every URL that serves it.

STW titles, specialties and volumes come from ICMR's own listing page (data/raw/indexes/icmr_stw_index.html).
Dates and page counts come from each PDF's metadata.
"""
import html, json, re, sys
from dataclasses import asdict
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pycharak.registry import Document

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "data/raw/indexes/icmr_stw_index.html"
OVERRIDES = ROOT / "sources/registry_overrides.json"
STW_HOSTS = ("www.icmr.gov.in/icmrobject/uploads/STWs/", "stw.icmr.org.in/Pdfs/")
PUBLISHER = {"icmr_stw": "DHR and ICMR", "icmr_guidelines": "ICMR", "indexes": "ICMR"}
KIND = {"icmr_guidelines": "icmr_guideline", "national_lists": "national_list", "programmes": "programme", "indexes": "index"}

TOKEN = re.compile(
    r"<h2>STWs Volume (?P<vol>[IV]+)</h2>.*?href=\"(?P<volurl>[^\"]+)\""
    r"|data-bs-toggle=\"collapse\"[^>]*>(?P<spec>[^<]+)</a>"
    r"|<tr><td>\d+</td><td>(?P<title>.*?)</td><td[^>]*><a[^>]*href=\"(?P<url>[^\"]+)\"",
    re.S,
)


def read_listing() -> dict[str, dict]:
    """URL -> {volume, specialty, titles}, in the order the ICMR page lists them."""
    out, vol, spec = {}, None, None
    for m in TOKEN.finditer(INDEX.read_text(encoding="utf-8")):
        if m["vol"]:
            vol, spec = m["vol"], None
            out.setdefault(m["volurl"].strip(), {"volume": vol, "specialty": None, "titles": [], "kind": "stw_volume"})
        elif m["spec"]:
            spec = html.unescape(m["spec"]).strip()
        else:
            title = re.sub(r"<[^>]+>", "", html.unescape(m["title"])).strip()
            entry = out.setdefault(m["url"].strip(), {"volume": vol, "specialty": spec, "titles": [],
                                                      "kind": "stw_specialty_all" if "(All)" in title else "stw_topic"})
            entry["titles"].append(title)
    return out


def pdf_date(raw: str | None) -> str | None:
    m = re.match(r"D:(\d{4})(\d{2})(\d{2})", raw or "")
    return f"{m[1]}-{m[2]}-{m[3]}" if m else None


def main() -> int:
    manifest = json.loads((ROOT / "data/MANIFEST.json").read_text())
    listing = read_listing()
    overrides = {u: v for u, v in json.loads(OVERRIDES.read_text()).items() if not u.startswith("_")}
    by_sha: dict[str, Document] = {}
    for url, src in manifest.items():
        group = src["path"].split("/")[2]
        if src["sha256"] in by_sha:
            by_sha[src["sha256"]].urls.append(url)
            continue
        doc = Document(sha256=src["sha256"], path=src["path"], urls=[url],
                       kind=KIND.get(group, "stw_topic"), title=Path(src["path"]).stem,
                       publisher=PUBLISHER.get(group, "MoHFW"))
        if src["is_pdf"]:
            with pymupdf.open(ROOT / src["path"]) as pdf:
                doc.pages = pdf.page_count
                doc.created = pdf_date(pdf.metadata.get("creationDate"))
                doc.modified = pdf_date(pdf.metadata.get("modDate"))
                if (pdf.metadata.get("title") or "").strip():
                    doc.title = pdf.metadata["title"].strip()
        by_sha[src["sha256"]] = doc

    unplaced = []
    for doc in by_sha.values():
        if not any(h in u for u in doc.urls for h in STW_HOSTS):
            continue
        fix = next((overrides[u] for u in doc.urls if u in overrides), None)
        if fix:
            doc.kind, doc.volume, doc.specialty, doc.title = fix["kind"], fix["volume"], fix["specialty"], fix["title"]
            continue
        hits = [listing[u] for u in doc.urls if u in listing]
        if not hits:  # a mirror file with different bytes, or a volume on the mirror: match the name without its timestamp
            names = {re.sub(r"^\d+_", "", u.rsplit("/", 1)[-1]) for u in doc.urls}
            hits = [v for u, v in listing.items() if re.sub(r"^\d+_", "", u.rsplit("/", 1)[-1]) in names]
        if not hits:
            vol = re.search(r"Vol(\d)\.pdf$", " ".join(doc.urls))
            if vol:
                doc.kind, doc.volume = "stw_volume", "I II III IV".split()[int(vol[1]) - 1]
            else:
                unplaced.append(doc)
            continue
        first = hits[0]
        doc.kind, doc.volume, doc.specialty = first["kind"], first["volume"], first["specialty"]
        doc.listed_titles = sorted({t for h in hits for t in h["titles"]})
        if doc.listed_titles:
            doc.title = doc.listed_titles[0]

    for doc in by_sha.values():
        if doc.kind.startswith("stw"):
            doc.current = any(u in listing for u in doc.urls)
        if doc.kind == "stw_volume":
            doc.title = f"STWs Volume {doc.volume}"
    docs = sorted(by_sha.values(), key=lambda d: (d.kind, d.volume or "", d.specialty or "", d.title))
    (ROOT / "data/registry.json").write_text(json.dumps([asdict(d) for d in docs], indent=1, ensure_ascii=False) + "\n")
    shared = sum(len(d.urls) > 1 for d in docs)
    print(f"{len(docs)} distinct files from {len(manifest)} URLs; {shared} served at more than one URL")
    for d in docs:
        if d.kind.startswith("stw") and not d.created:
            print(f"no date: {d.path}")
    for d in unplaced:
        print(f"not in ICMR's listing: {d.urls[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
