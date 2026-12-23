import csv, json, pytest
from src.base import DATA, REP
from src.validation.registry import R, check
from src.linguistics.verbs import parse
def test_no_speculation_supports_speculation(): assert check() == []
def test_every_claim_names_evidence_against_and_script():
    from src.base import ROOT
    for r in R: assert r["evidence"] and r["counterevidence"] and (ROOT / r["script"]).exists(), r["id"]
def test_nothing_claimed_as_established_by_this_study(): assert not [r for r in R if r["class"] in "AC"]
def test_numbers_in_claims_match_reports():
    j = lambda n: json.load(open(REP / f"{n}.json")); c = {r["id"]: r for r in R}; k = j("k_loss")["texts_h_x_vs_r_l"]
    assert f"{k[0][0]} of {sum(k[0])}" in c["C02"]["evidence"] and f"{k[1][0]} of {sum(k[1])}" in c["C02"]["evidence"]
    p = j("plural_recipients"); a, b = p["several_deceased"], p["one_deceased"]; assert f"{a['with_b']} of {sum(a.values())}" in c["C03"]["evidence"] and f"{b['with_b']} of {sum(b.values())}" in c["C03"]["evidence"]
    r = j("names_gender")["affixes"][0]; assert f"{r[2]} of {r[3]} mothers against {r[4]} of {r[5]} fathers" in c["C04"]["evidence"]
    s = j("slots")["place_rule_known"]; assert f"{s[0]} of {s[1]}" in c["C08"]["evidence"]
    q = j("categories"); assert f"{100*q['accuracy'][0]:.0f}% right" in c["C07"]["evidence"]
    g = j("extras")["by_genre"]; assert all(f"{100*v['accuracy']:.0f}% against {100*v['majority']:.0f}%" in c["C07"]["counterevidence"] for v in g.values())
@pytest.mark.parametrize("w,seg", [("psihte", "psi-h-(k)-te"), ("psixrkete", "psi-xr-ke-te"), ("psohebxekete", "pso-he-bxe-ke-te")])
def test_verb_parser(w, seg): assert parse(w)["seg"] == seg
def test_parser_leaves_other_words_alone(): assert parse("yetmdelowi") is None
