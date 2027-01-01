"""Ask the team a question: uv run python -m research_team "How many electric buses are in service in Brackmere?" """

import sys

from research_team.llm import model
from research_team.team import research


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = research(sys.argv[1], model())
    for note in out["notes"]:
        print(f"Researcher: {note['goal']}\n  read {', '.join(note['read'])}")
    for f in out["good"]:
        print(f"  + {f['source']}: {f['claim']}")
    for f in out["bad"]:
        print(f"  - {f['source']}: {f['claim']} (refused: {f['why']})")
    print(f"\n{out['report']}")


if __name__ == "__main__":
    main()
