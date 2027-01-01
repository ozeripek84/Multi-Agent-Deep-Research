"""Exact checks of a report. No language model grades anything."""

import re

from questions import cells, world

LABEL = re.compile(r"\bD\d+\b")
UNKNOWN = re.compile(
    r"not (?:yet )?(?:been )?(?:known|available|reported|measured|published|set|stated|provided|found|say"
    r"|determined|disclosed|specified|given|recorded|counted)"
    r"|none (?:known|found|given)|unknown|unavailable|missing|delayed|n/a|can ?not"
    r"|no (?:final|data|figure|information|record|documented|value)",
    re.I,
)

NUMBER = {  # column -> how a figure of this kind is written
    "cost_plan": r"(\d+(?:\.\d+)?) ?(?:million|m\b)",
    "cost_final": r"(\d+(?:\.\d+)?) ?(?:million|m\b)",
    "winter": r"(\d+(?:\.\d+)?) ?(?:km|kilomet)",
    "subsidy": r"(\d+(?:\.\d+)?) ?(?:%|percent|per cent)",
    "planned": r"(?<![\w.])(\d{1,3})(?![\w.%]| ?(?:million|m\b|km))",
    "service": r"(?<![\w.])(\d{1,3})(?![\w.%]| ?(?:million|m\b|km))",
    "rides": r"(?<![\w.])(\d{1,3}(?:,?\d{3})?)(?![\w.%]| ?(?:million|m\b|e-bikes))",
    "start_real": r"((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4})",
}


def _has(text: str, words: list[str]) -> bool:
    whole = [rf"(?<![\w.])(?<!\bno ){re.escape(w)}s?(?!\w|\.\d)" for w in words]
    return any(re.search(w, text, re.I) for w in whole)


def parts(report: str, town: str, only_town: bool, towns: dict) -> str:
    """The sentences that name a town, and those that follow until another town is named."""
    if only_town:
        return report
    out, mine = [], False
    for piece in re.split(r"(?<=[.!?\]])\s+(?=[A-Z*\-\[|#])|\n|;", report):
        named = [t for t in towns if t.lower() in piece.lower()]
        if named:
            mine = town in named
        if mine:
            out.append(piece if len(named) < 2 else _own_words(piece, town, named))
    return "\n".join(out)


def _own_words(piece: str, town: str, named: list[str]) -> str:
    """'15.6 in A and 27.9 in B' or 'A: 15.6, B: 27.9': the words around one town. 'A, B and C buy more' is said
    of all three, so towns with nothing but a comma or an "and" between them share their words."""
    groups: list[list] = []  # [start, end, towns]
    for m in sorted((m for t in named for m in re.finditer(re.escape(t), piece, re.I)), key=lambda m: m.start()):
        if groups and re.fullmatch(r"[\s,&]*(?:and|or|both)?\s*", piece[groups[-1][1] : m.start()], re.I):
            groups[-1][1] = m.end()
            groups[-1][2].append(m[0].lower())
        else:
            groups.append([m.start(), m.end(), [m[0].lower()]])
    out = []
    for i, (_, _, towns) in enumerate(groups):
        if town.lower() in towns:
            left = groups[i - 1][1] if i else 0
            right = groups[i + 1][0] if i + 1 < len(groups) else len(piece)
            out.append(piece[left:right])
    return " ".join(out)


def _another_value(text: str, cell: dict, table: list[dict], towns: dict, say: dict) -> bool:
    """Does the text give a value of this kind that is right nowhere in the question? Then somebody is misled."""
    column = cell["column"]
    if column in say:  # what is right for a neighbour may have slipped in from the next half sentence
        fine = {c["value"] for c in table}
        return any(_has(text, words) for option, words in say[column].items() if option not in fine)
    fine = {c["value"] for c in table} | {str(t[column]) for t in towns.values()}
    fine |= {v.removesuffix(".0") for v in fine}
    return any(v not in fine for v in re.findall(NUMBER[column], text))


def grade(question: tuple, report: str) -> dict:
    """Every cell is right, wrong or missing. The report is complete if all are right."""
    table, named, (data, say, _, _) = cells(question), question[5], world(question)
    towns = data["towns"]
    flat = re.sub(r"[*_`]", "", report)
    only = len(question[3]) == 1
    rows = []
    for cell in table:
        text = parts(flat, cell["town"], only, towns)
        bare = LABEL.sub("", text)
        wrong = _has(bare, cell["never"])
        if cell["say"] is None:
            state = "right" if UNKNOWN.search(bare) and not wrong else "wrong" if wrong else "missing"
            # an old plan may be mentioned as a plan, next to the plain word that the result is unknown
            if wrong and UNKNOWN.search(bare):
                state = "right"
        elif _has(bare, cell["say"]):
            state = "right"  # an old value next to the right one is fine: "31, not 36 as first reported"
        else:
            misled = wrong or (not UNKNOWN.search(bare) and _another_value(bare, cell, table, towns, say))
            state = "wrong" if misled else "missing"
        cited = set(LABEL.findall(text))
        rows.append(
            {"town": cell["town"], "column": cell["column"], "state": state,
             "source_ok": bool(cited & set(cell["sources"]))}
        )  # fmt: skip
    right = [r for r in rows if r["state"] == "right"]
    return {
        "complete": len(right) == len(rows) and all(t.lower() in flat.lower() for t in named),
        "cells": len(rows),
        "right": len(right),
        "wrong": sum(r["state"] == "wrong" for r in rows),
        "sourced": sum(r["source_ok"] for r in right),
        "rows": rows,
    }
