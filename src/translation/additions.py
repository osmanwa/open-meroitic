"""Scholarly meanings missing from the original lexicon, each read on the cited page of Rilly 2003 vol. II.
All class B: proposed or accepted by scholars, not discovered here."""
ADD = [  # form, variants, kind, gloss, page, note
 ("atepedemo", "", "title", "atepedemo (title, perhaps linked to Primis)", 47, ""), ("mleke", "mlke", "title", "priest of Mash (mleke)", 130, "always before 'of Mash'"),
 ("wosqer", "", "title", "servant of Isis (wosqer)", 260, "title in the cult of Isis"), ("mesen", "msen", "title", "senior priest (mesen)", 123, "cult of Amun"),
 ("sdose", "", "place", "Sdose", 200, "place, location unknown"), ("hlite", "", "place", "Hlite", 92, "place, location unknown"), ("yerwdode", "", "place", "Yerwdode", 270, "place, location unknown"),
 ("nmlo", "", "place", "Nmlo", 156, "place; perhaps an error for Nlote, Karanog"), ("beqe", "", "place", "Beqe (Qubban?)", 59, ""), ("mene", "", "place", "Mene", 122, "place, location unknown"), ("tketore", "", "place", "Tketore", 238, "place, cult of Apedemak"),
 ("mno", "", "god", "Amun of Napata (Mno)", 138, "short form of Amnote"), ("attx", "atetx", "noun", "offering (attx)", 52, "funerary offering, meaning unknown"), ("arbte", "", "noun", "artaba (grain measure)", 34, "Griffith"), ("kene", "", "function", "and (?)", 106, "conjunction in accounts"), ("seb", "", "function", "and (?)", 202, "conjunction in royal texts"),
 ("pl", "", "noun", "lord or lady (pl)", 174, "after place names, of deities; Griffith, disputed"), ("tdemdese", "tdemde", "title", "tdemdese (title)", 228, "")]
def install(LEX):
    for f, v, k, g, p, n in ADD:
        row = {"form": f, "variants": v, "kind": k, "gloss": g, "status": "proposed", "citation": f"Rilly 2003 II, p. {p}"}
        for x in [f] + [y for y in v.split(",") if y]: LEX.setdefault(x, row)
