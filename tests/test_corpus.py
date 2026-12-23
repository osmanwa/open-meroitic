import json, subprocess, pandas as pd, pytest
from src.base import ROOT, DATA, jl, inscriptions
from src.preprocessing.corpus import core, people, DROP
P = pd.read_parquet(DATA / "normalized_corpus.parquet"); T = pd.read_parquet(DATA / "tokens.parquet")
def test_published_corpus_untouched():
    out = subprocess.run(["git", "-C", str(ROOT), "diff", "--stat", "main", "--", "data/inscriptions.jsonl", "data/glosses.jsonl", "data/lexicon.tsv", "data/manual.json", "data/stats.json"], capture_output=True, text=True).stdout
    assert out == ""
def test_773_unique(): assert len(P) == 773 == P.id.nunique()
def test_missing_metadata_is_explicit():
    for c in ("rem", "location", "site", "object", "genre", "date", "relative_date"): assert (P[c] != "").all() and P[c].notna().all()
def test_source_text_is_verbatim():
    src = {r["id"]: r["text"] for r in jl(DATA / "inscriptions.jsonl")}; assert all(src[r.id] == r.source_text for r in P.itertuples())
def test_damage_uncertainty_and_unknown_kept_apart():
    assert (T.damaged == T.form.str.contains(".", regex=False)).all(); assert (T.uncertain_reading == T.form.str.contains("?", regex=False)).all()
    assert not (T.unknown_meaning & T["class"].isin(["A", "B"]) & (T.kind != "blessing verb")).any()
def test_core_has_no_machine_readings_or_duplicates():
    C = core(); assert all(r["quality"] != "ocr" and r["id"] not in DROP for r in C); assert len(C) == 393
def test_every_layer_file_exists():
    for k in ("established", "reconstructed", "experimental"): assert {p.stem for p in (ROOT / "translations" / k).glob("*.md")} == set(P.id)
def test_machine_readings_get_no_experimental_reading():
    assert P[P.quality == "ocr"].experimental.str.startswith("Withheld").all() and (P[P.quality == "ocr"].natural_english == "").all()
def test_class_b_words_have_a_citation():
    b = T[(T["class"] == "B") & (T.kind != "blessing verb") & (T.meaning != "")]; assert (b.citation != "").all()
def test_is_a_woman_is_not_a_person():
    C = {r["id"]: r for r in core()}
    for i in ("REM_0087", "REM_0261", "REM_0297"): assert ["kdi"] not in [[x.lower() for x in p["name"]] for p in people(C[i])]
def test_royal_stela_is_not_funerary(): assert next(r for r in inscriptions() if r["id"] == "REM_0407")["kind"].startswith("royal")
