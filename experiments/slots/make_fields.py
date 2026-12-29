"""Give every lexicon entry (established or published proposal) one semantic field, from its kind and gloss only.
No text is read. Writes experiments/slots/fields.csv. The table is sealed with the pre-registration."""
import csv, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from slotlib import LEX, HERE, LEXKINDS
RULES = [  # (kinds, regex on gloss, field), first match wins
 ({"title"}, r"priest|clergy|temple|servant of Isis|priestly", "priestly office"), ({"title"}, r".", "state or court office"),
 ({"place"}, r".", "place"), ({"god", "invocation"}, r".", "deity"), ({"epithet"}, r".", "divine or royal epithet"), ({"person"}, r".", "royal name"),
 ({"verb"}, r".", "action"), ({"function"}, r".", "grammar word"), ({"number"}, r".", "number"), ({"adjective"}, r".", "quality"),
 ({"noun"}, r"sister|wife|mother|brother|nephew|father|descendant|child or son|their mother|their brother|^child$", "kin"),
 ({"noun"}, r"water|bread|meat|meal|milk|offering|beer", "food and offering"),
 ({"noun"}, r"cow|bull|dog|horse|donkey", "animal"),
 ({"noun"}, r"\bgod\b|goddess|divine gift|lord or lady", "deity"),
 ({"noun"}, r"man|woman|boy|girl|child|virgin|person|people|Nubian|dependant", "person"),
 ({"noun"}, r"land|west|north|south|frontier|boundary", "land and direction"),
 ({"noun"}, r"authority|envoy|epithet of the king", "state or court office"),
 ({"noun"}, r"gold|silver|weight|measure|belongings", "goods and measures"),
 ({"noun"}, r".", "abstract or other"),
]
rows, seen = [], set()
for e in LEX.values():
    if e["form"] in seen or e["kind"] not in LEXKINDS: continue
    seen.add(e["form"])
    f = next(fl for ks, rx, fl in RULES if e["kind"] in ks and re.search(rx, e["gloss"]))
    rows.append({"form": e["form"], "kind": e["kind"], "status": e["status"], "gloss": e["gloss"], "field": f})
with open(HERE / "fields.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows))
