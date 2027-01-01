"""The grader is tested too: a perfect report passes, and every planted mistake is found."""

import pytest
from questions import DEV, TEST, TEST2, TOWNS, cells
from scoring import grade


def perfect(question, change=lambda cell, words: words):
    lines = [" and ".join(question[5])]
    for c in cells(question):
        words = "the value is not known" if c["say"] is None else c["say"][0]
        lines.append(f"- {c['town']}, {c['column']}: {change(c, words)} [{c['sources'][0]}]")
    return "\n".join(lines)


@pytest.mark.parametrize("question", DEV + TEST + TEST2, ids=lambda q: q[0])
def test_a_perfect_report_is_complete_and_sourced(question):
    got = grade(question, perfect(question))
    assert got["complete"] and got["wrong"] == 0 and got["sourced"] == got["cells"]


@pytest.mark.parametrize("question", DEV + TEST + TEST2, ids=lambda q: q[0])
def test_the_old_or_rumoured_value_alone_is_wrong(question):
    bad = [c for c in cells(question) if c["never"]]
    got = grade(question, perfect(question, lambda c, words: c["never"][0] if c["never"] else words))
    assert got["wrong"] == len(bad) and got["complete"] is (not bad)


def test_an_empty_report_scores_nothing():
    for question in TEST + TEST2:
        got = grade(question, "")
        assert got["right"] == got["wrong"] == 0 and not got["complete"]


def test_values_of_two_towns_cannot_be_swapped():
    question = TEST[0]
    swapped = perfect(question).replace("15.6", "x").replace("27.9", "15.6").replace("x", "27.9")
    assert grade(question, swapped)["right"] == 3


def test_one_sentence_about_several_towns():
    report = "The cost was 15.6 in Alderwick [D1], 27.9 in Brackmere and 10.2 in Corrin Bay."
    states = [r["state"] for r in grade(TEST[0], report)["rows"]]
    assert states[:3] == ["right", "right", "right"]


def test_every_town_has_a_known_operator():
    assert len({t["operator"] for t in TOWNS.values()}) == 6


def test_one_sentence_about_a_list_of_towns():
    report = "Alderwick, Farrowgate, and Islebrook decided to buy more buses; Brackmere buys no further ones."
    states = {r["town"]: r["state"] for r in grade(next(q for q in TEST if q[0] == "q07"), report)["rows"]}
    assert states["Alderwick"] == states["Farrowgate"] == states["Islebrook"] == states["Brackmere"] == "right"


def test_a_plan_sold_as_the_result_is_wrong():
    question = next(q for q in TEST if q[0] == "q12")
    plan, final = TOWNS["Mossbridge"]["cost_plan"], TOWNS["Mossbridge"]["cost_final"]
    assert grade(question, f"In Mossbridge it cost {plan} million pounds.")["wrong"] == 1
    assert grade(question, f"Mossbridge planned {plan} million pounds, the end is not known.")["wrong"] == 0
    assert grade(question, f"In Mossbridge it cost {final} million pounds.")["complete"]
