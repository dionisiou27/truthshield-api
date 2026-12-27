"""Is a text German or English? One answer for the whole project.

The language decides which word lists are applied and where sources are searched.
A wrong guess is costly: read as English, the German article "die" becomes a
death threat, and German slurs are not recognised at all.
"""
import re

# Everyday words that belong to one language only. Words that both know are left
# out ("in", "was", "war", "will", "also", "hat", "man", "so").
GERMAN_WORDS = frozenset("""
    aber alle allem allen aller alles als auch auf aus bei beim bis bitte da dafür damit dann
    darf das dass dein deine dem den denn der des dich dir diese diesem diesen dieser dieses
    doch du durch dürfen ein eine einem einen einer eines er es euch euer für gegen gehört
    gibt habe haben hatte hatten ich ihm ihn ihnen ihr ihre ihrem ihren ihrer im immer ist
    jede jeden jeder jedes jetzt kann kein keine keinen keiner können könnte macht machen
    mein meine mich mir mit muss müssen nach nicht nichts nie niemals niemand noch nur ob
    oder ohne sagt schon sehr sei sein seine seinen seiner seit selbst sich sie sind sogar
    soll sollen sollte sollten sondern über um und uns unser unsere unter viel viele vom von
    vor waren warum weil weiter wenn wer werden wie wieder wir wird wo wurde wurden zu zum
    zur zwischen
""".split())
ENGLISH_WORDS = frozenset("""
    a about after against all and any are as at be because been being but by can could did do
    does every for from get had has have he her how if into is it its just many more most
    must never not of on only or our out over people she should some than that the their
    them then there these they this those to too very we were what when where which while
    who why with would you your
    vaccine vaccines climate hoax
""".split())

# Letter groups that are typical of one language, for texts without any everyday
# word ("Elektroautos brennen dauernd"). "_" is the edge of a word. Taken from the
# 20,000 most frequent words of each language, checked on 29,000 rarer ones.
GERMAN_LETTERS = frozenset("""
    en_ sch che ich ten ung gen _ge _be hen _ve cht ein ier eit nge isc _au ert _er rei aus
    ch_ sen nen ges he_ ach _ei _ko rt_ ige ben auf wei eis hei ern ang chl len lei eic ht_
    ech lte ebe vor tel tei ege _vo hte tet _ab ken run eil uch gel
""".split())
ENGLISH_LETTERS = frozenset("""
    ed_ ing _co tio ly_ on_ ts_ ted rs_ con ate tin al_ ons ns_ nce ect com cti ty_ ica ce_
    _ca _su ry_ ic_ tic red rea _ex cal ds_ ity enc ble ve_ dis ous _sh act anc ain lly din
    igh ces _cr ght oun ove cat ned ear sed abl ded nin eas led _ad
""".split())

# The German article stands before a noun. "Die, traitor!" and "old habits die
# hard" are English.
ARTICLE_DIE = re.compile(r"\bdie\s+(?!in\b|hard\b)\w", re.IGNORECASE)


def detect_language(text: str) -> str:
    """Returns "de" or "en". English when nothing points to either."""
    text = text or ""
    tokens = re.findall(r"[^\W\d_]+", text)
    # Acronyms are no words: "WHO", "US", "IT" and "IS" say nothing about the
    # language. In a text that shouts all the way, capitals mean nothing.
    words = [t.lower() for t in tokens if not (len(t) > 1 and t.isupper())] or [t.lower() for t in tokens]

    german = sum(w in GERMAN_WORDS for w in words)
    english = sum(w in ENGLISH_WORDS for w in words)
    # One vote at most: English texts name people like "Müller" and "Björn", too.
    german += any(set(w) & set("äöüß") and w not in GERMAN_WORDS for w in words)
    if german == english:
        german += bool(ARTICLE_DIE.search(text))
    if german == english:
        groups = [f"_{w}_"[i:i + 3] for w in words for i in range(len(w))]
        german += sum(g in GERMAN_LETTERS for g in groups)
        english += sum(g in ENGLISH_LETTERS for g in groups)
    return "de" if german > english else "en"
