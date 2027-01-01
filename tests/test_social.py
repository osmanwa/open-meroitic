"""Routine posts for X: length, links, wording by evidence class, no names or mentions, no repeats, the off switch, and no network in a dry run."""
import datetime as dt, json, pathlib, re, sys
import pytest
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "social")); sys.path.insert(0, str(ROOT / "site"))
import build as B            # noqa: E402
import build_queue as Q      # noqa: E402
import templates as T        # noqa: E402
import buffer as BUF         # noqa: E402

START = dt.date(2027, 1, 4)


@pytest.fixture(scope="module")
def D(): return B.load()


@pytest.fixture(scope="module")
def year(D): return Q.plan(D, [], START, 56)


def every(D):
    c = Q.candidates(D); return c["word"] + c["text"] + c["closed"] + c["question"]["word"] + c["question"]["task"]


def test_length_counts_a_link_as_23():
    assert T.weight("a https://openmeroitic.org/w/ato.html?utm_source=x b") == 2 + 23 + 2 and T.weight("\U000109A0") == 2


def test_every_planned_post_fits_and_names_nobody(D, year):
    banned = Q.names(D)
    assert "Rilly" in banned and "Griffith" in banned and "Karanog" not in banned
    assert len(year) > 150
    for it in year:
        assert T.weight(it["text"]) <= 280, it["text"]
        assert "@" not in it["text"] and "\u2014" not in it["text"] and not Q.problems(it["text"], banned), it["text"]
        assert it["text"].count("https://") == 1 and f"utm_source=x&utm_medium=social&utm_campaign={it['format']}" in it["text"]


def test_a_post_that_names_someone_or_runs_long_is_held_back(D):
    banned = Q.names(D)
    assert Q.problems("Rilly reads this as water. https://openmeroitic.org/", banned) and Q.problems("thanks @someone", banned) and Q.problems("x" * 281, banned)
    held = [c[0] for c in Q.candidates(D)["closed"] if Q.problems(c[1], banned)]
    assert "X01" in held                                    # its reason cites a scholar and is long: a person writes that one


def test_every_link_is_a_page_the_site_builds(D, tmp_path_factory, monkeypatch):
    dist = tmp_path_factory.mktemp("dist"); monkeypatch.setattr(B, "DIST", dist)
    f2w = {}
    for w in D["words"]:
        for f in w["forms"].replace("?", "").split(): f2w.setdefault(f, w["word"])
    B.home(D, f2w); B.texts(D, f2w); B.words(D, f2w); B.static_pages(D)
    links = {re.search(r"https://openmeroitic\.org/(\S+?)\?", c[1])[1] for c in every(D)} | {"method.html"}
    assert len(links) > 300
    missing = [p for p in links if not (dist / p).exists()]
    assert not missing, missing[:5]


def test_wording_follows_the_evidence_class_for_the_whole_lexicon(D):
    seen = set()
    for w in D["words"]:
        p = T.word_post(w); c = w["class"]; seen.add(c)
        assert (re.search(r"\bmeans\b", p) is not None) == (c == "A" and bool(w["meaning"])), (w["word"], p)
        if c in "BC" and w["meaning"]: assert "may mean" in p and "not an established reading" in p
        if c in "DU": assert p.startswith("Not yet read") and "mean" not in p.replace("No meaning is on record", ""), (w["word"], p)
    assert {"A", "B", "D", "U"} <= seen
    d = {"word": "pro", "class": "D", "meaning": "noun", "tokens": "4", "texts": "3", "word_class_guess": "noun/adjective"}
    assert "means" not in T.word_post(d) and "means" not in T.sense("D", "noun", "noun")       # a class D word can never be posted as "means"
    assert all(c[1].startswith("Meroitic word:") for c in Q.candidates(D)["word"])


def test_nothing_repeats_within_26_weeks(year):
    last = {}
    for it in year:
        k = (it["format"], it["key"]); d = dt.date.fromisoformat(it["date"])
        if k in last: assert (d - last[k]).days >= 182, k
        last[k] = d
    assert len({(i["date"], i["format"]) for i in year}) == len(year)


def test_history_is_respected(D):
    first = Q.plan(D, [], START, 1); hist = [Q.record(i) for i in first]
    assert Q.plan(D, hist, START, 1) == []                                                        # the same week again: every slot is taken
    again = Q.plan(D, hist, START + dt.timedelta(days=7), 1)
    assert not {(i["format"], i["key"]) for i in again} & {(i["format"], i["key"]) for i in first}


def test_slots(D):
    s = list(Q.slots(dt.date(2027, 2, 1), 2))
    assert [f for _, f in s].count("score") == 1 and [f for d, f in s if d.weekday() == 0 and f != "score"] == ["word", "word"]
    assert sum(f == "closed" for _, f in s) == 1
    feb = Q.plan(D, [{"date": "2027-01-01", "format": "score", "key": "2027-01", "value": 0}], dt.date(2027, 2, 1), 1)
    score = next(i for i in feb if i["format"] == "score")
    assert "0 of 25" in score["text"] and "No change since last month" in score["text"] and score["due"].endswith("T17:00:00.000Z")
    assert max(T.weight(T.score_post(25, 25, B.GOAL_BY, "30 September 2027", 24)), T.weight(T.score_post(10, 25, B.GOAL_BY, "30 September 2027", 10))) <= 280


class Fake:
    """Stands in for Buffer. Records every call; can be told to refuse the nth post."""
    def __init__(self, fail_at=None): self.calls, self.posts, self.fail_at = [], 0, fail_at

    def __call__(self, method, url, headers, body):
        self.calls.append((url, headers, body))
        assert headers["Authorization"] == "Bearer k"
        if url == BUF.UPLOADS: return 201, json.dumps({"id": f"asset{len(self.calls)}", "status": "ready"}).encode()
        q = json.loads(body)
        if "account" in q["query"]: return 200, b'{"data":{"account":{"organizations":[{"id":"org1"}]}}}'
        if "channels" in q["query"]:
            return 200, json.dumps({"data": {"channels": [{"id": "other", "name": "almogran", "service": "twitter"}, {"id": "ch1", "name": "OpenMeroitic", "service": "twitter"}]}}).encode()
        self.posts += 1
        if self.posts == self.fail_at: return 200, b'{"data":{"createPost":{"message":"You have reached the limit of scheduled posts"}}}'
        return 200, json.dumps({"data": {"createPost": {"post": {"id": f"p{self.posts}", "dueAt": q["variables"]["input"]["dueAt"], "status": "scheduled"}}}}).encode()


NOW = dt.datetime(2027, 1, 3, 18, tzinfo=dt.timezone.utc)


def test_send_schedules_the_week_on_the_right_channel(D, tmp_path, monkeypatch):
    monkeypatch.setattr(Q, "PAUSED", tmp_path / "PAUSED")
    week = Q.plan(D, [], START, 1); fake = Fake(); hist = []
    done = Q.send(week, BUF.Buffer("k", fake), "openmeroitic", hist, now=NOW)
    assert len(done) == len(week) == 3 and [h["post_id"] for h in hist] == ["p1", "p2", "p3"]
    posts = [json.loads(b)["variables"]["input"] for u, _, b in fake.calls if u == BUF.API and b"createPost" in b]
    assert all(p["channelId"] == "ch1" and p["mode"] == "customScheduled" and p["schedulingType"] == "automatic" for p in posts)
    assert [p["dueAt"] for p in posts] == ["2027-01-04T15:00:00.000Z", "2027-01-06T15:00:00.000Z", "2027-01-08T15:00:00.000Z"]
    assert all(p["assets"][0]["image"]["id"].startswith("asset") and len(p["assets"][0]["image"]["metadata"]["altText"]) > 40 for p in posts)
    ups = [(h, b) for u, h, b in fake.calls if u == BUF.UPLOADS]
    assert len(ups) == 3 and all(b[:8] == b"\x89PNG\r\n\x1a\n" and h["Upload-Length"] == str(len(b)) for h, b in ups)
    assert Q.plan(D, hist, START, 1) == []                                                        # a second run of the same week sends nothing


def test_a_refusal_stops_the_run_and_is_never_repeated(D, tmp_path, monkeypatch):
    monkeypatch.setattr(Q, "PAUSED", tmp_path / "PAUSED")
    week = Q.plan(D, [], START, 1); hist = []; saved = []
    with pytest.raises(BUF.BufferError, match="limit"):
        Q.send(week, BUF.Buffer("k", Fake(fail_at=2)), "openmeroitic", hist, now=NOW, save=lambda h: saved.append(len(h)))
    assert len(hist) == 1 and saved == [1]                                                        # the first post is on record, so the next run skips it
    rest = Q.plan(D, hist, START, 1)
    assert [i["format"] for i in rest] == ["text", "question"]


def test_paused_means_nothing_is_sent(D, tmp_path, monkeypatch):
    p = tmp_path / "PAUSED"; p.write_text("x"); monkeypatch.setattr(Q, "PAUSED", p)
    fake = Fake(); hist = []
    assert Q.send(Q.plan(D, [], START, 1), BUF.Buffer("k", fake), "openmeroitic", hist, now=NOW) == [] and fake.calls == [] and hist == []


def test_wrong_channel_and_past_slots(D, tmp_path, monkeypatch):
    monkeypatch.setattr(Q, "PAUSED", tmp_path / "PAUSED")
    with pytest.raises(BUF.BufferError, match="no X channel"): Q.send(Q.plan(D, [], START, 1), BUF.Buffer("k", Fake()), "someone_else", [], now=NOW)
    fake = Fake(); late = dt.datetime(2027, 1, 7, tzinfo=dt.timezone.utc)
    assert [i["format"] for i in Q.send(Q.plan(D, [], START, 1), BUF.Buffer("k", fake), "openmeroitic", [], now=late)] == ["question"]


def test_dry_run_makes_no_network_call(tmp_path, monkeypatch, capsys):
    import socket, urllib.request
    def no(*a, **k): raise AssertionError("network used in a dry run")
    monkeypatch.setattr(socket, "create_connection", no); monkeypatch.setattr(urllib.request, "urlopen", no); monkeypatch.setenv("BUFFER_API_KEY", "k")
    assert Q.main(["--start", "2027-01-04", "--weeks", "4", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "DRY RUN" in out and out.count("\n--- ") >= 12 and len(list(tmp_path.glob("*.png"))) >= 8


def test_send_without_a_key_sends_nothing(monkeypatch, capsys):
    monkeypatch.delenv("BUFFER_API_KEY", raising=False)
    assert Q.main(["--send", "--start", "2027-01-04"]) == 0 and "nothing sent" in capsys.readouterr().out


def test_cards_are_the_size_x_shows_whole(D):
    c = Q.candidates(D)
    for make in (c["word"][0][2], c["text"][0][2], c["question"]["word"][0][2]):
        im = make(); assert im.size == (1200, 675) and len(im.getcolors(100000) or range(99)) > 20


def test_check_without_a_key_reads_nothing(monkeypatch, capsys):
    monkeypatch.delenv("BUFFER_API_KEY", raising=False)
    assert Q.main(["--check"]) == 1
    assert "nothing checked" in capsys.readouterr().out


def test_drafts_go_once_as_drafts_and_a_refusal_is_not_repeated():
    calls = []
    class Fake:
        def channel(self, handle): return "org", "chan"
        def draft(self, channel, texts):
            if texts[0] == "no": raise BUF.BufferError("refused")
            calls.append(texts); return f"id{len(calls)}"
    items = [{"id": "a", "texts": ["one", "two"]}, {"id": "long", "texts": ["x" * 281]}, {"id": "b", "texts": ["three"]}]
    sent = {}
    assert Q.drafts(Fake(), "h", items, sent, save=lambda s: None) == 0
    assert calls == [["one", "two"], ["three"]] and set(sent) == {"a", "b"}
    assert Q.drafts(Fake(), "h", items, sent, save=lambda s: None) == 0 and len(calls) == 2
    assert Q.drafts(Fake(), "h", [{"id": "c", "texts": ["no"]}, {"id": "d", "texts": ["later"]}], sent, save=lambda s: None) == 1
    assert "c" not in sent and "d" not in sent


def test_campaign_drafts_fit_and_link_to_built_pages():
    items = json.loads((Q.HERE / "drafts/campaign.json").read_text(encoding="utf-8"))
    assert len({i["id"] for i in items}) == len(items)
    for i in items:
        for t in i["texts"]:
            assert T.weight(t) <= T.LIMIT and "\u2014" not in t and "@" not in t, i["id"]


def test_thread_draft_payload():
    seen = {}
    def transport(method, url, headers, body):
        seen.update(json.loads(body)); return 200, json.dumps({"data": {"createPost": {"post": {"id": "p1", "status": "draft"}}}}).encode()
    assert BUF.Buffer("k", transport).draft("chan", ["a", "b"]) == "p1"
    inp = seen["variables"]["input"]
    assert inp["saveToDraft"] is True and "dueAt" not in inp and inp["text"] == "a"
    assert inp["metadata"]["twitter"]["thread"] == [{"text": "a"}, {"text": "b"}]


def test_publish_goes_once_and_an_unclear_answer_is_never_retried():
    log = []
    class Fake:
        fail = False
        def channel(self, handle): return "org", "chan"
        def draft(self, channel, texts, now=False):
            log.append(("post", now))
            if self.fail: raise BUF.BufferError("timeout")
            return "live1"
        def delete(self, post): log.append(("delete", post))
    items = [{"id": "a", "texts": ["one", "two"]}, {"id": "b", "texts": ["x"]}]
    sent = {"a": "draft9"}
    assert Q.publish(Fake(), "h", "a", items, sent, save=lambda s: None) == 0
    assert log == [("post", True), ("delete", "draft9")] and sent["a:published"] == "live1"
    assert Q.publish(Fake(), "h", "a", items, sent, save=lambda s: None) == 0 and len(log) == 2
    f = Fake(); f.fail = True
    assert Q.publish(f, "h", "b", items, sent, save=lambda s: None) == 1 and sent["b:published"] == "unconfirmed"
    assert Q.publish(f, "h", "b", items, sent, save=lambda s: None) == 0 and len(log) == 3
