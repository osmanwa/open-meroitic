"""Word-by-word gloss and formula-by-formula translation of every inscription.

Input : data/inscriptions.jsonl, data/lexicon.tsv, data/manual.json
Output: data/glosses.jsonl, translations/<id>.md, INDEX.md, data/stats.json

Two English versions are produced:
  translation : only words whose status is 'established', plus names identified by the
                formula they stand in. Everything else stays as ‹word›.
  best guess  : also uses 'proposed' meanings, each followed by (?)."""
import collections, csv, difflib, sys
from common import *

LEX = {}
for row in csv.DictReader(open(DATA / "lexicon.tsv", encoding="utf-8"), delimiter="\t"):
    for f in [row["form"]] + [v for v in row["variants"].split(",") if v]:
        LEX.setdefault(f, row)

# suffix chain -> (analysis, tag). Tags: P = predicate sg, PP = predicate pl
CHAINS = {
 "telisellowi": ("-te-li-se-l-o-wi", "in", "of", "P"),
 "telitowi": ("-te-li-se-l-o-wi", "in", "", "P"), "telito": ("-te-li-se-l-o", "in", "", "P"),
 "teliselowi": ("-te-li-se-l-o-wi", "in", "", "P"), "teliselo": ("-te-li-se-l-o", "in", "", "P"),
 "telebkwi": ("-te-leb-kwi", "in", "", "PP"), "tebkwi": ("-te-b-kwi", "in", "", "PP"),
 "telowi": ("-te-l-o-wi", "in", "", "P"), "telo": ("-te-l-o", "in", "", "P"),
 "teleb": ("-te-leb", "in", "", ""), "teli": ("-te-li", "in", "", ""), "tel": ("-te-l", "in", "", ""),
 "litowi": ("-li-se-l-o-wi", "of", "", "P"), "lito": ("-li-se-l-o", "of", "", "P"),
 "liselowi": ("-li-se-l-o-wi", "of", "", "P"), "liselo": ("-li-se-l-o", "of", "", "P"),
 "lebkwi": ("-leb-kwi", "", "", "PP"), "leb": ("-leb", "", "", "pl"),
 "selowi": ("-se-l-o-wi", "of", "", "P"), "selo": ("-se-l-o", "of", "", "P"),
 "seleb": ("-se-leb", "of", "", ""), "sel": ("-se-l", "of", "", ""),
 "towi": ("-se-l-o-wi", "of", "", "P"), "to": ("-se-l-o", "of", "", "P"),
 "teb": ("-se-leb", "of", "", ""), "lise": ("-li-se", "of", "", ""), "se": ("-se", "of", "", ""),
 "qowi": ("qo-wi", "", "", "Q"), "qewi": ("qo-wi", "", "", "Q"), "qo": ("qo", "", "", "Q"),
 "lowi": ("-l-o-wi", "", "", "P"), "lo": ("-l-o", "", "", "P"), "low": ("-l-o-w", "", "", "P"),
 "te": ("-te", "in", "", ""), "li": ("-li", "", "", ""), "l": ("-l", "", "", ""), "i": ("-i", "O", "", ""),
}
ORDER = sorted(CHAINS, key=len, reverse=True)
MORPH = {"in": "in", "of": "of", "O": "O (vocative)", "": ""}

# formula words: canonical form -> role
def forms(stem_list, role):
    out = {}
    for s in stem_list:
        for end in ("lowi", "li", "lo", "l", "lebkwi", "low", "liwi", "lwi", "leb"):
            out[s + end] = role
    return out
FORMULA = {}
FORMULA.update(forms(["tedxe", "tdxe", "tedhe", "yetedxe", "yedxe", "tedx", "dxe", "edxe"], "born"))
FORMULA.update(forms(["terike", "yerike", "trike", "yeterike", "erike", "tereke"], "begotten"))
FORMULA.update(forms(["yetmde", "yetemde", "ytmde", "yetmede", "yetmd"], "relative"))
for k, v in (("tedxe", "born"), ("tdxe", "born"), ("terike", "begotten"), ("yerike", "begotten")): FORMULA[k] = v
for k in ("dxel", "dxeli", "dxelo", "tedxl", "tedxli"): FORMULA.setdefault(k, "born")
LONG = [f for f in FORMULA if len(f) >= 7]
ROLE_TXT = {"born": "born of", "begotten": "begotten by", "relative": "nephew or niece of"}
KIN = {"kdise": "sister of", "kdite": "sister of", "sem": "wife of", "ste": "mother of", "wi": "brother of", "wide": "brother of", "mte": "child of"}
FOOD = {"ato": "water", "at": "bread", "xmlol": "a fine meal (?)", "xmloli": "a fine meal (?)", "xmlole": "a fine meal (?)",
        "xmlolw": "a fine meal (?)", "xblol": "a fine meal (?)", "xlhl": "a great meal (?)", "xlhle": "a great meal (?)", "yeto": "water", "atohe": ""}
BLESS = re.compile(r"^(p|b|y|i|h|x|d|k|s|t)?[a-z.]*?(h|x|hol|xol|tx|te)[a-z.]*(kete|kte|kese|ketese|te|to|r|h|he|k|l|ke|o)?$")

WAR = [False]
SISTER = {"kditowi", "kdito", "kditlowi", "kditebkwi", "kditlebkwi", "kdisowi", "kdiselowi"}

def tokens(text):
    t = text.replace("[.]", ".").replace("[", "").replace("]", "").replace("*", "")
    t = re.sub(r"\.{2,}", ".", t)
    parts = [p.strip() for p in t.split("/")]
    s = ""
    for p in parts:                       # a line end splits a word unless a divider or a finished word precedes it
        if not s: s = p; continue
        last = re.split(r"[\s:]+", s.strip())[-1].replace("?", "")
        done = s.rstrip().endswith(":") or p.startswith(":") or re.search(r"(lowi|qowi|kwi|kete|kte|kese|telo|tolo)$", last) or last in LEX or last in FORMULA
        s = s + (" " if done else "") + p
    out = [w for w in re.split(r"[\s:,·;|]+", s) if w and re.search(r"[a-z0-9.]", w)]
    return out

def known(w):
    return w in LEX or w in FORMULA

def resegment(ws):
    """Join formula words split by a line end, and split those written together."""
    clean = lambda w: w.replace("?", "")
    def tidy(w):                          # a lost sign at the edge of a complete formula word
        c = w.strip(".")
        return c if c != w and (clean(c) in FORMULA or re.search(r"[a-z]{2}(qowi|lowi|lebkwi)$", c)) else w
    ws, src = [], [tidy(w) for w in ws]
    for k, w in enumerate(src):
        prev = clean(ws[-1]) if ws else ""
        if prev == "qo" and w == "wi": ws[-1] += w; continue
        if prev == "qo" and w == "r": ws[-1] += w; continue
        if prev == "at" and w == "ri": ws[-1] += w; continue
        if prev == "at" and w == "riqo": ws[-1] += "ri"; ws.append("qo"); continue
        if prev and prev != "qo" and prev[-1:].isalpha():
            if w == "wi" and re.search(r"(lo|qo|to)$", prev): ws[-1] += w; continue
            if w in ("l", "li", "lo", "lowi", "low", "telowi", "telo", "selowi", "selo") and not re.search(r"(lo|lowi|qowi|kwi)$", prev): ws[-1] += w; continue
            if prev == "qo" and w == "wi": ws[-1] += w; continue
            if prev == "mlo" and w.startswith("mr"): ws[-1] += w; continue
            if prev == "a" or (len(prev) + len(w) >= 3 and prev + clean(w) in LEX and not (known(prev) and known(clean(w)))): ws[-1] += w; continue
        ws.append(w)
    out, i = [], 0
    while i < len(ws):
        for n in (3, 2):
            c = [clean(w) for w in ws[i:i+n]]
            if len(c) == n and "".join(c) in FORMULA and len("".join(c)) >= 6 and not all(known(x) for x in c):
                out.append("".join(ws[i:i+n])); i += n; break
        else:
            out.append(ws[i]); i += 1
    res = []
    for w in out:
        c = clean(w)
        c = {"attmhe": "atmhe", "atommhe": "atomhe"}.get(c, c)
        if c == "mh" and res and res[-1] in ("ato", "at"): res.append("mhe"); continue
        if known(c): res.append(w); continue
        m = re.match(r"^(wosi|wisi)(a?sor[ei]?y?i?)$", c) or re.match(r"^(ato|at)(m[hx]e|mlo)$", c) or re.match(r"^(ato|at)(m[hx]e)(p[a-z]+)$", c)
        if m: res += list(m.groups()); continue
        hit = next((f for f in sorted(LONG, key=len, reverse=True) if c.endswith(f) and len(c) - len(f) >= 3), None)
        if hit: res += [c[:-len(hit)], hit]; continue
        m = re.match(r"^(.+?)(a?mnp(?:t|to|towi|se|selo|selowi))$", c)      # title written on to Amanap
        if m and m.group(1) in LEX: res += list(m.groups()); continue
        res.append(w)
    return res

def analyse(w, fuzzy):
    c = w.replace("?", "")
    d = {"form": w, "base": c, "gloss": "", "status": "unknown", "kind": "", "chain": "", "prep": "", "pred": "", "role": ""}
    if re.fullmatch(r"[0-9.]*[0-9][0-9.]*", c): d.update(gloss=c, status="number"); return d
    if not re.search("[a-z]", c): d.update(gloss="[lost]", status="damaged"); return d
    if c in FORMULA:
        r = FORMULA[c]; d.update(role=r, gloss=ROLE_TXT[r], status="established", kind="formula", pred="PP" if c.endswith("kwi") else "P"); return d
    if c in SISTER:                       # kdise-l > kdit- by assimilation (Rilly 2003 II, p. 98-100)
        e = LEX["kdise"]; d.update(base="kdise", gloss=e["gloss"], status=e["status"], kind=e["kind"], cite=e["citation"], chain="-l-o-wi", pred="PP" if "b" in c else "P", role="kin"); return d
    if c in ("mnpt", "amnpt"):            # -se-l > -t by the same assimilation
        e = LEX["amnp"]; d.update(base="amnp", gloss=e["gloss"], status=e["status"], kind=e["kind"], cite=e["citation"], chain="-se-l", prep="of"); return d
    if re.search(r".te?bqo$", c):         # the title tbqo written on to its neighbour; its -qo is not the copula
        e = LEX["tbqo"]; d.update(base=c, gloss=e["gloss"], status=e["status"], kind=e["kind"], cite=e["citation"]); return d
    if c == "wi": return d                # alone it is usually the emphatic ending, not "brother"
    if c == "kdisel" and not WAR[0]: c = "kdise"
    if c in LEX:
        e = LEX[c]; d.update(base=e["form"], gloss=e["gloss"], status=e["status"], kind=e["kind"], cite=e["citation"]); return d
    for ch in reversed(ORDER):
        if c.endswith(ch) and c[:-len(ch)] in LEX:
            e = LEX[c[:-len(ch)]]
            if e["kind"] in ("function", "verb") or (len(e["form"]) < 3 and len(ch) < 2): continue
            a = CHAINS[ch]
            d.update(base=e["form"], gloss=e["gloss"], status=e["status"], kind=e["kind"], cite=e["citation"], chain=a[0], prep=a[1], pred=a[3])
            if e["form"] in KIN and d["pred"] in ("P", "PP"): d["role"] = "kin"
            return d
    if len(c) >= 7 and not c.endswith("se"):   # a misspelt or misread formula word; always shown as "read as"
        m = difflib.get_close_matches(c, LONG, n=1, cutoff=0.87 if fuzzy else 0.85)
        if m:
            r = FORMULA[m[0]]
            d.update(role=r, gloss=ROLE_TXT[r], status="established", kind="formula", read_as=m[0], pred="PP" if m[0].endswith("kwi") else "P"); return d
    if "." in c: d["status"] = "damaged"
    for ch in ORDER:
        if len(ch) >= 2 and CHAINS[ch][3] in ("P", "PP", "Q") and c.endswith(ch) and len(c) - len(ch) >= (1 if ch in ("qowi", "qewi") else 2):
            a = CHAINS[ch]; d.update(base=c[:-len(ch)], chain=a[0], prep=a[1], pred=a[3]); return d
    return d

NOUNS = r"(priest|official|viceroy|prince|general|envoy|scribe|agent|governor|ruler|man|woman|god|kroro)"
def plural(g):
    g2 = re.sub(r"\bman\b", "men", re.sub(r"\bwoman\b", "women", g, count=1), count=1)
    return g2 if g2 != g else re.sub(r"\b" + NOUNS + r"\b", r"\1s", g, count=1)

def cap(n):
    n = n.replace("?", "")
    return n[:1].upper() + n[1:]

def english(d, guess):
    """English for one token inside a phrase."""
    if d["status"] == "number": return d["gloss"]
    if d["gloss"] == "[lost]": return "[...]"
    if d["status"] == "name": g = d["gloss"]
    elif d["status"] == "established": g = d["gloss"]
    elif d["status"] == "proposed" and guess: g = d["gloss"] + " (?)"
    elif d["status"] == "damaged": g = "[" + re.sub(r"\.+", "...", d["base"]) + "]"
    else: g = "‹" + d["base"].replace("?", "") + "›"
    if d.get("plural") and d["status"] in ("established", "proposed") and d["kind"] in ("title", "noun"): g = plural(g)
    if d["prep"] == "O": g = "O " + g
    elif d["prep"] == "in" and d["kind"] != "formula": g = "in " + g
    elif d["prep"] == "of": g = "of " + g
    elif d.get("after_title"): g = "of " + g
    return g.replace("of of ", "of ")

def phrase(ds, guess):
    for a, b in zip(ds, ds[1:]):
        if a["kind"] == "title" and b["kind"] in ("god", "place") and not b["prep"]: b["after_title"] = True
    # 'great' and 'good' follow their noun in Meroitic
    if any("leb" in d["chain"] or "-b-" in d["chain"] for d in ds[-1:]) or any(d.get("plural_np") for d in ds):
        for d in ds: d["plural"] = True
    out, at = [], 0                       # at = where the current noun group begins (for postpositions)
    for d in ds:
        e = english(d, guess); ok = d["status"] == "established"
        if d["kind"] in ("god", "title", "person"): 
            if not d["prep"] and not d.get("after_title"): at = len(out)
        if d["kind"] == "adjective" and out and ok and d["pred"] and d["base"] == "mlo": out.append("(" + d["gloss"] + ")")
        elif d["kind"] == "adjective" and out and ok: out[-1] = re.sub(r"^((?:of|in|O) )?", lambda m: (m.group(1) or "") + d["gloss"] + " ", out[-1])
        elif d["base"] == "nlw" and out: out.insert(at, "before")
        elif d["base"] in ("lxte", "lbxte") and out and (ok or guess):
            out[-1] = ("give them " if "b" in d["base"] else "give this person ") + out[-1]
        else: out.append(e)
    return " ".join(out)

def set_name(ds, k=4):
    """In a naming formula, the words directly before it are a personal name."""
    seen = 0
    for d in reversed(ds):
        if d["status"] in ("number",) or d["gloss"] == "[lost]": continue
        if len(ds) > 1 and (d["kind"] in ("title", "god", "function") or d["base"] == "lh"): break
        if d["kind"] == "person": break
        if seen < k:
            d.update(status="name", gloss=cap(d["form"].strip(".") if not d["chain"].startswith("qo") else d["base"]), kind="name", prep="", chain=d["chain"] if d["chain"].startswith("qo") else "")
        seen += 1

def translate(ds):
    """Return (list of clause dicts)."""
    if len(ds) > 2 and ds[0]["base"] == "wosi" and ds[1]["status"] in ("unknown", "damaged"):
        c = ds[1]["form"].replace("?", "")
        if 4 <= len(c) <= 8 and max(difflib.SequenceMatcher(None, c, x).ratio() for x in ("soreyi", "asoreyi")) >= 0.7:
            ds[1].update(base="soreyi", gloss="O Osiris", status="established", kind="invocation", chain="", prep="", pred="", read_as="soreyi")
    for k, d in enumerate(ds[:-1]):       # the word before qo(wi) or a parent formula is a name, whatever it ends in
        n = ds[k+1]
        if d["status"] in ("unknown", "damaged") and d["pred"] in ("P", "PP") and (n["base"] in ("qo", "qowi") and n["kind"] == "function" or n["role"] in ("born", "begotten")):
            d.update(base=d["form"].replace("?", ""), chain="", prep="", pred="")
    for k, d in enumerate(ds):
        if d["kind"] == "invocation" and k > 1 and not (re.search(r"[iy]$", d["form"].replace("?", "")) and any(0 <= j < len(ds) and j != k and ds[j]["kind"] == "invocation" for j in (k-1, k+1))) and not (d["base"] == "wosi" and d["form"].endswith("i")):
            d.update(kind="god", gloss=d["gloss"].replace("O ", ""))
        elif d["kind"] == "invocation" and d["chain"]: d.update(kind="god", gloss=d["gloss"].replace("O ", ""))
    clauses, np, i = [], [], 0
    def flush(kind="phrase"):
        nonlocal np
        if np: clauses.append({"type": kind, "words": np}); np = []
    while i < len(ds):
        d = ds[i]
        nxt = ds[i+1] if i+1 < len(ds) else None
        if d["kind"] == "invocation":
            flush(); g = [d]
            while i+1 < len(ds) and (ds[i+1]["kind"] == "invocation" or (ds[i+1]["kind"] == "epithet" and ds[i+1]["base"] in ("wetneyineqeli", "mklh", "wetrri", "ptroti"))): i += 1; g.append(ds[i])
            clauses.append({"type": "invocation", "words": g})
        elif d["form"].replace("?", "") in FOOD and nxt is not None and (nxt["base"] in ("mhe", "mlo") or d["form"][0] == "x"):
            flush(); g = [d]; j = i + 1
            if ds[j]["base"] in ("mhe", "mlo"): g.append(ds[j]); j += 1
            if j < len(ds) and not (ds[j]["form"] in FOOD or ds[j]["kind"] in ("invocation", "formula", "title")) and (ds[j]["pred"] == "" or ds[j]["status"] in ("unknown", "damaged") and ds[j]["pred"] == "P" and re.search(r"to$", ds[j]["form"].replace("?", ""))):
                v = ds[j]
                if v["status"] in ("unknown", "damaged", "proposed"): v.update(kind="blessing verb", chain="", prep="", pred="", base=v["form"].replace("?", ""))
                g.append(v); j += 1
                if j < len(ds) and ds[j]["form"] in ("kete", "kte", "ketese", "kese", "te"):
                    ds[j]["kind"] = "blessing verb"; g.append(ds[j]); j += 1
            clauses.append({"type": "blessing", "words": g}); i = j - 1
        elif d["pred"] == "Q" or (d["base"] in ("qo", "qowi") and np and d["kind"] == "function"):
            if d["pred"] == "Q": np.append(d); set_name(np)
            else: set_name(np); np.append(d)
            clauses.append({"type": "this is", "words": np}); np = []
        elif d["base"] == "qo" and d["kind"] == "function" and not np and nxt is not None and nxt["status"] != "number" and nxt["form"] not in ("li", "qo"):
            clauses.append({"type": "opens", "words": [d]})
        elif d["role"] in ("born", "begotten"):
            # straight after the invocation, two names before "born of": the deceased, then the parent
            if len(np) >= 2 and clauses and clauses[-1]["type"] == "invocation" and np[0]["status"] in ("unknown", "damaged") and not np[0]["prep"] and len(np) == 2:
                set_name(np[:1]); clauses.append({"type": "this is", "words": np[:1]}); np = np[1:]
            if np: set_name(np)
            np.append(d); clauses.append({"type": d["role"], "words": np}); np = []
        elif d["role"] in ("relative", "kin"):
            np.append(d); clauses.append({"type": d["role"], "words": np}); np = []
        elif (d["pred"] == "P" and not np and d["status"] in ("unknown", "damaged") and clauses and clauses[-1]["type"] == "invocation"
              and any(x["role"] in ("born", "begotten", "kin", "relative") for x in ds[i+1:])):
            # an epitaph names the deceased first; here with -l-o-wi in place of qo-wi
            d.update(status="name", kind="name", gloss=cap(re.sub(r"(lowi|owi|lo)$", "", d["form"].strip("."))), prep="")
            clauses.append({"type": "this is", "words": [d]})
        elif d["pred"] in ("P", "PP"):
            np.append(d); clauses.append({"type": "was", "words": np}); np = []
        else: np.append(d)
        i += 1
    flush()
    return clauses

def render(clauses, guess):
    out, ident, opening = [], [], False
    def close():
        nonlocal ident
        if ident: out.append("; ".join(ident) + "."); ident = []
    for c in clauses:
        w = c["words"]; t = c["type"]
        if t == "invocation":
            close(); out.append(re.sub(r"\bO of\b", "of", ", ".join(x["gloss"] if x["kind"] == "invocation" else english(x, guess) for x in w)) + "!")
        elif t == "blessing":
            close()
            food = FOOD[w[0]["form"].replace("?", "")]; adj = "abundant " if any(x["base"] == "mhe" for x in w) else "good " if any(x["base"] == "mlo" for x in w) else ""
            verb = " ".join(x["form"].replace("?", "") for x in w if x["kind"] == "blessing verb")
            if guess:
                to = "them" if re.search(r"bx|bk", verb) else "this person"
                act = {"water": " to drink", "bread": " to eat"}.get(food, "")
                out.append((f"May you give {to} {adj}{food.replace(' (?)','')}{act} (?)." if verb else f"{cap(adj + food)}."))
            else:
                f = food if "(?)" not in food else f"‹{w[0]['form'].replace('?','')}›"
                x = (adj + f); out.append(x[:1].upper() + x[1:] + (f" ‹{verb}›." if verb else "."))
        elif t == "opens": close(); opening = True; continue
        elif t == "this is":
            opening = False; close()
            body = [x for x in w if not (x["base"] in ("qo", "qowi") and x["kind"] == "function")]
            ident = ["This is " + (phrase(body, guess) or "[name lost]")]
        elif t in ("born", "begotten"):
            body = [x for x in w if x is not w[-1]]
            if not body and ident and ident[-1].startswith(ROLE_TXT[t]): continue      # tedxeli tedxelowi: same statement twice
            ident.append(ROLE_TXT[t] + " " + (phrase(body, guess) or "[name not preserved]"))
        elif t == "relative":
            ident.append(ROLE_TXT[t] + " " + (phrase(w[:-1], guess) or "[...]"))
        elif t == "kin":
            ident.append(KIN[w[-1]["base"]] + " " + (phrase(w[:-1], guess) or "[...]"))
        elif t == "was":
            ident.append(phrase(w, guess))
        else:
            close(); x = phrase(w, guess)
            if opening: x = "This is " + x; opening = False
            out.append(x[:1].upper() + x[1:] + ".")
        if opening and ident: ident[-1] = "This is " + ident[-1]; opening = False
    close()
    txt = re.sub(r"(?<!\.)\.\.(?!\.)", ".", " ".join(x[:1].upper() + x[1:] for x in out))
    return re.sub(r"\b(of|by) of\b", r"\1", txt)

QUAL = {"reviewed": "checked by a person against the published drawing (not by a Meroitic specialist)",
        "edition": "Griffith's printed edition, transcribed by machine (about 95-98% of signs right)",
        "ocr": "machine reading only (its author estimates 80-95% of signs right); expect errors"}
STAT = {"established": "established", "proposed": "proposed", "name": "name (from the formula)", "unknown": "unknown",
        "damaged": "damaged", "number": "number"}

def entry_md(r, ds, tr, bg, manual):
    o = [f"# {r['id'].replace('_', ' ')}", ""]
    if r.get("object"): o.append(f"- **Object:** {r['object']}")
    if r.get("site"): o.append(f"- **Site:** {r['site']}")
    o += [f"- **Kind:** {r['kind'] or 'not stated'}", f"- **Reading used:** {QUAL[r['quality']]}",
          f"- **Source:** {r['readings'][0]['source']}; {r['readings'][0]['edition']} ({r['readings'][0]['licence']})", ""]
    if r["quality"] == "ocr": o += ["> **Caution:** the reading below is unchecked machine output, so some glosses will be wrong.", ""]
    o += ["## Text", "", "```", r["text"].replace(" / ", "\n"), "```", "", "## Translation", "", tr, ""]
    if bg: o += ["## Best guess (speculative)", "", bg, ""]
    if manual.get("notes"): o += ["## Notes", "", manual["notes"], ""]
    prop = {}
    for d in ds:
        if d["status"] == "proposed": prop[d["base"]] = f"*{d['base']}* \"{d['gloss']}\" ({d.get('cite','')})"
    if bg and not manual.get("best_guess"):
        o += ["Why: " + ("; ".join(prop.values()) + ". " if prop else "") +
              ("The food blessings follow the usual reading of these formulas; the verbs themselves are not securely understood (Rilly 2003 II, p. 87, 91, 92, 177)." if any(d["kind"] == "blessing verb" for d in ds) else ""), ""]
    if ds:
        o += ["## Word by word", "", "| Word | Analysis | Meaning | Status |", "|---|---|---|---|"]
        for d in ds:
            an = d["base"] + d["chain"].replace("qo", "-qo") if d["chain"] else ""
            if d.get("read_as"): an = f"read as *{d['read_as']}*"
            m = d["gloss"] if d["status"] != "unknown" else ("blessing verb" if d["kind"] == "blessing verb" else "")
            if d["prep"] in ("in", "of") : m = (MORPH[d["prep"]] + " " + m).strip()
            o.append(f"| {d['form']} | {an} | {m.replace('|','/')} | {STAT[d['status']]} |")
        o.append("")
    if len(r["readings"]) > 1:
        o += ["## Other readings", ""]
        for x in r["readings"][1:]: o += [f"- {x['source']}, {x['edition']}: `{x['text']}`"]
        o.append("")
    return "\n".join(o)

def main():
    R = read_jsonl(DATA / "inscriptions.jsonl")
    man = json.load(open(DATA / "manual.json", encoding="utf-8")) if (DATA / "manual.json").exists() else {}
    (ROOT / "translations").mkdir(exist_ok=True)
    G, stats, idx = [], collections.defaultdict(collections.Counter), []
    for r in R:
        ws = [w for w in resegment(tokens(r["text"])) if not re.fullmatch(r"l[0-9]{3}", w)]
        WAR[0] = any(w.replace("?", "").startswith("abrse") for w in ws)
        ds = [analyse(w, r["quality"] == "ocr") for w in ws]
        cl = translate(ds)
        tr, bg = render(cl, False), render(cl, True)
        m = man.get(r["id"], {})
        legible = any(re.search("[a-z]{2}", d["form"]) for d in ds)
        if not legible: tr, bg = "Nothing in the available reading can be translated.", ""
        elif not any(d["status"] in ("established", "name") for d in ds): tr = "No word here has an established meaning. " + tr
        tr, bg = m.get("translation", tr), m.get("best_guess", "" if bg == tr or bg in tr else bg)
        for d in ds: stats[r["quality"]][d["status"]] += 1
        G.append({"id": r["id"], "quality": r["quality"], "translation": tr, "best_guess": bg, "by_hand": bool(m), "words": ds})
        (ROOT / "translations" / f"{r['id']}.md").write_text(entry_md(r, ds, tr, bg, m), encoding="utf-8")
        n = sum(d["status"] in ("established", "name", "number") for d in ds)
        idx.append((r, len(ds), n, bool(m)))
    write_jsonl(DATA / "glosses.jsonl", G)
    json.dump({k: dict(v) for k, v in stats.items()}, open(DATA / "stats.json", "w"), indent=1)
    with open(ROOT / "INDEX.md", "w", encoding="utf-8") as f:
        f.write("# Index\n\n| Inscription | Site | Kind | Reading | Words | Understood |\n|---|---|---|---|---|---|\n")
        for r, a, n, h in idx:
            f.write(f"| [{r['id'].replace('_',' ')}](translations/{r['id']}.md) | {r['site'].split(',')[0].split('(')[0]} | {r['kind'].split('(')[0]} | {r['quality']} | {a} | {round(100*n/a) if a else 0}% |\n")
    tot = collections.Counter()
    for v in stats.values(): tot += v
    s = sum(tot.values()); print({k: f"{v} ({100*v/s:.1f}%)" for k, v in tot.items()})
if __name__ == "__main__": main()
