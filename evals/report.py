"""Fills the tables in README.md from evals/results. With --check it only says whether they are current.

uv run python evals/report.py
"""

import json
import random
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).parent
README = HERE.parent / "README.md"
NAMES = {
    "team": "**The team**",
    "single_agent": "One agent with the same search",
    "one_search": "One search, one answer",
}
REPEATS = (1, 2, 3)


def load(system: str, seed: int, exam: str = "exam2") -> list[dict] | None:
    path = HERE / "results" / exam / f"{system}__{seed}.json"
    return json.loads(path.read_text(encoding="utf-8"))["rows"] if path.exists() else None


def interval(values: list[float]) -> tuple[float, float]:
    """95 percent bootstrap interval of a mean. The questions are resampled, not the repeats."""
    dice = random.Random(0)
    means = sorted(statistics.fmean(dice.choices(values, k=len(values))) for _ in range(5000))
    return means[125], means[4874]


def total(rows: list[dict], key: str) -> int:
    return sum(r[key] for r in rows)


def main_table() -> str:
    some = next(rows for s in NAMES if (rows := load(s, 0)))
    out = [
        f"| System | Complete, of {len(some)} | 95% interval | Right facts, of {total(some, 'cells')} "
        "| Wrong facts | Right facts with the right source | Tokens per question | Seconds |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for system, name in NAMES.items():
        if rows := load(system, 0):
            low, high = interval([float(r["complete"]) for r in rows])
            out.append(
                f"| {name} | {total(rows, 'complete')} | {low:.0%} to {high:.0%} | {total(rows, 'right')} "
                f"| {total(rows, 'wrong')} | {total(rows, 'sourced')} "
                f"| {statistics.median(r['tokens'] for r in rows):,.0f} "
                f"| {statistics.median(r['seconds'] for r in rows):,.0f} |"
            )
    return "\n".join(out)


def repeat_table() -> str:
    out = [
        "| System | Complete in each repeat | In all three | Wrong facts in each |",
        "|---|---:|---:|---:|",
    ]
    for system, name in NAMES.items():
        runs = [load(system, s) for s in REPEATS]
        if all(runs):
            always = sum(all(r["complete"] for r in same) for same in zip(*runs, strict=True))
            out.append(
                f"| {name} | {', '.join(str(total(r, 'complete')) for r in runs)} | {always} "
                f"| {', '.join(str(total(r, 'wrong')) for r in runs)} |"
            )
    return "\n".join(out)


def first_exam_table() -> str:
    names = {"team_v1": "The team, first version", "team": "The team as it is now"} | {
        s: NAMES[s] for s in ("single_agent", "one_search")
    }
    out = [
        "| System | Complete, of 24 | In the repeats | Wrong facts | In the repeats | Seconds |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for system, name in names.items():
        runs = [load(system, s, "exam1") for s in (0, *REPEATS)]
        cells = []
        for key in ("complete", "wrong"):
            each = [str(total(run, key)) for run in runs if run]
            cells += [each[0] if each else "", ", ".join(each[1:]) or "not run"]
        seconds = statistics.median(r["seconds"] for r in runs[0] or [{"seconds": 0}])
        out.append(f"| {name} | {' | '.join(cells)} | {seconds:,.0f} |")
    return "\n".join(out)


def kind_table() -> str:
    runs = {name: rows for s, name in NAMES.items() if (rows := load(s, 0))}
    kinds = list(dict.fromkeys(r["kind"] for r in next(iter(runs.values()))))
    out = [f"| Kind of question | {' | '.join(runs)} |", "|---|" + "---:|" * len(runs)]
    for kind in kinds:
        each = [[r for r in rows if r["kind"] == kind] for rows in runs.values()]
        out.append(f"| {kind} ({len(each[0])}) | " + " | ".join(str(total(e, "complete")) for e in each) + " |")
    return "\n".join(out)


def failures() -> str:
    out = ["| Question | What was asked | What went wrong |", "|---|---|---|"]
    for r in load("team", 0) or []:
        if not r["complete"]:
            cells = [c for c in r["rows"] if c["state"] != "right"]
            bad = [f"{c['town']}: {c['column'].replace('_', ' ')} {c['state']}" for c in cells]
            out.append(f"| {r['id']} | {r['question']} | {'; '.join(bad) or r['error'] or 'the town is not named'} |")
    return "\n".join(out) if len(out) > 2 else "None."


def caught() -> str:
    rows = load("team", 0) or []
    bad = [f for r in rows for f in r["bad"]]
    kept = sum(len(r["good"]) for r in rows)
    return (
        f"In the {len(rows)} questions the researchers handed over {kept + len(bad)} findings, "
        f"and the code refused {len(bad)} of them."
    )


def main() -> None:
    text = old = README.read_text(encoding="utf-8")
    blocks = {
        "main": main_table,
        "repeats": repeat_table,
        "kinds": kind_table,
        "failures": failures,
        "caught": caught,
        "first": first_exam_table,
    }
    for name, make in blocks.items():
        text = re.sub(
            rf"(<!-- {name} -->\n).*?(<!-- /{name} -->)", lambda m, f=make: f"{m[1]}{f()}\n{m[2]}", text, flags=re.S
        )
    if "--check" in sys.argv:
        sys.exit("README.md is out of date: run uv run python evals/report.py" if text != old else 0)
    README.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
