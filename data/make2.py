"""Writes the library of the second exam: 12 other invented towns, e-bikes for hire, other documents, other words.

python data/make2.py
"""

import json
import random
from pathlib import Path

HERE = Path(__file__).parent
dice = random.Random(2028)

# town: operator, e-bikes ordered / on the road, cost planned / final (million), opened, rides a day,
# why it opened late, share paid by the region %, decision of the committee
T = {
    "Ashcombe": ("Pedalworks", 240, 228, 1.8, 2.1, "May 2025", 610, "the docking stations were delivered without locks", 30, "pause"),
    "Birchley": ("Roll On", 160, 160, 1.2, 1.3, "April 2025", 485, "", 25, "expand"),
    "Cranmoor": ("Pedalworks", 320, 275, 2.6, 3.4, "July 2025", 540, "the app could not take payments", 40, "keep"),
    "Dellwater": ("Free Wheel Union", 90, 84, 0.7, 0.8, "June 2025", 195, "a flood damaged the store room", 50, "expand"),
    "Eastmere": ("Blue Saddle", 410, 396, 3.1, 3.3, "March 2025", 870, "two neighbours went to court about a parking place", 20, "keep"),
    "Fernbank": ("Roll On", 130, 97, 1.1, 1.6, "August 2025", 240, "the brakes of the first bicycles were too weak", 45, "stop"),
    "Gorsefield": ("Blue Saddle", 200, 188, 1.6, 1.5, "May 2025", 455, "", 35, "expand"),
    "Hartsea": ("Pedalworks", 280, 262, 2.2, None, "September 2025", 730, "the insurance contract was missing", 28, "pause"),
    "Inverlow": ("Free Wheel Union", 75, 71, 0.6, 0.9, "October 2025", 130, "the charging cabinets were too small for the batteries", 55, "keep"),
    "Juniper Hill": ("Blue Saddle", 350, 318, 2.9, 3.0, "April 2025", None, "the police asked for brighter lamps", 22, "expand"),
    "Kelstow": ("City Spokes", 190, 176, 1.4, 1.9, "June 2025", 365, "the staff of the workshop were on strike", 38, "pause"),
    "Lowbridge": ("Roll On", 260, 251, 2.0, 2.4, "May 2025", 590, "a street was dug up for water pipes", 33, "stop"),
}  # fmt: skip
KEYS = "operator planned service cost_plan cost_final start_real rides late subsidy decision".split()
FACTS = {town: dict(zip(KEYS, row, strict=True)) for town, row in T.items()}
CORRECTED = {"Cranmoor": ("service", 312), "Eastmere": ("rides", 1020), "Kelstow": ("cost_final", 1.6)}  # first report
REVERSED = {"Ashcombe": "expand", "Inverlow": "stop", "Gorsefield": "pause"}  # the older decision
RUMOUR = {"Dellwater": ("service", 40), "Lowbridge": ("cost_final", 5.0), "Ashcombe": ("rides", 90)}
DECIDED = {
    "expand": "to order further e-bikes",
    "pause": "to order no e-bikes before 2028",
    "keep": "to leave the fleet as it is",
    "stop": "to close the scheme and sell the e-bikes",
}


def n(low: int, high: int) -> int:
    return dice.randint(low, high)


def asides(kind: str, town: str) -> list[str]:
    """What else stands in such a document: true, full of numbers, and no answer to any question."""
    rest = {
        "tender result": [
            f"{n(3, 7)} companies had sent an offer, and {n(1, 2)} of them came too late.",
            f"Each e-bike weighs {n(22, 29)} kilos and carries a basket for {n(8, 15)} kilos of shopping.",
            f"There will be {n(12, 38)} docking stations, most of them near schools and shops.",
            f"Half an hour will cost {n(1, 2)} pounds, and students pay half.",
            f"The supplier keeps spare parts for {n(7, 12)} years.",
            f"The town also bought {n(11, 48)} new benches from another company.",
        ],
        "local news": [
            f"The bakery on the square gave away {n(150, 400)} buns that morning.",
            f"A retired teacher of {n(67, 84)} was the first in the queue.",
            f"Our reporter needed {n(9, 24)} minutes from the station to the lake.",
            f"{town} had no hire bicycles since 19{n(51, 79)}, when an older company gave up.",
            f"The cycling club has {n(110, 480)} members and offers a course every {dice.choice(['Monday', 'Tuesday', 'Friday'])}.",
            "The brass band played in the rain, and nobody seemed to mind.",
        ],
        "yearly review": [
            f"The hotline took {n(210, 980)} calls, most of them about forgotten passwords.",
            f"{n(12, 48)} helmets were lost and {n(5, 11)} were found again.",
            f"Customers gave the service {n(3, 4)}.{n(1, 9)} out of 5 stars.",
            f"The workshop mended {n(110, 690)} flat tyres.",
            f"{n(51, 68)} percent of the customers live in the town itself.",
            f"The company now has {n(14, 46)} employees in {town}.",
        ],
        "auditor's letter": [
            f"We also looked at the new playground, which cost {n(110, 890)} thousand pounds.",
            f"We read {n(210, 940)} receipts and spoke with {n(5, 14)} people.",
            f"In {n(2, 9)} cases the date was missing and was added by hand.",
            f"The rent for the store room is {n(11, 29)} thousand pounds a year and was not compared with other offers.",
            "We thank the treasurer for the good coffee and the tidy folders.",
            f"Our next letter deals with the library and will be {n(20, 45)} pages long.",
        ],
        "committee minutes": [
            f"{n(9, 17)} members came, and {n(1, 4)} were ill.",
            f"The committee heard that {n(21, 64)} trees have to be cut back before winter.",
            f"The fee for the car park goes up by {n(10, 40)} pence.",
            "A resident complained about the noise of the fountain at night.",
            f"The chair closed the meeting after {n(70, 170)} minutes.",
            "The minutes of the last meeting were accepted without a change.",
        ],
        "erratum": [
            "We are sorry for the mistake and thank the reader who noticed it.",
            f"The review was printed in {n(210, 890)} copies.",
            "All other figures stay as they were.",
        ],
    }["auditor's letter" if kind.startswith("auditor") else kind]
    return dice.sample(rest, min(5, len(rest)))


TIED = ("They were hired ", "It opened ", "It decided ", "In the end ", "The region ", "Some receipts ")
docs: list[dict] = []


def add(town: str, kind: str, when: str, title: str, *sentences: str) -> None:
    body = [s for s in sentences if s]
    for line in asides(kind, town):  # anywhere, but never between two sentences that belong together
        places = [i for i in range(1, len(body) + 1) if i == len(body) or not body[i].startswith(TIED)]
        body.insert(dice.choice(places), line)
    docs.append({"town": town, "kind": kind, "date": when, "title": title, "text": " ".join(body)})


for i, (town, f) in enumerate(FACTS.items()):
    told = dict(f)
    if town in CORRECTED:
        told[CORRECTED[town][0]] = CORRECTED[town][1]
    odd = i % 2  # two ways to say everything
    add(town, "tender result", "2024-09-02", f"E-bikes for hire: {town} has chosen a company",
        f"{f['operator']} will run the hire scheme in {town}." if odd else f"The hire scheme in {town} goes to {f['operator']}.",
        f"The town orders {f['planned']} e-bikes.",
        f"The budget is {f['cost_plan']} million pounds." if odd else f"The council has set aside {f['cost_plan']} million pounds for it.")  # fmt: skip
    rumour = ""
    if town in RUMOUR:
        key, value = RUMOUR[town]
        rumour = {"service": f"Somebody in the queue claimed that only {value} e-bikes really work.",
                  "cost_final": f"At the market people say that the scheme has swallowed {value} million pounds.",
                  "rides": f"A taxi driver believes that there are no more than {value} rides a day."}[key]  # fmt: skip
    add(town, "local news", "2025-11-08", f"{town} on two wheels",
        f"Since {f['start_real']} everybody can hire an e-bike in {town}." if odd else f"The hire scheme in {town} opened in {f['start_real']}.",
        (f"It opened later than promised, because {f['late']}." if f["late"] else "It opened on the promised day."),
        rumour)  # fmt: skip
    add(town, "yearly review", "2026-01-30", f"{f['operator']} in {town}: our first year",
        f"On the last day of the year {told['service']} e-bikes were on the road in {town}." if odd else f"At the end of December {town} had {told['service']} e-bikes on the road.",
        f"They were hired {told['rides']} times a day on average." if told["rides"] else "The rides were not counted, because the counter was broken.")  # fmt: skip
    if f["cost_final"]:
        add(town, "auditor's letter", "2026-03-16", f"Letter of the auditor: the hire scheme in {town}",
            f"We have gone through the books of the hire scheme in {town}.",
            f"In the end it cost {told['cost_final']} million pounds.",
            f"The region carried {f['subsidy']} percent of that.")  # fmt: skip
    else:
        add(town, "auditor's notice", "2026-03-16", f"Letter of the auditor: {town} has to wait",
            f"We cannot say yet what the hire scheme in {town} has cost.",
            "Some receipts are still at the court, and nobody could tell us when they come back.")  # fmt: skip
    add(town, "committee minutes", "2026-02-11", f"Transport committee of {town}, 11 February 2026",
        f"The committee spoke about the e-bikes for hire in {town}.",
        f"It decided {DECIDED[REVERSED.get(town, f['decision'])]}.")  # fmt: skip
    if town in REVERSED:
        add(town, "committee minutes", "2026-06-24", f"Transport committee of {town}, 24 June 2026",
            f"The e-bikes for hire in {town} were on the agenda again, and the decision of February was cancelled.",
            f"It decided {DECIDED[f['decision']]}.")  # fmt: skip
    if town in CORRECTED:
        key, wrong = CORRECTED[town]
        right = f[key]
        add(town, "erratum", "2026-05-04", f"A mistake in our text about {town}",
            {"service": f"We wrote that {town} had {wrong} e-bikes on the road. That was the number in summer. On the last day of the year it was {right}.",
             "rides": f"We wrote that the e-bikes in {town} were hired {wrong} times a day. That was the best day of the year. The average is {right}.",
             "cost_final": f"We wrote that the hire scheme in {town} cost {wrong} million pounds. One bill had slipped behind a cupboard, and the right sum is {right} million pounds."}[key])  # fmt: skip

for title, text in [
    ("How long does an e-bike last?", "Hire e-bikes are ridden hard. Makers promise eight years, and most fleets replace them after five."),
    ("Helmets for everybody?", "Some countries ask for a helmet on every e-bike. Doctors are in favour, and hire companies fear for their customers."),
    ("Blue Saddle looks for mechanics", "Blue Saddle is looking for mechanics in the whole country. The company pays for the training."),
    ("Roll On moves its office", "Roll On has moved its office to a former cinema. Nothing changes for the hire schemes."),
    ("What a docking station costs", "A docking station costs between 9 and 40 thousand pounds. The price depends on the cable under the street."),
]:  # fmt: skip
    docs.append({"town": "", "kind": "magazine", "date": "2026-01-05", "title": title, "text": text})

dice.shuffle(docs)
out = HERE / "library2"
out.mkdir(exist_ok=True)
for old in out.glob("*.md"):
    old.unlink()
where: dict[str, list] = {}
for number, d in enumerate(docs, start=1):
    name = f"D{number:02d}"
    head = f"---\nid: {name}\ndate: {d['date']}\nkind: {d['kind']}\n---\n"
    (out / f"{name}.md").write_text(f"{head}# {d['title']}\n\n{d['text']}\n", encoding="utf-8")
    where.setdefault(d["town"] or "general", []).append({"id": name, "kind": d["kind"], "date": d["date"]})
(HERE / "facts2.json").write_text(json.dumps({"towns": FACTS, "documents": where}, indent=1, ensure_ascii=False) + "\n")
print(len(docs), "documents,", sum(len(d["text"].split()) for d in docs), "words")
