"""The sealed test of test.py with one repair. Plan: prereg/2026-12-29_slots.md and prereg/2026-12-29_slots_2.md.

test.py crashed before it computed anything: a formula word with a lost sign ('te.rikelowi') came back from
slotlib.ident as an established word and has no lexicon entry. The slot lists already leave out every word with
a lost sign (slotlib.occurrences); the count of established word types now does the same. Nothing else differs.
    board/run.sh .venv/bin/python experiments/slots/test_v2.py control
    board/run.sh .venv/bin/python experiments/slots/test_v2.py heldout
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import slotlib, test
test.ident = lambda form, *a, **k: ("", "damaged", "", "") if "." in form else slotlib.ident(form, *a, **k)
if __name__ == "__main__": {"control": test.control, "heldout": test.heldout, "check": lambda: print("loads")}[sys.argv[1]]()
