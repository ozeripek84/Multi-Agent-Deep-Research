# Multi-Agent Deep Research

Some questions have their answer in ten documents, and two of them disagree. Here a team of agents works on such a question: a lead says which places it is about, one researcher looks into each place, code throws away every finding that it cannot find in the document, and a writer sees only what is left. I measured whether the team is worth its price.

It is built with LangGraph and measured with a small open model (`qwen3.5:4b`) on free GitHub runners. Nothing here needs an API key.

```mermaid
flowchart LR
    Q([question]) --> P[plan<br/><i>model</i>]
    P -->|no place named| N[find the place<br/><i>model</i>]
    P -->|one place each| R1[researcher<br/><i>model</i>]
    P --> R2[researcher<br/><i>model</i>]
    P --> R3[researcher<br/><i>model</i>]
    N --> R1
    R1 --> C[check<br/>quote, place, numbers]
    R2 --> C
    R3 --> C
    C --> W[write<br/><i>model</i>]
    W --> F[proofread<br/>sources, numbers, gaps]
    F -->|once more| W
    F --> A([report])
```

"What did A, B and C cost?" becomes "What did A cost?", "What did B cost?" and "What did C cost?". Code does this splitting, the model only names the places. A researcher hands over findings: one claim, the document, and the sentence it stands in.

## Results

24 questions about e-bikes for hire in 12 invented towns. The library has 71 documents. I wrote the facts first and the documents from them, so the right answers are certain. The documents also hold what makes research hard: old plans, rumours, corrections, decisions that were withdrawn, and facts that nobody knows.

An answer is complete only if every asked fact is right. Exact checks decide, no model grades anything.

<!-- main -->
| System | Complete, of 24 | 95% interval | Right facts, of 62 | Wrong facts | Right facts with the right source | Tokens per question | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| **The team** | 20 | 67% to 96% | 58 | 1 | 46 | 6,086 | 207 |
| One agent with the same search | 15 | 42% to 83% | 45 | 6 | 39 | 1,814 | 41 |
| One search, one answer | 14 | 38% to 79% | 46 | 1 | 34 | 1,620 | 49 |
<!-- /main -->

The team got 58 of 62 facts right and one wrong. One agent got 45 right and 6 wrong. The price is three times the tokens and five times the time.

**Is it luck?** The run above uses temperature 0. Here are three more with temperature 0.7:

<!-- repeats -->
| System | Complete in each repeat | In all three | Wrong facts in each |
|---|---:|---:|---:|
| **The team** | 16, 18, 16 | 11 | 3, 5, 2 |
| One agent with the same search | 17, 16, 16 | 14 | 4, 6, 6 |
| One search, one answer | 13, 14, 12 | 10 | 4, 5, 5 |
<!-- /repeats -->

With chance in play the lead gets small: 16, 18 and 16 complete answers against 17, 16 and 16. What stays is the facts. The team got 51 to 53 of 62 right in these repeats, one agent 44 to 47, and the team wrote fewer wrong ones each time.

**So is a team worth it?** For a short question, no: one agent is faster and cheaper. For a question about many places, where a missing or a wrong fact is expensive, yes.

**By kind of question**

<!-- kinds -->
| Kind of question | **The team** | One agent with the same search | One search, one answer |
|---|---:|---:|---:|
| compare (8) | 7 | 4 | 4 |
| find first (6) | 4 | 2 | 1 |
| changed later (5) | 5 | 4 | 4 |
| rumour (3) | 2 | 3 | 3 |
| not known (2) | 2 | 2 | 2 |
<!-- /kinds -->

"Find first" means that the question hides the name of the town, as in "the town where a flood damaged the store room". "Changed later" means that an older document says something else.

<!-- caught -->
In the 24 questions the researchers handed over 127 findings, and the code refused 22 of them.
<!-- /caught -->

<details>
<summary>Every question that the team did not answer completely</summary>

<!-- failures -->
| Question | What was asked | What went wrong |
|---|---|---|
| x06 | Compare the budget and the real cost of the hire schemes in Dellwater, Inverlow and Kelstow. | Kelstow: cost plan missing |
| x11 | In which town were the brakes of the first bicycles too weak, and what has its committee decided? | Fernbank: decision missing |
| x12 | In one town a flood damaged the store room. How many e-bikes are on the road there, and what share did the region pay? | Dellwater: subsidy missing |
| x20 | How many of the e-bikes in Dellwater can people really use? | Dellwater: service wrong |
<!-- /failures -->

</details>

All reports, with the findings, the refused ones, the tokens and the seconds, are in [`evals/results`](evals/results).

### The first exam

These are the results of the second exam. The first one had 24 questions about electric buses in 12 other towns. There the first version of the team was no better than one agent, only slower. I read its mistakes and built the team anew, so the first exam is no fair test for it any more. That is why I wrote a second one, with other towns, another subject and other kinds of documents.

<!-- first -->
| System | Complete, of 24 | In the repeats | Wrong facts | In the repeats | Seconds |
|---|---:|---:|---:|---:|---:|
| The team, first version | 18 | not run | 0 | not run | 291 |
| The team as it is now | 20 | not run | 0 | not run | 179 |
| One agent with the same search | 18 | 16, 16, 13 | 4 | 3, 5, 3 | 55 |
| One search, one answer | 16 | 15, 15, 12 | 3 | 0, 1, 2 | 62 |
<!-- /first -->

The team as it is now ran only once here, and I made two small repairs after that run: a common word like "court case" is no town, and newspapers come last. The second exam ran with both.

## Run it

You need [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com).

```bash
ollama pull qwen3.5:4b
uv sync
uv run python -m research_team "Which has the longer range in winter, Farrowgate or Larkford?"
```

It prints who was sent out, what they found, what was refused and why, and the report.

**Your own library:** set `LIBRARY_DIR` to a folder of Markdown files with `date` and `kind` at the top, like those in [`data/library`](data/library).

`uv run pytest` runs the tests without a model. `uv run python evals/run.py --system team --set dev` measures the development set, and `uv run python evals/report.py` fills the tables of this page.

**A hosted model instead:** set `LLM_PROVIDER`, `LLM_MODEL` and the key in the environment, see [`.env.example`](.env.example). I have not measured a hosted model.

**Learn how it works:** [`walkthrough.ipynb`](walkthrough.ipynb) builds a smaller version step by step, with every function explained in plain words.

## Decisions

**Findings, not prose.** A claim with its sentence can be checked by code, a paragraph cannot. A finding is thrown away if the sentence is not in the document, if the document does not name the place, or if the claim has a number that the sentence does not have.

**One researcher, one place.** Nobody mixes up two towns if they only see one. The documents that one researcher reads also do not fill the context of the others.

**Code splits the question, not the model.** The first lead wrote the tasks in its own words. "What was the final cost in Kestrel Point?" became "Find the name of the town referred to as Kestrel Point", and nobody looked for the cost. Now the words of the question stay as they are.

**Newest first, newspapers last.** The writer gets the findings with title, kind and date in this order, because a correction has to beat the report that it corrects, and an office knows more than a rumour.

**Nothing found gets lost.** If the writer forgets a town twice, code puts the finding under the report.

## What did not work

- The first version sent researchers out a second time whenever something seemed to be missing. That happened in 16 of 24 questions and made it slow.
- In the second version the researchers kept only one finding each, often the outdated one. It was worse than the first: 10 of 24 complete and 7 wrong facts. I threw it away.
- Words like "court case" were taken for the name of a town. A name has to start with a capital letter now.
- My first documents were so short that one search could hold all of them. A test like that says nothing about research, so every document got sentences that are true and that nobody asks about.
- My grader missed right answers in sentences like "A, B and C decided to buy more", and it let a plan pass that was sold as the result. I repaired it and graded all old reports again with the same rules.

## Limits

- The library is invented and tidy: one fact stands in one sentence. Real reports are longer and less clear.
- 24 questions are few. Look at the intervals before you compare two systems.
- The check proves that a sentence stands in the document. It does not prove that the claim has the same meaning.
- On a machine with one processor the researchers wait for each other. "Side by side" saves time only if the model can answer several calls at once.

## Sources

The towns, companies and documents in [`data/`](data) were invented for this project and are free to use under the [MIT licence](LICENSE), like the code. Models: [Qwen 3.5](https://ollama.com/library/qwen3.5) for planning, reading and writing, [bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) for the search.

This is an independent portfolio project. It is not the system or the data of any employer.
