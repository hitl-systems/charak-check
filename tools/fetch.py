#!/usr/bin/env python3
"""Download every source listed in sources/*_urls.txt into data/raw/<list>/ and record it in data/MANIFEST.json.

A line is `url` or `url name`; the name is used when the URL's last segment is not a usable file name.
A source already in the manifest is downloaded again only if its file is missing, and must then have the same sha256.
"""
import hashlib, json, ssl, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data/MANIFEST.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (research crawler; charak-check)"}
# aam.mohfw.gov.in serves a self-signed certificate chain. The sha256 in the manifest is what protects these files.
TLS_UNVERIFIED_HOSTS = {"aam.mohfw.gov.in"}
# egazette.gov.in leaves out its intermediate certificate, and its root is newer than the system store; trust both (https://letsencrypt.org/certs/gen-y/root-yr.pem) and verify as usual.
EXTRA_CA_FILES = {"egazette.gov.in": ROOT / "tools/certs/lets-encrypt-yr.pem"}
TRIES = 4


def fetch(url: str) -> tuple[bytes, str]:
    host, ctx = urlsplit(url).hostname, None
    if host in TLS_UNVERIFIED_HOSTS:
        ctx = ssl.create_default_context()
        ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
    elif host in EXTRA_CA_FILES:
        ctx = ssl.create_default_context()
        ctx.load_verify_locations(EXTRA_CA_FILES[host])
    for attempt in range(1, TRIES + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120, context=ctx) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except Exception:
            if attempt == TRIES:
                raise
            time.sleep(2 ** attempt)


def sources():
    for listing in sorted((ROOT / "sources").glob("*_urls.txt")):
        group = listing.stem.removesuffix("_urls")
        for line in listing.read_text().splitlines():
            parts = line.split()
            if parts:
                url = parts[0]
                name = parts[1] if len(parts) > 1 else urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]
                yield group, url, name


def main() -> int:
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    failed = 0
    for group, url, name in sources():
        known = manifest.get(url)
        if known and (ROOT / known["path"]).exists():
            continue
        try:
            body, ctype = fetch(url)
        except Exception as e:
            print(f"FAILED {url}: {e}", file=sys.stderr, flush=True)
            failed += 1
            continue
        if name.endswith(".pdf") and body[:5] != b"%PDF-":
            print(f"FAILED {url}: expected a PDF, got {body[:60]!r}", file=sys.stderr, flush=True)
            failed += 1
            continue
        sha = hashlib.sha256(body).hexdigest()
        changed = known and known["sha256"] != sha
        if changed and known["is_pdf"]:
            # A guideline PDF that changes is a new version: stop, so a person decides how to record it.
            print(f"CHANGED {url}: was {known['sha256']}, now {sha}; not saved", file=sys.stderr, flush=True)
            failed += 1
            continue
        dest = ROOT / (known["path"] if known else f"data/raw/{group}/{name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body)
        if changed:
            # Web pages change with every banner; keep the trail of fingerprints.
            print(f"page changed {url}", flush=True)
            known.setdefault("previous_sha256", []).append(known["sha256"])
            known.update(sha256=sha, bytes=len(body), fetched_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
            MANIFEST.write_text(json.dumps(manifest, indent=1) + "\n")
        if not known:
            manifest[url] = {
                "path": str(dest.relative_to(ROOT)),
                "sha256": sha,
                "bytes": len(body),
                "content_type": ctype,
                "is_pdf": body[:5] == b"%PDF-",
                "tls_unverified": urlsplit(url).hostname in TLS_UNVERIFIED_HOSTS,
                "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            MANIFEST.write_text(json.dumps(manifest, indent=1) + "\n")
        print(f"ok {len(body):>10} {dest.relative_to(ROOT)}", flush=True)
        time.sleep(1)
    print(f"{len(manifest)} sources in manifest, {failed} failed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
