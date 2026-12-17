I passed the Nebius AI Leader exam, and it came with free Token Factory credits. So I built something with them instead of letting them sit there.

It's called Groan-Up Fact Check. You ask a dad-joke style question ("Are bananas berries?") and it only answers from a short list of facts I checked myself. If the answer isn't in the list, it says "I can't verify that one yet" instead of making something up.

How it works: simple keyword search finds the matching facts, then an open model on Nebius Token Factory (GLM-5.4) answers using only those facts and cites which one it used. A request cap keeps the free credits from disappearing.

The part I'm proudest of is the testing. I wrote 40 questions: direct ones, reworded ones, trick questions with a wrong assumption baked in ("Why can't lightning strike the same place twice?"), and questions the facts don't cover ("What is the capital of Atlantis?").

Results:
- 39 of 40 correct
- 20/20 direct questions
- 5/5 trick questions corrected
- 10/10 out-of-scope questions refused, not guessed
- 4/5 reworded questions (one miss, and I'm keeping it in the results)
- 36 requests, about 9,200 tokens in total

Two honest caveats. The question set is small and I wrote it myself, so treat the score as a sanity check, not a benchmark. And checking my own facts caught mistakes: the "tongue is the only muscle attached at one end" fact is a myth, so it got cut, along with two others that didn't hold up.

Code, tests and the full results table are open source: https://github.com/saikatsunilganguly-cpu/groan-up-fact-check

If you're building with a hosted model, what do you do to stop it from confidently making things up?

#AI #GenAI #Python #OpenSource #NebiusTokenFactory
