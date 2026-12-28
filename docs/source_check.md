# Source check

Checked 2026-12-23. Every fact the site states has two sources on two different websites.

"Checked" means the page was fetched and a passage supporting the fact was read. It is not a
review of the whole page. Four of the first sources for the original facts (f009, f010, f013,
f020) refuse automated fetching; the project owner opened those in a browser and confirmed them.

Several second sources are Wikipedia. It is independent of the first source, but anyone can edit
it, so swapping in a primary source later is worthwhile.

## Left out

These are not on the site or in the checker. They can return once two sources are confirmed.

| Fact | Why |
|---|---|
| "Sea otters sometimes hold paws while they sleep so they do not drift apart." (was f012) | No second source. discovermagazine.com and dmns.org refused the request (403), nwf.org had no page, and Wikipedia shows only a photo of otters holding paws, not the reason. |
| "A car's recommended tire pressure is on a sticker ..." (F005) | nhtsa.gov and canadiantire.ca both refused the request (403). |

## Sources that did not load or did not support the fact

| Fact | Source | What happened | Now |
|---|---|---|---|
| F002 compound interest | fdic.gov | 403 | en.wikipedia.org |
| F003 inflation | imf.org, weforum.org | both 403 | en.wikipedia.org, merriam-webster.com |
| F004 card minimum | canada.ca | network error | consumerfinance.gov |
| F005 tire pressure | nhtsa.gov, canadiantire.ca | both 403 | fact left out |
| F008 laundry dots | extension.iastate.edu | 404 | mentalfloss.com |
| F008 laundry dots | whirlpool.com | 403 | en.wikipedia.org |
| F010 QWERTY | wi101.wisc.edu | 502 | en.wikipedia.org |
| F012 dialing | cjr.org | 403 | en.wikipedia.org |
| F014 floppy disk | opensource.com | loaded, but only a reader poll | en.wikipedia.org |
| F015 oil fire | usf.edu | moved, and the new page does not cover it | en.wikipedia.org |
| F016 thunder | cdc.gov, noaa.gov (JetStream) | both 403 | weather.gov, en.wikipedia.org |
| F017 carbon monoxide | cpsc.gov | 403 | en.wikipedia.org |
| F020 robot | thereader.mitpress.mit.edu | 403 | en.wikipedia.org |
| F022 goodbye | etymonline.com | 403 | merriam-webster.com |
| F026 wombats | utas.edu.au | 403 | rsc.org |
| F027 flamingos | columbuszoo.org | 403 | en.wikipedia.org |

A 403 means the site refuses automated requests. The page may well be fine in a browser.

For the original checker facts, two first sources changed because the old page could not be read:
f008 and f014 now cite science.nasa.gov.

## Where the two old fact lists overlapped or disagreed

Each overlap is one record now. The checker (`/check`) shows the short wording. Dad says the
longer wording in `data/dad_facts.csv`, so the recorded voice clips still match.

| Fact | Checker says | Dad says | Difference |
|---|---|---|---|
| f002 / F025 | Octopuses have three hearts. | An octopus has three hearts and blue blood. Two hearts pump blood to the gills and the third pumps it around the rest of the body. | Dad adds blue blood and the gill hearts. |
| f004 / F030 | Bananas are botanically classified as berries. | Botanically, bananas count as berries but strawberries do not. Strawberries grow from a flower with many ovaries, which makes them a different kind of fruit. | Dad adds that strawberries are not berries. |
| f005 / F028 | A day on Venus (about 243 Earth days) is longer than its year (about 225 Earth days). | A day on Venus is longer than its year. Venus takes about 243 Earth days to spin once, but only 225 Earth days to go around the Sun. | Dad says a "day" is one spin. |
| f006 / F029 | Light from the Sun takes about 8 minutes and 20 seconds to reach Earth. | Sunlight takes about 8 minutes and 20 seconds to reach Earth, so you always see the Sun as it was a few minutes ago. | Same claim, different wording. |
| f007 / F031 | Water expands when it freezes. | Water expands by about 9 percent when it freezes. That is why ice floats, and why water pipes can burst in winter. | Dad adds the figure of about 9 percent. |
| f010 / F026 | Wombats produce cube-shaped droppings. | Wombats are the only animals known to make cube-shaped poop. The shape forms inside their intestines, not on the way out. | Dad makes the stronger claim "the only animals known". |

The two flamingo facts (the group name, f003, and the pink colour, f043) are different claims and
are kept separately.

Small numeric differences between sources, not changed: sharks are dated to about 450 million
years ago from scales, but the oldest widely accepted modern-style sharks are later (livescience
says it depends what you count as a shark); penn state gives "a little over 9%" for ice expansion
where usgs says "about 9 percent".

## The list

| id | Dad list | Fact | Sources |
|---|---|---|---|
| f001 |  | An adult human skeleton has 206 bones. | [training.seer.cancer.gov](https://www.training.seer.cancer.gov/anatomy/skeletal/divisions/) · [medlineplus.gov](https://medlineplus.gov/ency/imagepages/9065.htm) |
| f002 | F025 | Octopuses have three hearts. | [smithsonianmag.com](https://www.smithsonianmag.com/science-nature/ten-wild-facts-about-octopuses-they-have-three-hearts-big-brains-and-blue-blood-7625828/) · [nwf.org](https://www.nwf.org/Educational-Resources/Wildlife-Guide/Invertebrates/Octopuses) |
| f003 |  | A group of flamingos is called a flamboyance. | [nationalzoo.si.edu](https://nationalzoo.si.edu/animals/news/why-are-flamingos-pink-and-other-flamingo-facts) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Flamingo) |
| f004 | F030 | Bananas are botanically classified as berries. | [livescience.com](https://www.livescience.com/57477-why-are-bananas-considered-berries.html) · [stanfordmag.org](https://stanfordmag.org/contents/bananas-are-berries) |
| f005 | F028 | A day on Venus (about 243 Earth days) is longer than its year (about 225 Earth days). | [spaceplace.nasa.gov](https://spaceplace.nasa.gov/all-about-venus/) · [snopes.com](https://www.snopes.com/fact-check/one-day-on-venus-is-longer-than-a-year-on-venus/) |
| f006 | F029 | Light from the Sun takes about 8 minutes and 20 seconds to reach Earth. | [howthingsfly.si.edu](https://howthingsfly.si.edu/ask-an-explainer/how-long-does-it-take-light-sun-get-earth) · [scied.ucar.edu](https://scied.ucar.edu/learning-zone/earth-system/energy-from-sun) |
| f007 | F031 | Water expands when it freezes. | [courses.ems.psu.edu](https://courses.ems.psu.edu/earth111/node/842) · [usgs.gov](https://www.usgs.gov/special-topics/water-science-school/science/water-density) |
| f008 |  | Lightning can strike the same place more than once. | [science.nasa.gov](https://science.nasa.gov/svs/where-does-lightning-strike/) · [weather.gov](https://www.weather.gov/safety/lightning-myths) |
| f009 |  | Banff, established in 1885, is Canada's first national park. | [thecanadianencyclopedia.ca](https://thecanadianencyclopedia.ca/en/article/banff-national-park) · [parks.canada.ca](https://parks.canada.ca/lhn-nhs/ab/caveandbasin/culture/heritage-legacy) |
| f010 | F026 | Wombats produce cube-shaped droppings. | [rsc.org](https://www.rsc.org/news-events/articles/2021/jan/wombat-poo/) · [nationalgeographic.com](https://www.nationalgeographic.com/animals/article/wombat-poop-cube-why-is-it-square-shaped) |
| f011 |  | Sharks as a group are older than trees: sharks appeared about 450 million years ago and the first trees about 385 million years ago. | [discoverwildlife.com](https://www.discoverwildlife.com/prehistoric-life/are-sharks-older-than-trees) · [livescience.com](https://www.livescience.com/animals/sharks/are-sharks-really-older-than-trees) |
| f013 |  | The first email sent over a computer network was sent by Ray Tomlinson in 1971. | [npr.org](https://www.npr.org/2016/03/06/469428062/ray-tomlinson-inventor-of-modern-email-has-died) · [lemelson.mit.edu](https://lemelson.mit.edu/resources/ray-tomlinson) |
| f014 |  | Jupiter is the largest planet in the solar system. | [science.nasa.gov](https://science.nasa.gov/jupiter/jupiter-facts/) · [esa.int](https://www.esa.int/Science_Exploration/Space_Science/Juice/Facts_about_Jupiter) |
| f015 |  | Sound travels faster in water than in air. | [oceanservice.noaa.gov](https://oceanservice.noaa.gov/facts/sound.html) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Speed_of_sound) |
| f016 |  | Tooth enamel is the hardest substance in the human body. | [my.clevelandclinic.org](https://my.clevelandclinic.org/health/body/24798-tooth-enamel) · [nidcr.nih.gov](https://www.nidcr.nih.gov/news-events/nidcr-news/cracks-code-what-really-keeps-teeth-strong) |
| f017 |  | Peanuts are legumes, not true nuts. | [site.caes.uga.edu](https://site.caes.uga.edu/pins/2015/12/peanuts-the-nuts-that-arent-really-nuts) · [plants.ces.ncsu.edu](https://plants.ces.ncsu.edu/plants/arachis-hypogaea/common-name/peanut/) |
| f018 |  | The Great Wall of China is not visible from the Moon. | [nasa.gov](https://www.nasa.gov/image-article/great-wall) · [scientificamerican.com](https://www.scientificamerican.com/article/is-chinas-great-wall-visible-from-space/) |
| f019 |  | Dolphins sleep with one half of their brain at a time. | [smithsonianmag.com](https://www.smithsonianmag.com/smart-news/dolphins-sleep-with-only-half-their-brain-at-a-time-81426439/) · [pmc.ncbi.nlm.nih.gov](https://pmc.ncbi.nlm.nih.gov/articles/PMC8742503) |
| f020 |  | Glass is an amorphous solid rather than a true crystal. | [pubs.rsc.org](https://pubs.rsc.org/en/content/getauthorversionpdf/C3CS60305A) · [libanswers.cmog.org](https://libanswers.cmog.org/faq/377238) |
| f021 | F001 | The Rule of 72 is a quick way to estimate how long money takes to double: divide 72 by the yearly interest rate. At 8 percent, that is about 9 years. | [utep.edu](https://www.utep.edu/student-affairs/financialaid/_files/docs/rule-of-72.pdf) · [makecentsmakesense.nebraska.gov](https://makecentsmakesense.nebraska.gov/node/806) |
| f022 | F002 | Compound interest means you earn interest on your savings and also on the interest you already earned, so growth speeds up over time. | [consumerfinance.gov](https://www.consumerfinance.gov/ask-cfpb/what-is-compound-interest-en-1683/) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Compound_interest) |
| f023 | F003 | Inflation means prices rise over time, so the same amount of money buys a little less each year. | [en.wikipedia.org](https://en.wikipedia.org/wiki/Inflation) · [merriam-webster.com](https://www.merriam-webster.com/dictionary/inflation) |
| f024 | F006 | The little arrow next to the fuel pump symbol on a car's dashboard points to the side of the car where the fuel door is. | [mazdausa.com](https://www.mazdausa.com/static/manuals/2025/mx-5/contents/65661000.html) · [snopes.com](https://www.snopes.com/autos/techno/icon.asp) |
| f025 | F007 | A best before date on food is about taste and quality, not safety. Food is often fine after it, but use-by and expiry dates should be followed. | [gov.uk](https://www.gov.uk/understanding-food-labelling/best-before-and-use-by-dates) · [inspection.canada.ca](https://inspection.canada.ca/en/inspect-and-protect/food-safety/three-facts-about-best-dates-can-save) |
| f026 | F008 | On clothing care labels, dots mean heat: more dots inside the washtub, iron or dryer symbol means a higher temperature is allowed. | [mentalfloss.com](https://www.mentalfloss.com/live-smarter/home/what-those-laundry-care-symbols-your-clothes-mean) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Laundry_symbol) |
| f027 | F009 | We say hang up a phone because early phones had an earpiece that literally hung on a hook when the call ended. | [theweek.com](https://theweek.com/articles/559890/15-common-expressions-younger-generations-wont-understand) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Telephone_hook) |
| f028 | F010 | The QWERTY keyboard layout comes from the Sholes and Glidden typewriter of the 1870s. Historians still argue about exactly why the letters were arranged that way. | [smithsonianmag.com](https://www.smithsonianmag.com/innovation/origins-qwerty-keyboard-typewriter-180982726/) · [en.wikipedia.org](https://en.wikipedia.org/wiki/QWERTY) |
| f029 | F011 | Before time zones, towns set their clocks by the local sun. Railways in the US and Canada adopted standard time zones in 1883, helped by Canadian engineer Sandford Fleming. | [smithsonianmag.com](https://www.smithsonianmag.com/smithsonian-institution/sandford-fleming-sets-the-worlds-clock-389930/) · [blogs.loc.gov](https://blogs.loc.gov/law/2024/11/whose-time-is-it-anyway-a-brief-history-of-standardized-time-zones-in-the-united-states/) |
| f030 | F012 | We dial a phone number because older phones had a round rotary dial that you turned with your finger for each digit. | [en.wikipedia.org](https://en.wikipedia.org/wiki/Rotary_dial) · [theweek.com](https://theweek.com/articles/559890/15-common-expressions-younger-generations-wont-understand) |
| f031 | F013 | Before electric fridges, many homes kept food cold in an icebox, and an iceman delivered blocks of ice to refill it. | [mshistorynow.mdah.ms.gov](https://www.mshistorynow.mdah.ms.gov/issue/making-ice-in-mississippi) · [atlasobscura.com](https://www.atlasobscura.com/articles/how-food-kept-cold-before-fridges) |
| f032 | F014 | The save icon in many apps is a picture of a floppy disk, a kind of storage disk computers used before USB sticks and the cloud. | [nngroup.com](https://www.nngroup.com/articles/floppy-disk-icon-understandability/) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Floppy_disk) |
| f033 | F015 | Never throw water on a pan of burning oil. It can make the fire flare up and spread. Slide a lid over the pan and turn off the heat instead. | [cambridgema.gov](https://www.cambridgema.gov/cfd/News/2023/05/cookingfiresafety) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Chip_pan_fire) |
| f034 | F016 | If you can hear thunder, you are close enough to be struck by lightning. Go indoors and wait 30 minutes after the last thunder. | [weather.gov](https://www.weather.gov/safety/lightning-safety-overview) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Lightning_strike) |
| f035 | F017 | Carbon monoxide has no colour and no smell, so people cannot sense it. A carbon monoxide alarm is how a home detects it. | [epa.gov](https://www.epa.gov/indoor-air-quality-iaq/what-about-carbon-monoxide-detectors) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Carbon_monoxide) |
| f036 | F018 | Never mix bleach with ammonia. Together they release toxic chloramine gas, which can hurt your lungs. | [doh.wa.gov](https://doh.wa.gov/community-and-environment/contaminants/bleach-mixing-dangers) · [recalls-rappels.canada.ca](https://recalls-rappels.canada.ca/en/alert-recall/reduce-your-risk-toxic-gases-never-mix-bleach-other-cleaning-products) |
| f037 | F019 | If your clothes catch fire, do not run. Stop, drop to the ground, cover your face with your hands, and roll until the flames are out. | [usfa.fema.gov](https://www.usfa.fema.gov/gallery/pictographs/pictograph49.html) · [cheshirefire.gov.uk](https://www.cheshirefire.gov.uk/your-safety/in-the-event-of-a-fire/stop-drop-and-roll) |
| f038 | F020 | The word robot comes from Karel Čapek's play R.U.R., written in 1920. It is based on robota, a Czech word for forced labour. | [npr.org](https://www.npr.org/2025/09/11/nx-s1-5532095/where-word-robot-came-from-rur) · [en.wikipedia.org](https://en.wikipedia.org/wiki/R.U.R.) |
| f039 | F021 | The word quarantine comes from the Italian for forty days, the time ships had to wait before landing during plague outbreaks in medieval Europe. | [mcgill.ca](https://www.mcgill.ca/oss/node/8102) · [pmc.ncbi.nlm.nih.gov](https://pmc.ncbi.nlm.nih.gov/articles/PMC3559069) |
| f040 | F022 | Goodbye started as a shortened form of God be with ye, a farewell used in English in the 1500s. | [dictionary.com](https://www.dictionary.com/browse/goodbye) · [merriam-webster.com](https://www.merriam-webster.com/dictionary/goodbye) |
| f041 | F023 | A clue was once a clew, a ball of thread. In the Greek myth, Theseus used one to find his way out of the Minotaur's labyrinth. | [merriam-webster.com](https://www.merriam-webster.com/dictionary/clue) · [mentalfloss.com](https://www.mentalfloss.com/language/words/how-ball-of-thread-gave-us-word-clue) |
| f042 | F024 | The word muscle comes from the Latin musculus, meaning little mouse. People in ancient times thought some muscles looked like small mice under the skin. | [merriam-webster.com](https://www.merriam-webster.com/dictionary/muscle) · [saturdayeveningpost.com](https://www.saturdayeveningpost.com/2024/07/in-a-word-of-mice-and-muscle/) |
| f043 | F027 | Flamingos are pink because of their food. The algae and tiny shrimp they eat contain pigments called carotenoids, and without them their feathers fade. | [nationalzoo.si.edu](https://nationalzoo.si.edu/animals/news/why-are-flamingos-pink-and-other-flamingo-facts) · [en.wikipedia.org](https://en.wikipedia.org/wiki/Flamingo) |
| f044 | F004 | Paying only the minimum on a credit card means interest keeps charging on what is left, so the debt takes longer to clear and costs more overall. | [consumerfinance.gov](https://files.consumerfinance.gov/f/documents/cfpb_adult-fin-ed_paying-more-than-minimum_bookmark.pdf) · [experian.com](https://www.experian.com/blogs/ask-experian/what-happens-if-you-only-pay-the-minimum-amount-due/) |

## The AI at work cards

Six of these make a specific claim about a ruling, a law, a company or a number. One or both
sources were read on 27 December 2026 and support the card.

| id | What was confirmed | Read |
|---|---|---|
| f048 | BC Civil Resolution Tribunal, Moffatt v. Air Canada, 2024: liable for the chatbot's wrong fare information | mccarthy.ca |
| f051 | Best practice is not to enter personal information; it is hard to control and may be impossible to remove | oaic.gov.au |
| f052 | Closed July 2023 for low accuracy; it flagged human writing as AI 9% of the time | techcrunch.com, technology.inquirer.net |
| f053 | The rule names AI-generated fake reviews; penalties are for knowing violators | ftc.gov |
| f054 | Learned from ten years of resumes, mostly from men; the tool was dropped | euronews.com |
| f055 | 11 models tested; 49 percent on average (the same article gives 48 for one set of advice questions) | scientificamerican.com |

f034 (thunder, 30 minutes) and f037 (stop, drop and roll) were read again the same day and still match.
The general AI cards (f045, f046, f047, f049, f050, f056) were not re-read in this pass.
