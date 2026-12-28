# Evaluation results (43-fact version)

Recorded before the model was given every fact (27 Dec 2026), when word matching chose up to three.
Running `python src/evaluate.py --online` replaces this file.

Questions: 63
Retrieval check: 56/63 = 89%
Answer check (cites the right fact, or refuses when it should): 63/63 = 100%
Model: zai-org/GLM-5.4
Requests: 60, prompt tokens: 14998, completion tokens: 6135

## By question type

| Type | Questions | Retrieval ok | Answer ok |
|---|---|---|---|
| direct | 43 | 43/43 | 43/43 |
| paraphrase | 5 | 5/5 | 5/5 |
| false_premise | 5 | 5/5 | 5/5 |
| out_of_scope | 10 | 3/10 | 10/10 |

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
| direct | Who sent the first email? | f013 | yes | yes |
| direct | What is the largest planet in the solar system? | f014 | yes | yes |
| direct | Does sound travel faster in water or air? | f015 | yes | yes |
| direct | What is the hardest substance in the human body? | f016 | yes | yes |
| direct | Are peanuts true nuts? | f017 | yes | yes |
| direct | Can you see the Great Wall of China from the Moon? | f018 | yes | yes |
| direct | How do dolphins sleep? | f019 | yes | yes |
| direct | Is glass a true crystal? | f020 | yes | yes |
| direct | Okay, quick one: how can you tell how long it takes your money to double, without a calculator? | f021 | yes | yes |
| direct | Here's a riddle: how can your savings earn money on money you never even put in? | f022 | yes | yes |
| direct | Why does the same ten dollars buy you less candy every year? | f023 | yes | yes |
| direct | See that little arrow next to the gas pump symbol on the dashboard? What's it for? | f024 | yes | yes |
| direct | Is food dangerous the day after its best before date? | f025 | yes | yes |
| direct | What do the little dots on a clothing label mean? | f026 | yes | yes |
| direct | Why do we say we hang up the phone, when nobody hangs anything? | f027 | yes | yes |
| direct | Why are the letters on a keyboard in such a weird order? | f028 | yes | yes |
| direct | Before time zones, how did towns decide what time it was? | f029 | yes | yes |
| direct | Why do we say we dial a phone number? | f030 | yes | yes |
| direct | How did people keep food cold before fridges? | f031 | yes | yes |
| direct | What is the save button in apps actually a picture of? | f032 | yes | yes |
| direct | A pan of oil catches fire. Do you throw water on it? | f033 | yes | yes |
| direct | How close does a storm have to be before lightning can reach you? | f034 | yes | yes |
| direct | Why does a home need a carbon monoxide alarm? Can't you just smell it? | f035 | yes | yes |
| direct | Which two cleaning products should never, ever be mixed? | f036 | yes | yes |
| direct | What do you do if your clothes catch fire? | f037 | yes | yes |
| direct | Where does the word robot come from? | f038 | yes | yes |
| direct | What does the word quarantine have to do with forty days? | f039 | yes | yes |
| direct | What did the word goodbye used to be? | f040 | yes | yes |
| direct | What does a clue have to do with a ball of thread? | f041 | yes | yes |
| direct | What does your muscle have to do with a mouse? | f042 | yes | yes |
| direct | Why are flamingos pink? | f043 | yes | yes |
| direct | What happens if you only pay the minimum on a credit card? | f044 | yes | yes |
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
| out_of_scope | What should I eat for dinner tonight? | refuse | no | yes |
| out_of_scope | How many moons does Mars have? | refuse | no | yes |
| out_of_scope | What is the boiling point of water in Celsius? | refuse | no | yes |
| out_of_scope | How many bones does a shark have? | refuse | no | yes |
| out_of_scope | Do dolphins have hearts? | refuse | no | yes |
| out_of_scope | Which planet has the most moons? | refuse | no | yes |
| out_of_scope | How fast does light travel? | refuse | no | yes |
