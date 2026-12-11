"""One record per source document: what it is, where it sits in ICMR's listing, and which other files have the same bytes."""
from dataclasses import dataclass, field


@dataclass
class Document:
    sha256: str
    path: str
    urls: list[str]
    kind: str  # stw_topic | stw_specialty_all | stw_volume | icmr_guideline | national_list | programme | index
    title: str
    publisher: str
    specialty: str | None = None  # the ICMR listing's section, e.g. "Cardiology"
    volume: str | None = None  # "I" to "IV" for STWs
    created: str | None = None  # from the PDF's own metadata, YYYY-MM-DD
    modified: str | None = None
    pages: int | None = None
    listed_titles: list[str] = field(default_factory=list)  # every title the ICMR page gives this file
    current: bool | None = None  # STWs only: True if ICMR's listing page links this file today
