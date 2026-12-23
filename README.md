# Groan-Up Fact Check

A dad-joke fact checker that only answers with facts it can verify. It retrieves matching facts from a curated list, then asks a hosted open-source model to answer using only those facts. If the facts don't cover a question, it says so instead of making something up.

Built as a portfolio project on [Nebius Token Factory](https://tokenfactory.nebius.com/), an OpenAI-compatible inference platform.

## How it works

```
question ──► keyword retrieval over data/facts.json ──► top facts
                                                          │
                     hosted model (Token Factory API) ◄───┘
                     "answer ONLY from these facts, cite the id"
                                                          │
                     answer + cited fact id + token usage log
```

Design choices:

- **Grounded answers.** The model sees only retrieved facts, and must cite a fact id. A reply without a valid citation is replaced by a refusal. A reply containing a number the cited facts don't contain is replaced by the facts word for word.
- **Known limit.** Those checks cover citations and numbers only. A wrong claim made purely in words could still get through.
- **Every fact has a source.** The test suite fails if a fact is added without one.
- **Budget guard.** A request cap stops the app before free credits run out.
- **Offline mode.** Without an API key the app still runs with no spend. It shows the closest matching fact and says it can't check whether that answers the question.
- **Measured.** `src/evaluate.py` reports retrieval accuracy and, online, answer accuracy across direct, paraphrased, false-premise and out-of-scope (trick) questions, and writes `docs/eval_results.md`.

## Quick start

```bash
git clone https://github.com/saikatsunilganguly-cpu/groan-up-fact-check.git
cd groan-up-fact-check
pip install -r requirements.txt

# Offline mode (no credits used)
python src/fact_checker.py

# Online mode (uses Token Factory credits)
export NEBIUS_API_KEY="your-key-here"
export TOKEN_FACTORY_MODEL="zai-org/GLM-5.4"   # list the models your key can use with client.models.list()
export TOKEN_FACTORY_BASE_URL="https://api.tokenfactory.eu-south1.nebius.com/v1/"   # use the base_url shown in your console
python src/fact_checker.py
```

Never commit your API key. Keep it in an environment variable. `.gitignore` already excludes `.env` files.

## Tests and evaluation

```bash
python -m pytest -q tests          # unit tests, no network
python src/evaluate.py             # offline retrieval accuracy
python src/evaluate.py --online --max-requests 60   # adds answer accuracy (uses credits, capped by --max-requests)
```

Results: see [docs/eval_results.md](docs/eval_results.md).

## Project layout

```
data/facts.json            verified facts with sources
data/eval_questions.json   labelled questions for evaluation
src/fact_checker.py        retrieval, model call, budget guard, CLI
src/evaluate.py            accuracy report
tests/                     unit tests
docs/                      evaluation results and notes
```

## Roadmap

- Add more facts, each with a source, reviewed before publishing.
- Add a web front end and a spoken demo.
- Compare two or three models on the same evaluation set and report cost per correct answer.

## Licence

MIT. See [LICENSE](LICENSE).
