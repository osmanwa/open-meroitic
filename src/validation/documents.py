"""DISCOVERIES.md and REJECTED_HYPOTHESES.md are printed from the registry so that they cannot drift from it."""
from src.base import RES
from src.validation.registry import R
from src.validation.claims import LEAD
def block(c): return f"### {c['id']}. {c['claim']}\n\n- **Class:** {c['class']}. **Status:** {c['status']}\n- **Is it new?** {c['novelty']}\n- **Evidence:** {c['evidence']}\n- **Against it:** {c['counterevidence']}\n- **Rests on:** {c['depends_on'].replace('DATA:', '').replace(';', '; ')}\n- **Reproduce:** `{c['script']}`\n"
def main():
    g = lambda ks: "\n".join(block(c) for c in R if c["class"] in ks)
    (RES / "DISCOVERIES.md").write_text(f"# Findings\n\n{LEAD}\n\nNo finding reached class C (new, with several independent lines of evidence). C13 and C14 are the closest and stand at class D.\n\n## Known results, now measured (class B)\n\n{g('B')}\n## Possibly new, weak (class D)\n\n{g('D')}\n## Observation only (class E)\n\n{g('E')}", encoding="utf-8")
    (RES / "REJECTED_HYPOTHESES.md").write_text(f"# Rejected hypotheses\n\nKept so that nobody has to try them again.\n\n{g('X')}", encoding="utf-8")
if __name__ == "__main__": main()
