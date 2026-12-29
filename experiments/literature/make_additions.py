"""Write proposed_additions.csv and results.json for the open literature sweep (board tasks 13 and 14).
Run from the repository root: .venv/bin/python -I experiments/literature/make_additions.py
These are published meanings, typed by hand after reading each passage. They are not discoveries
and do not count toward the 25. Nothing here was tested on the corpus; no statistics were run."""
import csv, json, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent

SRC = {  # key: (citation, url, licence, how it was read)
 "G22": ("Rilly, C. 2022. Graffiti for Gods and Kings. The Meroitic secondary inscriptions of Musawwarat es-Sufra: a preliminary study. Der Antike Sudan 33, 7-18. Pages given are those of the 17-page HAL author PDF, not of the journal",
         "https://hal.science/hal-03956626", "CC BY 4.0 (HAL record)", "full text, local copy vendor/hal/graffiti.pdf"),
 "B22": ("Rilly, C. 2022. Quand lire n'est pas comprendre. Le dechiffrement inacheve du meroitique. Bulletin de la Societe francaise d'egyptologie 205. Pages given are those of the 14-page HAL author PDF",
         "https://hal.science/hal-03925556", "HAL deposit, no open licence (HAL authorisation v1)", "full text, local copy vendor/hal/bsfe2022.pdf"),
 "H17": ("Rilly, C. 2017. Upon Hintze's Shoulders. Today's Challenges in the Translation of Meroitic. Der Antike Sudan (MittSAG) 28, 25-33",
         "https://journals.ub.uni-heidelberg.de/index.php/mittsag/article/view/90327", "free to read; copyright Der Antike Sudan; no CC licence seen on the archived article page", "full text, Wayback copy of the publisher PDF"),
 "S21": ("Rilly, C. 2017. New Light on the Royal Lineage in the Last Decades of the Meroitic Kingdom. Appendix to K. Grzymski, The Amun Temple at Meroe Revisited. Sudan & Nubia 21, 134-147 (appendix 144-147)",
         "http://www.sudarchrs.org.uk/wp-content/uploads/2020/03/SARS_SN21_Grzymski.pdf", "free PDF on the publisher's site; no licence statement seen", "appendix read in full"),
 "S22": ("Rilly, C. and Francigny, V. 2018. Closer to the Ancestors. Excavations of the French Mission in Sedeinga 2013-2017. Sudan & Nubia 22, 65-74",
         "http://www.sudarchrs.org.uk/wp-content/uploads/2020/11/SARS_SN22_Rilly_Francigny.pdf", "free PDF on the publisher's site; no licence statement seen", "epigraphic passages read (pp. 70-74)"),
 "S24": ("Ferrandino, G. and van Gerven Oei, V. W. J. 2020. Potential Old Nubian cognates for Meroitic aleqese. Sudan & Nubia 24, 292-300",
         "https://www.sudarchrs.org.uk/wp-content/uploads/2021/10/SARS_SN24_Ferrandino_vanGervenOei.pdf", "free PDF on the publisher's site; no licence statement seen", "pp. 292-298 read"),
 "D7":  ("Rilly, C. 2020. Personal Markers and Verbal Number in Meroitic. Dotawo 7",
         "https://doi.org/10.5070/D67052246", "CC BY-NC 4.0", "passages read in the local copy vendor/dotawo/rilly.pdf"),
 "U22": ("Rilly, C. 2022. Meroitic Writing. UCLA Encyclopedia of Egyptology",
         "https://escholarship.org/uc/item/2ts0n9p0", "free to read; copyright the author, all rights reserved unless otherwise indicated", "examples section read, Wayback copy of the eScholarship PDF"),
 "C17": ("Cooper, J. 2017. Toponymic Strata in Ancient Nubia until the Common Era. Dotawo 4, 197-212",
         "https://escholarship.org/uc/item/53p880tn", "CC BY-NC 4.0", "passage read, Wayback copy of the eScholarship PDF"),
}

# form, variants, meaning in my own words, status the author gives (settled / proposed / rejected), source key, page,
# what the project holds now, what Rilly 2003 says (local OCR), kind of change, note
R = [
 ("yerehlo", "erehlo", "closing phrase of visitors' graffiti at Kawa, after a name and title; perhaps 'is the name of ...'", "proposed", "G22", "4, 9",
  "not held", "p. 268: verbal form (?); Macadam 'prostrates, adores'", "new form", "Rilly: 'I suspect'. Rests on Proto-Nubian *er-i 'name'; the -h is unexplained"),
 ("ydxno", "dexn", "phrase after a god's name in the vocative in graffiti; perhaps 'I made offerings to you'", "proposed", "G22", "4, 9, 10",
  "not held", "entry ydhno: verb (?), no meaning (printed page not confirmed)", "new form", "Rilly calls the meaning obscure; an imperative is ruled out by the final copula -o"),
 ("so", "", "'it is from ...', added after the name and titles of a pilgrim (-s-o)", "settled", "G22", "4, 9",
  "not held", "not looked up", "grammar", "two graffiti, MS 10 and MS 80"),
 ("pinnidte", "pinni,yinni,yinnidte", "'shower your gifts (on someone)'; root inn- 'fill', p- causative, -id verbal suffix, -te second person", "proposed", "G22", "9 n. 20, 14 with n. 27",
  "yinnidte is class U in experimental_lexicon.csv (REM 1001)", "p. 274: verbal form (?), no meaning", "new meaning", "Rilly: tentative, 'moderate degree of reliability'. Rests on Nubian 'fill' and Nara 'pour in'"),
 ("d", "dqeseli,dqebesewi", "'house (?)', in 'his house (?)' and 'their houses (?)'", "proposed", "G22", "14",
  "dqebesewi is class U (REM 1003)", "not found", "new meaning", "also Rilly 2020, Dotawo 7, p. 40 and n. 95 (p. 84): from context and Andaandi daa, Nara da"),
 ("mseqorose", "mse qorose", "'royal son': the crown prince in early texts, later a title of local officers", "settled", "G22", "14",
  "held as 'mseqorose (title)', class B", "p. 145 (as cited in the project lexicon)", "changed meaning", "MS 57, where it stands before the name of Taneyidamani"),
 ("isplto", "", "royal name Aspelta; perhaps 'another was given' (is- 'other', pl 'offer', -to passive)", "proposed", "G22", "13 with n. 25",
  "not held", "not found", "new form", "also Dotawo 7, p. 63. The reading of the graffito MS 5 is partly guessed, by Rilly's own account"),
 ("ple", "pl", "verb 'offer', in funerary benediction D", "settled", "G22", "13 n. 25",
  "pl is held as 'lord or lady', class B: a different word", "not looked up", "rival meaning", "Rilly refers to his 2007 book, p. 173, which could not be read"),
 ("tlxmneyi", "tlxmnyi", "'O Talakhamani': the Napatan king addressed as a god in three graffiti", "settled", "G22", "10",
  "not held", "not found", "new form", "name plus vocative"),
 ("id", "ide", "verbalizing suffix, known from royal names such as Taney-id-amani", "settled", "G22", "14 n. 27",
  "not held as an entry", "not looked up", "grammar", "also S&N 21, p. 145: 'verbal suffix ide, pronounced /id/'"),
 ("to", "te", "suffix on verbs in royal names, presumably a passive marker ('born of', 'begotten by')", "proposed", "G22", "13 n. 25",
  "not held as an entry", "not looked up", "grammar", "Rilly: 'presumably'"),
 ("wrtxn", "", "female title 'sacred (temple) musician', a loan from Egyptian wr.t dxn 'great of rhythm'", "settled", "B22", "8",
  "class U in experimental_lexicon.csv", "entry wrthn: Griffith's loan, rejected by Hintze, Leclant and Millet (printed page not confirmed)", "new meaning", "also S&N 22, p. 73. Rilly now accepts the loan that his 2003 entry reports as rejected"),
 ("telepe", "telpe", "'grain jar', a large storage jar", "settled", "B22", "10-11",
  "not held; not in the 393 texts", "not found", "new form", "Rilly: 'bien etabli'. From the vessels that carry the word and from Nyimang words for grain jars"),
 ("pe", "pi", "'place', as the last element of compounds", "settled", "B22", "11",
  "not held as an entry", "not looked up", "new form", "also S&N 24, p. 293 n. 4, reporting Rilly on Aborepi"),
 ("tele", "tel", "'grain, seed', first element of telepe", "proposed", "B22", "11",
  "not held", "not found", "new form", "rests on Proto-Nubian *teer 'sow'"),
 ("abese", "", "'gazelle', on two painted tablets from Qasr Ibrim that show a gazelle (REM 1198, 1199)", "settled", "B22", "10",
  "not held; not in the 393 texts", "not found", "new form", "texts published by Hallof, whose edition could not be read"),
 ("aribet", "", "'tax controller' or 'tax collector (?)'", "proposed", "B22", "12",
  "held as 'aribet (title)', proposed", "p. 37: title (?); Torok 'corn-measurer'", "changed meaning", "no hedge in BSFE 2022; 'tax collector (?)' in S&N 22, p. 70"),
 ("tley", "tleh,tlh", "the goddess Taleya (Talekha), of war or victory, the Meroitic counterpart of Nike", "proposed", "S21", "146",
  "not held", "not found", "new form", "also BSFE 2022 p. 12 and S&N 22 p. 70. S&N 21 reads the caption of REM 1005 as Tleh, not Tly, and says 'if'"),
 ("dxe", "", "verb stem 'give birth'; tdxe is 'child born of a mother'", "settled", "S21", "145",
  "dxe is class U; tdxe and tedxe are class A 'born of'", "not looked up", "new meaning", "the stem is not entered on its own in the project lexicon"),
 ("erike", "yerike", "'begotten (by a father)', the stem of terike; yerike-l-o 'she was begotten by'", "settled", "D7", "45, 62",
  "terike is class A; the stem and yerike are not entered", "not looked up", "new form", "also BSFE 2022 p. 12 (yerike-l-o)"),
 ("sxe", "sxeto,sxete", "verb stem 'beget, give birth' in the name Amanishakheto, 'Amun has begotten her'", "proposed", "H17", "32",
  "sxe is class U", "not found", "new meaning", "Rilly: 'very probably'. Depends on his new value for x and on Proto-NES *sung"),
 ("kwi", "", "plural copula 'they are' (ant-leb-kwi 'they are priests'); singular is -o(-wi)", "settled", "H17", "31",
  "not held as an entry", "not looked up", "grammar", ""),
 ("elxmni", "", "King Arnekhamani, as written in Meroitic on his sistrum", "settled", "H17", "28",
  "not held; not in the 393 texts", "not found", "new form", "the object is unprovenanced and was sold; publication was 'in preparation' in 2017"),
 ("bohe", "", "the Meroitic form of the royal name Piankhy", "proposed", "H17", "28",
  "not held; yesebohe is held as 'beloved of, or blessed by'", "p. 62: element of personal names", "rival meaning", "Rilly: 'probably'. S&N 24, p. 295 n. 18 reports that Rilly translates the verb bohe as 'to rule'; his own passage for that was not read"),
 ("aleqese", "", "adverbial opening formula, something like 'verily'", "proposed", "S21", "145",
  "class U in experimental_lexicon.csv (3 texts)", "entry not found in the OCR", "new meaning", "Rilly: 'tentatively', 'with some likelihood'. S&N 24, pp. 292-298, argues it is an adverb cognate with Old Nubian alesin"),
 ("aleqese", "", "'his or her monument, inscription' (Hintze 1960, Torok 1984)", "rejected", "S24", "295-296",
  "class U", "entry not found in the OCR", "rejected meaning", "rejected by Ferrandino and van Gerven Oei: the word does not always open a text, and no comparison supports it"),
 ("aleqese", "", "'belonging to Aleq' (Griffith 1912)", "rejected", "S24", "292-293",
  "class U", "entry not found in the OCR", "rejected meaning", "reported as the first analysis; superseded in the article"),
 ("qr", "qrne", "a word tied to royal power, 'hardly translatable still'; Millet suggested 'heir'", "proposed", "S21", "145",
  "qr is class U", "p. 195: Millet 'heir (?)', Haycock 'ruler'", "new meaning", "S&N 24, p. 294 n. 13: 'perhaps royal'"),
 ("tdbto", "td-b-to", "verb form, probably 'they offered (them)', after a list of offerings in REM 0101", "proposed", "S21", "145",
  "tdb is class U", "not found", "new meaning", "Rilly: 'meaning probably'"),
 ("tlhidemni", "tlhidmni", "King Talakhidamani, replacing the older reading 'Lakhidamani'; the name may mean 'he is victorious, Amun'", "settled", "S21", "145-146",
  "not held", "not found", "new form", "the name is settled by the new text; its meaning is only proposed"),
 ("mloqorebr", "", "personal name Maloqorebar, probably 'beautiful is the boy of the kings'", "proposed", "S21", "146",
  "class U", "not found", "new meaning", "a child prince named before the ruler in REM 0101"),
 ("ptroti", "", "'Patarus', probably an epithet of Isis", "proposed", "S21", "146",
  "held as 'Lord (ptroti)', proposed", "p. 178 (as cited in the project lexicon)", "changed meaning", "Rilly refers to his 2007 book, p. 94"),
 ("armte", "", "Harpocrates, 'Horus the Child'", "settled", "S21", "146",
  "not held", "p. 40: already there, after Griffith and Millet, with a question mark", "missing from lexicon", "in print before 2003; missing from the project lexicon"),
 ("selw", "", "after a god's name: 'under the protection of', 'under the authority of'", "settled", "S21", "145-146",
  "not held as an entry", "not looked up", "grammar", "also S&N 24, p. 293 n. 6"),
 ("nete", "", "a divine gift; 'cannot yet be translated'", "proposed", "S21", "146",
  "held as 'father or divine gift', proposed", "p. 153 (as cited in the project lexicon)", "status change", "in 2017 Rilly leaves it untranslated"),
 ("pke", "", "a divine gift; 'cannot yet be translated'", "proposed", "S21", "146",
  "held as 'favour or protection', proposed", "p. 173 (as cited in the project lexicon)", "status change", "in 2017 Rilly leaves it untranslated"),
 ("penbese", "", "the place Pnubs (Doukki Gel, Kerma); first certain occurrence in Meroitic", "settled", "S22", "73",
  "not held; amnbse 'Amun of Pnubs' is held", "not found", "new form", "stela of Ataqelula, Sedeinga II T 355d1"),
 ("ar", "", "the god Horus, in lh Ar-se-l 'great of Horus'", "settled", "S22", "73",
  "ar is held only as 'boy'", "p. 40 refers to an entry Ar and its compounds", "rival meaning", "a different word from ar 'boy'"),
 ("kroro", "akroro", "'first one (?)', in kroro qor-i-se-l 'first one (?) of the king'; a title of obscure meaning", "proposed", "S22", "74",
  "held as 'kroro (title)', established", "p. 110: variant of akroro", "changed meaning", "question mark in the source"),
 ("kisri", "", "'Caesar', as a title", "settled", "U22", "9",
  "not held", "p. 108: already there, 'Cesar', after Millet", "missing from lexicon", "in print before 2003; missing from the project lexicon"),
 ("abore", "", "'elephant'; the place name Aborepi (Musawwarat) is built on it", "settled", "D7", "34",
  "not held; aborepi is held as a place", "not found", "new form", "also Cooper 2017, Dotawo 4, p. 206 ('likely')"),
 ("nse", "", "'tall', in the birth name of Queen Amanirenas, (A)rense 'you are tall'", "proposed", "D7", "63-64",
  "not held (nse is held only as a spelling of ns 'offering')", "not found", "new meaning", "rests on Nubian adjectives; one name"),
 ("qerem", "", "'black', in the birth name of King Amanakhareqerema, (A)reqerem 'you are black'", "proposed", "D7", "63-64",
  "not held", "not found", "new meaning", "rests on Nubian adjectives; one name"),
 ("amnxe", "", "the god name Amanakh, added to a king's birth name", "settled", "D7", "63",
  "not held", "not found", "new form", ""),
 ("nsi", "", "'long', in ns nsi 'a long offering'", "proposed", "S24", "294 n. 17",
  "not held", "not found", "new form", "Rilly's suggestion as reported by Ferrandino and van Gerven Oei; his own passage was not read"),
 ("sdk", "", "'travel, journey'", "proposed", "S24", "295 n. 23",
  "not held", "p. 200: 'journey, return (?)', from Demotic parallels", "missing from lexicon", "reported from Rilly 2010, pp. 97-98, which could not be read"),
 ("s", "", "verb 'to write' in REM 0610 (Torok 1984)", "proposed", "S24", "293",
  "not held", "not looked up", "new form", "reported, not endorsed, by Ferrandino and van Gerven Oei"),
]

COLS = ["form", "variants", "meaning", "status_given_by_author", "citation", "page", "url", "licence", "passage_read_by_me",
        "held_by_project_now", "rilly_2003_local_ocr", "kind", "note"]

def main():
    with open(HERE / "proposed_additions.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f); w.writerow(COLS)
        for form, var, mean, st, k, page, held, r03, kind, note in R:
            cit, url, lic, how = SRC[k]
            w.writerow([form, var, mean, st, cit, page, url, lic, "yes (" + how + ")", held, r03, kind, note])
    out = {"rows": len(R), "distinct_forms": len({r[0] for r in R}),
           "by_status": dict(collections.Counter(r[3] for r in R)),
           "by_kind": dict(collections.Counter(r[8] for r in R)),
           "by_source": dict(collections.Counter(r[4] for r in R)),
           "sources_read": len(SRC), "tests_run_on_meroitic_data": 0, "counts_toward_the_25": 0}
    json.dump(out, open(HERE / "results.json", "w"), indent=1)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
