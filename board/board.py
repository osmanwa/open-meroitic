#!/usr/bin/env python3
"""Shared task board for the agent team. State is board/board.json; a file lock makes it safe for
several agents at once. Standard library only.
Adapted from board/board.py in Open Indus (HarshInvader/open-indus, MIT licence).

Run from the repository root:
  python3 -I board/board.py list [--all]           open and claimed tasks (or all of them)
  python3 -I board/board.py show ID                the full task
  python3 -I board/board.py add --title T --milestone M --body B [--needs N] [--done-when D]
                                [--parent ID] [--deps 3,4] [--prio N] [--by NAME]
  python3 -I board/board.py claim NAME [ID]        claim ID, or the best open task whose
                                                   dependencies are done; the first claim wins
  python3 -I board/board.py done ID --agent NAME --verdict V --path P --summary S
        V is one of: positive, negative, untestable, data, tool, mixed
  python3 -I board/board.py release ID --agent NAME --why W    give a task back
  python3 -I board/board.py note NAME "text"       post to the notes
  python3 -I board/board.py notes [N]              the last N notes (default 30)
  python3 -I board/board.py landed                 the log of finished work
"""
import argparse, contextlib, json, os, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.environ.get("BOARD_FILE") or os.path.join(HERE, "board.json")
VERDICTS = ("positive", "negative", "untestable", "data", "tool", "mixed")
EMPTY = {"milestones": {}, "next_id": 1, "tasks": [], "notes": [], "landed": []}


@contextlib.contextmanager
def board(write=True):
    """Hold the lock, hand out the state, save it on the way out if `write`."""
    lock = open(STATE + ".lock", "a+")
    try:
        try:
            import fcntl; fcntl.flock(lock, fcntl.LOCK_EX)
        except ImportError:                                   # Windows
            import msvcrt; lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        b = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else json.loads(json.dumps(EMPTY))
        yield b
        if write:
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(STATE), suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8") as f: json.dump(b, f, ensure_ascii=False, indent=1); f.write("\n")
            os.replace(tmp, STATE)
    finally:
        lock.close()


def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def task(b, i):
    t = next((t for t in b["tasks"] if t["id"] == i), None)
    if t is None: sys.exit(f"no task {i}")
    return t
def ready(b, t): return t["status"] == "open" and all(task(b, d)["status"] == "done" for d in t["deps"])
def line(t): return f"{t['id']:>3}  {t['milestone']:<3} p{t['prio']}  {t['status']:<7} {(t['owner'] or '-'):<12} {t['title']}"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Shared task board."); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list"); p.add_argument("--all", action="store_true")
    p = sub.add_parser("show"); p.add_argument("id", type=int)
    p = sub.add_parser("add"); p.add_argument("--title", required=True); p.add_argument("--body", default=""); p.add_argument("--needs", default=""); p.add_argument("--done-when", default="")
    p.add_argument("--milestone"); p.add_argument("--parent", type=int); p.add_argument("--deps", default=""); p.add_argument("--prio", type=int, default=5); p.add_argument("--by", default="")
    p = sub.add_parser("claim"); p.add_argument("name"); p.add_argument("id", type=int, nargs="?")
    p = sub.add_parser("done"); p.add_argument("id", type=int); p.add_argument("--agent", required=True); p.add_argument("--verdict", required=True, choices=VERDICTS); p.add_argument("--path", required=True); p.add_argument("--summary", required=True)
    p = sub.add_parser("release"); p.add_argument("id", type=int); p.add_argument("--agent", required=True); p.add_argument("--why", required=True)
    p = sub.add_parser("note"); p.add_argument("name"); p.add_argument("text")
    p = sub.add_parser("notes"); p.add_argument("n", type=int, nargs="?", default=30)
    sub.add_parser("landed")
    a = ap.parse_args(argv)

    if a.cmd == "list":
        with board(False) as b:
            for m, text in b["milestones"].items(): print(f"{m}  {text}")
            print()
            for t in sorted(b["tasks"], key=lambda t: (t["milestone"], t["prio"], t["id"])):
                if a.all or t["status"] != "done": print(line(t) + ("" if t["status"] != "open" or ready(b, t) else "  (waits for " + ",".join(map(str, t["deps"])) + ")"))
    elif a.cmd == "show":
        with board(False) as b:
            t = task(b, a.id); print(line(t)); print()
            for k in ("body", "needs", "done_when"):
                if t[k]: print(f"{k.replace('_', ' ')}: {t[k]}\n")
            print(f"parent: {t['parent']}  deps: {t['deps']}  added by: {t['created_by'] or '-'} {t['created']}")
            for l in b["landed"]:
                if l["task"] == t["id"]: print(f"landed {l['time']} by {l['agent']}: {l['verdict']}. {l['summary']} ({l['path']})")
    elif a.cmd == "add":
        with board() as b:
            parent = task(b, a.parent) if a.parent else None
            m = a.milestone or (parent and parent["milestone"])
            if m not in b["milestones"]: sys.exit(f"give --milestone, one of: {', '.join(b['milestones'])}")
            deps = [int(x) for x in a.deps.split(",") if x.strip()]
            for d in deps: task(b, d)
            t = {"id": b["next_id"], "milestone": m, "title": a.title, "body": a.body, "needs": a.needs, "done_when": a.done_when, "parent": a.parent, "deps": deps, "prio": a.prio,
                 "status": "open", "owner": None, "created_by": a.by, "created": now(), "claimed": None, "finished": None}
            b["tasks"].append(t); b["next_id"] += 1; print(f"added {t['id']}")
    elif a.cmd == "claim":
        with board() as b:
            if a.id is not None:
                t = task(b, a.id)
                if not ready(b, t): print("NOTHING: task " + (f"is {t['status']}" + (f" by {t['owner']}" if t["owner"] else "") if t["status"] != "open" else "waits for its dependencies")); return 1
            else:
                r = sorted((t for t in b["tasks"] if ready(b, t)), key=lambda t: (t["prio"], t["id"]))
                if not r: print("NOTHING: no task is ready. Add one under a milestone and claim it."); return 1
                t = r[0]
            t.update(status="claimed", owner=a.name, claimed=now()); print(f"claimed {t['id']}: {t['title']}")
    elif a.cmd == "done":
        with board() as b:
            t = task(b, a.id)
            if t["status"] == "done": sys.exit(f"task {a.id} is already done")
            if t["owner"] not in (None, a.agent): sys.exit(f"task {a.id} is claimed by {t['owner']}")
            t.update(status="done", owner=a.agent, finished=now())
            b["landed"].append({"time": now(), "task": t["id"], "agent": a.agent, "verdict": a.verdict, "path": a.path, "summary": a.summary}); print(f"landed {t['id']} ({a.verdict})")
    elif a.cmd == "release":
        with board() as b:
            t = task(b, a.id)
            if t["status"] != "claimed" or t["owner"] != a.agent: sys.exit(f"task {a.id} is not claimed by {a.agent}")
            t.update(status="open", owner=None, claimed=None); b["notes"].append({"time": now(), "agent": a.agent, "text": f"released {a.id}: {a.why}"}); print(f"released {a.id}")
    elif a.cmd == "note":
        with board() as b: b["notes"].append({"time": now(), "agent": a.name, "text": a.text}); print("noted")
    elif a.cmd == "notes":
        with board(False) as b:
            for n in b["notes"][-a.n:]: print(f"{n['time']}  {n['agent']}: {n['text']}")
    elif a.cmd == "landed":
        with board(False) as b:
            for l in b["landed"]: print(f"{l['time']}  #{l['task']} {l['agent']}  {l['verdict']}: {l['summary']}  ({l['path']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
