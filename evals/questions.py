"""The exams. The right answers come from data/facts.json and facts2.json, from which the libraries were written.

DEV and TEST ask about the electric buses of 12 towns. TEST2 is the second exam, about other towns, another
subject and another library. It was written after the first exam had shown the faults of the first team.

A question asks for cells of a table: (town, column). `never` are values that stand in the library but
are wrong today: an old plan, a rumour, a figure that was corrected later.
"""

import json
from pathlib import Path

FOLDER = Path(__file__).parents[1] / "data"
DATA, DATA2 = (json.loads((FOLDER / f).read_text(encoding="utf-8")) for f in ("facts.json", "facts2.json"))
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
TEST2 = [
    ("x01", "compare", "What did the hire schemes in Ashcombe, Birchley, Eastmere and Gorsefield cost in the end?",
     ["Ashcombe", "Birchley", "Eastmere", "Gorsefield"], ["cost_final"], []),
    ("x02", "compare", "How many e-bikes were ordered and how many are on the road in Cranmoor, Fernbank and Juniper Hill?",
     ["Cranmoor", "Fernbank", "Juniper Hill"], ["planned", "service"], []),
    ("x03", "compare", "How often are the e-bikes hired on an average day in Birchley, Dellwater, Eastmere, Kelstow and Lowbridge? Where is it the most?",
     ["Birchley", "Dellwater", "Eastmere", "Kelstow", "Lowbridge"], ["rides"], ["Eastmere"]),
    ("x04", "compare", "When did the hire of e-bikes open in Ashcombe, Fernbank, Hartsea and Inverlow?",
     ["Ashcombe", "Fernbank", "Hartsea", "Inverlow"], ["start_real"], []),
    ("x05", "compare", "Which share of the cost did the region carry in Cranmoor, Dellwater, Juniper Hill and Lowbridge?",
     ["Cranmoor", "Dellwater", "Juniper Hill", "Lowbridge"], ["subsidy"], []),
    ("x06", "compare", "Compare the budget and the real cost of the hire schemes in Dellwater, Inverlow and Kelstow.",
     ["Dellwater", "Inverlow", "Kelstow"], ["cost_plan", "cost_final"], []),
    ("x07", "compare", "What have the committees of Birchley, Fernbank, Hartsea, Kelstow and Lowbridge decided about the e-bikes?",
     ["Birchley", "Fernbank", "Hartsea", "Kelstow", "Lowbridge"], ["decision"], []),
    ("x08", "compare", "Why did the hire schemes in Cranmoor, Eastmere, Juniper Hill and Kelstow open late?",
     ["Cranmoor", "Eastmere", "Juniper Hill", "Kelstow"], ["late"], []),
    ("x09", "find first", "City Spokes runs the hire scheme of one town. What did it cost in the end, and how many e-bikes are on the road there?",
     ["Kelstow"], ["cost_final", "service"], []),
    ("x10", "find first", "How often are the e-bikes hired on an average day in the towns where Free Wheel Union runs the scheme?",
     ["Dellwater", "Inverlow"], ["rides"], []),
    ("x11", "find first", "In which town were the brakes of the first bicycles too weak, and what has its committee decided?",
     ["Fernbank"], ["decision"], ["Fernbank"]),
    ("x12", "find first", "In one town a flood damaged the store room. How many e-bikes are on the road there, and what share did the region pay?",
     ["Dellwater"], ["service", "subsidy"], ["Dellwater"]),
    ("x13", "find first", "Roll On runs hire schemes in several towns. What did each of them cost in the end?",
     ["Birchley", "Fernbank", "Lowbridge"], ["cost_final"], []),
    ("x14", "find first", "What is the latest decision of the committee in the town whose app could not take payments?",
     ["Cranmoor"], ["decision"], []),
    ("x15", "changed later", "How many e-bikes does Cranmoor have on the road?", ["Cranmoor"], ["service"], []),
    ("x16", "changed later", "How many rides a day do the e-bikes in Eastmere make on average?", ["Eastmere"], ["rides"], []),
    ("x17", "changed later", "What was the real cost of the hire scheme in Kelstow?", ["Kelstow"], ["cost_final"], []),
    ("x18", "changed later", "Will Ashcombe order more e-bikes?", ["Ashcombe"], ["decision"], []),
    ("x19", "changed later", "What is going to happen to the e-bikes in Inverlow?", ["Inverlow"], ["decision"], []),
    ("x20", "rumour", "How many of the e-bikes in Dellwater can people really use?", ["Dellwater"], ["service"], []),
    ("x21", "rumour", "How much money did Lowbridge spend on its hire scheme?", ["Lowbridge"], ["cost_final"], []),
    ("x22", "rumour", "How many times a day are the e-bikes in Ashcombe hired?", ["Ashcombe"], ["rides"], []),
    ("x23", "not known", "Compare the final cost of the hire schemes in Hartsea, Inverlow and Juniper Hill.",
     ["Hartsea", "Inverlow", "Juniper Hill"], ["cost_final"], []),
    ("x24", "not known", "How often are the e-bikes in Juniper Hill and in Gorsefield hired per day?",
     ["Juniper Hill", "Gorsefield"], ["rides"], []),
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


SAY2 = {
    "decision": {
        "expand": ["further e-bikes", "more e-bikes", "order more", "buy more", "expand", "additional"],
        "pause": ["no e-bikes", "no more e-bikes", "no new", "no further", "no additional", "before 2028", "until 2028", "not order", "not to order"],
        "keep": ["as it is", "unchanged", "keep", "maintain", "leave the fleet", "same size", "no change"],
        "stop": ["close the scheme", "close the hire scheme", "sell", "closed", "shut"],
    },
    "late": {
        "the docking stations were delivered without locks": ["lock"],
        "the app could not take payments": ["payment"],
        "a flood damaged the store room": ["flood"],
        "two neighbours went to court about a parking place": ["court", "parking place", "neighbour"],
        "the brakes of the first bicycles were too weak": ["brake"],
        "the insurance contract was missing": ["insurance"],
        "the charging cabinets were too small for the batteries": ["cabinet"],
        "the police asked for brighter lamps": ["lamp"],
        "the staff of the workshop were on strike": ["strike"],
        "a street was dug up for water pipes": ["pipe", "street was dug"],
    },
}  # fmt: skip
WRONG_NOW2 = {
    ("Cranmoor", "service"): ["312"], ("Eastmere", "rides"): ["1020", "1,020"], ("Kelstow", "cost_final"): ["1.6"],
    ("Dellwater", "service"): ["40"], ("Lowbridge", "cost_final"): ["5.0", "5"], ("Ashcombe", "rides"): ["90"],
    ("Ashcombe", "decision"): ["further e-bikes"], ("Inverlow", "decision"): ["close the scheme", "sell"],
    ("Gorsefield", "decision"): ["before 2028"], ("Hartsea", "cost_final"): ["2.2"],
}  # fmt: skip
KIND2 = {
    "planned": ["tender result"], "cost_plan": ["tender result"], "service": ["yearly review", "erratum"],
    "rides": ["yearly review", "erratum"], "cost_final": ["auditor's letter", "auditor's notice", "erratum"],
    "subsidy": ["auditor's letter"], "start_real": ["local news"], "late": ["local news"], "decision": ["committee minutes"],
}  # fmt: skip
WORLD1, WORLD2 = (DATA, SAY, WRONG_NOW, KIND), (DATA2, SAY2, WRONG_NOW2, KIND2)
SETS = {"dev": (DEV, "library"), "test": (TEST, "library"), "test2": (TEST2, "library2")}


def world(question: tuple) -> tuple[dict, dict, dict, dict]:
    """The facts, the words, the outdated values and the proving documents that belong to a question."""
    return WORLD2 if question[0].startswith("x") else WORLD1


def cells(question: tuple) -> list[dict]:
    """One cell per town and column: what must be said, and what must not."""
    (data, words, outdated, kinds), out = world(question), []
    for town in question[3]:
        for column in question[4]:
            value = data["towns"][town][column]
            if value is None:
                say = None  # the right answer is that nobody knows
            elif column in words:
                say = words[column][value]
            else:
                say = [str(value)] + ([str(int(value))] if str(value).endswith(".0") else [])
            sources = [d["id"] for d in data["documents"][town] if d["kind"] in kinds[column]]
            row = {"town": town, "column": column, "value": str(value), "say": say, "sources": sources}
            out.append(row | {"never": outdated.get((town, column), [])})
    return out
