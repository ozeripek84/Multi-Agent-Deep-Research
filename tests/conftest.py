import pytest
from langchain_core.messages import AIMessage

from research_team import library
from research_team.team import Answer, Places, Plan


class Scripted:
    """A language model that does what the test says: answers are taken by the goal, in order."""

    def __init__(self, plan, answers, reports, places=()):
        self.plan, self.answers = plan, {g: list(a) for g, a in answers.items()}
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
                goal = text.split("\n")[0].removeprefix("Question: ")
                left = outer.answers.get(goal) or [("", "", "")]
                value, source, quote = left.pop(0)
                return {"parsed": Answer(why="", value=value, source=source, quote=quote), "raw": AIMessage("")}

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

    def run(question, names, facts, answers, reports, clue="", places=(), **options):
        model = Scripted(Plan(names=names, clue=clue, facts=facts), answers, reports, places)
        return research(question, model, search=by_words, **options), model

    return run


@pytest.fixture
def audit():
    """The audit report of Alderwick: its label and the sentence with the cost."""
    doc = next(d for d in library.documents().values() if d.title.endswith("programme in Alderwick"))
    return doc.id, "The final cost was 15.6 million pounds."
