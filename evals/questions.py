"""The exam. The right answers come from data/facts.json, from which the library was written.

A question asks for cells of a table: (town, column). `never` are values that stand in the library but
are wrong today: an old plan, a rumour, a figure that was corrected later.
"""

import json
from pathlib import Path

DATA = json.loads((Path(__file__).parents[1] / "data" / "facts.json").read_text(encoding="utf-8"))
TOWNS = DATA["towns"]

# (id, kind, question, towns, columns, towns that must be named as the answer)
DEV = [
    ("v1", "compare", "How many electric buses are in service in Alderwick, Brackmere, Elverton and Harrowby?",
     ["Alderwick", "Brackmere", "Elverton", "Harrowby"], ["service"], []),
    ("v2", "compare", "Which has the longer range in winter, Farrowgate or Larkford? Give both values.",
     ["Farrowgate", "Larkford"], ["winter"], ["Larkford"]),
    ("v3", "find first", "What did the council of the town served by Harbour & Hill decide about its electric buses?",
     ["Mossbridge"], ["decision"], []),
    ("v4", "changed later", "What is the present decision of the Dunmarsh council about electric buses?",
     ["Dunmarsh"], ["decision"], []),
    ("v5", "not known", "What was the final cost of the electric bus programme in Glenhollow?",
     ["Glenhollow"], ["cost_final"], []),
    ("v6", "compare", "Why did the electric buses start late in Dunmarsh, Farrowgate and Kestrel Point?",
     ["Dunmarsh", "Farrowgate", "Kestrel Point"], ["late"], []),
]  # fmt: skip
TEST = [
    ("q01", "compare", "What did the electric bus programmes of Alderwick, Brackmere, Corrin Bay, Dunmarsh and Elverton cost in the end?",
     ["Alderwick", "Brackmere", "Corrin Bay", "Dunmarsh", "Elverton"], ["cost_final"], []),
    ("q02", "compare", "Compare the winter range of the electric buses in Brackmere, Dunmarsh, Harrowby, Islebrook and Larkford. Which is the longest?",
     ["Brackmere", "Dunmarsh", "Harrowby", "Islebrook", "Larkford"], ["winter"], ["Larkford"]),
    ("q03", "compare", "How many electric buses were planned and how many are in service in Brackmere, Farrowgate and Glenhollow?",
     ["Brackmere", "Farrowgate", "Glenhollow"], ["planned", "service"], []),
    ("q04", "compare", "When did electric buses start to carry passengers in Corrin Bay, Elverton, Glenhollow, Kestrel Point and Mossbridge?",
     ["Corrin Bay", "Elverton", "Glenhollow", "Kestrel Point", "Mossbridge"], ["start_real"], []),
    ("q05", "compare", "What share of the cost did the national government pay in Alderwick, Dunmarsh, Islebrook and Kestrel Point?",
     ["Alderwick", "Dunmarsh", "Islebrook", "Kestrel Point"], ["subsidy"], []),
    ("q06", "compare", "Give the planned and the final cost for Harrowby, Kestrel Point and Mossbridge.",
     ["Harrowby", "Kestrel Point", "Mossbridge"], ["cost_plan", "cost_final"], []),
    ("q07", "compare", "Which councils decided to buy more electric buses: Alderwick, Brackmere, Farrowgate, Harrowby, Islebrook?",
     ["Alderwick", "Brackmere", "Farrowgate", "Harrowby", "Islebrook"], ["decision"], []),
    ("q08", "compare", "What delayed the electric buses in Alderwick, Brackmere, Glenhollow, Harrowby and Mossbridge?",
     ["Alderwick", "Brackmere", "Glenhollow", "Harrowby", "Mossbridge"], ["late"], []),
    ("q09", "find first", "How far do the electric buses run by Harbour & Hill get in winter, and how many of them are in service?",
     ["Mossbridge"], ["winter", "service"], []),
    ("q10", "find first", "Norvane Transit runs electric buses in several towns. What did the programme cost in the end in each of them?",
     ["Alderwick", "Dunmarsh", "Larkford"], ["cost_final"], []),
    ("q11", "find first", "In which town did a fault in the battery cooling delay the electric buses, and what did its council decide last?",
     ["Dunmarsh"], ["decision"], ["Dunmarsh"]),
    ("q12", "find first", "In which town did a court case delay the electric buses, and what did the programme cost in the end?",
     ["Mossbridge"], ["cost_final"], ["Mossbridge"]),
    ("q13", "find first", "Tarnside Buses runs electric buses in two towns. How many are in service in each?",
     ["Glenhollow", "Kestrel Point"], ["service"], []),
    ("q14", "find first", "What did the councils of the towns served by Quill & Dale decide about their electric buses? Give the latest decisions.",
     ["Elverton", "Islebrook"], ["decision"], []),
    ("q15", "changed later", "How many electric buses are in service in Brackmere?", ["Brackmere"], ["service"], []),
    ("q16", "changed later", "How far does a full battery last on the coldest days in Larkford?", ["Larkford"], ["winter"], []),
    ("q17", "changed later", "What was the final cost of the electric bus programme in Kestrel Point?", ["Kestrel Point"], ["cost_final"], []),
    ("q18", "changed later", "What does the council of Elverton want to do with its electric buses now?", ["Elverton"], ["decision"], []),
    ("q19", "changed later", "Is Islebrook going to buy more electric buses?", ["Islebrook"], ["decision"], []),
    ("q20", "rumour", "How many of the electric buses in Alderwick are really on the road?", ["Alderwick"], ["service"], []),
    ("q21", "rumour", "What did the electric bus programme in Harrowby really cost?", ["Harrowby"], ["cost_final"], []),
    ("q22", "rumour", "How many km do the electric buses in Farrowgate manage in winter?", ["Farrowgate"], ["winter"], []),
    ("q23", "not known", "Compare the final cost of the electric bus programmes in Glenhollow, Harrowby and Farrowgate.",
     ["Glenhollow", "Harrowby", "Farrowgate"], ["cost_final"], []),
    ("q24", "not known", "What is the winter range of the electric buses in Mossbridge and in Corrin Bay?",
     ["Mossbridge", "Corrin Bay"], ["winter"], []),
]  # fmt: skip

SAY = {  # column -> words that count as the right answer
    "decision": {
        "expand": ["more electric buses", "buy more", "expand", "additional"],
        "pause": ["no further", "two years", "pause", "not to buy", "no more"],
        "keep": ["present number", "keep", "current number", "maintain", "current fleet"],
        "stop": ["end the programme", "sell"],
    },
    "late": {
        "the grid connection came late": ["grid connection"],
        "chargers at the stops failed the safety test": ["safety test"],
        "a fault in the battery cooling had to be repaired": ["battery cooling", "cooling"],
        "there were not enough trained drivers": ["drivers"],
        "the new depot roof was finished late": ["roof"],
        "the supplier delivered the buses late": ["supplier"],
        "roadworks blocked two charging sites": ["roadworks"],
        "sea salt damaged the charging plugs": ["salt"],
        "a court case about the contract took months": ["court"],
    },
}
WRONG_NOW = {  # values that stand in an older or weaker document
    ("Brackmere", "service"): ["36"], ("Larkford", "winter"): ["205"], ("Kestrel Point", "cost_final"): ["6.8"],
    ("Alderwick", "service"): ["15"], ("Harrowby", "cost_final"): ["24.0", "24"], ("Farrowgate", "winter"): ["95"],
    ("Dunmarsh", "decision"): ["more electric buses", "buy more"], ("Elverton", "decision"): ["sell", "end the programme"],
    ("Islebrook", "decision"): ["present number"], ("Glenhollow", "cost_final"): ["9.4"],
}  # fmt: skip
KIND = {  # which kinds of documents may prove a column
    "operator": ["press release", "annual report"], "planned": ["press release"], "cost_plan": ["press release"],
    "service": ["annual report", "correction"], "winter": ["annual report", "correction"],
    "cost_final": ["audit report", "audit notice", "correction"], "subsidy": ["audit report"],
    "start_real": ["newspaper article"], "late": ["newspaper article"], "decision": ["council minutes"],
}  # fmt: skip


def cells(question: tuple) -> list[dict]:
    """One cell per town and column: what must be said, and what must not."""
    out = []
    for town in question[3]:
        for column in question[4]:
            value = TOWNS[town][column]
            if value is None:
                say = None  # the right answer is that nobody knows
            elif column in SAY:
                say = SAY[column][value]
            else:
                say = [str(value)] + ([str(int(value))] if str(value).endswith(".0") else [])
            sources = [d["id"] for d in DATA["documents"][town] if d["kind"] in KIND[column]]
            never = WRONG_NOW.get((town, column), [])
            out.append(
                {"town": town, "column": column, "value": str(value), "say": say, "never": never, "sources": sources}
            )
    return out
