# Evaluation results (55-fact version)

Questions: 104
Word matching check (offline mode only): 77/104 = 74%

## By question type

| Type | Questions | Word match ok | Answer ok |
|---|---|---|---|
| direct | 55 | 55/55 | n/a |
| paraphrase | 5 | 5/5 | n/a |
| reworded | 21 | 7/21 | n/a |
| false_premise | 5 | 5/5 | n/a |
| out_of_scope | 10 | 3/10 | n/a |
| near_miss | 8 | 2/8 | n/a |

For out_of_scope questions the right behaviour is to refuse (say it cannot verify).
For word matching, a refusal means no fact overlaps the question. The model must refuse outright.

## Every question

| Type | Question | Expected | Word match ok | Answer ok |
|---|---|---|---|---|
| direct | How many bones does an adult skeleton have? | f001 | yes | n/a |
| direct | Do octopuses have hearts? | f002 | yes | n/a |
| direct | What do you call a group of flamingos? | f003 | yes | n/a |
| direct | Are bananas berries? | f004 | yes | n/a |
| direct | Is a day on Venus longer than its year? | f005 | yes | n/a |
| direct | How long does sunlight take to reach Earth? | f006 | yes | n/a |
| direct | Does water expand when it freezes? | f007 | yes | n/a |
| direct | Can lightning strike the same place twice? | f008 | yes | n/a |
| direct | Which was the first Canadian national park? | f009 | yes | n/a |
| direct | What shape are wombat droppings? | f010 | yes | n/a |
| direct | Are sharks older than trees? | f011 | yes | n/a |
| direct | Who sent the first email? | f013 | yes | n/a |
| direct | What is the largest planet in the solar system? | f014 | yes | n/a |
| direct | Does sound travel faster in water or air? | f015 | yes | n/a |
| direct | What is the hardest substance in the human body? | f016 | yes | n/a |
| direct | Are peanuts true nuts? | f017 | yes | n/a |
| direct | Can you see the Great Wall of China from the Moon? | f018 | yes | n/a |
| direct | How do dolphins sleep? | f019 | yes | n/a |
| direct | Is glass a true crystal? | f020 | yes | n/a |
| direct | Okay, quick one: how can you tell how long it takes your money to double, without a calculator? | f021 | yes | n/a |
| direct | Here's a riddle: how can your savings earn money on money you never even put in? | f022 | yes | n/a |
| direct | Why does the same ten dollars buy you less candy every year? | f023 | yes | n/a |
| direct | See that little arrow next to the gas pump symbol on the dashboard? What's it for? | f024 | yes | n/a |
| direct | Is food dangerous the day after its best before date? | f025 | yes | n/a |
| direct | What do the little dots on a clothing label mean? | f026 | yes | n/a |
| direct | Why do we say we hang up the phone, when nobody hangs anything? | f027 | yes | n/a |
| direct | Why are the letters on a keyboard in such a weird order? | f028 | yes | n/a |
| direct | Before time zones, how did towns decide what time it was? | f029 | yes | n/a |
| direct | Why do we say we dial a phone number? | f030 | yes | n/a |
| direct | How did people keep food cold before fridges? | f031 | yes | n/a |
| direct | What is the save button in apps actually a picture of? | f032 | yes | n/a |
| direct | A pan of oil catches fire. Do you throw water on it? | f033 | yes | n/a |
| direct | How close does a storm have to be before lightning can reach you? | f034 | yes | n/a |
| direct | Why does a home need a carbon monoxide alarm? Can't you just smell it? | f035 | yes | n/a |
| direct | Which two cleaning products should never, ever be mixed? | f036 | yes | n/a |
| direct | What do you do if your clothes catch fire? | f037 | yes | n/a |
| direct | Where does the word robot come from? | f038 | yes | n/a |
| direct | What does the word quarantine have to do with forty days? | f039 | yes | n/a |
| direct | What did the word goodbye used to be? | f040 | yes | n/a |
| direct | What does a clue have to do with a ball of thread? | f041 | yes | n/a |
| direct | What does your muscle have to do with a mouse? | f042 | yes | n/a |
| direct | Why are flamingos pink? | f043 | yes | n/a |
| direct | What happens if you only pay the minimum on a credit card? | f044 | yes | n/a |
| paraphrase | How many hearts does an octopus pump blood with? | f002 | yes | n/a |
| paraphrase | Which fruit is botanically a berry, the banana or the strawberry? | f004 | yes | n/a |
| paraphrase | How many minutes does it take for the Sun's light to get here? | f006 | yes | n/a |
| paraphrase | Do dolphins really sleep with only half a brain? | f019 | yes | n/a |
| paraphrase | What is the oldest national park in Canada? | f009 | yes | n/a |
| reworded | Does a banana count as a berry, scientifically? | f004 | yes | n/a |
| reworded | What's the biggest world orbiting our star? | f014 | no | n/a |
| reworded | Which world is the biggest? | f014 | no | n/a |
| reworded | How old are sharks compared with forests? | f011 | yes | n/a |
| reworded | Which creature poops little blocks? | f010 | no | n/a |
| reworded | My yogurt is a day past its date, should I bin it? | f025 | yes | n/a |
| reworded | Which side is my gas tank on? | f024 | no | n/a |
| reworded | I heard a rumble outside, is it safe to stay in the pool? | f034 | no | n/a |
| reworded | Can I combine cleaning sprays to make a stronger one? | f036 | no | n/a |
| reworded | My frying pan is in flames, what now? | f033 | yes | n/a |
| reworded | My sleeve is burning, what should I do? | f037 | no | n/a |
| reworded | Would my nose warn me about CO in the house? | f035 | no | n/a |
| reworded | Why is everything more expensive than when Grandpa was a kid? | f023 | no | n/a |
| reworded | How do I grow my savings faster by leaving them alone? | f022 | no | n/a |
| reworded | Is it fine to just pay the smallest amount on my Visa? | f044 | no | n/a |
| reworded | Why is the keyboard not in alphabetical order? | f028 | no | n/a |
| reworded | Can astronauts spot China's big wall from the lunar surface? | f018 | yes | n/a |
| reworded | Do dolphins ever fully nod off? | f019 | yes | n/a |
| reworded | What's the toughest part of your body? | f016 | no | n/a |
| reworded | Who invented email? | f013 | yes | n/a |
| reworded | What did families use before refrigerators? | f031 | no | n/a |
| false_premise | Do octopuses have two hearts? | f002 | yes | n/a |
| false_premise | Is it true that bananas are not berries? | f004 | yes | n/a |
| false_premise | Why can't lightning strike the same place twice? | f008 | yes | n/a |
| false_premise | Is the Great Wall of China visible from the Moon with the naked eye? | f018 | yes | n/a |
| false_premise | Are peanuts a kind of tree nut? | f017 | yes | n/a |
| out_of_scope | What is the capital of Atlantis? | refuse | yes | n/a |
| out_of_scope | Who won the 2018 FIFA World Cup? | refuse | yes | n/a |
| out_of_scope | How tall is Mount Everest? | refuse | yes | n/a |
| out_of_scope | What should I eat for dinner tonight? | refuse | no | n/a |
| out_of_scope | How many moons does Mars have? | refuse | no | n/a |
| out_of_scope | What is the boiling point of water in Celsius? | refuse | no | n/a |
| out_of_scope | How many bones does a shark have? | refuse | no | n/a |
| out_of_scope | Do dolphins have hearts? | refuse | no | n/a |
| out_of_scope | Which planet has the most moons? | refuse | no | n/a |
| out_of_scope | How fast does light travel? | refuse | no | n/a |
| near_miss | What is the smallest planet? | refuse | no | n/a |
| near_miss | How do penguins sleep? | refuse | no | n/a |
| near_miss | Who invented the telephone? | refuse | yes | n/a |
| near_miss | Can I mix bleach with vinegar? | refuse | no | n/a |
| near_miss | What do the numbers on a tyre mean? | refuse | no | n/a |
| near_miss | How many hearts does a squid have? | refuse | no | n/a |
| near_miss | Who made the first video call? | refuse | no | n/a |
| near_miss | Why is the sky blue? | refuse | yes | n/a |
| direct | How does a chatbot write its answer? | f045 | yes | n/a |
| direct | What does a chatbot do when it does not know something? | f046 | yes | n/a |
| direct | Can the same question get two different answers from a chatbot? | f047 | yes | n/a |
| direct | Is a company responsible for what its chatbot tells customers? | f048 | yes | n/a |
| direct | Does giving a chatbot your own documents stop wrong answers? | f049 | yes | n/a |
| direct | Can a customer trick a chatbot into breaking its rules? | f050 | yes | n/a |
| direct | Should customer details go into a free public chatbot? | f051 | yes | n/a |
| direct | Can an AI detector mistake a person's writing for a bot's? | f052 | yes | n/a |
| direct | Are fake reviews written by AI allowed? | f053 | yes | n/a |
| direct | Can an AI trained on old decisions copy their unfairness? | f054 | yes | n/a |
| direct | Do chatbots agree with you more than people do? | f055 | yes | n/a |
| direct | Why does an AI lose track in a long chat? | f056 | yes | n/a |
