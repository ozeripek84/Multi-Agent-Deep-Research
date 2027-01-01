from research_team import library
from research_team.team import Place, find_problems, left_out, problem_of

ASK = "What did the programmes of Alderwick and Glenhollow cost?"
BOTH = ["Alderwick", "Glenhollow"]
COST = "15.6 million pounds"


def test_code_makes_one_question_of_each_place_and_fact(team, audit):
    answers = {"cost: Alderwick": [(COST, *audit)]}
    out, model = team(ASK, BOTH, ["cost"], answers, [f"Alderwick cost {COST} [{audit[0]}]."])
    assert [n["goal"] for n in out["notes"]] == ["cost: Alderwick", "cost: Glenhollow"]
    assert out["gaps"] == ["cost: Glenhollow"] and out["problems"] == []
    written = model.seen[-1][1]
    assert "15.6" in written and "did not find" in written


def test_a_researcher_sees_only_their_own_question(team):
    _, model = team(ASK, BOTH, ["cost"], {}, ["Not known."])
    asked = [text for kind, text in model.seen if kind == "Answer"]
    assert asked and all(ASK not in text for text in asked)


def test_an_invented_quote_never_reaches_the_writer(team, audit):
    bad = ("9 million pounds", audit[0], "The final cost was 9 million pounds.")
    out, model = team(
        ASK, ["Alderwick"], ["cost"], {"cost: Alderwick": [bad, (COST, *audit)]}, [f"Alderwick 15.6 [{audit[0]}]"]
    )
    assert [b["why"] for b in out["bad"]] == ["the quote is not in the document"]
    assert "9 million" not in model.seen[-1][1] and "15.6" in model.seen[-1][1]


def test_without_the_check_the_invented_quote_gets_through(team, audit):
    bad = ("9 million pounds", audit[0], "The final cost was 9 million pounds.")
    out, model = team(ASK, ["Alderwick"], ["cost"], {"cost: Alderwick": [bad]}, ["9 million"], verify=False)
    assert "9 million" in model.seen[-1][1] and out["bad"] == []


def test_a_hidden_name_is_found_first(team, audit):
    place = Place(
        name="Alderwick",
        source=audit[0],
        quote="The audit office checked all invoices of the electric bus programme in Alderwick.",
    )
    out, _ = team(
        "What did the town with the audit pay?",
        [],
        ["cost"],
        {"cost: Alderwick": [(COST, *audit)]},
        [f"Alderwick, 15.6 [{audit[0]}]"],
        clue="the town with the audit",
        places=[place],
    )
    assert [p["node"] for p in out["path"]] == ["plan", "find", "research", "check", "write", "proofread"]
    assert [f["place"] for f in out["good"]] == ["Alderwick", "Alderwick"] and out["gaps"] == []


def test_no_name_found_means_nobody_is_sent_out(team):
    out, _ = team("What did it cost?", [], ["cost"], {}, ["Not known."], clue="the town on the moon")
    assert "notes" not in out or out["notes"] == []
    assert out["gaps"] == ["the town on the moon"]


def test_a_name_that_is_not_in_the_question_is_ignored(team):
    out, _ = team(ASK, ["Alderwick", "Atlantis"], ["cost"], {}, ["Not known."])
    assert [n["goal"] for n in out["notes"]] == ["cost: Alderwick"]


def test_an_empty_plan_asks_the_question_itself(team):
    out, _ = team(ASK, [], [], {}, ["Not known."])
    assert [n["goal"] for n in out["notes"]] == [ASK]


def test_a_bad_report_gets_one_second_chance(team, audit):
    answers = {"cost: Alderwick": [(COST, *audit)]}
    out, model = team(
        ASK, ["Alderwick"], ["cost"], answers, ["It cost 17 [D99].", f"Alderwick cost 15.6 [{audit[0]}]."]
    )
    assert out["report"].startswith("Alderwick cost 15.6") and out["problems"] == []
    assert "17" in model.seen[-1][1] and "D99" in model.seen[-1][1]


def test_what_the_writer_forgets_twice_is_put_under_the_report(team, audit):
    answers = {"cost: Alderwick": [(COST, *audit)]}
    out, _ = team(ASK, ["Alderwick"], ["cost"], answers, [f"All is well [{audit[0]}]."] * 2)
    assert out["report"].endswith(f"- cost: Alderwick: {COST} [{audit[0]}]") and out["problems"] == []


def test_every_corrupted_finding_is_caught(audit):
    label, quote = audit
    docs = library.documents()
    good = {
        "claim": "It cost 15.6 million pounds.",
        "value": "15.6",
        "place": "Alderwick",
        "source": label,
        "quote": quote,
    }
    assert problem_of(good, docs) == ""
    other = next(d for d in docs if d != label)
    for change in (
        {"source": "D999"},
        {"source": other},
        {"quote": quote.replace("15.6", "16.5")},
        {"quote": "cost"},
        {"claim": "It cost 16.5 million pounds."},
        {"place": "Brackmere"},
        {"value": "not known"},
    ):
        assert problem_of(good | change, docs), change


def test_not_known_is_fine_if_the_document_says_so():
    doc = next(d for d in library.documents().values() if d.kind == "audit notice")
    told = {"claim": "not known", "value": "not known", "place": "Glenhollow", "source": doc.id}
    assert problem_of(told | {"quote": "A date for the final report has not been set."}, library.documents()) == ""


def test_numbers_in_the_report_must_come_from_the_findings():
    good = [{"claim": "It cost 15.6 million.", "source": "D07", "quote": "cost 15.6 million"}]
    assert find_problems("It cost 15.6 million [D07].", good, "cost?") == []
    assert find_problems("It cost 15.9 million [D07].", good, "cost?")
    assert find_problems("It cost 15.6 million.", good, "cost?") == ["no source labels"]


def test_a_forgotten_finding_is_seen():
    good = [{"claim": "x", "place": "Dunmarsh", "value": "133 km", "source": "D69", "quote": "133 km"}]
    assert left_out("Dunmarsh is not known [D69].", good) and left_out("133 km [D69]", good)
    assert not left_out("Dunmarsh: 133 km [D69]", good)
