import pytest
from langchain_core.messages import AIMessage

from research_team import library
from research_team.team import Finding, Notes, Places, Plan


class Scripted:
    """A language model that does what the test says: notes are taken by the place, in order."""

    def __init__(self, plan, notes, reports, places=()):
        self.plan, self.notes = plan, {place: list(rounds) for place, rounds in notes.items()}
        self.reports, self.places, self.seen = list(reports), list(places), []

    def with_structured_output(self, schema, include_raw):
        outer = self

        class Form:
            def invoke(self, messages):
                text = messages[-1][1]
                outer.seen.append((schema.__name__, text))
                if schema is Plan:
                    return {"parsed": outer.plan, "raw": AIMessage("")}
                if schema is Places:
                    return {"parsed": Places(places=outer.places), "raw": AIMessage("")}
                place = next((p for p in outer.notes if f"Only about: {p}" in text), "")
                left = outer.notes.get(place) or [[]]
                findings = [Finding(claim=c, source=s, quote=q) for c, s, q in left.pop(0)]
                note = Notes(findings=findings, missing="" if findings else "all", next_search="")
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

    def run(question, names, notes, reports, clue="", places=(), **options):
        model = Scripted(Plan(names=names, clue=clue), notes, reports, places)
        return research(question, model, search=by_words, **options), model

    return run


@pytest.fixture
def audit():
    """The audit report of Alderwick: its label and the sentence with the cost."""
    doc = next(d for d in library.documents().values() if d.title.endswith("programme in Alderwick"))
    return doc.id, "The final cost was 15.6 million pounds."
