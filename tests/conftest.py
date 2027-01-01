import pytest
from langchain_core.messages import AIMessage

from research_team import library
from research_team.team import Finding, Notes, Plan, Task


class Scripted:
    """A language model that does what the test says: plans are taken in order, notes by the goal."""

    def __init__(self, plans, notes, reports):
        self.plans, self.notes, self.reports, self.seen = list(plans), notes, list(reports), []

    def with_structured_output(self, schema, include_raw):
        outer = self

        class Form:
            def invoke(self, messages):
                text = messages[-1][1]
                outer.seen.append((schema.__name__, text))
                if schema is Plan:
                    tasks = [Task(goal=g, search=g) for g in outer.plans.pop(0)] if outer.plans else []
                    return {"parsed": Plan(tasks=tasks), "raw": AIMessage("")}
                goal = text.split("\n")[0].removeprefix("Goal: ")
                found, missing = outer.notes.get(goal, ([], "nothing"))
                findings = [Finding(claim=c, source=s, quote=q) for c, s, q in found]
                note = Notes(findings=findings, missing=missing, next_search="")
                return {"parsed": note, "raw": AIMessage("")}

        return Form()

    def invoke(self, messages):
        self.seen.append(("report", messages[-1][1]))
        return AIMessage(self.reports.pop(0))


def by_words(query: str, k: int = 5) -> list[library.Document]:
    """A search without a model download: count the words that a document shares with the query."""
    wanted = set(library.words(query))
    docs = library.documents().values()
    return sorted(docs, key=lambda d: -len(wanted & set(library.words(f"{d.title} {d.text}"))))[:k]


@pytest.fixture
def team():
    from research_team.team import research

    def run(question, plans, notes, reports, **options):
        model = Scripted(plans, notes, reports)
        return research(question, model, search=by_words, **options), model

    return run


@pytest.fixture
def audit():
    """The audit report of Alderwick: its label and the sentence with the cost."""
    doc = next(d for d in library.documents().values() if d.title.endswith("programme in Alderwick"))
    return doc.id, "The final cost was 15.6 million pounds."
