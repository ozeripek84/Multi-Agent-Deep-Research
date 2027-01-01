from research_team import library
from research_team.team import Place, find_problems, honest, keys, left_out, problem_of, question_for

ASK = "What did the programmes of Alderwick and Glenhollow cost?"
BOTH = ["Alderwick", "Glenhollow"]
COST = "It cost 15.6 million pounds."
WRONG = "The final cost was 9 million pounds."


def test_code_makes_one_question_for_each_place(team, audit):
    out, model = team(ASK, BOTH, {"Alderwick": [[(COST, *audit)]]}, [f"Alderwick cost 15.6 [{audit[0]}]."])
    asked = [f"What did the programmes of {town} cost?" for town in BOTH]
    assert [n["goal"] for n in out["notes"]] == asked
    assert out["gaps"] == asked[1:] and out["problems"] == []
    written = model.seen[-1][1]
    assert "15.6" in written and "did not find" in written


def test_a_list_of_names_becomes_one_name():
    names = ["A-Town", "B", "Corrin Bay"]
    assert question_for("B", names, "What did A-Town, B and Corrin Bay cost?") == "What did B cost?"
    assert question_for("B", names, "How far in A-Town and in Corrin Bay?") == "How far in B?"
    assert question_for("B", names, "Who buys more: A-Town, B, or Corrin Bay?") == "Who buys more: B?"


def test_a_researcher_sees_only_their_own_question(team):
    _, model = team(ASK, BOTH, {}, ["Not known."])
    asked = [text for kind, text in model.seen if kind == "Notes"]
    assert asked and all(ASK not in text for text in asked)


def test_an_invented_quote_never_reaches_the_writer(team, audit):
    notes = {"Alderwick": [[("9 million", audit[0], WRONG)], [(COST, *audit)]]}
    out, model = team(ASK, ["Alderwick"], notes, [f"Alderwick 15.6 [{audit[0]}]"])
    assert [b["why"] for b in out["bad"]] == ["the quote is not in the document"]
    assert "9 million" not in model.seen[-1][1] and "15.6" in model.seen[-1][1]


def test_without_the_check_the_invented_quote_gets_through(team, audit):
    notes = {"Alderwick": [[("9 million", audit[0], WRONG)]]}
    out, model = team(ASK, ["Alderwick"], notes, ["9 million"], verify=False)
    assert "9 million" in model.seen[-1][1] and out["bad"] == []


def test_a_hidden_name_is_found_first(team, audit):
    proof = "The audit office checked all invoices of the electric bus programme in Alderwick."
    place = Place(name="Alderwick", source=audit[0], quote=proof)
    ask, clue = "What did the town with the checked invoices pay?", "audit office checked all invoices Alderwick"
    out, _ = team(ask, [], {"Alderwick": [[(COST, *audit)]]}, [f"Alderwick, 15.6 [{audit[0]}]"], clue, [place])
    assert [p["node"] for p in out["path"]] == ["plan", "find", "research", "check", "write", "proofread"]
    assert [f["place"] for f in out["good"]] == ["Alderwick", "Alderwick"] and out["gaps"] == []


def test_a_place_has_to_fit_the_company_in_the_question(team, audit):
    place = Place(name="Alderwick", source=audit[0], quote=audit[1])  # the audit does not name the company
    out, _ = team("What did Norvane Transit pay?", [], {}, ["Not known."], "run by Norvane Transit", [place])
    assert out["places"] == [] and out["tasks"] == [{"place": "", "goal": "What did Norvane Transit pay?"}]


def test_companies_in_a_question():
    assert keys("Norvane Transit runs buses. What did it cost?", []) == ["Norvane Transit"]
    assert keys("What did the towns served by Quill & Dale decide?", []) == ["Quill & Dale"]
    assert keys("In which town was it late? What did Corrin Bay pay?", ["Corrin Bay"]) == []


def test_a_name_that_is_not_in_the_question_is_ignored(team):
    out, _ = team(ASK, ["Alderwick", "Atlantis"], {}, ["Not known."])
    assert [n["place"] for n in out["notes"]] == ["Alderwick"]


def test_a_common_word_is_not_a_place(team, audit):
    place = Place(name="Alderwick", source=audit[0], quote=audit[1])
    out, _ = team("in which town did a court case cost money?", ["court case"], {}, ["Not known."] * 2, "", [place])
    assert [t["place"] for t in out["tasks"]] == ["Alderwick"]


def test_an_empty_plan_asks_the_question_itself(team):
    out, _ = team("what did it cost?", [], {}, ["Not known."])
    assert [n["goal"] for n in out["notes"]] == ["what did it cost?"]


def test_a_bad_report_gets_one_second_chance(team, audit):
    reports = ["Alderwick paid 15.6 and 17 [D99].", f"Alderwick cost 15.6 [{audit[0]}]."]
    out, model = team(ASK, ["Alderwick"], {"Alderwick": [[(COST, *audit)]]}, reports)
    assert out["report"] == reports[1] and out["problems"] == []
    assert "17" in model.seen[-1][1] and "D99" in model.seen[-1][1]


def test_what_the_writer_forgets_twice_is_put_under_the_report(team, audit):
    notes = {"Alderwick": [[(COST, *audit)]]}
    out, _ = team(ASK, ["Alderwick"], notes, [f"All is well [{audit[0]}]."] * 2)
    assert out["report"].endswith(f"- Alderwick: {audit[1]} [{audit[0]}]") and out["problems"] == []


def test_every_corrupted_finding_is_caught(audit):
    label, quote = audit
    docs = library.documents()
    good = {"claim": COST, "place": "Alderwick", "source": label, "quote": quote}
    assert problem_of(good, docs) == ""
    other = next(d for d in docs if d != label)
    for change in (
        {"source": "D999"},
        {"source": other},
        {"quote": quote.replace("15.6", "16.5")},
        {"quote": "cost"},
        {"claim": "It cost 16.5 million pounds."},
        {"place": "Brackmere"},
    ):
        assert problem_of(good | change, docs), change


def test_a_claim_that_denies_its_own_quote_is_replaced_by_the_quote():
    lasted = {"claim": "The range is not known.", "quote": "A full battery lasted for 133 km."}
    assert honest(lasted)["claim"] == lasted["quote"]
    unknown = {"claim": "The cost is not known.", "quote": "A date for the report has not been set."}
    assert honest(unknown) == unknown


def test_numbers_in_the_report_must_come_from_the_findings():
    good = [{"claim": "It cost 15.6 million.", "source": "D07", "quote": "cost 15.6 million"}]
    assert find_problems("It cost 15.6 million [D07].", good, "cost?") == []
    assert find_problems("It cost 15.9 million [D07].", good, "cost?")
    assert find_problems("It cost 15.6 million.", good, "cost?") == ["no source labels"]


def test_a_forgotten_finding_is_seen():
    good, tasks = [{"place": "Dunmarsh", "quote": "lasted for 133 km"}], [{"place": "Dunmarsh"}]
    assert left_out("Dunmarsh is not known [D69].", tasks, good) and left_out("133 km [D69]", tasks, good)
    assert not left_out("Dunmarsh: 133 km [D69]", tasks, good)
