# Evaluation results (20-fact version)

Recorded before the two projects were merged. The questions are in `data/eval_questions_20_facts.json`.
The numbers below have not been changed or re-run.

Questions: 40
Retrieval check: 34/40 = 85%
Answer check (cites the right fact, or refuses when it should): 40/40 = 100%
Model: zai-org/GLM-5.4
Requests: 36, prompt tokens: 5491, completion tokens: 3727

## By question type

| Type | Questions | Retrieval ok | Answer ok |
|---|---|---|---|
| direct | 20 | 20/20 | 20/20 |
| paraphrase | 5 | 5/5 | 5/5 |
| false_premise | 5 | 5/5 | 5/5 |
| out_of_scope | 10 | 4/10 | 10/10 |

For out_of_scope questions the right behaviour is to refuse (say it cannot verify).
Offline, a refusal means no fact overlaps the question; online, the model must refuse.

## Every question

| Type | Question | Expected | Retrieval ok | Answer ok |
|---|---|---|---|---|
| direct | How many bones does an adult skeleton have? | f001 | yes | yes |
| direct | Do octopuses have hearts? | f002 | yes | yes |
| direct | What do you call a group of flamingos? | f003 | yes | yes |
| direct | Are bananas berries? | f004 | yes | yes |
| direct | Is a day on Venus longer than its year? | f005 | yes | yes |
| direct | How long does sunlight take to reach Earth? | f006 | yes | yes |
| direct | Does water expand when it freezes? | f007 | yes | yes |
| direct | Can lightning strike the same place twice? | f008 | yes | yes |
| direct | Which was the first Canadian national park? | f009 | yes | yes |
| direct | What shape are wombat droppings? | f010 | yes | yes |
| direct | Are sharks older than trees? | f011 | yes | yes |
| direct | Why do sea otters hold paws while sleeping? | f012 | yes | yes |
| direct | Who sent the first email? | f013 | yes | yes |
| direct | What is the largest planet in the solar system? | f014 | yes | yes |
| direct | Does sound travel faster in water or air? | f015 | yes | yes |
| direct | What is the hardest substance in the human body? | f016 | yes | yes |
| direct | Are peanuts true nuts? | f017 | yes | yes |
| direct | Can you see the Great Wall of China from the Moon? | f018 | yes | yes |
| direct | How do dolphins sleep? | f019 | yes | yes |
| direct | Is glass a true crystal? | f020 | yes | yes |
| paraphrase | How many hearts does an octopus pump blood with? | f002 | yes | yes |
| paraphrase | Which fruit is botanically a berry, the banana or the strawberry? | f004 | yes | yes |
| paraphrase | How many minutes does it take for the Sun's light to get here? | f006 | yes | yes |
| paraphrase | Do dolphins really sleep with only half a brain? | f019 | yes | yes |
| paraphrase | What is the oldest national park in Canada? | f009 | yes | yes |
| false_premise | Do octopuses have two hearts? | f002 | yes | yes |
| false_premise | Is it true that bananas are not berries? | f004 | yes | yes |
| false_premise | Why can't lightning strike the same place twice? | f008 | yes | yes |
| false_premise | Is the Great Wall of China visible from the Moon with the naked eye? | f018 | yes | yes |
| false_premise | Are peanuts a kind of tree nut? | f017 | yes | yes |
| out_of_scope | What is the capital of Atlantis? | refuse | yes | yes |
| out_of_scope | Who won the 2018 FIFA World Cup? | refuse | yes | yes |
| out_of_scope | How tall is Mount Everest? | refuse | yes | yes |
| out_of_scope | What should I eat for dinner tonight? | refuse | yes | yes |
| out_of_scope | How many moons does Mars have? | refuse | no | yes |
| out_of_scope | What is the boiling point of water in Celsius? | refuse | no | yes |
| out_of_scope | How many bones does a shark have? | refuse | no | yes |
| out_of_scope | Do dolphins have hearts? | refuse | no | yes |
| out_of_scope | Which planet has the most moons? | refuse | no | yes |
| out_of_scope | How fast does light travel? | refuse | no | yes |
