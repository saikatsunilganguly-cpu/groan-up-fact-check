I built an AI that knows when to say "I don't know."

Well, that's what I was trying to do anyway. 😄

This morning i cleared the Nebius AI Leader exam, which came with some free Token Factory credits . Sweet !

Naturally, I couldn't just leave them sitting there...and then I decided to experiment.

Meet Groan-Up Fact Check, a little Python project that answers dad-joke-style factual questions.

The twist?  It can only answer from facts I've verified myself. If it doesn't know something, it has to admit it rather than invent an answer.

I built it using GLM-5.4 on Nebius Token Factory, with keyword-based fact retrieval, source citations, and a request cap to keep my credits under control.

But building it was only half the fun. I wanted to see how easily I could break it.

So I created 40 test questions, including deliberately misleading ones.

The results speak for themselves:

39/40 correct overall
20/20 straightforward questions
5/5 misleading questions corrected
10/10 unknown questions refused
4/5 reworded questions

And yes, I'm leaving that one failure in there.

Because what's the point of testing something if you're only interested in showing the successes?

The funniest part?

I ended up fact-checking myself.

Three facts I'd initially included didn't survive verification. One was the old myth about the tongue being the only muscle attached at one end.

A rather fitting lesson for a project about not making things up!

Is this a groundbreaking AI achievement? Absolutely not.

Is it a meaningful way for me to turn what I'm learning into something practical?

Absolutely.

And that's what I enjoy most about exploring AI. You don't always need a massive project to learn something valuable.

Sometimes you just need curiosity, a few free credits, and the willingness to discover you're wrong.

The code, tests, and full results are on GitHub: https://github.com/saikatsunilganguly-cpu/groan-up-fact-check

If you're building with a hosted model, what do you do to stop it from confidently making things up?

#AI #GenAI #Python #OpenSource #NebiusTokenFactory
