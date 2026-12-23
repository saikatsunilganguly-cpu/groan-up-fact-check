# Groan-Up Fact Check

A dad-joke fact checker that only answers with facts it can verify. It retrieves matching facts from a curated list, then asks a hosted open-source model to answer using only those facts. If the facts don't cover a question, it says so instead of making something up.

**[Try the live demo](https://groan-up-fact-check-09pr.onrender.com)** (free hosting, so the first load after a quiet spell can take up to a minute).

Built as a portfolio project on [Nebius Token Factory](https://tokenfactory.nebius.com/), an OpenAI-compatible inference platform.

![The Case File screen: a fact stamped "In the files" with its source and a punchline](docs/case_file.png)

## How it works

```
question ──► keyword retrieval over data/facts.json ──► up to 3 facts
                                                          │
       no match: refuse, no model call                    ▼
                                    hosted model picks the fact that answers, or refuses
                                                          │
       checks on the reply (citation, numbers) ◄──────────┘
                     │
                     ▼
  web page: the fact file's own wording + source + a punchline from data/jokes.json
```

Design choices:

- **The model never writes the facts you see on the web page.** It chooses which fact answers; the page shows that fact word for word. The command-line version does show the model's reply, after the checks below.
- **Checks on every reply.** No valid citation means a refusal. A number missing from the cited fact means the fact is shown word for word.
- **Known limits.** The model can still pick a fact that doesn't answer the question, and in the command line a wrong claim made only in words could get through. Keyword retrieval misses rewordings such as "Which world is the biggest?". The same question can get a slightly different verdict on different runs.
- **Spending limits.** A daily cap on model calls, a per-visitor rate limit, and a cache of repeat questions. They are held in memory and reset on restart, so they are not a substitute for a provider-side limit.
- **Every fact has a source link**, and the tests fail if one is added without it.
- **Practice mode.** Without an API key the app runs with no spend and labels the closest match as unchecked.
- **Accessibility.** Animation follows the system's reduced-motion setting and has an on-page switch; results are announced to screen readers. Not yet tested with a screen reader or audited.

## Quick start

```bash
git clone https://github.com/saikatsunilganguly-cpu/groan-up-fact-check.git
cd groan-up-fact-check
pip install -r requirements-dev.txt

# Offline mode (no credits used)
python src/fact_checker.py

# Online mode (uses Token Factory credits)
export NEBIUS_API_KEY="your-key-here"
export TOKEN_FACTORY_MODEL="zai-org/GLM-5.4"   # list the models your key can use with client.models.list()
export TOKEN_FACTORY_BASE_URL="https://api.tokenfactory.eu-south1.nebius.com/v1/"   # use the base_url shown in your console
python src/fact_checker.py
```

Never commit your API key. Keep it in an environment variable. `.gitignore` already excludes `.env` files.

## Web app

```bash
uvicorn web:app --app-dir src
```

Then open http://127.0.0.1:8000. Settings are listed in [.env.example](.env.example).

### Deploy

`render.yaml` and `Dockerfile` describe a Render web service: create a Blueprint from this repository and enter `NEBIUS_API_KEY` in the dashboard. After deploying, check `/healthz`, ask one question, and confirm that rate limiting applies per visitor: more than ten quick questions from one connection should be refused. Render needs `CLIENT_IP_HEADER` (set in `render.yaml`); other hosts may need `TRUSTED_PROXY_HOPS`.

## Tests and evaluation

```bash
python -m pytest -q tests          # no model calls; browser tests need: playwright install chromium
python src/evaluate.py             # offline retrieval accuracy
python src/evaluate.py --online --max-requests 60   # adds answer accuracy (uses credits, capped by --max-requests)
```

Results: see [docs/eval_results.md](docs/eval_results.md).

## Project layout

```
data/facts.json            verified facts with sources
data/eval_questions.json   labelled questions for evaluation
src/fact_checker.py        retrieval, model call, reply checks, CLI
src/web.py                 web server, limits, cache
web/                       Case File page (HTML, CSS, JavaScript)
data/jokes.json            punchlines, kept apart from facts
src/evaluate.py            accuracy report
tests/                     unit tests
docs/                      evaluation results and notes
```

## Roadmap

- Add more facts, each with a source, reviewed before publishing.
- Add a spoken demo.
- Compare two or three models on the same evaluation set and report cost per correct answer.

## Licence

MIT. See [LICENSE](LICENSE).
