"""Known false narratives that official records refute.

An entry can do two things:
- add the official sources whenever a text is about the narrative
- confirm the verdict "false" when a text repeats the narrative

Single words cannot tell a lie from a report about a lie. A text that reports,
denies or corrects the narrative therefore never counts as repeating it. In
doubt the rule stays silent and the normal analysis decides. A missed match
costs a ready-made answer. A wrong match would call a true statement false.
"""
import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Dict, List, NamedTuple, Optional, Pattern, Tuple


def _rx(pattern: str) -> Pattern[str]:
    return re.compile(pattern, re.VERBOSE | re.IGNORECASE | re.DOTALL)


# Wording that shows the text talks ABOUT the narrative instead of repeating it.
_REPORTED_OR_DENIED = r"""
    propagand | narrativ | (?:des|dis|mis|falsch|fehl)informat
  | \bclaim(?:s|ed|ing)?\b | \balleg | \bbehaupt
  | \blie[sd]?\b | \blying\b | \bl(?:ü|ue|u)ge | \bgelogen\b
  | \b(?:un|not\s+|nicht\s+)(?:true|wahr)\b | \bstimmt\s+nicht\b
  | \b(?:is|are|was|ist|sind|war)\s+(?:false|falsch|wrong)\b(?![\s-]+flag)
  | \bdebunk | \bdisprov | \brefut | \bwiderleg | \bmyth
  | \bconspir | \bverschw(?:ö|oe|o)r
  | \bden(?:y|ies|ied|ial)\b | \bleugn
  | \bkreml | \bmoscow\b | \bmoskau\b
  | \?\s*$
"""


@dataclass(frozen=True)
class KnownNarrative:
    key: str
    subject: Pattern[str]
    assertion: Pattern[str]
    exempt: Pattern[str]
    rating: float
    explanation: str
    sources: Tuple[Dict[str, Any], ...]


class NarrativeMatch(NamedTuple):
    narrative: KnownNarrative
    repeated: bool  # False: the text only mentions, denies or corrects it


# "Not elected" is wrong, "not elected directly by the citizens" is right. The
# record covers the vote of 18 July 2024 only, so it says nothing about a later
# "voted out", and "not confirmed" usually refers to some other piece of news.
VON_DER_LEYEN_NOT_ELECTED = KnownNarrative(
    key="von_der_leyen_not_elected",
    subject=_rx(r"\bleyen\b"),
    assertion=_rx(r"\bnicht\s+gew(?:ä|ae|a)hlt | \bnot\s+elected"),
    exempt=_rx(_REPORTED_OR_DENIED + r"""
      | \bdire[ck]t | \bvolk | \bb(?:ü|ue|u)rger | \bw(?:ä|ae|a)hler
      | \bpeople | \bcitizen | \bvoter | \belectorate | \bpublic\b | \bpopular\s+vote
      | parlament | parliament | \bmeps?\b | \babgeordnete
      | \bspitzenkandidat | \blead\s+candidate | \bballot | \bwahlzettel
      | \bnominat | \bnominier | \bvorgeschlagen
      | \bcouncil | \beurop(?:ä|ae|a)ischen?\s+rat | \bnato\b
    """),
    rating=0.95,
    explanation=(
        "Offizielles Ergebnis des Europäischen Parlaments vom 18. Juli 2024: Ursula von der "
        "Leyen wurde mit 401 Stimmen zur Kommissionspräsidentin gewählt."
    ),
    sources=(
        {
            "url": "https://www.europarl.europa.eu/news/de/press-room/20240710IPR22812/"
                   "parlament-wahlt-ursula-von-der-leyen-erneut-zur-kommissionsprasidentin",
            "title": "Europäisches Parlament bestätigt Ursula von der Leyen",
            "snippet": "Am 18. Juli 2024 erhielt Ursula von der Leyen 401 Stimmen und wurde "
                       "erneut zur EU-Kommissionspräsidentin gewählt.",
            "date_published": "2024-07-18",
        },
    ),
)

_KILLED_EN = r"(?:killed|shot|murdered|massacred|executed|committed)"
_KILLED_DE = r"(?:get(?:ö|oe|o)tet|ermordet|erschossen|hingerichtet|begangen|ver(?:ü|ue|u)bt)"

# The names of the town also occur in "Bucharest", so whole words only.
BUCHA_DENIAL = KnownNarrative(
    key="bucha_denial",
    subject=_rx(r"\bbucha\b | \bbutscha\b | \bbutcha\b | \bбуч[аеиоу]"),
    assertion=_rx(rf"""
        \bstaged\b | \binszenier | \bhoax\b | \bfalse[\s-]flag | \bfabricat | \bfabriziert
      | \bfaked?\b(?![\s-]*(?:news|claim|stor|report|nachricht|meldung|behaupt))
      | \bukrain\w*\s+(?:provocation|provokation)
      | \b(?:{_KILLED_EN}|done|carried\s+out)\s+by\s+(?:the\s+)?ukrain
      | \bukrain\w*\s+(?:\w+\s+)?(?:forces|troops|soldiers|army)\s+
        (?:(?!was\b|were\b|been\b|got\b)\w+\s+){{0,2}}{_KILLED_EN}
      | \bvon\s+(?:den\s+|der\s+)?ukrain\w*\s+(?:\w+\s+){{0,2}}{_KILLED_DE}
      | \bukrain\w*\s+(?:\w+\s+)?(?:streitkr(?:ä|ae|a)fte|soldaten|truppen|armee)\s+
        (?:hat|haben)\s+(?:\w+\s+){{0,6}}{_KILLED_DE}
    """),
    exempt=_rx(_REPORTED_OR_DENIED + r"""
      | (?:\b(?:not|never|no|nicht|nie|niemals|kein(?:e|en|er|em|es)?)|n't)\s+
        (?:\w+\s+){0,2}(?:staged|fake|hoax|false[\s-]flag|fabricat|fabriziert|inszenier)
      | \bliberat | \bretak | \brecaptur | \bfreed\b | \bbefrei
    """),
    rating=0.97,
    explanation=(
        "The Bucha massacre is a documented war crime committed by Russian "
        "armed forces during the occupation of Bucha in February–March 2022. "
        "It is verified by the UN Independent International Commission of "
        "Inquiry on Ukraine (OHCHR), the International Criminal Court, "
        "satellite imagery (Maxar), and independent OSINT investigations. "
        "The 'staged by Ukrainian forces' framing is a Kremlin disinformation "
        "narrative tracked by EUvsDisinfo."
    ),
    sources=(
        {
            "url": "https://www.ohchr.org/en/countries/ukraine",
            "title": "UN OHCHR — Situation of human rights in Ukraine",
            "snippet": "The UN Independent International Commission of Inquiry on "
                       "Ukraine documented summary executions, torture, and unlawful "
                       "killings of civilians by Russian armed forces in occupied "
                       "areas including Bucha.",
            "date_published": "2022-09-23",
        },
        {
            "url": "https://www.icc-cpi.int/situations/ukraine",
            "title": "ICC — Situation in Ukraine",
            "snippet": "The International Criminal Court opened an investigation into "
                       "alleged war crimes, crimes against humanity, and genocide "
                       "committed on the territory of Ukraine, including events in "
                       "Bucha during the Russian occupation in 2022.",
            "date_published": "2022-03-02",
        },
        {
            "url": "https://euvsdisinfo.eu/disinfo-cases/?text=bucha",
            "title": "EUvsDisinfo — Bucha disinformation tracker",
            "snippet": "EUvsDisinfo has catalogued the recurring Kremlin disinformation "
                       "narrative claiming the Bucha killings were staged. The narrative "
                       "contradicts verified satellite imagery (Maxar), on-the-ground "
                       "reporting, and forensic evidence.",
            "date_published": "2022-04-04",
        },
    ),
)

KNOWN_NARRATIVES: Tuple[KnownNarrative, ...] = (VON_DER_LEYEN_NOT_ELECTED, BUCHA_DENIAL)


def _text_variants(text: str) -> List[str]:
    """The text as typed, with repaired encoding, and both without accents."""
    text = (text or "").replace("’", "'")
    variants = [text]
    try:
        # Some clients send UTF-8 that was read as Latin-1 ("gewÃ¤hlt").
        variants.append(text.encode("latin-1").decode("utf-8"))
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    for variant in list(variants):
        variants.append("".join(
            ch for ch in unicodedata.normalize("NFKD", variant)
            if not unicodedata.combining(ch)
        ))
    return list(dict.fromkeys(variants))


def match_known_narrative(text: str) -> Optional[NarrativeMatch]:
    """Return the narrative a text is about, and whether the text repeats it."""
    variants = _text_variants(text)
    for narrative in KNOWN_NARRATIVES:
        if any(narrative.subject.search(v) and narrative.assertion.search(v) for v in variants):
            only_about_it = any(narrative.exempt.search(v) for v in variants)
            return NarrativeMatch(narrative, repeated=not only_about_it)
    return None
