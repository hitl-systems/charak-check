"""Rules for what may be published from a source. Phase 6 runs `check_publishable` on every quote it writes out."""

# Short quotes only, for criticism and review (Copyright Act 1957, s.52(1)(a)). See NOTICE.
MAX_QUOTE_WORDS = 40


def check_publishable(quote: str) -> None:
    words = len(quote.split())
    if words > MAX_QUOTE_WORDS:
        raise ValueError(f"quote has {words} words; at most {MAX_QUOTE_WORDS} may be published: {quote[:80]!r}")
