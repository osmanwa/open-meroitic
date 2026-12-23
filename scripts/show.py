"""usage: show.py REM_0001 ... : print the translation of these inscriptions"""
import sys
from common import *
G = {g["id"]: g for g in read_jsonl(DATA / "glosses.jsonl")}
T = {r["id"]: r for r in read_jsonl(DATA / "inscriptions.jsonl")}
for i in sys.argv[1:]:
    print(i, G[i]["quality"], "\n  X:", T[i]["text"][:600], "\n  T:", G[i]["translation"], "\n  G:", G[i]["best_guess"][:600])
