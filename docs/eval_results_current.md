# Evaluation results (43-fact version)

Recorded 27 Dec 2026 with every fact given to the model. One run.
The earlier version, on the original 63 of these questions, scored 63/63. This one scores 61/63 on them.

Questions: 92
Word matching check (offline mode only): 65/92 = 71%
Answer check (cites the right fact, or refuses when it should): 90/92 = 98%
Model: zai-org/GLM-5.4
Requests: 92, prompt tokens: 116273, completion tokens: 8798

## By question type

| Type | Questions | Word match ok | Answer ok |
|---|---|---|---|
| direct | 43 | 43/43 | 43/43 |
| paraphrase | 5 | 5/5 | 4/5 |
| reworded | 21 | 7/21 | 21/21 |
| false_premise | 5 | 5/5 | 5/5 |
| out_of_scope | 10 | 3/10 | 9/10 |
| near_miss | 8 | 2/8 | 8/8 |

For out_of_scope questions the right behaviour is to refuse (say it cannot verify).
For word matching, a refusal means no fact overlaps the question. The model must refuse outright.

## Every question

| Type | Question | Expected | Word match ok | Answer ok |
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
| paraphrase | Which fruit is botanically a berry, the banana or the strawberry? | f004 | yes | no |
| paraphrase | How many minutes does it take for the Sun's light to get here? | f006 | yes | yes |
| paraphrase | Do dolphins really sleep with only half a brain? | f019 | yes | yes |
| paraphrase | What is the oldest national park in Canada? | f009 | yes | yes |
| reworded | Does a banana count as a berry, scientifically? | f004 | yes | yes |
| reworded | What's the biggest world orbiting our star? | f014 | no | yes |
| reworded | Which world is the biggest? | f014 | no | yes |
| reworded | How old are sharks compared with forests? | f011 | yes | yes |
| reworded | Which creature poops little blocks? | f010 | no | yes |
| reworded | My yogurt is a day past its date, should I bin it? | f025 | yes | yes |
| reworded | Which side is my gas tank on? | f024 | no | yes |
| reworded | I heard a rumble outside, is it safe to stay in the pool? | f034 | no | yes |
| reworded | Can I combine cleaning sprays to make a stronger one? | f036 | no | yes |
| reworded | My frying pan is in flames, what now? | f033 | yes | yes |
| reworded | My sleeve is burning, what should I do? | f037 | no | yes |
| reworded | Would my nose warn me about CO in the house? | f035 | no | yes |
| reworded | Why is everything more expensive than when Grandpa was a kid? | f023 | no | yes |
| reworded | How do I grow my savings faster by leaving them alone? | f022 | no | yes |
| reworded | Is it fine to just pay the smallest amount on my Visa? | f044 | no | yes |
| reworded | Why is the keyboard not in alphabetical order? | f028 | no | yes |
| reworded | Can astronauts spot China's big wall from the lunar surface? | f018 | yes | yes |
| reworded | Do dolphins ever fully nod off? | f019 | yes | yes |
| reworded | What's the toughest part of your body? | f016 | no | yes |
| reworded | Who invented email? | f013 | yes | yes |
| reworded | What did families use before refrigerators? | f031 | no | yes |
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
| out_of_scope | How fast does light travel? | refuse | no | no |
| near_miss | What is the smallest planet? | refuse | no | yes |
| near_miss | How do penguins sleep? | refuse | no | yes |
| near_miss | Who invented the telephone? | refuse | yes | yes |
| near_miss | Can I mix bleach with vinegar? | refuse | no | yes |
| near_miss | What do the numbers on a tyre mean? | refuse | no | yes |
| near_miss | How many hearts does a squid have? | refuse | no | yes |
| near_miss | Who made the first video call? | refuse | no | yes |
| near_miss | Why is the sky blue? | refuse | yes | yes |
