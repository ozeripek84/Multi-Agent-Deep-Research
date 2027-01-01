"""Exact checks of a report. No language model grades anything."""

import re

from questions import TOWNS, cells

LABEL = re.compile(r"\bD\d+\b")
UNKNOWN = re.compile(
    r"not (?:yet )?(?:been )?(?:known|available|reported|measured|published|set|stated|provided|found|say"
    r"|determined|disclosed|specified|given|recorded)|unknown|unavailable|missing|delayed|n/a|can ?not"
    r"|no (?:final|data|figure|information|record|documented|value)",
    re.I,
)


def _has(text: str, words: list[str]) -> bool:
    whole = [rf"(?<![\w.])(?<!\bno ){re.escape(w)}(?!\w|\.\d)" for w in words]
    return any(re.search(w, text, re.I) for w in whole)


def parts(report: str, town: str, only_town: bool) -> str:
    """The sentences about one town: those that name it, and those that follow until another town is named."""
    if only_town:
        return report
    out, mine = [], False
    for piece in re.split(r"(?<=[.!?\]])\s+(?=[A-Z*\-\[|#])|\n|;", report):
        named = [t for t in TOWNS if t.lower() in piece.lower()]
        if named:
            mine = town in named
        if mine:
            out.append(piece if len(named) < 2 else _own_words(piece, town, named))
    return "\n".join(out)


def _own_words(piece: str, town: str, named: list[str]) -> str:
    """'15.6 in A and 27.9 in B' or 'A: 15.6, B: 27.9': the words around one town."""
    at = sorted((m.start(), t) for t in named for m in re.finditer(re.escape(t), piece, re.I))
    out = []
    for i, (_, name) in enumerate(at):
        if name == town:
            left = at[i - 1][0] + len(at[i - 1][1]) if i else 0
            right = at[i + 1][0] if i + 1 < len(at) else len(piece)
            out.append(piece[left:right])
    return " ".join(out)


def grade(question: tuple, report: str) -> dict:
    """Every cell is right, wrong or missing. The report is complete if all are right."""
    table, named = cells(question), question[5]
    flat = re.sub(r"[*_`]", "", report)
    only = len(question[3]) == 1
    rows = []
    for cell in table:
        text = parts(flat, cell["town"], only)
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
            state = "wrong" if wrong else "missing"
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
