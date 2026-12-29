"""Exploration of the Coptic lexicon XML (no Meroitic data). Run: .venv/bin/python -I experiments/loans/explore_coptic.py words..."""
import pathlib, sys, collections
import xml.etree.ElementTree as ET   # stdlib parser; the file is a plain TEI document without a DTD
RAW = pathlib.Path(__file__).resolve().parent / "raw"
NS = {"t": "http://www.tei-c.org/ns/1.0"}
root = ET.parse(RAW / "coptic_lexicon_v1.2.xml").getroot()
ents = root.findall(".//t:entry", NS)
print("entries", len(ents), collections.Counter(e.get("type") for e in ents).most_common(8))
e = ents[100]; print(ET.tostring(e, encoding="unicode")[:2500])
pos = collections.Counter()
for e in ents:
    p = e.find(".//t:gramGrp/t:pos", NS); pos[p.text if p is not None else None] += 1
print(pos.most_common(30))
for q in sys.argv[1:]:
    for e in ents:
        orths = [o.text for o in e.findall("t:form/t:orth", NS) if o.text]
        if q in orths:
            g = [x.text for x in e.findall(".//t:sense//t:quote[@{http://www.w3.org/XML/1998/namespace}lang='en']", NS)][:2]
            print(q, e.get("{http://www.w3.org/XML/1998/namespace}id"), e.get("type"), orths[:6], g)
