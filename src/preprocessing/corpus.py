"""Core corpus (edition or person-checked readings, duplicates removed) and the people named in epitaphs."""
from src.base import *
DROP = {"REM_0017","REM_0020","REM_0036","REM_0035","REM_0030","REM_0032","REM_0067","REM_0120","Sh_1","Sh_4","Sh_5","Meroe_6","Meroe_13",
        "REM_0520_F2","REM_0527_F2","REM_0534_F2","REM_0539_F2","F_O_13"}
def core():
    out = []
    for r in inscriptions():
        if r["quality"] == "ocr" or r["id"] in DROP: continue
        W = G.WAR; ws = words(r["text"]); W[0] = any(w.startswith("abrse") for w in ws)
        ds = [G.analyse(w, False) for w in ws]
        out.append({**r, "words": ws, "ds": ds})
    return out
def site(r):
    s = r["site"]
    for k in ("Karanog", "Faras", "Shablul", "Naga", "Philae", "Meroe", "Buhen", "Sedeinga", "Barkal", "Dakka", "Amâra", "Musawwarat"):
        if k.lower() in s.lower(): return k
    return s.split(",")[0].split("(")[0].strip() or "unknown"
FEM = {"semlowi": "wife", "semlo": "wife", "stelowi": "mother", "stelo": "mother"} | {k: "sister" for k in G.SISTER}
MASC = {"widelowi", "widelo", "wilowi", "wilo", "widelw"}
def people(r):
    """[(role, name words)] in order; plus sex evidence from kin statements that follow each deceased."""
    ds = [dict(d) for d in r["ds"]]; cl = G.translate(ds); P, cur = [], None
    for c in cl:
        w = c["words"]
        nm = [x["base"] if x["chain"].startswith("qo") else x["form"].strip(".") for x in w if x["status"] == "name"]
        ti = [x["base"] for x in w if x["kind"] == "title"]
        if c["type"] == "this is" and [x.replace("?", "").lower() for x in nm] in (["kdi"], ["wetrri"]): nm = []      # "is a woman"; an epithet
        if c["type"] == "this is" and nm: cur = {"role": "deceased", "name": nm, "titles": ti, "sex": set(), "after": []}; P.append(cur)
        elif c["type"] in ("born", "begotten") and nm: P.append({"role": "mother" if c["type"] == "born" else "father", "name": nm, "titles": ti, "sex": {"f" if c["type"] == "born" else "m"}, "after": []})
        elif cur is not None and c["type"] in ("kin", "was", "relative"):
            f = w[-1]["form"].replace("?", ""); cur["after"].append((c["type"], [x["form"] for x in w]))
            if f in FEM: cur["sex"].add("f")
            if f in MASC: cur["sex"].add("m")
    return P
if __name__ == "__main__":
    C = core(); print(len(C), sum(len(r["words"]) for r in C), "types", len({w for r in C for w in r["words"]}))
    print(collections.Counter(site(r) for r in C))
    pp = [(r["id"], p) for r in C for p in people(r)]
    for role in ("mother", "father", "deceased"): print(role, sum(p["role"] == role for _, p in pp), " ".join("+".join(p["name"]) for _, p in pp if p["role"] == role)[:2300])
    print("sexed deceased", [("+".join(p["name"]), *p["sex"]) for _, p in pp if p["role"] == "deceased" and p["sex"]])
    unk = collections.Counter(d["base"] for r in C for d in r["ds"] if d["status"] in ("unknown",)); print(len(unk), unk.most_common(170))
