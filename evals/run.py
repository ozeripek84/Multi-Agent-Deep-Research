"""Runs one system on one set of questions and writes every report to a file.

uv run python evals/run.py --system team --set test --seed 0
"""

import argparse
import json
import time
from pathlib import Path

from questions import SETS
from scoring import grade

from research_team import config, library
from research_team.baselines import one_search, single_agent
from research_team.llm import model
from research_team.team import research

RESULTS = Path(__file__).parent / "results"
REPEAT_TEMPERATURE = 0.7  # seed 0 is the real setting, temperature 0; other seeds are repeats with dice
SYSTEMS = {
    "team": research,
    "team_unchecked": lambda q, llm: research(q, llm, verify=False),
    "single_agent": single_agent,
    "one_search": one_search,
}


def main() -> None:
    args = argparse.ArgumentParser()
    args.add_argument("--system", choices=SYSTEMS, required=True)
    args.add_argument("--set", choices=SETS, default="dev")
    args.add_argument("--seed", type=int, default=0)
    args.add_argument("--only", nargs="*")
    args.add_argument("--part", default="1/1", help="2/3 is the second of three parts, for three runners")
    args = args.parse_args()
    temperature = REPEAT_TEMPERATURE if args.seed else 0

    questions, folder = SETS[args.set]
    config.LIBRARY = config.ROOT / "data" / folder
    library.search("warm up")
    rows = []
    part, parts = (int(x) for x in args.part.split("/"))
    for question in questions[part - 1 :: parts]:
        if args.only and question[0] not in args.only:
            continue
        started = time.perf_counter()
        try:
            out = SYSTEMS[args.system](question[2], model(args.seed, temperature))
        except Exception as error:  # a crash is a failed question, not a missing one
            out = {"report": "", "path": [], "error": f"{type(error).__name__}: {error}"}
        row = {
            "id": question[0],
            "kind": question[1],
            "question": question[2],
            **grade(question, out["report"]),
            "report": out["report"],
            "error": out.get("error", ""),
            "tasks": [n["goal"] for n in out.get("notes", [])],
            "good": out.get("good", []),
            "bad": out.get("bad", []),
            "gaps": out.get("gaps", []),
            "problems": out.get("problems", []),
            "path": out["path"],
            "tokens": sum(p["tokens"] for p in out["path"]),
            "seconds": round(time.perf_counter() - started, 1),
        }
        rows.append(row)
        print(f"{row['id']} {row['right']}/{row['cells']} right, {row['wrong']} wrong, {row['seconds']}s "
              f"{row['tokens']} tokens, rejected {len(row['bad'])} {row['error']}", flush=True)  # fmt: skip
        if not row["complete"]:
            missed = [f"{r['town']}/{r['column']}={r['state']}" for r in row["rows"] if r["state"] != "right"]
            print("    ", missed, "|", repr(row["report"][:700]), flush=True)

    print(f"{args.system}: complete {sum(r['complete'] for r in rows)} of {len(rows)}, "
          f"cells {sum(r['right'] for r in rows)} of {sum(r['cells'] for r in rows)}, "
          f"wrong {sum(r['wrong'] for r in rows)}")  # fmt: skip
    if args.only:
        return
    folder = RESULTS / args.set
    folder.mkdir(parents=True, exist_ok=True)
    doc = {
        "system": args.system,
        "model": config.LLM_MODEL,
        "seed": args.seed,
        "temperature": temperature,
        "rows": rows,
    }
    name = f"{args.system}__{args.seed}" + (f"__{part}of{parts}" if parts > 1 else "")
    (folder / f"{name}.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
