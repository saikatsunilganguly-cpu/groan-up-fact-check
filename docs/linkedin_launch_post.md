I built an AI that knows when to say "I don't know."

Well, that's what I was trying to do anyway. 😄

I recently cleared the Nebius AI Leader exam, which came with some free Token Factory credits. Sweet!

Naturally, I couldn't just leave them sitting there...and then I decided to experiment.

Meet Groan-Up Fact Check, a little Python project where Inspector Sigh investigates your factual questions and rewards you with a dad joke.

The twist? It can only answer from a small file of 20 sourced facts. If the file doesn't cover something, it has to admit it rather than invent an answer.

I built it using GLM-5.4 on Nebius Token Factory, with keyword-based fact retrieval, source citations, and request limits to keep my credits under control. The model only picks the fact. The web page shows the fact file's own wording.

But building it was only half the fun. I wanted to see how easily I could break it.

So I wrote 40 test questions, including deliberately misleading ones.

The latest run scored 40/40. Before you're impressed: it's a small test set that I wrote, on 20 facts.

The more useful finding was elsewhere. In offline mode it was labelling some wrong answers "verified", and the check on model replies only looked for a valid fact ID, not whether the numbers matched. Both passed my original tests. Both are fixed now.

Then I put it online, and found my per-visitor rate limit didn't work on the hosting platform. It passed locally. Fixed that too.

It still isn't perfect. The keyword search can miss a reworded question like "Which world is the biggest?"

The funniest part?

I ended up fact-checking myself.

Three facts I'd initially included didn't survive verification. One was the old myth about the tongue being the only muscle attached at one end.

A rather fitting lesson for a project about not making things up!

Is this a groundbreaking AI achievement? Absolutely not.

Is it a meaningful way for me to turn what I'm learning into something practical?

Absolutely.

And that's what I enjoy most about exploring AI. You don't always need a massive project to learn something valuable.

Sometimes you just need curiosity, a few free credits, and the willingness to discover you're wrong.

Try it (give it a minute to wake up): https://groan-up-fact-check-09pr.onrender.com

The code, tests, and full results are on GitHub: https://github.com/saikatsunilganguly-cpu/groan-up-fact-check

If you're building with a hosted model, what do you do to stop it from confidently making things up?

#AI #GenAI #Python #OpenSource #NebiusTokenFactory
