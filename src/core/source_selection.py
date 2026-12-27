"""Which institutions fit a claim, and which sources a reply may name.

Two rules live here:
- A topic counts only when the claim contains the word itself. "geschimpft" is
  not about "impf", and "werden" is not about "Erde".
- A reply names only sources that were really found. The homepage of an
  institution is offered as further reading, never as a source for the claim.
  The closing line is written here, not by the language model.
"""
import re
from typing import Any, Dict, Iterable, List, Pattern, Set
from urllib.parse import urlparse

MAX_NAMED_SOURCES = 3


def _rx(pattern: str) -> Pattern[str]:
    return re.compile(pattern, re.VERBOSE | re.IGNORECASE)


TOPIC_PATTERNS: Dict[str, Pattern[str]] = {
    "health": _rx(r"""
        \bvaccin | \bmrna\b | \bcovid | \bcorona(?!tion|do\b) | \bvirus
      | (?<!sch)(?<!gl)impf | auffrischimpf      # not "geschimpft", "verunglimpft"
      | \bmedic(?:al|ine|ation) | \bhealth | mi[ck]rochip | \bautis
      | \b5g\b | \bpfizer\b | \bmoderna\b | \bbiontech\b
    """),
    "science": _rx(r"""
        \bclimate | \bklima(?!anlage|tis|kter) | \b(?:welt|erd)klima
      | \bearth\b | \berde\b | \berderw(?:ä|ae|a)rm | \bflacherd
      | \bevolution | \bmoon | \bmond(?:e?s)?\b | \bmondland
      | \bnasa\b | \bweltraum | \bouter\s+space\b | \bspace(?:craft|x)\b
      | \bspace\s+(?:agency|station|travel|flight|mission|program)
      | \bco2\b | \bwarming\b
    """),
    "eu": _rx(r"""
        \beu\b | \beurop | \bcommission\b | \bkommission\b | \bbr(?:ü|ue|u)ssel
      | \bmerkel\b | \bscholz\b | \bmacron\b | \bleyen\b
      | \bparlia | \bparlam | \babgeordnete | \bfraktion
    """),
}


# Short names for the closing line of a reply.
SOURCE_LABELS: Dict[str, str] = {
    # Health authorities
    "who.int": "WHO",
    "ema.europa.eu": "EMA",
    "rki.de": "RKI",
    "cdc.gov": "CDC",
    "fda.gov": "FDA",
    "nih.gov": "NIH",
    "pubmed.ncbi.nlm.nih.gov": "PubMed",
    "ncbi.nlm.nih.gov": "PubMed",
    # EU, UN, courts
    "europarl.europa.eu": "Europäisches Parlament",
    "ec.europa.eu": "EU-Kommission",
    "europa.eu": "EU",
    "fra.europa.eu": "EU Grundrechteagentur",
    "eeas.europa.eu": "EU Außendienst",
    "euvsdisinfo.eu": "EUvsDisinfo",
    "ohchr.org": "UN Menschenrechte",
    "un.org": "UN",
    "icc-cpi.int": "ICC",
    # Science and climate
    "ipcc.ch": "IPCC",
    "nasa.gov": "NASA",
    "nature.com": "Nature",
    "science.org": "Science",
    # Fact-checkers
    "correctiv.org": "Correctiv",
    "faktenfinder.tagesschau.de": "ARD Faktenfinder",
    "afp.com": "AFP",
    "factcheck.afp.com": "AFP Faktenfinder",
    "dpa.com": "dpa",
    "snopes.com": "Snopes",
    "politifact.com": "PolitiFact",
    "fullfact.org": "Full Fact",
    # Media
    "reuters.com": "Reuters",
    "bpb.de": "bpb",
    "tagesschau.de": "Tagesschau",
    "dw.com": "Deutsche Welle",
    "zeit.de": "Zeit",
    "spiegel.de": "Spiegel",
    "sueddeutsche.de": "SZ",
    # NGOs
    "amnesty.org": "Amnesty",
    "hrw.org": "Human Rights Watch",
    "transparency.org": "Transparency Int.",
    "reporter-ohne-grenzen.de": "Reporter ohne Grenzen",
}


# A source line in a generated text, on its own line or after the last sentence.
_WRITTEN_SOURCE_LINE = re.compile(
    r"(?:^|(?<=[.!?…)\"”“])[ \t]+)[^\w\n]{0,6}"  # emoji, markdown
    r"(?:quellen?|sources?|referenz(?:en)?|references?|mehr\s+dazu|read\s+more)"
    r"[ *_]{0,3}:[^\n]*",
    re.IGNORECASE | re.MULTILINE,
)


def claim_topics(text: str) -> Set[str]:
    """Topics a claim is about: any of "health", "science", "eu"."""
    return {name for name, pattern in TOPIC_PATTERNS.items() if pattern.search(text or "")}


def is_claim_specific(url: str) -> bool:
    """True when the URL leads to a page, False for a bare homepage."""
    try:
        return bool(urlparse(url or "").path.strip("/"))
    except ValueError:
        return False


def source_label(url: str, title: str = "") -> str:
    """Short name of a source, taken from its domain, else from its title."""
    domain = urlparse(url or "").netloc.lower()
    known = [d for d in SOURCE_LABELS if domain == d or domain.endswith("." + d)]
    if known:
        return SOURCE_LABELS[max(known, key=len)]  # fra.europa.eu before europa.eu
    return (title or domain).split(" - ")[0].split(" | ")[0][:25].strip()


def source_line(sources: Iterable[Any], language: str) -> str:
    """Closing line of a reply, built only from sources that exist.

    Pages found for the claim   "Quellen: A | B"
    Only homepages              "Mehr dazu: A | B" (nobody read them for this claim)
    Nothing                     "" (the reply then names no source)
    """
    sources = list(sources or [])
    found = [s for s in sources if is_claim_specific(s.url)]
    names: List[str] = []
    for source in found or sources:
        name = source_label(source.url, getattr(source, "publisher", None) or source.title)
        if name and name not in names:
            names.append(name)
    if not names:
        return ""
    german = (language or "en").lower().startswith("de")
    if found:
        prefix = "Quellen" if german else "Sources"
    else:
        prefix = "Mehr dazu" if german else "Read more"
    return f"{prefix}: {' | '.join(names[:MAX_NAMED_SOURCES])}"


def with_source_line(text: str, line: str) -> str:
    """Remove any source line the model wrote and add the real one."""
    body = _WRITTEN_SOURCE_LINE.sub("", text or "")
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return f"{body}\n\n{line}".strip() if line else body
