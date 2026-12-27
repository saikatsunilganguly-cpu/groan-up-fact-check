# Risk register

Reviewed every Sunday. Likelihood and impact: Low, Medium, High.

| # | Risk | Likelihood | Impact | Mitigation | Owner | Status |
|---|---|---|---|---|---|---|
| R1 | The model invents facts | High (certain) | High | All model output labelled "AI, may be wrong"; verified facts shown separately; fidelity check in Sprint 2 | Sai | Open |
| R2 | A fact is wrong or a source doesn't say what we claim | Medium | High | Two independent sources per fact; a person opens both links before marking a fact verified; `validate_facts.py` blocks same-site pairs | Sai | Open |
| R3 | Free GPU time runs out or a session disconnects | Medium | Medium | Small model; checkpoints every few hundred steps uploaded to Hugging Face; train in chunks | Sai | Open |
| R4 | Licence or attribution mistakes | Low | Medium | `ATTRIBUTIONS.md` kept from day one; mixed corpus not published (TinyStories is share-alike) | Sai | Open |
| R5 | Crude jokes reach the training data or demo | Medium | High | Strict blocklist plus better-profanity; read 300 random jokes; every demo joke read by hand | Sai | Open |
| R6 | Jokes and facts get confused | Medium | Medium | Mystery is only the format: every card shows "Dad fact (verified)" or "Dad joke" after the reveal | Sai | Open |
| R7 | Randomness looks broken (four facts in a row) | High | Low | Simulate 1,000 draws; optional cap of three in a row ready if testers complain | Sai | Open |
| R8 | Scope creep | Medium | Medium | Three layers are fixed; extras go to the v0.2 list | Sai | Open |
| R9 | Low-energy or busy days (exam 18 Dec, job search, holidays) | High | Medium | Every sprint has a minimum win; Sprint 2 planned lighter | Sai | Open |
| R10 | Terms on AI-generated training data | Low | Medium | Facts are human-written and checked; wrappings come from rule-based templates, not another AI model | Sai | Open |
| R11 | A key or token is committed | Low | High | `.gitignore` covers secrets; keys live in Kaggle Secrets or environment variables; search history before each release | Sai | Open |
| R12 | A fib sticks in a player's mind as true | Medium | Medium | Stamped at the reveal, struck through, next to the true fact and its sources; never used alone in a picture or video | Sai | Open |
| R13 | A fib is accidentally true, or not suitable for teens | Low | High | Each one compared with the fact it was copied from; owner signs off in `data/fibs.json` | Sai | Mitigated: all 10 signed off 27 Dec 2026 |
| R14 | "File found" is read as "you're right" on Ask Nova | Medium | Medium | Stamp reworded and a "compare this" line added | Sai | Mitigated |
