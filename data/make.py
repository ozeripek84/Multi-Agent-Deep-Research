"""Writes the library: 12 invented towns, their electric bus programmes, and the documents about them.

The truth is fixed first (facts.json) and the documents are written from it, so an exam can know for
certain what is right. Old plans, rumours and corrections are in the documents on purpose.

python data/make.py
"""

import json
import random
from pathlib import Path

HERE = Path(__file__).parent
dice = random.Random(2027)

# town: operator, buses planned / in service, cost planned / final (million), start planned / real,
# winter range km, charging, why it was late, subsidy %, decision of the council, and what is special
T = {
    "Alderwick": ("Norvane Transit", 24, 22, 14.0, 15.6, "March 2024", "June 2024", 168, "depot", "the grid connection came late", 45, "expand"),
    "Brackmere": ("Helmsby Lines", 40, 31, 23.5, 27.9, "January 2024", "September 2024", 141, "stops", "chargers at the stops failed the safety test", 50, "pause"),
    "Corrin Bay": ("Seaway Mobility", 18, 18, 10.8, 10.2, "May 2024", "May 2024", 176, "depot", "", 40, "expand"),
    "Dunmarsh": ("Norvane Transit", 30, 26, 18.0, 21.4, "April 2024", "November 2024", 133, "depot", "a fault in the battery cooling had to be repaired", 55, "pause"),
    "Elverton": ("Quill & Dale", 12, 12, 7.1, 7.9, "August 2024", "October 2024", 159, "stops", "there were not enough trained drivers", 35, "keep"),
    "Farrowgate": ("Helmsby Lines", 36, 34, 21.0, 22.3, "February 2024", "April 2024", 182, "depot", "the new depot roof was finished late", 48, "expand"),
    "Glenhollow": ("Tarnside Buses", 15, 9, 9.4, None, "June 2024", "February 2025", 118, "stops", "the supplier delivered the buses late", 60, "stop"),
    "Harrowby": ("Seaway Mobility", 28, 27, 16.5, 17.0, "March 2024", "May 2024", 164, "stops", "roadworks blocked two charging sites", 42, "keep"),
    "Islebrook": ("Quill & Dale", 20, 20, 12.2, 11.9, "July 2024", "July 2024", 171, "depot", "", 38, "expand"),
    "Kestrel Point": ("Tarnside Buses", 10, 8, 6.3, 7.4, "September 2024", "January 2025", 126, "depot", "sea salt damaged the charging plugs", 52, "pause"),
    "Larkford": ("Norvane Transit", 33, 33, 19.8, 20.6, "January 2024", "March 2024", 187, "stops", "the software for the timetable was not ready", 44, "expand"),
    "Mossbridge": ("Harbour & Hill", 22, 19, 13.1, 14.8, "May 2024", "December 2024", None, "depot", "a court case about the contract took months", 47, "keep"),
}  # fmt: skip
KEYS = "operator planned service cost_plan cost_final start_plan start_real winter charging late subsidy decision".split()
FACTS = {town: dict(zip(KEYS, row, strict=True)) for town, row in T.items()}
# What changed after the first report: the later document is right.
CORRECTED = {
    "Brackmere": ("service", 31, 36),
    "Larkford": ("winter", 187, 205),
    "Kestrel Point": ("cost_final", 7.4, 6.8),
}
REVERSED = {"Dunmarsh": ("expand", "pause"), "Elverton": ("stop", "keep"), "Islebrook": ("keep", "expand")}
RUMOUR = {"Alderwick": ("service", 15), "Harrowby": ("cost_final", 24.0), "Farrowgate": ("winter", 95)}
DECIDED = {
    "expand": "to buy more electric buses",
    "pause": "to buy no further electric buses for two years",
    "keep": "to keep the present number of electric buses",
    "stop": "to end the programme and sell the electric buses",
}
CHARGING = {"depot": "overnight in the depot", "stops": "with fast chargers at the end stops"}


def n(low: int, high: int) -> int:
    return dice.randint(low, high)


def month() -> str:
    return dice.choice(["January", "February", "March", "April", "May", "June", "October", "November"])


def asides(kind: str, town: str) -> list[str]:
    """What else stands in such a document: true, full of numbers, and no answer to any question."""
    rest = {
        "press release": [
            f"At present the town has {n(210, 390)} diesel buses, and the oldest of them is {n(13, 19)} years old.",
            f"The mayor signed the papers in the town hall in front of about {n(60, 90)} guests.",
            f"Each bus has room for {n(70, 88)} passengers and two wheelchairs.",
            f"The maker of the buses employs {n(1100, 4900):,} people and gives a guarantee of {n(6, 9)} years.",
            "A single ticket will cost the same as before.",
            f"The old diesel buses will be sold to a dealer, who pays about {n(3, 9)},000 pounds for each of them.",
            f"Residents can see a first bus on the market square in {month()}.",
        ],
        "newspaper article": [
            f"{town} has used diesel buses since 19{n(31, 58)}.",
            f"On a cold morning we rode line {n(2, 9)} from the station to the hospital, which took {n(21, 39)} minutes.",
            f"A woman of {n(66, 84)} told us that she misses the sound of the old engines.",
            f"The bus drivers took a course of {n(3, 9)} days before they were allowed to drive.",
            f"The bakery at the station sells about {n(210, 380)} rolls a day to people who wait for the bus.",
            f"A day ticket costs {n(4, 7)} pounds and {n(10, 90)} pence.",
            "A school class has painted a picture of the bus, and it hangs in the waiting room.",
            f"The bridge on the way to the station will be closed for {n(3, 8)} weeks in summer.",
        ],
        "annual report": [
            f"The diesel fleet had {n(210, 390)} vehicles, {n(3, 9)} fewer than a year before.",
            f"All buses together carried {n(2, 8)},{n(100, 999)},000 passengers.",
            f"{n(88, 94)} percent of all trips were on time, and the target was 95.",
            f"A diesel bus drove {n(410, 590)} km on a full tank.",
            f"The workshop hired {n(3, 9)} mechanics, and {n(2, 6)} retired.",
            f"Income from tickets rose by {n(2, 7)} percent.",
            f"There were {n(210, 690)} complaints, most of them about full buses on school days.",
            f"The company paid {n(210, 480)},000 pounds for new bus shelters.",
        ],
        "audit": [
            f"The office also looked at the repair of the town hall, which cost {n(210, 890)},000 pounds.",
            f"The office read {n(410, 980)} documents and spoke with {n(8, 19)} people.",
            f"In {n(3, 9)} cases a signature was missing. These were added later.",
            f"The contract for the cleaning of the depot was not put out to tender. It is worth {n(21, 88)},000 pounds a year.",
            f"The office recommends keeping all invoices for {n(8, 12)} years.",
            f"The next audit deals with the swimming pool and begins in {month()}.",
            "The head of the audit office thanks the staff of the town for their help.",
        ],
        "council minutes": [
            f"{n(19, 33)} members were present, and {n(2, 5)} sent their apologies.",
            f"The council first spoke about the swimming pool. It will stay closed until {month()}, and the repair costs {n(210, 890)},000 pounds.",
            f"A petition with {n(410, 990)} signatures asks for a crossing near the school. The traffic department will look into it.",
            f"The fee for market stalls rises from {n(11, 15)} to {n(16, 19)} pounds.",
            "Two members asked for a report on the street lights. It will be presented at the next meeting.",
            "The council decided to plant new trees along the river.",
            f"The meeting ended at {n(8, 10)}:{n(10, 50)} in the evening.",
        ],
        "correction": [
            f"The report was printed in {n(210, 890)} copies. New copies can be fetched from the town hall.",
            "We thank the reader who wrote to us. All other figures in the report stay as they were.",
            f"The telephone number of the press office has also changed. It is open on {n(3, 5)} days a week.",
        ],
    }["audit" if kind.startswith("audit") else kind]
    return dice.sample(rest, min(6, len(rest)))


TIED = (
    "That was ",
    "They will ",
    "After a long ",
    "It decided ",
    "The national ",
    "The final ",
    "Several invoices",
    "The vote ",
)
docs: list[dict] = []


def add(town: str, kind: str, when: str, title: str, *sentences: str) -> None:
    body = [s for s in sentences if s]
    spare = asides(kind, town)
    for line in spare:  # anywhere, but never between two sentences that belong together
        places = [i for i in range(1, len(body) + 1) if i == len(body) or not body[i].startswith(TIED)]
        body.insert(dice.choice(places), line)
    docs.append({"town": town, "kind": kind, "date": when, "title": title, "text": " ".join(body)})


for town, f in FACTS.items():
    was = {k: v for k, v in f.items()}
    if town in CORRECTED:
        was[CORRECTED[town][0]] = CORRECTED[town][2]
    add(town, "press release", "2023-06-12", f"{town} orders electric buses",
        f"The town of {town} has signed a contract for {f['planned']} electric buses.",
        f"They will be run by {f['operator']} and charged {CHARGING[f['charging']]}.",
        f"The programme is expected to cost {f['cost_plan']} million pounds.",
        f"The first bus should carry passengers in {f['start_plan']}.")  # fmt: skip
    rumour = ""
    if town in RUMOUR:
        key, value = RUMOUR[town]
        rumour = {"service": f"A reader told us that only {value} of the buses are really on the road.",
                  "cost_final": f"People in the market hall say that the whole thing cost {value} million pounds.",
                  "winter": f"One driver, who did not want to be named, said that the buses manage {value} km in winter."}[key]  # fmt: skip
    add(town, "newspaper article", "2025-01-20", f"Electric buses in {town}: a look back",
        f"The electric buses of {town} carried their first passengers in {f['start_real']}.",
        f"That was later than planned, because {f['late']}." if f["late"] else "That was exactly as planned.",
        rumour, "Passengers we met at the station liked how quiet the buses are.")  # fmt: skip
    winter = (
        f"On the coldest days a full battery lasted for {was['winter']} km."
        if was["winter"]
        else "The range in winter was not measured."
    )
    add(town, "annual report", "2025-03-31", f"{f['operator']}: annual report for {town}",
        f"At the end of the year {was['service']} electric buses were in service in {town}.",
        winter, "The electric buses needed fewer repairs than the diesel buses.")  # fmt: skip
    if f["cost_final"]:
        add(town, "audit report", "2025-06-15", f"Audit of the electric bus programme in {town}",
            f"The audit office checked all invoices of the electric bus programme in {town}.",
            f"The final cost was {was['cost_final']} million pounds.",
            f"The national government paid {f['subsidy']} percent of it.")  # fmt: skip
    else:
        add(town, "audit notice", "2025-06-15", f"Audit of the electric bus programme in {town} is delayed",
            f"The audit office cannot yet say what the electric bus programme in {town} has cost.",
            "Several invoices are missing. A date for the final report has not been set.")  # fmt: skip
    first = REVERSED[town][0] if town in REVERSED else f["decision"]
    add(town, "council minutes", "2025-10-08", f"{town} town council, meeting of 8 October 2025",
        f"The council discussed the electric buses of {town}.",
        f"After a long debate it decided {DECIDED[first]}.", "The vote was public.")  # fmt: skip
    if town in REVERSED:
        add(town, "council minutes", "2026-05-13", f"{town} town council, meeting of 13 May 2026",
            f"The council looked again at the electric buses of {town} and withdrew its decision of October 2025.",
            f"It decided {DECIDED[f['decision']]}.")  # fmt: skip
    if town in CORRECTED:
        key, right, wrong = CORRECTED[town]
        what = {"service": f"The number of electric buses in service in {town} was given as {wrong}. The right number is {right}, because the others were waiting for repairs.",
                "winter": f"The range on the coldest days in {town} was given as {wrong} km. That was measured in October. The right value is {right} km.",
                "cost_final": f"One invoice was counted twice. The final cost of the programme in {town} was not {wrong} but {right} million pounds."}[key]  # fmt: skip
        if key == "cost_final":  # here the first figure was too low
            what = f"One invoice was forgotten. The final cost of the programme in {town} was not {wrong} but {right} million pounds."
        add(town, "correction", "2025-11-20", f"Correction to an earlier report on {town}", what)

for title, text in [
    ("How batteries behave in the cold", "A battery gives less energy when it is cold. Makers of electric buses often state the range at 20 degrees. In frost it can be a third lower."),
    ("Hydrogen buses in the north", "Three northern regions tried hydrogen buses. The fuel cost more than expected, and two of the regions have returned to diesel."),
    ("What a fast charger costs", "A fast charger for buses costs between 200,000 and 400,000 pounds. The connection to the grid is often the larger part of the bill."),
    ("Trams or buses?", "A tram line carries more people than a bus line, but it takes ten years to build. Small towns rarely choose it."),
    ("Norvane Transit buys a rival", "Norvane Transit has bought a small coach company. The bus services for towns are not affected."),
    ("Helmsby Lines has a new director", "Helmsby Lines has a new director. She worked for a railway company before."),
]:  # fmt: skip
    docs.append({"town": "", "kind": "magazine", "date": "2025-09-01", "title": title, "text": text})

dice.shuffle(docs)
out = HERE / "library"
out.mkdir(exist_ok=True)
for old in out.glob("*.md"):
    old.unlink()
for number, d in enumerate(docs, start=1):
    d["id"] = f"D{number:02d}"
    head = f"---\nid: {d['id']}\ndate: {d['date']}\nkind: {d['kind']}\n---\n"
    (out / f"{d['id']}.md").write_text(f"{head}# {d['title']}\n\n{d['text']}\n", encoding="utf-8")
where = {}
for d in docs:
    where.setdefault(d["town"] or "general", []).append(
        {"id": d["id"], "kind": d["kind"], "date": d["date"]}
    )
(HERE / "facts.json").write_text(
    json.dumps({"towns": FACTS, "documents": where}, indent=1, ensure_ascii=False) + "\n"
)
print(len(docs), "documents,", sum(len(d["text"].split()) for d in docs), "words")
