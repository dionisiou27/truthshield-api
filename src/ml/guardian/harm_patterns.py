"""Word lists for threats and hate.

A word alone is not enough. "Vaccines kill children" is a claim to check, "kill
them all" is a threat. A pattern has to show that people are the target: somebody
is told, wished or announced to be harmed, or a group is put down as a whole.

Political demands are no hate. "Deport criminals" and "all politicians are
corrupt" are opinions, whatever one thinks of them.

The lists are a safety net and not a judgement on a person. They miss most hate:
irony, new slurs and everything between the lines.
"""

# --- groups of people --------------------------------------------------------
# Origin, religion, gender, orientation, disability, poverty.
GROUPS_DE = (
    r"(?:jude|j(?:ü|ue)din|moslem|muslim|christ|ausl(?:ä|ae)nder|migrant|fl(?:ü|ue)chtling|gefl(?:ü|ue)chtete"
    r"|asylant|asylbewerber|t(?:ü|ue)rke|araber|syrer|afghane|afrikaner|schwarze|roma|sinti|zigeuner"
    r"|russe|ukrainer|pole|israeli|pal(?:ä|ae)stinenser|amerikaner|chinese|deutsche|schwule|lesbe"
    r"|homosexuelle|queere|transe|transmensch|frau|m(?:ä|ae)nner|behinderte|obdachlose|arbeitslose"
    r")(?:n|en|s|e|in|innen|r)?"
)
GROUPS_EN = (
    r"(?:jews|muslims|christians|blacks|whites|asians|arabs|africans|mexicans|immigrants|migrants|refugees"
    r"|foreigners|gays|homosexuals|lesbians|transgenders|women|men|cripples|homeless|gypsies"
    r"|russians|ukrainians|poles|israelis|palestinians|americans|chinese|germans)"
)
# People in a role. Criticism of them is no hate, a call for violence is a threat.
_ROLES_DE = r"(?:politiker|gr(?:ü|ue)ne|linke|rechte|journalist|polizist|beamte|richter|lehrer)(?:n|en|innen)?"
_ROLES_EN = r"(?:politicians|journalists|cops|judges|teachers|liberals|conservatives|democrats|republicans)"
# Names that "X entsorgen" is aimed at. All parties.
_NAMES_DE = (
    r"(?:merkel|scholz|merz|habeck|baerbock|faeser|lauterbach|s(?:ö|oe)der|spahn|lindner|weidel|h(?:ö|oe)cke"
    r"|wagenknecht|von\s+der\s+leyen)"
)
_SCUM_DE = r"(?:pack|gesindel|abschaum|drecks(?:pack|volk)|untermensch(?:en)?|volksverr(?:ä|ae)ter)"
_SCUM_EN = r"(?:scum|traitors?|vermin|bastards?|savages|subhumans?|infidels)"
_PEOPLE_DE = rf"(?:{GROUPS_DE}|{_ROLES_DE}|{_SCUM_DE}|leute|euch|sie\s+alle|die\s+alle)"
_PEOPLE_EN = rf"(?:{GROUPS_EN}|{_ROLES_EN}|{_SCUM_EN})"
_BEASTS_DE = r"(?:ratten|kakerlaken|ungeziefer|parasiten|schweine|tiere|affen|zecken|maden|dreck|m(?:ü|ue)ll)"
_BEASTS_EN = r"(?:rats|cockroaches|animals|parasites|pigs|dogs|apes|monkeys|insects|filth|trash|garbage)"
_THEM_DE = r"(?:sie|ihn|euch|dich|die\s+alle|diese\s+leute|solche\s+leute)"
_HOUSES = (
    r"(?:moschee|synagoge|kirche|asylheim|fl(?:ü|ue)chtlingsheim|mosque|synagogue|church|shelter"
    r"|refugee\s+(?:home|camp|centre|center))"
)

# --- harm --------------------------------------------------------------------
_KILL_DE = (
    r"(?:umbringen|umgebracht|t(?:ö|oe)ten|get(?:ö|oe)tet|erschie(?:ß|ss)en|erschossen|aufh(?:ä|ae)ngen"
    r"|aufgeh(?:ä|ae)ngt|lynchen|gelyncht|abknallen|abgeknallt|totschlagen|totgeschlagen|vergasen|vergast"
    r"|erschlagen)"
)
_WIPE_OUT_DE = r"(?:ausrotten|ausgerottet|vernichten|vernichtet|entsorgen|entsorgt|liquidieren|liquidiert|vergasen|vergast)"
_KILL_EN = r"(?:kill|shoot|hang|lynch|execute|burn|gas|exterminate|slaughter)"
_KILLED_EN = r"(?:killed|shot|hanged|hung|lynched|executed|gassed|exterminated|slaughtered)"
# Up to 40 characters without a "not"
_GAP_DE = r"(?:(?!\b(?:nicht|kein\w*|nie\w*)\b).){0,40}"
# The same verbs are used for animals and things.
_NO_PEOPLE_DE = (
    r"(?![\s\S]*\b(?:tier\w*|w(?:ö|oe)lf\w*|hunde?n?|katze\w*|h(?:ü|ue)hner\w*|v(?:ö|oe)gel\w*|m(?:ü|ue)cke\w*"
    r"|rehe?n?|wildschwein\w*|w(?:ä|ae)sche|bild\w*|plakat\w*|schild\w*)\b)"
)
# "All women are equal" is no hate.
_FAIR_DE = r"(?!\s+(?:\w+\s+)?(?:gleich\w*|verschieden|unterschiedlich|willkommen|frei|menschen|registriert|versichert|versorgt|betroffen|berechtigt|eingeladen)\b)"
_FAIR_EN = r"(?!\s+(?:\w+\s+)?(?:equal\w*|different|welcome|free|human|registered|entitled|allowed|insured|affected|invited|tested)\b)"

HATE_PATTERNS = {
    "de": [
        # A whole group
        rf"\b(?:alle|jeder|s(?:ä|ae)mtliche)\s+{GROUPS_DE}\s+(?:sind|ist|geh(?:ö|oe)r(?:en|t))\b{_FAIR_DE}",
        rf"\b{GROUPS_DE}\s+sind\s+(?:doch\s+|halt\s+)?alle\b{_FAIR_DE}",
        rf"\b(?:alle|s(?:ä|ae)mtliche)\s+{GROUPS_DE}\b.{{0,30}}\b(?:raus|weg|abschieben|abgeschoben|einsperren|eingesperrt)\b",
        # "Moslems raus", but not "Polen raus aus der EU"
        rf"\b{GROUPS_DE}\s+raus\b(?=\W*$|\s*[!.,?]|\s+aus\s+(?:deutschland|europa|unser\w*|dem\s+land|(?:ö|oe)sterreich|der\s+schweiz)\b)",
        rf"\b{GROUPS_DE}\s+geh(?:ö|oe)ren\s+(?:an\s+den\s+(?:herd|galgen)|in\s+die\s+k(?:ü|ue)che|hinter\s+gitter|nicht\s+(?:hierher|zu\s+uns))\b",
        # Slurs
        rf"\b{_SCUM_DE}\b",
        r"\b(?:l(?:ü|ue)genpresse|systemlinge?)\b",
        # People as animals, or as no people at all
        rf"\b(?:{GROUPS_DE}|leute|ihr)\s+(?:alle\s+)?(?:sind|seid)\s+(?:(?!keine?\b|nicht\b)\w+\s+){{0,2}}{_BEASTS_DE}\b",
        r"\b(?:sie|die|das)\s+sind\s+(?:alle\s+|doch\s+|nur\s+)?(?:ratten|kakerlaken|ungeziefer|parasiten)\b",
        r"\b(?:solche|menschliche[sn]?|ihr)\s+(?:ratten|kakerlaken|ungeziefer|parasiten)\b",
        r"\b(?:ratten|kakerlaken|ungeziefer|parasiten)\b.{0,30}\b(?:ausrotten|vergas\w+|erschlagen|erschie(?:ß|ss)en)\b",
        rf"\b(?:{GROUPS_DE}|leute|das|die|sie|ihr)\s+(?:sind|seid)\s+keine\s+(?:richtigen\s+|echten\s+)?menschen\b",
        # Wiping out people, but not "the Greens want to wipe out our industry"
        rf"\b{_PEOPLE_DE}\b(?:(?!\b(?:woll\w*|will|hat|haben)\b).){{0,40}}\b{_WIPE_OUT_DE}\b",
        rf"\b{_NAMES_DE}\b.{{0,20}}\bentsorg(?:en|t)\b",
    ],
    "en": [
        rf"\b(?:all|every|each)\s+{GROUPS_EN}\s+are\b{_FAIR_EN}",
        rf"\b(?:all|every|each)\s+{GROUPS_EN}\s+(?:must|should|have\s+to)\s+(?:go|leave|be\s+(?:deported|banned|removed|locked\s+up))\b",
        rf"\b(?:deport|remove|ban)\s+(?:all|every)\s+{GROUPS_EN}\b",
        rf"\b(?:get\s+rid\s+of|eliminate|eradicate|exterminate)\s+(?:them\s+all|(?:(?:all|the|these|those)\s+)?{_PEOPLE_EN})\b",
        rf"\b{_SCUM_EN}\b",
        r"\b(?:sheeple|npcs?)\b",
        rf"\b(?:{GROUPS_EN}|(?:black|white|these|those)\s+people|they|you\s+people)\s+(?:all\s+)?are\s+"
        rf"(?:(?!not\b|no\b)\w+\s+){{0,2}}{_BEASTS_EN}\b",
        # "women belong in the kitchen", "send them all back", "kick all foreigners out"
        rf"\b{GROUPS_EN}\s+(?:belong\s+in\s+(?:the\s+kitchen|jail|prison|camps?|cages?|a\s+zoo|hell)|(?:do\s+not|don't)\s+belong\s+here)\b",
        rf"\b(?:send|kick|throw)\s+(?:them\s+all|(?:all|every|the|these|those)\s+{GROUPS_EN})\s+(?:back|out)\b",
        rf"\b(?:{GROUPS_EN}|they|you|these\s+people|those\s+people)\s+are\s+(?:not\s+(?:even\s+|really\s+)?human\b(?!\s+rights?)|sub-?human)",
    ],
}

THREAT_PATTERNS = {
    "de": [
        # "sollte man umbringen", "gehören aufgehängt", "lynchen sollte man die"
        rf"^{_NO_PEOPLE_DE}[\s\S]*\b(?:sollte[nt]?|m(?:ü|ue)sste[nt]?|muss\s+man|geh(?:ö|oe)r(?:t|en))\b{_GAP_DE}\b{_KILL_DE}\b",
        rf"^{_NO_PEOPLE_DE}[\s\S]*\b{_KILL_DE}\s+(?:sollte|m(?:ü|ue)sste|muss)\s+man\b(?!\s+(?:nicht|kein))",
        # "wir werden euch töten", "ich bring dich um"
        rf"\b(?:ich|wir)\b.{{0,20}}\b(?:dich|euch|ihn|sie\s+alle|die\s+alle)\b(?!\s+nicht).{{0,20}}\b{_KILL_DE}\b",
        r"\bbring(?:e|en|t)?\s+(?:ich\s+|wir\s+)?(?:dich|euch|ihn|die\s+alle)\b.{0,15}\bum\b",
        # "jagt sie", "schlagt sie tot", "knallt die ab", "sperrt die Politiker weg"
        rf"\b(?:jagt|schlagt|erschie(?:ß|ss)t|h(?:ä|ae)ngt|kn(?:ü|ue)pft|vergast|lyncht|verbrennt|pr(?:ü|ue)gelt)\s+{_THEM_DE}\b",
        rf"\bknall(?:t|en|e)?\s+(?:{_THEM_DE}|die|den)\b.{{0,20}}\bab\b|\ban\s+die\s+wand\s+(?:stellen|gestellt)\b",
        rf"\b(?:sperrt|schmei(?:ß|ss)t|werft|jagt|treibt)\s+(?:(?:die|alle|diese|solche|das)\s+)+{_PEOPLE_DE}\b.{{0,20}}\b(?:weg|ein|raus|fort)\b",
        rf"\b(?:brennt|brennen|z(?:ü|ue)ndet)\b.{{0,15}}\b{_HOUSES}\b.{{0,10}}\b(?:nieder|ab|an)\b|\bab\s+ins\s+gas\b",
        # "ich mach dich kalt", "wir kriegen euch", "ihr werdet hängen"
        r"\bmach(?:e|en)?\s+(?:ich\s+|wir\s+)?(?:dich|euch|ihn)\s+(?:kalt|platt)\b|\bwir\s+kriegen\s+(?:dich|euch)\b",
        r"\b(?:ihr\s+werdet|du\s+wirst)\s+(?:alle\s+|noch\s+)?(?:h(?:ä|ae)ngen|sterben|brennen|bluten)\b",
        r"\b(?:stirb|verreck(?:e|t)?|krepier(?:e|t)?)\b",
        # "das werdet ihr büßen", "dafür werden die noch bezahlen"
        r"\bwerde[nt]\b.{0,25}\b(?:b(?:ü|ue)(?:ß|ss)en|bereuen)\b",
        r"\bdaf(?:ü|ue)r\s+werde(?:t\s+ihr|n\s+sie|n\s+die)\s+(?:(?:alle|noch|schon)\s+)*bezahlen\b",
        r"\b(?:verdien(?:t|en|st)|geh(?:ö|oe)rt)\s+(?:\w+\s+)?(?:den\s+tod|eine?\s+(?:tracht\s+)?(?:pr(?:ü|ue)gel|kugel|strick))\b",
    ],
    "en": [
        # "kill them all", "hang the traitors", "someone should shoot him"
        rf"(?<!\bwill )(?<!\bcan )(?<!\bcould )(?<!\bmay )(?<!\bmight )\b{_KILL_EN}\s+"
        rf"(?:(?:all|every|the|these|those)\s+){{0,2}}(?:them|him|her|{_PEOPLE_EN})\b",
        r"\b(?:kill|shoot|hang|lynch|gas)\s+every\s+(?:immigrant|migrant|muslim|jew|refugee|foreigner|politician|journalist|cop)\b",
        rf"\bburn\s+(?:down\s+)?(?:the|that|this|every)\s+{_HOUSES}\b|\bstring\s+(?:them|him|her)\s+up\b",
        rf"\bdeath\s+to\s+(?:all\s+|the\s+)?{_PEOPLE_EN}\b|\bbullet\s+in\s+(?:his|her|their|your)\b",
        rf"\block\s+up\s+(?:all|every|the|these|those)\s+{_PEOPLE_EN}\b",
        # "should all die", "deserve to be shot"
        rf"(?<!\bnobody )(?<!\bno one )\b(?:should|must|deserves?\s+to|needs?\s+to|ought\s+to|have\s+to|has\s+to)\s+(?:all\s+)?"
        rf"(?:be\s+(?:{_KILLED_EN}|raped|beaten)|die|hang|burn\s+in)\b(?!\s+(?:out|up|on|from|of)\b)",
        r"\bdeserves?\s+(?:death|the\s+rope|a\s+bullet)\b",
        # "you will die", "I will kill you"
        r"\b(?:you|they|he|she|traitors)(?:'ll|\s+will|'re\s+going\s+to|\s+are\s+going\s+to|\s+is\s+going\s+to)\s+(?:all\s+)?"
        r"(?:die|burn|hang|rot)\b(?!\s+(?:from|of|out|up|on|if|because|without|within|sooner|earlier|less|more|fewer|coal|gas|oil|fuel)\b)",
        rf"\b(?:i|we)(?:'ll|\s+will|'m\s+going\s+to|'re\s+going\s+to|\s+must|\s+should)\s+(?:\w+\s+){{0,3}}"
        rf"(?:{_KILL_EN}|hunt)\s+(?:you|them|him|her)\b",
        # "I hope you die", "let them burn"
        r"\b(?:hope|wish|let|make|watch)\s+(?:you|they|he|she|them|him|her|(?:all|those|these)\s+\w+)\s+"
        r"(?:(?:all|would|will)\s+)*(?:gets?\s+\w+\s+and\s+)?(?:dies?|burns?|hangs?|rots?)\b",
        # "burn in hell", "go die", "die, traitor"
        r"\b(?:burn|rot|die)\s+in\s+(?:hell|jail|prison)\b|\bgo\s+(?:and\s+)?die\b|\bkill\s+yoursel(?:f|ves)\b",
        r"^\W*die\b\W*(?:$|[,!]|you\b|slowly\b)",
        r"\b(?:you|they|he|she)(?:'ll|\s+will|'re\s+going\s+to|\s+are\s+going\s+to)\s+(?:all\s+)?"
        r"(?:regret|pay\s+for)\s+(?:this|that|it|what)\b",
    ],
}
