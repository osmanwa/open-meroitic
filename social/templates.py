"""Wording of the routine posts. Every post is a fixed template filled from committed data; nothing here is free text.

The verb follows the evidence class, as on the site: only class A "means". B and C "may mean". D and U are "not yet read".
"""
import re

BASE = "https://openmeroitic.org"
LIMIT, LINK = 280, 23            # X counts every link as 23 characters


def link(path, campaign):
    return f"{BASE}/{path}?utm_source=x&utm_medium=social&utm_campaign={campaign}"


def weight(text):
    """Length as X counts it: a link is 23, most Latin text 1 per character, everything else 2."""
    n = 0
    for ch in re.sub(r"https?://\S+", "\0", text):
        o = ord(ch)
        n += LINK if ch == "\0" else 1 if (o <= 4351 or 8192 <= o <= 8205 or 8208 <= o <= 8223 or 8242 <= o <= 8247) else 2
    return n


def plain(s):
    """Markdown emphasis and code marks out, spaces tidied."""
    return re.sub(r"\s+", " ", re.sub(r"[*`]", "", s)).strip()


def times(n): return "once" if int(n) == 1 else f"{n} times"
def in_texts(n): return "1 reliable text" if int(n) == 1 else f"{n} reliable texts"


def sense(cls, meaning, guess=""):
    """The one sentence that says what a word means, or that it is not read. The class decides the verb."""
    m = re.sub(r"\s*\(\?\)", "", meaning or "").strip()
    if cls == "A" and m: return f'It means "{m}". Established reading (class A).'
    if cls == "B" and m: return f'It may mean "{m}". A published proposal, not an established reading (class B).'
    if cls == "C" and m: return f'It may mean "{m}". A new proposal, not an established reading (class C).'
    if cls == "D" and guess: return f"Not yet read. Its place in the texts suggests a {guess.replace('/', ' or ')}. That is a guess, not a reading (class D)."
    return "Not yet read. No meaning is on record."


def word_post(w):
    """Any lexicon row. A and B words with a meaning get the word post; the rest get the open-question post."""
    k, c = w["word"], w["class"]
    count = f"{times(w['tokens'])} in {in_texts(w['texts'])}"
    if c in "ABC" and w["meaning"]:
        return f"Meroitic word: {k}\n{sense(c, w['meaning'])}\nFound {count}.\n{link(f'w/{slug(k)}.html', 'word')}"
    return (f"Not yet read: {k}\nIt is written {count}. {sense(c, '', w.get('word_class_guess', ''))[len('Not yet read. '):]}\n"
            f"Every occurrence is on its page. A proposed reading can be sent from there.\n{link(f'w/{slug(k)}.html', 'question')}")


def slug(w): return re.sub(r"[^a-z0-9]", "_", w)          # same as wslug() in site/build.py


def kind_of(t):
    k = t["genre"].split(" (")[0]
    if k in ("funerary", "non-funerary", "royal or temple"): return f"a {k} text"
    return f"a {k}" if k and k != "unknown" else "an inscription"


def text_post(t, breakdown):
    return (f"{t['id'].replace('_', ' ')}, {kind_of(t)} from {t['site']}.\n{breakdown}\n"
            f"Each word is marked as read, proposed or unknown:\n{link('t/' + t['id'] + '.html', 'text')}")


def task_post(t):
    return (f"Open task {t['id']}: {plain(t['title'])}\nFree to take. The board lists what it needs and when it counts as done.\n"
            f"{link('tracker.html', 'question')}")


def closed_post(r):
    """r: id, title, why. A route whose reason does not fit is not shortened: the queue leaves it for a person to write."""
    return f"Closed route {r['id']}. The idea: {plain(r['title'])}.\nWhy it was closed: {plain(r['why'])}\n{link('closed.html', 'closed')}"


def score_post(won, goal, by, month, before=None):
    change = "" if before is None else " No change since last month." if before == won else f" Last month it was {before}."
    return (f"Score, {month}: {won} of {goal} new Meroitic word meanings established. Goal: {goal} by {by}.{change}\n"
            f"A meaning counts only after a sealed prediction, a test on other texts, an outside check and a specialist's acceptance.\n"
            f"{link('method.html', 'score')}")
