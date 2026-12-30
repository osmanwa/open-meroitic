"""Build the Open Meroitic site into site/dist/. Run from the repo root:

    python site/build.py

Reads only files that are in the repository. Every internal link is checked; a broken one stops the build.
"""
import csv, html, json, os, pathlib, re, shutil, sys
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DIST = SITE / "dist"
REPO = "https://github.com/osmanwa/open-meroitic"
BASE = os.environ.get("SITE_BASE", "https://openmeroitic.org").rstrip("/")
GOAL_N, GOAL_BY = 25, "the end of 2027"
esc = html.escape

# ---------------------------------------------------------------- script
SIGN = {"a": 0x109A0, "e": 0x109A1, "i": 0x109A2, "o": 0x109A3, "y": 0x109A4, "w": 0x109A5, "b": 0x109A6, "p": 0x109A7,
        "m": 0x109A8, "n": 0x109A9, "ne": 0x109AA, "r": 0x109AB, "l": 0x109AC, "x": 0x109AD, "h": 0x109AE, "s": 0x109AF,
        "se": 0x109B1, "k": 0x109B2, "q": 0x109B3, "t": 0x109B4, "te": 0x109B5, "to": 0x109B6, "d": 0x109B7}


def to_script(form):
    """Project spelling to Unicode Meroitic Cursive. ne, se, te, to are single signs; h is Rilly's h-underline (HHA), x his h-breve (KHA).
    Damage dots become a dotted circle; digits and anything else pass through."""
    out, i, f = [], 0, form.replace("?", "")
    while i < len(f):
        if f[i:i + 2] in SIGN: out.append(chr(SIGN[f[i:i + 2]])); i += 2
        elif f[i] in SIGN: out.append(chr(SIGN[f[i]])); i += 1
        elif f[i] == ".":
            while i < len(f) and f[i] == ".": i += 1
            out.append("\u25cc")
        else: out.append(f[i]); i += 1
    return "".join(out)


# ---------------------------------------------------------------- tiny markdown
def inline(s, up=""):
    s = esc(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", s)

    def link(m):
        t, u = m[1], m[2]
        if not re.match(r"(https?:|mailto:|#)", u): u = f"{REPO}/blob/main/{u.lstrip('./')}"
        return f'<a href="{u}">{t}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    return s


def md(text, skip_h1=True):
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"): j += 1
            out.append("<pre><code>" + esc("\n".join(lines[i + 1:j])) + "</code></pre>"); i = j + 1; continue
        m = re.match(r"(#{1,4}) (.*)", l)
        if m:
            n = len(m[1])
            if not (n == 1 and skip_h1): out.append(f"<h{min(n + 1, 4)}>{inline(m[2])}</h{min(n + 1, 4)}>")
            i += 1; continue
        if l.startswith("|") and i + 1 < len(lines) and re.match(r"\|[\s:|-]+\|?$", lines[i + 1]):
            cells = lambda r: [c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]
            head = cells(l); j = i + 2; rows = []
            while j < len(lines) and lines[j].startswith("|"): rows.append(cells(lines[j])); j += 1
            lab = [esc(re.sub(r"[*`]", "", c)) for c in head]
            out.append('<div class="scroll"><table class="stack"><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>" +
                       "".join("<tr>" + "".join(f'<td data-l="{lab[k] if k < len(lab) else ""}">{inline(c)}</td>' for k, c in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table></div>"); i = j; continue
        m = re.match(r"(\s*)([-*]|\d+\.) (.*)", l)
        if m:
            tag = "ol" if m[2][0].isdigit() else "ul"; items = []; pre = []
            while i < len(lines) and (re.match(r"\s*([-*]|\d+\.) ", lines[i]) or (lines[i].startswith("  ") and lines[i].strip())):
                if lines[i].strip().startswith("```") and items:                      # a fenced block inside a list item
                    j = i + 1
                    while j < len(lines) and not lines[j].strip().startswith("```"): j += 1
                    pre.append("<pre><code>" + esc("\n".join(x.strip() for x in lines[i + 1:j])) + "</code></pre>")
                    items[-1] += f" PREBLOCK{len(pre) - 1}X "; i = j + 1; continue
                mm = re.match(r"(\s*)([-*]|\d+\.) (.*)", lines[i])
                if mm and len(mm[1]) < 2: items.append(mm[3])
                elif mm: items[-1] += "<br>&bull; " + mm[3]
                else: items[-1] += " " + lines[i].strip()
                i += 1
            h = f"<{tag}>" + "".join(f"<li>{inline(x).replace('&lt;br&gt;&amp;bull;', '<br>&bull;')}</li>" for x in items) + f"</{tag}>"
            for k, b in enumerate(pre): h = h.replace(f"PREBLOCK{k}X", b)
            out.append(h); continue
        if l.startswith(">"):
            j = i; q = []
            while j < len(lines) and lines[j].startswith(">"): q.append(lines[j].lstrip("> ")); j += 1
            out.append("<blockquote>" + inline(" ".join(q)) + "</blockquote>"); i = j; continue
        if not l.strip(): i += 1; continue
        j = i; p = []
        while j < len(lines) and lines[j].strip() and not re.match(r"(#{1,4} |\||```|>|\s*([-*]|\d+\.) )", lines[j]): p.append(lines[j]); j += 1
        out.append("<p>" + inline(" ".join(p)) + "</p>"); i = max(j, i + 1)
    return "\n".join(out)


# ---------------------------------------------------------------- data
def load():
    D = {}
    D["texts"] = json.load(open(ROOT / "reports/layers.json", encoding="utf-8"))
    TK = pd.read_parquet(ROOT / "data/tokens.parquet").fillna("")
    D["tok"] = {k: g.to_dict("records") for k, g in TK.groupby("id", sort=False)}
    D["words"] = list(csv.DictReader(open(ROOT / "data/experimental_lexicon.csv", encoding="utf-8")))
    D["claims"] = list(csv.DictReader(open(ROOT / "data/evidence_registry.csv", encoding="utf-8")))
    D["hyp"] = list(csv.DictReader(open(ROOT / "data/semantic_hypotheses.csv", encoding="utf-8")))
    D["metrics"] = json.load(open(ROOT / "reports/metrics.json"))
    D["ledger"] = list(csv.DictReader(open(ROOT / "docs/test_ledger.csv", encoding="utf-8", newline="")))
    D["updates"] = json.load(open(SITE / "updates.json", encoding="utf-8"))
    b = ROOT / "board/board.json"; D["board"] = json.load(open(b)) if b.exists() else None
    g = SITE / "data/griffith.json"; D["griffith"] = json.load(open(g, encoding="utf-8")) if g.exists() else {}
    return D


STATUS = {"established": ("est", "Established"), "name": ("name", "Name"), "number": ("num", "Number"), "proposed": ("prop", "Proposed"),
          "unknown": ("unk", "Unknown"), "damaged": ("dmg", "Damaged")}
KNOWN = ("established", "name", "number", "proposed")
CLASS = {"A": "established scholarship", "B": "strong published proposal, or a measurement that agrees with one", "C": "new, with several independent lines of evidence",
         "D": "plausible but weak", "E": "speculative", "U": "unknown", "X": "rejected"}
QUAL = {"edition": ("Printed edition", "good"), "reviewed": ("Checked by a person", "good"), "ocr": ("Machine reading only", "poor")}


def label(i): return i.replace("_", " ")
def wslug(w): return re.sub(r"[^a-z0-9]", "_", w)


# ---------------------------------------------------------------- layout
GROUPS = [("Explore", [("texts.html", "Texts"), ("words.html", "Words")]),
          ("Research", [("findings.html", "Findings"), ("predictions.html", "Predictions"), ("closed.html", "Closed routes")]),
          ("Resources", [("method.html", "Method"), ("data.html", "Data and sources"), ("updates.html", "Updates")]),
          (None, [("experts.html", "Specialists")]),
          ("Contribute", [("contribute.html", "How to contribute"), ("tracker.html", "Task board")])]


def sky(pyrs, w, cls):
    """A group of Meroe pyramids: steep sides, some with the top lost, each with its chapel and pylon on the east side."""
    d = ""
    for x, bw, h, lost in pyrs:
        top = bw * (0.3 if lost else 0.1); l = x + (bw - top) / 2; cw = bw * 0.3; ch = h * 0.24; cx = x + bw - cw * 0.35
        d += f"M{x} 96L{l:.1f} {96 - h}h{top:.1f}L{x + bw} 96zM{cx:.1f} 96v-{ch:.1f}h{cw:.1f}v{ch:.1f}zM{cx + cw * 0.8:.1f} 96v-{ch * 1.3:.1f}h{cw * 0.32:.1f}v{ch * 1.3:.1f}z"
    return f'<svg class="sky {cls}" viewBox="0 0 {w} 96" aria-hidden="true"><path d="{d}"/></svg>'


SKY = (sky([(8, 34, 44, 1), (50, 54, 72, 0), (116, 38, 40, 1), (176, 66, 88, 0), (256, 36, 48, 0), (304, 46, 50, 1), (392, 30, 38, 0)], 440, "r")
       + sky([(10, 40, 52, 0), (62, 28, 30, 1), (128, 46, 60, 0)], 190, "l"))
MARK = '<svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M2 21 8.2 3h3.6L18 21zM15.5 21v-5h3v-2h2.5v7z"/></svg>'
GH = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0a8 8 0 0 0-2.53 15.59c.4.07.55-.17.55-.38v-1.33c-2.23.48-2.7-1.07-2.7-1.07-.36-.93-.89-1.17-.89-1.17-.73-.5.05-.49.05-.49.8.06 1.23.83 1.23.83.72 1.22 1.88.87 2.33.66.07-.52.28-.87.5-1.07-1.77-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.03 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.28.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48v2.2c0 .21.15.46.55.38A8 8 0 0 0 8 0z"/></svg>'
ORN = '<span class="orn" aria-hidden="true">\u205a</span>'


GA_ID = "G-XXV3EW9XKM"  # Google Analytics measurement ID; loaded by static/consent.js only after consent

def page(path, title, body, desc="", cls=""):
    up = "../" * path.count("/"); here = "texts.html" if path.startswith("t/") else "words.html" if path.startswith("w/") else path
    nav = ""
    for name, links in GROUPS:
        on = any(h == here for h, _ in links)
        if name is None:
            h, t = links[0]; nav += f'<a href="{up}{h}"{" class=cur aria-current=page" if h == path else ""}>{t}</a>'
        else:
            nav += (f'<div class="grp"><button type="button" aria-expanded="false"{" class=cur" if on else ""}>{name}</button><div class="dd">'
                    + "".join(f'<a href="{up}{h}"{" aria-current=page" if h == path else ""}>{t}</a>' for h, t in links) + "</div></div>")
    foot = "".join(f'<div><h2>{name or "Specialists"}</h2>' + "".join(f'<a href="{up}{h}">{"What would help" if name is None else t}</a>' for h, t in links) + "</div>" for name, links in GROUPS if name != "Contribute")
    foot += (f'<div><h2>Contribute</h2><a href="{up}contribute.html">How to contribute</a><a href="{up}tracker.html">Task board</a>'
             f'<a href="{REPO}">Code and data on GitHub</a><a href="mailto:contact@openmeroitic.org">contact@openmeroitic.org</a></div>')
    full = f"{title} · Open Meroitic" if path != "index.html" else "Open Meroitic: reading the language of ancient Kush in the open"
    desc = desc or "An open project to read Meroitic, the language of ancient Kush: 773 inscriptions with what is and is not understood, and a public test for every new meaning."
    out = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title><meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/{'' if path == 'index.html' else path}"><meta property="og:image" content="{BASE}/static/social.png"><meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{BASE}/{'' if path == 'index.html' else path}"><link rel="icon" href="{up}static/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#132831"><script>try{{var t=localStorage.getItem("theme");if(t&&t!=="system")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<link rel="preload" href="{up}static/font/SourceSerif4.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{up}static/style.css"></head>
<body class="{cls}"><a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap"><a class="brand" href="{up}index.html">{MARK}<span>Open Meroitic</span></a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav">Menu</button><nav id="nav" aria-label="Main">{nav}<a class="icon" href="{REPO}" aria-label="Code on GitHub">{GH}</a><button class="theme" type="button" aria-label="Change colour theme">Theme: System</button></nav></div></header>
<main id="main">{body}</main>
<footer><div class="wrap"><div class="fcols">{foot}</div>
<p>Meroitic is not deciphered. Entries here are partial and the gaps are left visible. A specialist should check anything before it is cited.</p>
<p>Maintained by Waleed Osman. Scripts, lexicon file and drafts written with Claude, an AI model. Code MIT, data and text CC BY 4.0. Fonts: Noto Sans Meroitic, Source Serif 4, Source Sans 3 and IBM Plex Mono, all under the Open Font Licence. Structure modelled on <a href="https://github.com/HarshInvader/open-indus">Open Indus</a>.</p>
<p>If you agree, visits are counted with Google Analytics, which sets cookies and sends the page, referring site, rough location and device type to Google. Nothing is sent if you decline. <button class="ck" type="button">Cookie settings</button></p></div></footer>
<script src="{up}static/app.js" defer></script>
<script src="{up}static/consent.js" data-ga="{GA_ID}"></script></body></html>"""
    f = DIST / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(out, encoding="utf-8")


CLABEL = {"A": "Established", "B": "Published", "C": "New evidence", "D": "Tentative", "E": "Speculative", "U": "Unknown", "X": "Rejected"}


def chip(c): return f'<span class="cls c{c}" title="Class {c}: {esc(CLASS.get(c, ""))}"><b>{c}</b>{CLABEL.get(c, "")}</span>'


def doc(path, title, lead, body, desc=""):
    page(path, title, f'<div class="wrap narrow"><h1>{esc(title)}</h1><p class="lead">{lead}</p><div class="prose">{body}</div></div>', desc)


# ---------------------------------------------------------------- pages
def tok_html(t, f2w, up, k=None):
    st, name = STATUS[shown(t)]; form = t["form"]; scr = to_script(form)
    seg = t["segmentation"] if "-" in t["segmentation"] else ""
    mean = t["meaning"] or {"unknown": "?", "damaged": "damaged"}.get(shown(t), "")
    key = f2w.get(form.replace("?", ""))
    inner = (f'<span class="mer" dir="rtl" lang="xmr" aria-hidden="true">{esc(scr)}</span><span class="f">{esc(form)}</span>'
             + (f'<span class="sg">{esc(seg)}</span>' if seg else "") + f'<span class="g">{esc(mean)}</span><span class="ev">{name}</span>')
    tag = f'a href="{up}w/{wslug(key)}.html"' if key else "span"
    pos = f' id="w{k}" data-i="{k}"' if k is not None else ""
    return f'<{tag} class="tk {st}"{pos}' + (f' title="{esc(t["citation"])}"' if t["citation"] else "") + f'>{inner}</{tag.split()[0]}>'


def shown(t):
    """Status used for colour and counts. Blessing verbs with a published reading are 'unknown' in the token table but class B."""
    return "proposed" if t["status"] == "unknown" and t["class"] == "B" else t["status"]


def script_line(toks): return " \u205a ".join(to_script(t["form"]) for t in toks)


def script_html(toks): return "<i>\u205a</i>".join(f'<span data-i="{k}">{esc(to_script(t["form"]))}</span>' for k, t in enumerate(toks))


def cover(toks):
    n = len(toks) or 1; return round(100 * sum(shown(t) in KNOWN for t in toks) / n)


def breakdown(toks):
    """'49 words: 20 established, 14 names, ...' so a proposal is never counted as understood."""
    names = {"established": "established", "name": ("name", "names"), "number": ("number", "numbers"), "proposed": ("published proposal", "published proposals"),
             "unknown": "unknown", "damaged": "damaged"}
    parts = []
    for s_, nm in names.items():
        k = sum(shown(t) == s_ for t in toks)
        if k: parts.append(f"{k} {nm if isinstance(nm, str) else nm[k != 1]}")
    return f"{len(toks)} word{'s' if len(toks) != 1 else ''}: " + ", ".join(parts) + "." if toks else "No words read."


def bar(toks):
    n = len(toks) or 1; parts = []
    for s in ("established", "name", "number", "proposed", "unknown", "damaged"):
        k = sum(shown(t) == s for t in toks)
        if k: parts.append(f'<i class="{STATUS[s][0]}" style="width:{100 * k / n:.2f}%" title="{STATUS[s][1]}: {k}"></i>')
    return '<span class="bar">' + "".join(parts) + "</span>"


LEGEND = '<p class="legend">' + "".join(f'<span class="lg {c}">{n}</span>' for c, n in STATUS.values()) + "</p>"


def controls(table, search, selects, none):
    """Filter bar, empty state and pager for a list table. selects: [(name, label, options html)]."""
    sel = "".join(f'<label>{lab}<select name="{n}">{opts}</select></label>' for n, lab, opts in selects)
    top = (f'<form class="filter" data-table="{table}" role="search"><label class="grow">Search<input type="search" name="s" placeholder="{search}"></label>{sel}'
           '<label>Per page<select name="n"><option>25</option><option selected>50</option><option>100</option></select></label>'
           '<button type="button" class="tool clear" hidden>Clear filters</button><span class="count" aria-live="polite"></span></form>')
    end = (f'<div class="empty" id="{table}-empty" hidden><h2>{none}</h2><p>Try a different spelling, or remove a filter.</p><button type="button" class="btn line clear">Clear filters</button></div>'
           f'<div class="pager" id="{table}-pager"><button type="button" class="tool prev">Previous</button><span class="pg"></span><button type="button" class="tool next">Next</button></div>')
    return top, end


def texts(D, f2w):
    T = D["texts"]; ids = [t["id"] for t in T]; rows = []
    for k, t in enumerate(T):
        toks = D["tok"].get(t["id"], []); q = QUAL[t["quality"]]; cv = cover(toks); up = "../"
        prev = f'<a href="{ids[k - 1]}.html">&larr; {label(ids[k - 1])}</a>' if k else "<span></span>"
        nxt = f'<a href="{ids[k + 1]}.html">{label(ids[k + 1])} &rarr;</a>' if k + 1 < len(ids) else "<span></span>"
        warn = ('<p class="warn"><strong>Machine reading only.</strong> No printed or checked reading of this text is in open sources. '
                'Measured against printed editions, about a quarter of the signs in readings like this are wrong and only 31% of words match. '
                'Do not use it as evidence.</p>') if t["quality"] == "ocr" else ""
        meta = [("Site", t["site"]), ("Object", t["object"]), ("Kind", t["genre"]), ("Lettering", t["relative_date"]), ("Reading", t["reliability"]),
                ("Edition", t["edition"]), ("Source", t["source"]), ("Licence", t["licence"])]
        meta = "".join(f"<dt>{a}</dt><dd>{esc(str(b))}</dd>" for a, b in meta if b and b != "unknown")
        lay = ""
        if t["natural_english"]: lay += f'<div class="layer plain"><h3>In plain English</h3><p>{esc(t["natural_english"])}</p><p class="note">A smoothed version of the reconstruction below. It hides the gaps, so check the layers.</p></div>'
        lay += f'<div class="layer"><h3>Established only</h3><p>{esc(t["established"])}</p><p class="note">Uses only words with a settled meaning, and names identified by the formula they stand in.</p></div>'
        if t["reconstruction"] != t["established"]: lay += f'<div class="layer"><h3>With published proposals</h3><p>{esc(t["reconstruction"])}</p><p class="note">Adds meanings that scholars have proposed. A (?) marks the doubtful ones.</p></div>'
        if t["experimental"] not in (t["reconstruction"], t["established"]): lay += f'<div class="layer exp"><h3>Experimental</h3><p>{inline(t["experimental"])}</p><p class="note">Adds this project\'s own weak guesses. Not evidence.</p></div>'
        gr = D["griffith"].get(t["id"])
        if gr: lay += f'<div class="layer"><h3>Griffith\'s English ({esc(gr["year"])})</h3><p>{esc(gr["text"])}</p><p class="note">From his printed edition, for comparison.</p></div>'
        extra = ""
        if t["alternatives"]: extra += "<h3>Other readings in print</h3><ul>" + "".join(f"<li>{inline(a)}</li>" for a in t["alternatives"]) + "</ul>"
        if t["notes"]: extra += "<h3>Notes</h3><ul>" + "".join(f"<li>{inline(a)}</li>" for a in t["notes"]) + "</ul>"
        body = f"""<div class="wrap"><p class="crumb"><a href="../texts.html">Texts</a></p>
<h1>{label(t["id"])} <span class="q {q[1]}">{q[0]}</span></h1>
<p class="lead">{esc(t["site"] if t["site"] != "unknown" else "Site not recorded")}{", " + esc(t["object"]) if t["object"] != "unknown" else ""}. {breakdown(toks)}</p>{warn}
<nav class="rbar" aria-label="Sections of this entry"><a href="#script">Script</a><a href="#words">Word by word</a><a href="#translation">Translation</a><a href="#record">Record</a>
<span class="tools"><button type="button" class="tool sz" data-sz="-1" aria-label="Smaller script">A&minus;</button><button type="button" class="tool sz" data-sz="1" aria-label="Larger script">A+</button>
<button type="button" class="tool dense" aria-pressed="false">Compact words</button><button type="button" class="tool copy" data-copy="{esc(t["source_text"])}">Copy transliteration</button></span></nav>
<div class="rcols"><div class="rmain">
<section id="script"><h2>The text</h2><p class="merline clamp" dir="rtl" lang="xmr" data-reader>{script_html(toks)}</p>
<button type="button" class="btn line more" aria-expanded="false">Show full inscription</button>
<p class="note">Shown in Meroitic cursive, right to left, generated from the transliteration. It is not a drawing of the stone: sign shapes, line breaks and word dividers are normalised.</p>
<p class="tl">{esc(t["source_text"])}</p></section>
<section id="words"><h2>Word by word</h2>{LEGEND}<div class="toks" data-reader>{"".join(tok_html(x, f2w, up, k) for k, x in enumerate(toks))}</div>{bar(toks)}</section></div>
<aside class="rside"><section id="translation"><h2>Translation</h2><div class="layers">{lay}</div>{extra}</section></aside></div>
<section id="record"><h2>Record</h2><dl class="meta">{meta}</dl>
<p><a href="{REPO}/blob/main/translations/{t["id"]}.md">Entry in the repository</a> · <a href="{REPO}/issues/new?template=report-error.yml&title={t["id"]}:+">Report an error in this text</a></p></section>
<nav class="pn" aria-label="Neighbouring texts">{prev}{nxt}</nav></div>"""
        kind = t["genre"].split(" (")[0]; kind = kind + " text" if kind in ("funerary", "non-funerary", "royal or temple") else kind; where = f" from {t['site']}" if t["site"] != "unknown" else ""
        ttl = f"{label(t['id'])}: {kind}{where}" if kind and kind != "unknown" else f"{label(t['id'])}: Meroitic inscription{where}"
        page(f"t/{t['id']}.html", ttl, body, f"{ttl}. Meroitic inscription read word by word. {breakdown(toks)}")
        first = t["established"] if cv else ""
        rows.append(f'<tr data-q="{t["quality"]}" data-g="{esc(t["genre"].split(" (")[0])}" data-s="{esc((t["id"] + " " + t["site"] + " " + t["object"] + " " + t["normalized"]).lower())}">'
                    f'<td><a href="t/{t["id"]}.html">{label(t["id"])}</a></td><td>{esc(t["site"] if t["site"] != "unknown" else "")}</td><td>{esc(t["genre"].split(" (")[0])}</td>'
                    f'<td><span class="q {q[1]}">{q[0]}</span></td><td class="n">{len(toks)}</td><td class="n" data-v="{cv}">{cv}%{bar(toks)}</td><td class="x">{esc(first[:110])}{"…" if len(first) > 110 else ""}</td></tr>')
    genres = sorted({t["genre"].split(" (")[0] for t in T})
    top, end = controls("tt", "Number, site, or Meroitic word", [
        ("q", "Reading", '<option value="">Any</option><option value="edition">Printed edition</option><option value="reviewed">Checked by a person</option><option value="ocr">Machine reading only</option>'),
        ("g", "Kind", '<option value="">Any</option>' + "".join(f"<option>{esc(g)}</option>" for g in genres))], "No matching texts")
    body = f"""<div class="wrap"><h1>Texts</h1>
<p class="lead">All {len(T)} inscriptions held in open sources. {sum(t["quality"] != "ocr" for t in T)} have a printed or checked reading. The other {sum(t["quality"] == "ocr" for t in T)} are machine readings and are poor.</p>
{top}<table id="tt" class="list sortable"><thead><tr><th>Text</th><th>Site</th><th>Kind</th><th>Reading</th><th class="n">Words</th><th class="n" title="Established words, names and numbers, and published proposals">Read</th><th>Established translation</th></tr></thead><tbody>{"".join(rows)}</tbody></table>{end}</div>"""
    page("texts.html", "Texts", body, f"All {len(T)} Meroitic inscriptions in open sources, each with a word-by-word reading.")


def words(D, f2w):
    W = D["words"]; occ = {}
    for t in D["texts"]:
        toks = D["tok"].get(t["id"], [])
        for k, x in enumerate(toks):
            w = f2w.get(x["form"].replace("?", ""))
            if w: occ.setdefault(w, []).append((t["id"], t["quality"], toks[max(0, k - 4):k], x, toks[k + 1:k + 5], k))
    hyp = {}
    for h in D["hyp"]: hyp.setdefault(h["subject"], []).append(h)
    rows = []
    for w in W:
        k = w["word"]; o = occ.get(k, []); forms = w["forms"].split()
        mean = w["meaning"] or (f"{w['word_class_guess']} (class guess only)" if w["word_class_guess"] else "")
        kw = "".join(f'<li><a href="../t/{i}.html#w{pos}">{label(i)}{" (machine)" if q == "ocr" else ""}</a><span class="l">{esc(" ".join(a["form"] for a in L))}</span> '
                     f'<mark>{esc(x["form"])}</mark> <span class="r">{esc(" ".join(a["form"] for a in R))}</span></li>' for i, q, L, x, R, pos in o[:200])
        hy = "".join(f'<tr><td data-l="">{chip(h["class"])}</td><td data-l="Reading">{inline(h["hypothesis"])}</td><td data-l="For">{inline(h["evidence_for"])}</td><td data-l="Against">{inline(h["evidence_against"])}</td>'
                     f'<td data-l="Status">{esc(h["status"])}</td><td data-l="Source">{esc(h["source"])}</td></tr>' for h in hyp.get(k, []))
        body = f"""<div class="wrap"><p class="crumb"><a href="../words.html">Words</a></p>
<header class="entry"><div><p class="mer" dir="rtl" lang="xmr" aria-hidden="true">{esc(to_script(k))}</p><h1>{esc(k)}</h1>
<p class="sense{"" if mean else " none"}">{esc(mean) if mean else "Meaning unknown"}</p>
<p class="chips">{chip(w["class"])}{f'<span class="cls">{esc(w["kind"])}</span>' if w["kind"] else ""}</p></div>
<dl class="meta"><dt>Found</dt><dd>{w["tokens"]} times in {w["texts"]} reliable texts</dd><dt>Spellings</dt><dd>{" ".join(f"<i>{esc(f)}</i>" for f in forms)}</dd>
<dt>Evidence</dt><dd>Class {w["class"]}: {esc(CLASS[w["class"]])}</dd>{f'<dt>Source</dt><dd>{esc(w["evidence"])}</dd>' if w["evidence"] else ""}
{'<dt>Added</dt><dd>Missing from the first version of the lexicon; added from the published literature during this study.</dd>' if w["added_in_this_study"] == "True" else ""}</dl></header>
{f'<section><h2>Readings on record</h2><div class="scroll"><table class="stack"><thead><tr><th></th><th>Reading</th><th>For</th><th>Against</th><th>Status</th><th>Source</th></tr></thead><tbody>{hy}</tbody></table></div></section>' if hy else ""}
<section><h2>Where it occurs</h2><p class="note">{len(o)} occurrence{"s" if len(o) != 1 else ""} across all texts, machine readings included{", first 200 shown" if len(o) > 200 else ""}. Each line opens the word in its text.</p>
<ul class="kw">{kw}</ul></section>
<p><a class="btn line" href="{REPO}/issues/new?template=submit-reading.yml&title={k}:+">Propose a reading for this word</a></p></div>"""
        page(f"w/{wslug(k)}.html", k, body, f"Meroitic {k}: {mean or 'meaning unknown'}. Evidence class {w['class']}, with every occurrence.")
        rows.append(f'<tr data-q="{w["class"]}" data-s="{esc((w["forms"] + " " + w["meaning"] + " " + w["kind"]).lower())}"><td><a href="w/{wslug(k)}.html"><i>{esc(k)}</i></a></td>'
                    f'<td class="mer" dir="rtl" lang="xmr">{esc(to_script(k))}</td><td>{chip(w["class"])}</td><td>{esc(mean)}</td><td>{esc(w["kind"])}</td><td class="n">{w["tokens"]}</td><td class="n">{w["texts"]}</td></tr>')
    n = {c: sum(w["class"] == c for w in W) for c in "ABDU"}
    top, end = controls("wt", "Spelling or meaning", [("q", "Evidence", '<option value="">Any</option><option value="A">A Established</option><option value="B">B Published</option><option value="D">D Tentative</option><option value="U">U Unknown</option>')], "No matching words")
    body = f"""<div class="wrap"><h1>Words</h1>
<p class="lead">Every word in the {D["metrics"]["other"]["used_for_inference"]} reliable texts, {len(W)} in all. {n["A"]} have an established meaning, {n["B"]} a published proposal, {n["D"]} a class guess only, and {n["U"]} are unknown. Personal names are counted apart and are not listed.</p>
{top}<table id="wt" class="list sortable"><thead><tr><th>Word</th><th>Script</th><th>Evidence</th><th>Meaning</th><th>Kind</th><th class="n">Times</th><th class="n">Texts</th></tr></thead><tbody>{"".join(rows)}</tbody></table>{end}</div>"""
    page("words.html", "Words", body, f"{len(W)} Meroitic words with their evidence class, meaning where one is known, and every occurrence.")


def claim_card(c):
    return f"""<details class="claim" id="{c["id"]}"><summary>{chip(c["class"])}<span class="cid">{c["id"]}</span><span class="cl">{inline(c["claim"])}</span></summary>
<dl><dt>Status</dt><dd>{esc(c["status"])}</dd><dt>Evidence</dt><dd>{inline(c["evidence"])}</dd><dt>Against it</dt><dd>{inline(c["counterevidence"])}</dd><dt>Is it new?</dt><dd>{inline(c["novelty"])}</dd>
<dt>Reproduce</dt><dd><a href="{REPO}/blob/main/{c["script"]}"><code>{c["script"]}</code></a></dd></dl></details>"""


def home(D, f2w):
    m = D["metrics"]["393 reliable texts"]; o = D["metrics"]["other"]; est, nam = m["established_tokens_pct"][1], m["names_tokens_pct"][1]
    prop = round(m["established_plus_published_proposals_pct"][1] - est, 1); rest = round(100 - est - nam - prop, 1)
    won = o["new_word_meanings_established"]; pend = [c for c in D["claims"] if c["type"] == "semantic" and c["class"] == "D" and c["status"].startswith("open")]
    T = {t["id"]: t for t in D["texts"]}; s = T["REM_0018"] if "REM_0018" in T else D["texts"][0]; st = D["tok"][s["id"]]
    feat = [("REM_0289", "Epitaph of a woman with a long list of priestly relatives"), ("REM_1003", "The great stela of Queen Amanirenas and Prince Akinidad"),
            ("REM_0018", "A short royal prayer"), ("REM_0094", "King Kharamadoye at Kalabsha")]
    feat = "".join(f'<a class="card" href="t/{i}.html"><span class="mer" dir="rtl" lang="xmr">{esc(script_line(D["tok"][i][:6]))}</span><strong>{label(i)}</strong><span>{d}</span>{bar(D["tok"][i])}</a>' for i, d in feat if i in T)
    ups = "".join(f'<li><time>{u["date"]}</time><span>{inline(u["text"])}</span></li>' for u in D["updates"][:3])
    ex = T["REM_0289"] if "REM_0289" in T else s; et = D["tok"][ex["id"]][:26]
    body = f"""<section class="hero"><div class="wrap hero-inner"><div><p class="kick">Open Meroitic</p>
<h1>Reading the lost language of Kush</h1>
<p class="lead">Explore the inscriptions of ancient Sudan, word by word. The script was read in 1911. Most of the words are still unknown.</p>
<p class="cta"><a class="btn" href="t/{s["id"]}.html">Explore an inscription</a><a class="btn ghost" href="findings.html">See the evidence</a><a class="btn ghost" href="contribute.html">Contribute</a></p></div>
<a class="exhibit" href="t/{ex["id"]}.html" aria-label="Open {label(ex["id"])}"><span class="mer" dir="rtl" lang="xmr" aria-hidden="true">{esc(script_line(et))}</span>
<span class="cap"><b>{label(ex["id"])} · {esc(ex["site"])}</b>{esc(ex["object"])}. The opening of an epitaph, set in Meroitic cursive from the printed reading. It is not a photograph of the stone.</span></a></div>{SKY}</section>
<section class="goal"><div class="wrap"><strong>{won} of {GOAL_N}</strong><span>new word meanings established. The goal is {GOAL_N} by {GOAL_BY}.</span>
<span class="meter" role="img" aria-label="{won} of {GOAL_N}"><i style="width:{100 * won / GOAL_N:.0f}%"></i></span><a href="method.html">What counts</a></div></section>
<section class="score"><div class="wrap grid3">
<div><span class="big">{won}<small> of {GOAL_N}</small></span><h2>New meanings established</h2><p>{len(pend)} reading{"s are" if len(pend) != 1 else " is"} waiting for a specialist and a photograph. <a href="findings.html#C13">See them</a>.</p></div>
<div><span class="big">{est}<small>%</small></span><h2>Of running words understood</h2><p>In the {o["used_for_inference"]} texts with a reliable reading. Another {prop}% have a published proposal and {nam}% are personal names.</p></div>
<div><span class="big">{o["hypotheses_rejected"]}</span><h2>Ideas tested and rejected</h2><p>Kept on record so nobody has to try them again. <a href="closed.html">Closed routes</a>.</p></div></div>
<div class="wrap"><span class="bar tall" role="img" aria-label="Share of running words in the reliable texts: {est}% established, {nam}% names, {prop}% proposed, {rest}% unknown or damaged"><i class="est" style="width:{est}%"></i><i class="name" style="width:{nam}%"></i><i class="prop" style="width:{prop}%"></i><i class="unk" style="width:{rest}%"></i></span>
<p class="legend"><span class="lg est">Established {est}%</span><span class="lg name">Names {nam}%</span><span class="lg prop">Published proposals {prop}%</span><span class="lg unk">Unknown or damaged {rest}%</span></p></div></section>
<section><div class="wrap">{ORN}<h2>What a text looks like</h2><p class="sub">{label(s["id"])}, {esc(s["site"])}. Colour shows how far each word is understood. <a href="t/{s["id"]}.html">Open the full entry</a>.</p>
<p class="merline" dir="rtl" lang="xmr">{script_html(st)}</p><div class="toks">{"".join(tok_html(x, f2w, "") for x in st)}</div>
<p class="tr">{esc(s["reconstruction"])}</p>{LEGEND}</div></section>
<section class="alt"><div class="wrap"><h2>What counts as a new meaning</h2><p class="sub">A reading is counted toward the {GOAL_N} only when all four hold.</p>
<ol class="rules"><li><strong>Sealed first.</strong> The prediction is written down and its hash committed before the test is run.</li>
<li><strong>Held-out texts.</strong> It holds on texts it was not fitted to, against a stated null.</li>
<li><strong>Red team.</strong> Someone who did not make the claim tries to break it and fails.</li>
<li><strong>A specialist accepts it.</strong> By name, in public.</li></ol>
<p>The rules and the sealed files are on the <a href="predictions.html">predictions</a> page. The evidence classes, A to E, are on the <a href="method.html">method</a> page.</p></div></section>
<section><div class="wrap"><h2>Start with these</h2><div class="cards">{feat}</div></div></section>
<section class="alt"><div class="wrap grid2"><div><h2>Latest</h2><ul class="ups">{ups}</ul><p><a href="updates.html">All updates</a></p></div>
<div><h2>How to help</h2><ul class="help"><li><strong>You read Meroitic, Egyptian, Demotic or a Nubian language.</strong> <a href="experts.html">See what would unlock the next step</a>, or check one entry and tell us what is wrong.</li>
<li><strong>You hold photographs or unpublished texts.</strong> <a href="{REPO}/issues/new?template=offer-data.yml">Offer data</a>. More reliable texts is the thing most likely to move the count.</li>
<li><strong>You have a reading.</strong> <a href="{REPO}/issues/new?template=submit-reading.yml">Submit it</a>. It is tested the same way as ours.</li>
<li><strong>You would rather write.</strong> <a href="mailto:contact@openmeroitic.org">contact@openmeroitic.org</a>.</li>
<li><strong>You write code.</strong> <a href="tracker.html">Take a task from the board</a>, or try to break a finding.</li></ul></div></div></section>"""
    page("index.html", "Open Meroitic", body, cls="home")


def static_pages(D):
    C = D["claims"]; live = [c for c in C if c["class"] != "X"]; dead = [c for c in C if c["class"] == "X"]
    page("findings.html", "Findings", f"""<div class="wrap narrow"><h1>Findings</h1>
<p class="lead">No Meroitic word has been securely deciphered by this project. These are the {len(live)} claims that are still standing, each with the evidence against it. Most confirm or measure something scholars already proposed.</p>
<p class="legend">{"".join(chip(k) for k in "ABCDE")}</p><p class="note">Open a row for the evidence, what speaks against it, and whether it is new.</p>
{"".join(claim_card(c) for c in sorted(live, key=lambda c: (c["class"], c["id"])))}</div>""", "What Open Meroitic can defend so far, with the evidence against each claim.")
    cr = ROOT / "docs/CLOSED_ROUTES.md"
    page("closed.html", "Closed routes", f"""<div class="wrap narrow"><h1>Closed routes</h1>
<p class="lead">{len(dead)} ideas that were tested and did not hold. Each says what was tried, the number that closed it, and what would reopen it.</p>
{"".join(claim_card(c) for c in dead)}{'<div class="prose"><h2>What would reopen each one</h2>' + md(cr.read_text(encoding="utf-8")) + "</div>" if cr.exists() else ""}</div>""", "Ideas about Meroitic that were tested and rejected, kept so nobody repeats them.")
    hs = ROOT / "prereg/HASHES.txt"; sealed = ""
    if hs.exists():
        rows = [l.split() for l in hs.read_text().splitlines() if l.strip() and not l.startswith("#")]
        sealed = '<div class="scroll"><table><thead><tr><th>Sealed file</th><th>sha256</th><th>Sealed (UTC)</th></tr></thead><tbody>' + "".join(
            f'<tr><td><a href="{REPO}/blob/main/{r[1]}"><code>{esc(r[1])}</code></a></td><td><code>{r[0][:16]}…</code></td><td>{esc(" ".join(r[2:]))}</td></tr>' for r in rows if len(r) >= 2) + "</tbody></table></div>"
    r3 = (ROOT / "research/ROUND3_RESULTS.md").read_text(encoding="utf-8"); r4 = (ROOT / "research/ROUND4_RESULTS.md").read_text(encoding="utf-8")
    L = D["ledger"]; pre = [r for r in L if r["preregistered"] == "yes"]
    now = "".join(f'<tr><td><a href="findings.html#{c["id"]}">{c["id"]}</a></td><td>{chip(c["class"])}</td><td>{inline(c["claim"])}</td><td>{esc(c["status"])}</td></tr>'
                  for c in sorted(live, key=lambda c: c["id"]) if c["type"] == "semantic")
    nsealed = sealed.count("<tr>") - 1 if sealed else 0
    page("predictions.html", "Predictions", f"""<div class="wrap narrow"><h1>Predictions</h1>
<p class="lead">A prediction is written and sealed before the test is run. The file's hash goes into a list that can only grow, and the checks fail if a sealed file changes or is sealed twice.</p>
<nav class="jump" aria-label="On this page"><a href="#now">Where things stand</a><a href="#r4">Round 4</a><a href="#r3">Round 3</a><a href="#sealed">Sealed files</a></nav>
<div class="prose"><h2 id="now">Where things stand</h2>
<p>{len(L)} tests are on record, {len(pre)} of them sealed before they were run. New meanings established: {D["metrics"]["other"]["new_word_meanings_established"]} of {GOAL_N}. No reading has been accepted by a specialist, and no result has been re-run by an outside person.</p>
<div class="scroll"><table class="stack"><thead><tr><th>Claim</th><th>Evidence</th><th>Reading under test</th><th>Status</th></tr></thead><tbody>{now}</tbody></table></div>
<p>This table is written from the <a href="{REPO}/blob/main/data/evidence_registry.csv">evidence registry</a> and is the current grade. The round reports below are kept as they were written; where an older report gives a different grade, this table is right. Every test, with its number and verdict, is in the <a href="{REPO}/blob/main/docs/test_ledger.csv">test ledger</a>.</p>
<h2 id="r4">Round 4: six lines of work, 29 December 2026</h2>{md(r4)}
<h2 id="r3">Round 3: five predictions on 151 new texts</h2>
<p class="warn"><strong>Kept as written on 23 December 2026.</strong> The round 4 red team later narrowed C13 and lowered C14 (<i>henese</i>) from class D to class E. Current grades are in the table above.</p>{md(r3)}
<h2 id="sealed">Sealed files</h2><details class="fold"><summary>{nsealed} sealed files and their hashes</summary>{sealed or '<p>None yet.</p>'}</details></div></div>""",
         "Sealed predictions about Meroitic, how each one came out, and the current grade of every reading under test.")
    form = f"{REPO}/issues/new?template="
    rq = f"""<div class="rqs">
<div class="rq"><span class="id">REM 1333 · lines 20, 21, 24</span><h2>Check a reading</h2><p>Three words after counts of donkeys in the stela of Abratoye. Are the forms verbs, and is the reading of the signs right?</p>
<a class="btn" href="mailto:contact@openmeroitic.org?subject=REM%201333">Write to us</a><a class="alt2" href="findings.html#C13">See the claim and what speaks against it</a></div>
<div class="rq"><span class="id">Any word or text</span><h2>Point to a publication</h2><p>If a meaning or reading here is already in print, or has been withdrawn, tell us where. Several books could not be read for this project.</p>
<a class="btn" href="{form}report-error.yml">Report it</a><a class="alt2" href="words.html">Browse the words</a></div>
<div class="rq"><span class="id">366 texts with a machine reading only</span><h2>Share a photograph or a reading</h2><p>A photograph or an edition's reading of a text held here only as a machine reading. Terms of use are agreed with you first.</p>
<a class="btn" href="mailto:contact@openmeroitic.org?subject=Material%20for%20Open%20Meroitic">Write to us</a><a class="alt2" href="{form}offer-data.yml">Or use the public form</a></div></div>"""
    roles = [("r1", "Linguist or historian", "You read Meroitic, Egyptian, Demotic or a Nubian language.", "Tell us whether a reading is already in print, judge the pending reading in REM 1333, or check a sample of our readings against an edition.",
              [("What would help most", "experts.html"), ("Report an error", form + "report-error.yml")]),
             ("r2", "Museum or archive", "You hold photographs, squeezes or unpublished readings.", "First on the list: a raking-light photograph of REM 1333, and photographs of texts that have only a machine reading here. Terms of use are agreed with you before anything is published.",
              [("Write to us", "mailto:contact@openmeroitic.org"), ("Offer data in public", form + "offer-data.yml")]),
             ("r3", "Programmer or statistician", "You can re-run a result or attack one.", "Re-run a finding from its description, give an old test a fairer null, or try to break the frozen split. Seal your plan before you look at outcomes.",
              [("Open tasks", "tracker.html"), ("Propose a test", form + "propose-test.yml")]),
             ("r4", "Careful reader", "No special training needed.", "Compare an entry with its printed edition and report what differs, or check a page reference in the lexicon.",
              [("Pick a text", "texts.html"), ("Report an error", form + "report-error.yml")])]
    rolehtml = ('<div class="roles" role="tablist" aria-label="Who are you?">' + "".join(
        f'<button type="button" class="role" role="tab" aria-selected="{"true" if k == 0 else "false"}" aria-controls="{i}">{t}</button>' for k, (i, t, _, _, _) in enumerate(roles)) + "</div>" + "".join(
        f'<div class="rolep" id="{i}" role="tabpanel"{"" if k == 0 else " hidden"}><p><strong>{a}</strong> {b}</p><p class="cta">' + "".join(f'<a class="btn line" href="{h}">{x}</a>' for x, h in links) + "</p></div>"
        for k, (i, t, a, b, links) in enumerate(roles)))
    lead_html = {"experts.html": rq, "contribute.html": rolehtml}
    for path, title, lead, src, dsc in [
        ("experts.html", "For specialists", "Where the open data runs out, and the material that would move each question.", "docs/EXPERT_GATES.md",
         "For Meroiticists, Egyptologists and collections: the photographs, editions and judgements that would settle each open question about a Meroitic text."),
        ("method.html", "Method", "The rules every claim on this site has to follow.", "research/METHODOLOGY.md",
         "How Open Meroitic grades evidence, what counts as a new word meaning, and how each test is checked."),
        ("contribute.html", "Contribute", f"The goal is {GOAL_N} new word meanings by {GOAL_BY}. A careful contribution counts, including one that breaks a result of ours.", "CONTRIBUTING.md",
         "How to help read Meroitic: take a task, check a reading against its edition, offer photographs, or try to break a finding."),
    ]:
        f = ROOT / src
        text = md(f.read_text(encoding="utf-8")) if f.exists() else f"<p>This page is being written. See the <a href='{REPO}'>repository</a>.</p>"
        if path in lead_html: text = lead_html[path] + ("<h2>The full guide</h2>" if path == "contribute.html" else "<h2>Every open question</h2>") + text
        page(path, title, f'<div class="wrap narrow"><h1>{esc(title)}</h1><p class="lead">{lead}</p><div class="prose">{text}</div></div>', dsc)
    lic = ROOT / "LICENSING.md"
    doc("data.html", "Data and sources", "Everything here comes from open sources at fixed versions. What is missing, and why, is listed too.",
        f"""<h2>Download</h2><ul><li><a href="{REPO}/blob/main/data/inscriptions.jsonl">inscriptions.jsonl</a>: every text with each reading, its edition and licence</li>
<li><a href="{REPO}/blob/main/data/lexicon.tsv">lexicon.tsv</a>: meanings with a citation for each</li><li><a href="{REPO}/blob/main/data/experimental_lexicon.csv">experimental_lexicon.csv</a>: every word with its evidence class</li>
<li><a href="{REPO}/blob/main/data/evidence_registry.csv">evidence_registry.csv</a>: every claim, with evidence and counterevidence</li><li><a href="{REPO}/blob/main/data/tokens.parquet">tokens.parquet</a>: one row per word of every text</li></ul>"""
        + md((ROOT / "SOURCES.md").read_text(encoding="utf-8")) + (("<h2>Licences</h2>" + md(lic.read_text(encoding="utf-8"))) if lic.exists() else "")
        + "<h2>Not included</h2>" + md((ROOT / "NOT_INCLUDED.md").read_text(encoding="utf-8").split("## Texts in closed editions")[0])
        + f'<p>The full list of texts in closed editions is in <a href="{REPO}/blob/main/NOT_INCLUDED.md">NOT_INCLUDED.md</a>.</p>',
        "Download the Open Meroitic data: inscriptions, lexicon, evidence registry and word table, with the source and licence of each.")
    page("updates.html", "Updates", '<div class="wrap narrow"><h1>Updates</h1><ul class="ups long">' + "".join(f'<li><time>{u["date"]}</time><span>{inline(u["text"])}</span></li>' for u in D["updates"]) + "</ul></div>", "What changed in Open Meroitic, newest first: research rounds, corrections and new data.")
    B = D["board"]
    if B:
        ms = B.get("milestones", {}); tasks = B.get("tasks", [])
        mname = {k: (v if isinstance(v, str) else v.get("title", "")).partition(". ")[0] for k, v in ms.items()}
        n = {st: sum(t.get("status", "open") == st for t in tasks) for st in ("open", "claimed", "done")}
        cards = "".join(
            f'<details class="task" data-st="{esc(t.get("status", "open"))}" data-m="{esc(t.get("milestone", ""))}" data-s="{esc((t.get("title", "") + " " + (t.get("body", "") or "")).lower())}">'
            f'<summary><span class="num">{esc(str(t.get("id", "")))}</span><span>{esc(t.get("title", ""))}<span class="ms">{esc(t.get("milestone", ""))} · {esc(mname.get(t.get("milestone", ""), ""))}</span></span>'
            f'<span class="st {esc(t.get("status", "open"))}">{esc(t.get("status", "open"))}</span></summary>'
            + (f'<p>{esc(t.get("body", "") or "")}</p>' if t.get("body") else "") + (f'<p><strong>Done when:</strong> {esc(t["done_when"])}</p>' if t.get("done_when") else "")
            + (f'<p><strong>Result:</strong> {esc((t.get("verdict", "") or "") + " " + (t.get("summary", "") or ""))}</p>' if t.get("verdict") or t.get("summary") else "")
            + (f'<p><a class="btn line" href="{REPO}/issues/new?title=Task+{t.get("id")}:+{esc(t.get("title", "")).replace(" ", "+")}">Take this task</a></p>' if t.get("status", "open") == "open" else "") + "</details>"
            for t in sorted(tasks, key=lambda t: (t.get("prio", 5), t.get("id", 0))))
        tb = (f'<form class="filter tfilter"><div class="tabs" role="group" aria-label="State">'
              + "".join(f'<button type="button" class="tool" data-st="{st}" aria-pressed="{"true" if st == "open" else "false"}">{st.capitalize()} ({n[st]})</button>' for st in ("open", "claimed", "done"))
              + '</div><label>Milestone<select name="m"><option value="">Any</option>' + "".join(f'<option value="{esc(k)}">{esc(k)} · {esc(v)}</option>' for k, v in mname.items() if k != "R")
              + '</select></label><label class="grow">Search<input type="search" name="s" placeholder="Word in the task"></label><span class="count" aria-live="polite"></span></form>'
              + f'<div class="tasks">{cards}</div><div class="empty" id="tasks-empty" hidden><h2>No tasks here</h2><p>Nothing matches in this state. Try another tab or milestone.</p></div>'
              + f'<p class="note">The board is a file in the repository. Taking a task opens an issue with its number; <a href="{REPO}/blob/main/board/README.md">how the board works</a>.</p>')
    else: tb = f"<p>The board is being set up. See the <a href='{REPO}'>repository</a>.</p>"
    page("tracker.html", "Task board", f'<div class="wrap narrow"><h1>Task board</h1><p class="lead">What is free to take, what is being worked on, and what has landed.</p>{tb}</div>', "Open research tasks on Meroitic: what is free to take, what is in progress and what each finished task found.")


def check():
    bad = []
    for f in DIST.rglob("*.html"):
        for h in re.findall(r'(?:href|src)="([^"#?]+)', f.read_text(encoding="utf-8")):
            if re.match(r"(https?:|mailto:)", h): continue
            if not (f.parent / h).resolve().exists(): bad.append((str(f.relative_to(DIST)), h))
    if bad:
        for b in bad[:20]: print("broken link:", *b)
        sys.exit(f"{len(bad)} broken internal links")


def main():
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir(parents=True); shutil.copytree(SITE / "static", DIST / "static")
    D = load(); f2w = {}
    for w in D["words"]:
        for f in w["forms"].replace("?", "").split(): f2w.setdefault(f, w["word"])
    home(D, f2w); texts(D, f2w); words(D, f2w); static_pages(D)
    cn = SITE / "CNAME"
    if cn.exists(): shutil.copy(cn, DIST / "CNAME")
    (DIST / ".nojekyll").write_text("")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    pages = sorted(str(p.relative_to(DIST)) for p in DIST.rglob("*.html"))
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                      "".join(f"<url><loc>{BASE}/{'' if p == 'index.html' else p}</loc></url>\n" for p in pages) + "</urlset>\n")
    check()
    (DIST / "404.html").write_text((DIST / "index.html").read_text(encoding="utf-8").replace('href="static/', 'href="/static/').replace('src="static/', 'src="/static/'), encoding="utf-8")
    print(len(pages), "pages,", round(sum(p.stat().st_size for p in DIST.rglob("*") if p.is_file()) / 1e6, 1), "MB")


if __name__ == "__main__": main()
