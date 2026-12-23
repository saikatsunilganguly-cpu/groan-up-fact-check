# data/

| File | What it is |
|---|---|
| `dad_facts.csv` | The facts list. One row per fact, two sources each. |
| `blocklist.txt` | Words that remove a joke from the pool. |
| `jokes_demo.csv` | The 300 to 500 jokes users will see, hand-picked (you create this). |
| `scripts/voice.py` | bucketdad's openers, closers, nicknames and "I don't know" lines. |
| `scripts/dadify.py` | Wraps facts and jokes in bucketdad's voice. |
| `scripts/clean_jokes.py` | Filters the dad jokes dataset into a clean pool. |
| `scripts/build_corpus.py` | Builds `build/corpus.txt` and `build/instructions.txt`. |
| `scripts/validate_facts.py` | Checks the facts file against the rules. |

Generated files (`build/`, `jokes_clean.csv`, review and candidate files) are not committed. The scripts rebuild them.

## Fact categories

| Category | What goes in it |
|---|---|
| `money` | How money behaves: interest, inflation, debt. Concepts, never product advice. |
| `practical_life_skills` | Things you need once you run your own life: labels, cars, laundry. |
| `how_things_used_to_work` | Why old words and icons survive: dial, hang up, save icon. |
| `safety_and_common_sense` | Short, well-established safety rules from fire and weather agencies. |
| `word_origins` | Where everyday words came from. |
| `animal_oddities` | Fun: strange but true animal facts. |
| `science_and_space` | Fun: surprising science you can picture. |

## Fact rules

- One or two sentences, 250 characters at most, no question marks (it's read aloud).
- True everywhere, or says where it applies. No prices, populations or records that go stale.
- Nothing contested, political, medical or legal, and no money products.
- Two independent sources on different sites. Prefer government, university, museum and standards pages.

## Status column

| Status | Meaning |
|---|---|
| `sources_found` | Two sources found and linked, not yet checked by a person. |
| `verified` | You opened both links, both support the fact as worded, and `date_verified` is filled in. |
| `rejected` | Failed the check. Kept so it isn't re-added by accident. |

Only `verified` facts go into training data and the demo.
