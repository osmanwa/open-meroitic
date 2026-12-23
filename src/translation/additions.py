"""Scholarly meanings missing from the original lexicon, each read on the cited page.
All class B: proposed or accepted by scholars, not discovered here.
ADD: Rilly 2003 vol. II. LATER: Rilly, "Personal Markers and Verbal Number in Meroitic", Dotawo 7 (2020).
CONTEXT: forms that mean this only in the named text; elsewhere the same spelling is another word."""
ADD = [  # form, variants, kind, gloss, page, note
 ("atepedemo", "", "title", "atepedemo (title, perhaps linked to Primis)", 47, ""), ("mleke", "mlke", "title", "priest of Mash (mleke)", 130, "always before 'of Mash'"),
 ("wosqer", "", "title", "servant of Isis (wosqer)", 260, "title in the cult of Isis"), ("mesen", "msen", "title", "senior priest (mesen)", 123, "cult of Amun"),
 ("sdose", "", "place", "Sdose", 200, "place, location unknown"), ("hlite", "", "place", "Hlite", 92, "place, location unknown"), ("yerwdode", "", "place", "Yerwdode", 270, "place, location unknown"),
 ("nmlo", "", "place", "Nmlo", 156, "place; perhaps an error for Nlote, Karanog"), ("beqe", "", "place", "Beqe (Qubban?)", 59, ""), ("mene", "", "place", "Mene", 122, "place, location unknown"), ("tketore", "", "place", "Tketore", 238, "place, cult of Apedemak"),
 ("mno", "", "god", "Amun of Napata (Mno)", 138, "short form of Amnote"), ("attx", "atetx", "noun", "offering (attx)", 52, "funerary offering, meaning unknown"), ("arbte", "", "noun", "artaba (grain measure)", 34, "Griffith"), ("kene", "", "function", "and (?)", 106, "conjunction in accounts"), ("seb", "", "function", "and (?)", 202, "conjunction in royal texts"),
 ("pl", "", "noun", "lord or lady (pl)", 174, "after place names, of deities; Griffith, disputed"), ("tdemdese", "tdemde", "title", "tdemdese (title)", 228, "")]
R20 = "Rilly 2020 (Dotawo 7), p. "
LATER = [  # form, variants, kind, gloss, page, note
 ("kb", "wkbte,wkbxte,kbbte,kbxelo", "verb", "seize, plunder", 40, "REM 1003, 1044, 1333, 0094"),
 ("tk", "tkto,tkbte,yetkbxi,etkbxi,etkbxt,tkbxelo", "verb", "seize", 40, "stem of tkk"),
 ("bqo", "wbqobte,bqobte,bqobx", "verb", "take control of", 47, "REM 0094"),
 ("arohe", "arohebx", "verb", "take control of, protect", 66, "'take control' in war reports, probably 'protect' in amulets"),
 ("ertd", "erbxi,werk", "verb", "take or capture", 41, ""),
 ("ekedbto", "ekedeto,ekedtd,kedbx,kedebx,kedebxe", "verb", "kill", 41, ""),
 ("mdxe", "", "noun", "virgin", 24, "REM 1333"), ("anese", "", "noun", "donkey", 24, "REM 1333"),
 ("hrl", "", "noun", "the north", 28, ""), ("alose", "", "function", "entirely", 28, ""), ("kesekene", "", "function", "also", 28, ""),
 ("yemoqe", "emoqe", "noun", "belongings (?)", 48, "REM 1003; Rilly marks it doubtful"),
 ("eqebesewit", "qebesewit,eqebesewi,qebesewi", "function", "their", 48, "with an unexplained ending"),
 ("stebese", "", "noun", "their mother", 49, "REM 1044"), ("widebese", "", "noun", "their brother or brothers", 48, "REM 1044"), ("apotebese", "", "noun", "their envoy", 32, "REM 1003"),
 ("arese", "", "function", "your (one god)", 56, ""), ("debse", "", "function", "your (several gods)", 56, ""),
]
# Accepted in Rilly 2003 (page given); first proposed by the scholar named, mostly in the Meroitic Newsletter (MN).
HARVEST = [  # form, variants, kind, gloss, Rilly page, proposer
 ("tbo", "", "number", "two", 226, "Millet 1969"), ("hrw", "", "noun", "the north, northwards", 93, "Griffith 1912"), ("tenekelxe", "", "noun", "to the west", 232, "Griffith 1912"),
 ("sedew", "", "adjective", "abundant", 203, "Hintze 1960"), ("semle", "", "noun", "wife", 205, "Millet, MN 30"), ("qoresemle", "", "title", "royal consort", 192, "Griffith 1911"), ("ssorlh", "", "title", "great scribe", 221, "Griffith 1922"),
 ("kbx", "", "verb", "seize, plunder", 98, "Millet, MN 13"), ("nle", "", "function", "before, in the presence of", 156, "Griffith 1912"), ("dik", "", "function", "all the way", 71, "Trigger 1964"), ("mtr", "", "noun", "boundary (?)", 149, "Zyhlarz 1956; Millet, MN 13"),
 ("tebwe", "", "place", "the Abaton", 230, "Griffith 1912"), ("adereke", "", "place", "from or to Adere", 17, "Millet, MN 30"), ("pilqoke", "", "place", "from or to Philae", 174, "Millet, MN 30"), ("pilqoyte", "", "place", "as far as Philae", 174, "Rilly; Millet reads 'from Philae'"),
 ("seleleke", "", "place", "from or to Selele", 204, "Millet, MN 30"), ("seleleyte", "", "place", "as far as Selele", 204, "Rilly; Millet reads 'from Selele'"), ("boqxw", "", "place", "from Boq", 59, "Carrier, MN 28"),
 ("mlkeyose", "", "title", "mlkeyose (title)", 132, "Hofmann, MN 14"), ("mseqorose", "", "title", "mseqorose (title)", 145, "Hofmann, MN 14"), ("pelmetreyose", "", "title", "pelmetreyose (title)", 167, "Hofmann, MN 14"),
 ("pelmosneyi", "", "title", "general", 167, "Griffith 1911"), ("pwide", "", "noun", "pwide (epithet of the king)", 179, "Hintze 1955"), ("atepo", "", "noun", "offerings", 47, "Macadam 1950"),
]
CONTEXT = {"REM_0094": [("wse", "wsi,wese", "function", "his or her", 50, "Rilly: a late variant of qese; Millet 2003 also reads 'his, her, its'")]}
# Wording rewritten with the meanings above, in place of the hand-written guess on main. Published meanings only (Rilly 2003, 2020; Millet 1973, 2003).
REVISED = {"REM_0094": "Lines 1-2: Kharamadoye, the ruler, descendant (?) of Aritene, beloved (?) of Amun. Lines 7-13: from Qurta (?) all the way to Philae he took control (?); from Simlo all the way to Philae he took control (?). Lines 18-20: they killed ...; the women and others were seized (?). Lines 22-23: ... to Adere, its boundary (?); northwards to Philae, its boundary (?). 8 rulers of the north ... Lines 24-26: control was taken (?) of two young daughters of Aqatoye; his wife was seized (?), control was taken (?) of his mother. Line 27: from Simlo all the way to Selele ... women and men of the Nakhabar (?) were seized (?). Lines 30-32: northwards to Selele, its boundary (?); southwards to Adere, its boundary (?)."}
def row(f, v, k, g, cite): return {"form": f, "variants": v, "kind": k, "gloss": g, "status": "proposed", "citation": cite}
def install(LEX):
    for table, src in ((ADD, "Rilly 2003 II, p. "), (LATER, R20)):
        for f, v, k, g, p, n in table:
            for x in [f] + [y for y in v.split(",") if y]: LEX.setdefault(x, row(f, v, k, g, f"{src}{p}"))
    for f, v, k, g, p, who in HARVEST: LEX.setdefault(f, row(f, v, k, g, f"Rilly 2003 II, p. {p} ({who})"))
class context:
    """with context(LEX, id): the meanings that hold only in this text"""
    def __init__(s, LEX, i): s.L, s.new = LEX, {x: row(f, v, k, g, f"{R20}{p}") for f, v, k, g, p, n in CONTEXT.get(i, []) for x in [f] + v.split(",")}
    def __enter__(s): s.old = {x: s.L.get(x) for x in s.new}; s.L.update(s.new)
    def __exit__(s, *a):
        for x, o in s.old.items():
            if o is None: s.L.pop(x, None)
            else: s.L[x] = o
