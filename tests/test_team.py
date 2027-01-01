from research_team import library
from research_team.team import find_problems, problem_of

ASK = "What did the programmes of Alderwick and Glenhollow cost?"


def test_the_work_is_split_and_comes_back_together(team, audit):
    label, quote = audit
    notes = {
        "cost of Alderwick": ([("It cost 15.6 million pounds.", label, quote)], ""),
        "cost of Glenhollow": ([], "the final cost of Glenhollow"),
    }
    out, model = team(ASK, [list(notes)], notes, [f"Alderwick cost 15.6 million pounds [{label}]."])
    assert {n["goal"] for n in out["notes"]} == set(notes)
    assert out["gaps"] == ["the final cost of Glenhollow"]
    assert out["problems"] == []
    written = model.seen[-1][1]
    assert "15.6" in written and "did not find" in written


def test_a_researcher_sees_only_their_own_task(team, audit):
    notes = {"cost of Alderwick": ([], "x"), "cost of Glenhollow": ([], "x")}
    _, model = team(ASK, [list(notes)], notes, ["Not known."])
    for kind, text in model.seen:
        if kind == "Notes":
            assert ASK not in text and not ("Alderwick" in text.split("\n")[0] and "Glenhollow" in text[:40])


def test_an_invented_quote_never_reaches_the_writer(team, audit):
    label, quote = audit
    bad = ("It cost 9 million pounds.", label, "The final cost was 9 million pounds.")
    good = ("It cost 15.6 million pounds.", label, quote)
    notes = {"cost": ([bad, good], "")}
    out, model = team(ASK, [["cost"]], notes, [f"15.6 [{label}]"])
    assert [b["why"] for b in out["bad"]] == ["the quote is not in the document"]
    assert "9 million" not in model.seen[-1][1]


def test_without_the_check_the_invented_quote_gets_through(team, audit):
    bad = ("It cost 9 million pounds.", audit[0], "The final cost was 9 million pounds.")
    out, model = team(ASK, [["cost"]], {"cost": ([bad], "")}, ["9 million"], verify=False)
    assert "9 million" in model.seen[-1][1] and out["bad"] == []


def test_the_lead_can_send_the_team_again(team, audit):
    label, quote = audit
    notes = {"who": ([], "the town"), "cost": ([("It cost 15.6 million pounds.", label, quote)], "")}
    out, _ = team(ASK, [["who"], ["cost"]], notes, [f"15.6 [{label}]"])
    assert [p["node"] for p in out["path"]].count("plan") == 2
    assert out["gaps"] == []  # the first gap was sent out again and is closed


def test_a_finished_job_is_not_done_twice(team, audit):
    label, quote = audit
    notes = {"cost": ([("It cost 15.6 million pounds.", label, quote)], "None.")}
    out, _ = team(ASK, [["cost"], ["cost"]], notes, [f"15.6 [{label}]"])
    assert [p["node"] for p in out["path"]].count("plan") == 1 and out["gaps"] == []


def test_the_lead_never_sends_it_a_third_time(team):
    out, _ = team(ASK, [["a"], ["b"], ["c"]], {}, ["Not known."])
    assert [n["goal"] for n in out["notes"]] == ["a", "b"]


def test_an_empty_plan_becomes_one_task(team):
    out, _ = team(ASK, [[]], {}, ["Not known."])
    assert out["notes"][0]["goal"] == ASK


def test_a_bad_report_gets_one_second_chance(team, audit):
    label, quote = audit
    notes = {"cost": ([("It cost 15.6 million pounds.", label, quote)], "")}
    out, model = team(ASK, [["cost"]], notes, ["It cost 17 [D99].", f"It cost 15.6 [{label}]."])
    assert out["report"].startswith("It cost 15.6") and out["problems"] == []
    assert "17" in model.seen[-1][1] and "D99" in model.seen[-1][1]


def test_every_corrupted_finding_is_caught(audit):
    label, quote = audit
    docs = library.documents()
    assert problem_of({"claim": "15.6 million", "source": label, "quote": quote}, docs) == ""
    other = next(d for d in docs if d != label)
    for change in (
        {"source": "D999"},
        {"source": other},
        {"quote": quote.replace("15.6", "16.5")},
        {"quote": "cost"},
        {"claim": "It cost 16.5 million pounds."},
    ):
        good = {"claim": "It cost 15.6 million pounds.", "source": label, "quote": quote}
        assert problem_of(good | change, docs), change


def test_numbers_in_the_report_must_come_from_the_findings():
    good = [{"claim": "It cost 15.6 million.", "source": "D07", "quote": "cost 15.6 million"}]
    assert find_problems("It cost 15.6 million [D07].", good, "cost?") == []
    assert find_problems("It cost 15.9 million [D07].", good, "cost?")
    assert find_problems("It cost 15.6 million.", good, "cost?") == ["no source labels"]
