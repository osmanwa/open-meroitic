"""Build the routine posts for the Open Meroitic account on X and, with --send, schedule them in Buffer.

    python social/build_queue.py                   # dry run: print the next 4 weeks, write the cards to social/out/
    python social/build_queue.py --send            # the weekly workflow: schedule the coming week, record it in history.json

Nothing is sent without --send and a key in BUFFER_API_KEY. Nothing is sent at all while social/PAUSED exists.
Slots: Monday a word, Wednesday a text, Friday an open question, Thursday of even weeks a closed route, the 1st of a month the score.
"""
import argparse, datetime as dt, hashlib, io, json, os, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "site"))
import build as B          # noqa: E402
import templates as T      # noqa: E402

HISTORY, PAUSED, CONFIG = HERE / "history.json", HERE / "PAUSED", HERE / "config.json"
NO_REPEAT_DAYS = 26 * 7
# People and bodies cited in the data. A routine post names none of them; a candidate that does is left for a person to write.
EXTRA_NAMES = ["Zibelius", "Schäfer", "Borchardt", "Priese", "Török", "Abdalla", "Haycock", "Trigger", "Hallof", "Edwards", "Garstang", "Woolley",
               "Randall", "Reisner", "Dunham", "Lepsius", "Museum", "University", "Institute", "Library", "Persee", "Persée", "Sudan today"]
CITED = re.compile(r"([A-Z][a-zà-ÿ]+)(?: et al\.)?,? \(?(?:1[89]\d\d|20\d\d)")


def config(): return json.loads(CONFIG.read_text())
def read_history(): return json.loads(HISTORY.read_text()) if HISTORY.exists() else []
def day(s): return dt.date.fromisoformat(s)


def names(D):
    src = " ".join([w["evidence"] for w in D["words"]] + [" ".join(c.values()) for c in D["claims"]] + [t["edition"] for t in D["texts"]]
                   + [" ".join(h.values()) for h in D["hyp"]] + [(ROOT / "docs/CLOSED_ROUTES.md").read_text(encoding="utf-8")])
    places = {t["site"] for t in D["texts"]}
    return sorted((set(CITED.findall(src)) | set(EXTRA_NAMES)) - places)


def problems(text, banned):
    """Why a post may not go out unreviewed. Empty means it may."""
    out = []
    if T.weight(text) > T.LIMIT: out.append(f"{T.weight(text)} characters")
    if "@" in text: out.append("mention")
    if "\u2014" in text: out.append("em dash")
    hit = [n for n in banned if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text)]
    if hit: out.append("names " + ", ".join(hit))
    return out


def closed_routes():
    out = []
    for m in re.finditer(r"^### (X\d+)\. (.+?)\n(.*?)(?=^##|\Z)", (ROOT / "docs/CLOSED_ROUTES.md").read_text(encoding="utf-8"), re.S | re.M):
        why = re.search(r"\*\*Why closed:\*\* (.+)", m[3])
        if why: out.append({"id": m[1], "title": m[2].strip(), "why": why[1].strip()})
    return out


def good_site(s): return bool(s) and not re.search(r"unknown|Purchased|Provenance|Museum", s)


def candidates(D):
    """For each format, the posts that may be made, in the order they will be used. Each is (key, text, card maker or None, alt text)."""
    import cards as C
    W, out = D["words"], {}
    said = [w for w in W if w["class"] in "AB" and w["meaning"] and int(w["tokens"]) >= 5 and w["kind"] != "person" and w["word"] not in w["meaning"].lower()]
    out["word"] = [(w["word"], T.word_post(w), (lambda w=w: C.word_card(w["word"], w["class"], T.sense(w["class"], w["meaning"]).split(". ")[0] + ".",
                                                                           f"Found {T.times(w['tokens'])} in {T.in_texts(w['texts'])}", "Meroitic word")),
                    f"The Meroitic word {w['word']} in Meroitic cursive script, which reads right to left. Under it: {w['word']}. {T.sense(w['class'], w['meaning'])}")
                   for w in sorted(said, key=lambda w: (-int(w["tokens"]), w["word"]))]
    unread = [w for w in W if w["class"] in "UD" and not w["meaning"] and int(w["tokens"]) >= 3 and int(w["texts"]) >= 2 and len(w["word"]) >= 5]
    q_word = [("w:" + w["word"], T.word_post(w), (lambda w=w: C.word_card(w["word"], w["class"], "Not yet read.", f"Written {T.times(w['tokens'])} in {T.in_texts(w['texts'])}", "Not yet read")),
               f"The Meroitic word {w['word']} in Meroitic cursive script, which reads right to left. Under it: {w['word']}. Not yet read.")
              for w in sorted(unread, key=lambda w: (-int(w["tokens"]), w["word"]))]
    tasks = [t for t in (D["board"] or {}).get("tasks", []) if t.get("status") == "open" and not t.get("owner") and not t["title"].startswith("Owner:")]
    q_task = [(f"t:{t['id']}", T.task_post(t), None, "") for t in sorted(tasks, key=lambda t: t["id"])]
    out["question"] = {"word": q_word, "task": q_task}
    texts = [t for t in D["texts"] if t["quality"] != "ocr" and good_site(t["site"]) and len(D["tok"].get(t["id"], [])) >= 8]
    out["text"] = []; h = lambda t: hashlib.sha1(t["id"].encode()).hexdigest(); turn = {}
    for t in sorted(texts, key=h): turn[t["id"]] = sum(1 for i in turn if i.startswith(t["site"] + "|")); turn[t["site"] + "|" + t["id"]] = 0
    for t in sorted(texts, key=lambda t: (turn[t["id"]], h(t))):                                  # sites take turns, so one cemetery does not fill a month
        toks = D["tok"][t["id"]]; bd = B.breakdown(toks)
        out["text"].append((t["id"], T.text_post(t, bd), (lambda t=t, toks=toks, bd=bd: C.text_card(t, toks, bd)),
                            f"The opening of {B.label(t['id'])} from {t['site']} in Meroitic cursive script, which reads right to left. A bar shows how much is read. {bd}"))
    out["closed"] = [(r["id"], T.closed_post(r), None, "") for r in closed_routes()]
    return out


def slots(start, weeks):
    """(date, format) for each posting day in the period."""
    for k in range(7 * weeks):
        d = start + dt.timedelta(days=k)
        if d.day == 1: yield d, "score"
        if d.weekday() == 0: yield d, "word"
        if d.weekday() == 2: yield d, "text"
        if d.weekday() == 3 and d.isocalendar().week % 2 == 0: yield d, "closed"
        if d.weekday() == 4: yield d, "question"


def plan(D, history, start, weeks, hour=15):
    """The posts for the period, given what has gone out before. Reads only; history is not changed."""
    hist, banned, cand, out = list(history), names(D), candidates(D), []

    def fresh(fmt, key, d): return not any(h["format"] == fmt and h["key"] == key and 0 <= (d - day(h["date"])).days < NO_REPEAT_DAYS for h in hist)

    for d, fmt in slots(start, weeks):
        if any(h["date"] == d.isoformat() and h["format"] == fmt for h in hist): continue          # this slot was already filled
        if fmt == "score":
            won = D["metrics"]["other"]["new_word_meanings_established"]; prev = [h for h in hist if h["format"] == "score"]
            pool = [(d.strftime("%Y-%m"), T.score_post(won, B.GOAL_N, B.GOAL_BY, f"{d.day} {d.strftime('%B %Y')}", prev[-1].get("value") if prev else None), None, "")]
        elif fmt == "question":
            a, b = ("word", "task") if d.isocalendar().week % 2 else ("task", "word"); pool = cand[fmt][a] + cand[fmt][b]
        else: pool = cand[fmt]
        pick = next((c for c in pool if fresh(fmt, c[0], d) and not problems(c[1], banned)), None)
        if not pick: continue                                                                    # nothing fit to post: the slot stays empty
        item = {"date": d.isoformat(), "due": f"{d.isoformat()}T{hour + (2 if fmt == 'score' else 0):02d}:00:00.000Z", "format": fmt, "key": pick[0], "text": pick[1], "card": pick[2], "alt": pick[3]}
        if fmt == "score": item["value"] = D["metrics"]["other"]["new_word_meanings_established"]
        out.append(item); hist.append(item)
    return out


def record(item, post_id=None):
    r = {k: item[k] for k in ("date", "format", "key") if k in item}
    if "value" in item: r["value"] = item["value"]
    if post_id: r["post_id"] = post_id
    return r


def png(image):
    b = io.BytesIO(); image.save(b, "PNG", optimize=True); return b.getvalue()


def send(items, client, handle, history, now=None, save=None):
    """Schedule each post in Buffer and record it. The record is saved after every post, so a failure part-way never causes a repeat."""
    if PAUSED.exists(): print("social/PAUSED exists: nothing sent."); return []
    now = now or dt.datetime.now(dt.timezone.utc); done = []
    org, channel = client.channel(handle)
    for it in items:
        if dt.datetime.fromisoformat(it["due"].replace("Z", "+00:00")) <= now: print("skipped, time has passed:", it["date"], it["format"]); continue
        asset = client.upload(org, f"{it['format']}-{it['date']}.png", png(it["card"]())) if it["card"] else None
        pid = client.schedule(channel, it["text"], it["due"], asset, it["alt"])
        history.append(record(it, pid)); done.append(it)
        if save: save(history)
        print("scheduled", it["due"], it["format"], it["key"], pid)
    return done


def next_monday(today): return today + dt.timedelta(days=(7 - today.weekday()) % 7 or 7)


DRAFTS, SENT = HERE / "drafts/campaign.json", HERE / "drafts/sent.json"


def drafts(client, handle, items=None, sent=None, save=None):
    """Written drafts go to Buffer as drafts, never scheduled. Each id goes once; a refusal stops the run and is not retried."""
    from buffer import BufferError
    items = json.loads(DRAFTS.read_text(encoding="utf-8")) if items is None else items
    sent = json.loads(SENT.read_text(encoding="utf-8")) if sent is None else sent
    save = save or (lambda s: SENT.write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8"))
    for it in items:
        bad = [t for t in it["texts"] if T.weight(t) > T.LIMIT or "\u2014" in t]
        if bad: print(f"{it['id']}: a text is too long or has an em dash, left out"); continue
    todo = [it for it in items if it["id"] not in sent and all(T.weight(t) <= T.LIMIT and "\u2014" not in t for t in it["texts"])]
    if not todo: print("No new drafts."); return 0
    _, channel = client.channel(handle)
    for it in todo:
        try: sent[it["id"]] = client.draft(channel, it["texts"])
        except BufferError as e: print(f"{it['id']}: Buffer refused, stopping: {e}"); save(sent); return 1
        save(sent); print(f"{it['id']}: draft in Buffer ({len(it['texts'])} post(s))")
    return 0


def publish(client, handle, ident, items=None, sent=None, save=None):
    """One approved item goes out now. It is marked before the call, so an unclear answer is never followed by a second try."""
    from buffer import BufferError
    items = json.loads(DRAFTS.read_text(encoding="utf-8")) if items is None else items
    sent = json.loads(SENT.read_text(encoding="utf-8")) if sent is None else sent
    save = save or (lambda s: SENT.write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8"))
    it = next((i for i in items if i["id"] == ident), None); mark = ident + ":published"
    if not it: print(f"no item {ident}"); return 1
    if mark in sent: print(f"{ident} was already sent for publishing: nothing done."); return 0
    _, channel = client.channel(handle)
    sent[mark] = "unconfirmed"; save(sent)
    try: sent[mark] = client.draft(channel, it["texts"], now=True)
    except BufferError as e: print(f"{ident}: not confirmed, will not retry: {e}"); return 1
    save(sent); print(f"{ident}: published through Buffer ({len(it['texts'])} post(s))")
    old = sent.get(ident)
    if old:
        try: client.delete(old); sent[ident] = "draft removed after publishing"; save(sent); print("its draft was removed")
        except BufferError as e: print(f"its draft is still in Buffer, remove it by hand: {e}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--send", action="store_true", help="schedule in Buffer (default is a dry run)")
    ap.add_argument("--check", action="store_true", help="only look up the X channel in Buffer; reads, never writes")
    ap.add_argument("--drafts", action="store_true", help="put the written drafts of social/drafts/campaign.json in Buffer as drafts, each once")
    ap.add_argument("--publish", metavar="ID", help="publish one approved item of social/drafts/campaign.json now, once, and remove its draft")
    ap.add_argument("--weeks", type=int, help="weeks to build (default 4 for a dry run, 1 with --send)")
    ap.add_argument("--start", help="first day, YYYY-MM-DD (default: next Monday)")
    ap.add_argument("--out", default=str(HERE / "out"), help="where a dry run writes the cards")
    a = ap.parse_args(argv)
    cfg = config()
    if a.check:
        key = os.environ.get("BUFFER_API_KEY", "")
        if not key: print("BUFFER_API_KEY is not set: nothing checked."); return 1
        from buffer import Buffer, BufferError
        try: Buffer(key).channel(cfg["handle"])
        except BufferError as e: print(f"Buffer check failed: {e}"); return 1
        print(f"Buffer check passed: the key works and the X channel @{cfg['handle']} is connected and usable. Nothing was sent."); return 0
    if a.drafts:
        key = os.environ.get("BUFFER_API_KEY", "")
        if not key: print("BUFFER_API_KEY is not set: nothing sent."); return 1
        from buffer import Buffer
        return drafts(Buffer(key), cfg["handle"])
    if a.publish:
        key = os.environ.get("BUFFER_API_KEY", "")
        if not key: print("BUFFER_API_KEY is not set: nothing sent."); return 1
        from buffer import Buffer
        return publish(Buffer(key), cfg["handle"], a.publish)
    start = day(a.start) if a.start else next_monday(dt.date.today()); weeks = a.weeks or (1 if a.send else 4)
    D = B.load(); history = read_history(); items = plan(D, history, start, weeks, cfg["hour_utc"])
    if a.send:
        key = os.environ.get("BUFFER_API_KEY", "")
        if not key: print("BUFFER_API_KEY is not set: nothing sent."); return 0
        from buffer import Buffer
        send(items, Buffer(key), cfg["handle"], history, save=lambda h: HISTORY.write_text(json.dumps(h, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"))
        return 0
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    print(f"DRY RUN, nothing sent. {len(items)} posts from {start} for {weeks} week(s), to @{cfg['handle']}." + ("  social/PAUSED exists." if PAUSED.exists() else ""))
    for it in items:
        f = ""
        if it["card"]: p = out / f"{it['date']}-{it['format']}.png"; p.write_bytes(png(it["card"]())); f = f"  card: {p}"
        print(f"\n--- {dt.date.fromisoformat(it['date']).strftime('%a %d %b %Y')} {it['due'][11:16]} UTC · {it['format']} · {it['key']} · {T.weight(it['text'])} of {T.LIMIT}{f}\n{it['text']}")
        if it["alt"]: print(f"[alt] {it['alt']}")
    return 0


if __name__ == "__main__": sys.exit(main())
