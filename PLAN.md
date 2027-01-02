# Record what the model gets wrong

Frozen: 2027-01-01 15:15 (UTC)

No simulated test recording exists. The real recordings are public. From their test half only the number of pieces of each type was looked at.

## The question

You have a robot world model and can afford a fixed number of new recordings. Does it pay to measure first what the model predicts worst, and then record more of that?

**Example.** A lab has 2,000 old recordings and money for 960 new ones. It tries its model on 10 new pushes of each type and sees that it is far off when an object hits a wall. So it records many more pushes against walls. Would it have been better off with the same number of each type, or with a simple rule that measures nothing?

**The words used here**
- **World model:** an AI that looks at a picture and a planned push, and imagines what will happen.
- **Type:** a kind of situation, for example "a ball" or "a flat object is pushed against a wall". There are 14.
- **Aimed:** the types with the largest measured errors get more of the new recordings. This is the idea.
- **Even mix:** the same number of each type.
- **Interval:** the range the true number most likely lies in (95%).

## What is already known

[EVIDENCE.md](EVIDENCE.md) has the sources. In short:
- **Most of it has been tested in simulation.** WAKER (2024) gave scene types more recordings where its world model was unsure. Then it measured how well robots did tasks that they had learned inside the model. On the worst 10% of the scenes this clearly beat an even mix and a fixed rule. On the average over all scenes the gain was small but clear.
- **On real robots:** one team recorded more of what its world model got wrong on a real humanoid, but didn't compare that with ordinary recordings. For a control model, which isn't a world model, recordings aimed at earlier failures beat random ones by 6 to 12 points.
- **People did better once:** in a simulated test human play scored 0.362 and error-aimed recording 0.325. People played there, they didn't choose what to record.
- **Not tested, as far as we found:** all of this side by side: aimed, an even mix, a fixed rule, counting and a person's choice, with types of action and not only of scene. Nor with a JEPA model, nor side by side for a world model with real robot recordings.
- **Theory warns:** what counts is how much a type improves per recording, not how wrong it is now. Some errors can't be learned away, because the outcome depends on things nobody can see.

So this is partly a repeat of WAKER. If our result looks like theirs, aimed is clearly better on the weakest types and only a little better on average.

## The world, for all simulated rounds

**In simulation.** A physics simulator (MuJoCo) plays reality. A paddle pushes an object on a small table for up to 1.6 seconds. The camera looks down.

**14 types of situation.** Six situations with a flat object (box, disc, bar, T-shape) and with a tall one (can, cup), and two more:

| Situation | What happens |
|---|---|
| Plain | the paddle stays behind the object and slides it to the goal |
| Glance | the paddle hits far off the middle, turns the object and slips past |
| Flick | a short fast hit, then the object slides on alone |
| Wall | a fixed wall stands in the way |
| Second | a second loose object lies in the way |
| Ice | a part of the table is slippery |
| Ball | the object is a ball and rolls on alone |
| Topple | the paddle is raised and hits a tall object high up. It may fall over |

- **What nobody sees:** friction, weight, and a load inside the object. So a part of every error can't be learned away. It is small for a plain push and large for a ball, a flick or a fall.
- **The world model** has two parts. A released **eye** turns a picture into 96 numbers. It is a small JEPA: an AI that learns by guessing what comes next in its own short description of the picture. It learned from 8,008 recordings, the same number of each type, and stays fixed. During its training it was also told where the object is, what kind it is and what else lies on the table. A **forecaster** imagines from these numbers what a push does. Each lab trains its own. There are three eyes, trained the same way but with different random numbers. Lab 1 uses the first, lab 2 the second, and so on.

**A lab** is one full run: its own 2,000 old recordings, its own first forecaster, its own check, its own new recordings. No two labs share a recording. The old recordings are an uneven mix, drawn at random for each lab. So some types were recorded 1,000 times and some hardly ever. Every way in a lab goes on from the same first forecaster with the same training.

**The test** is the same for all labs of a round: new starts of each type, with 8 pushes each. Each push is really done 10 times.

**The scores**
- **Average error:** how far is the imagined end of a push from the average of its ten real ends, in mm? First the average inside each type, then over the 14 types, each counting the same. It is the plain average of the distances. To get a feeling for it: a push works if the object ends less than 20 mm from its goal.
- **Weakest five:** the same, but only for the five types where this lab's first model was worst. That is what the idea wants to repair.
- **Other nine:** the rest. That is where the price would show.
- **Choosing** (reported): of two pushes from the same start, does the model see which one works better? This comes closest to what a robot would use the model for.
- **As used** (reported): the average error if each type counts as often as it is in the lab's old recordings, and not the same.

## The ways

All ways get the same number of new recordings, unless it says otherwise, and the same training: 800 steps on old and new recordings together.

**The idea: aimed.** First 10 new recordings of each type. They are the check: how far off is the first model? Then the other 820 go where the error is largest. These five forms were tried in practice, and one of them is the idea's entry for the test:
1. shares in proportion to the error
2. shares in proportion to the error squared
3. everything to the worst third (five types)
4. half to the worst third, half evenly
5. three rounds of measuring and recording, with shares as in 2. Each round checks with 5 of each type

**How the form was chosen.** This rule was written down before practice round P1 was finished: the one with the lowest average error in P1. If two are within 0.3%, the one with less error on the weakest five. Error against the even mix in P1 (24 labs):

| Form | Average error | Weakest five | Other nine |
|---|---|---|---|
| 1. by error | -0.4% | -2.2% | +1.3% |
| **2. by error squared** | **-0.5%** | **-3.9%** | **+2.7%** |
| 3. worst third | +0.2% | -4.5% | +4.6% |
| 4. half to the worst third | -0.2% | -2.9% | +2.3% |
| 5. three rounds | -0.2% | -3.1% | +2.5% |

**So the idea's entry is form 2: shares by the error squared.** The others are reported.

**The main rival: even mix.** To see what a gain is worth, there is also an even mix with half as many, a quarter more and twice as many recordings.

**Ways that measure nothing:**
- **More of the same:** the mix of the old recordings.
- **Fill the thin spots:** count the old recordings and fill up the types that have the fewest.
- **Fixed rule:** 80% to the eight types that look hard to an engineer beforehand, because the contact is short, sudden or unstable (glance, flick, wall, ball, topple). 20% evenly. WAKER's rule gave 80% to hard scenes too.
- **A person's choice, without measuring:** we can't ask people, so eight AI agents stand in for them. Each plays another experienced person and chooses for ten labs. Each gets one page and a short instruction: the 14 types, the number of old recordings of each type, and the two things that count. The eight people, the instruction and the page are in [code/people.py](code/people.py). **They only stand in for people.**

**Ways that measure and think further:**
- **A person's choice that sees the errors:** eight more stand-ins also see the result of the check. Each chooses for three labs.
- **Falls fastest:** more where the error fell most between a model trained on half of the old recordings and one trained on all. In practice this measurement had nothing to do with the real gain of a type (correlation -0.1). So nothing about the theory will be concluded from it.
- **Error over count:** more where the error is large and old recordings are few. In two forms: with the error and with the error squared. The second one is the idea's **strongest relative**: it measures and counts.

**The idea taken literally:** everything to the single worst type. And copies of the 14 worst-predicted single cases.

**Doing nothing, the simplest fix, and the best a good engineer could do:**
- **Nothing:** the first model as it is. And the same model trained longer.
- **Aimed training:** the even mix, but the weak types are shown more often in training. And the same without any new recording in the training. Then aimed *recordings* wouldn't be needed, only the check.
- **An engineer** with the even mix and 1,920 recordings of the weak types from a simulator set up by hand. It has it easy, because it uses the same physics engine as our reality.
- **The hand-made simulator** on its own, without a world model. It is told almost exactly what stands where, while the world model has to see it in a small picture.

**Yardsticks:**
- **The same shares for every lab:** what form 2 gave each type on average in practice, as 14 fixed numbers. The weakest types are mostly the same ones in every lab (the two wall types and the ball in at least 22 of 24 labs). So this shows if it is worth measuring in *this* lab, or if it is enough to know what is hard in general. The shares come from the checks of 24 other labs, so a single lab wouldn't have them for free.
- **Shuffled:** the shares of form 2, given to random types. It shows what an uneven mix does without any aim.
- **Planner:** it has learned from hundreds of training runs in practice how the types help each other, and looks for the best split for each lab. No real lab could know that. It may not be the perfect split, so it shows at least how much room there is.
- **Two guesses without any model:** "it ends at the goal" and "it stays where it is".

## Round 1: the plain question

80 labs, each with 2,000 old recordings in its own uneven mix, and 960 new ones. 120 test starts of each type. Labs 1 to 24 train all ways above. Labs 25 to 80 train only the ones that the verdict needs, error squared over count, and the same shares for every lab.

### The answers

Each comparison gets one of these answers, checked from top to bottom. **The pass mark is a saving:** aimed has to do as well with 960 recordings as an even mix with 1,200. That saves a fifth of the recordings.

| Answer | Aimed against the even mix, on the average error |
|---|---|
| **Saves a fifth** | clearly less error than the even mix, and no more error than the even mix with a quarter more recordings |
| **A little better** | clearly less error than the even mix, but not by that much |
| **Worse** | clearly more error |
| **Not better** | the interval leaves no room for the gain that a quarter more recordings bring |
| **Too close to say** | anything else |

"Clearly" means that the whole interval is on one side of zero. The same answers are given for the weakest five.

- **The saving is judged by the middle values.** A way that is exactly as good as a quarter more recordings passes about half of the time. So the direct comparison with its interval is shown beside every "saves a fifth".
- **The price,** on the other nine: "at most 5% worse" if the interval ends below 5% more error, and "clearly worse, but by less than 5%" if it also starts above zero. Else "clearly worse, maybe by more than 5%", or "not shown". 5% is a lot: with half of the new recordings an even mix lost 4% there in practice.

## Round 2: harder and more realistic

### 2a. Six other labs, in simulation

16 labs each (32 with few new recordings), 40 test starts of each type. The ways: nothing, the even mix, a quarter more, fill the thin spots, the fixed rule, the idea (form 2), error squared over count, and the same shares for every lab.

| Setting | What changes | Why |
|---|---|---|
| **Even old library** | the old recordings are an even mix | then counting can't find the weak spots, only measuring can. So this shows what measuring alone is worth |
| **Small old library** | 500 old recordings | the first model is poor everywhere |
| **Few new recordings** | 240, check with 5 of each type | the check is rough. This one may stay "too close to say", because 240 recordings change little |
| **Many new recordings** | 3,840. Every way trains for 1,600 steps here, not 800 | WAKER's gain grew with more data |
| **Nothing hidden** | friction, weight and load are always the same | then almost all errors can be learned away |
| **Much hidden** | they differ one and a half to two times as much | then the largest errors can't be learned away |

### 2b. Real robot pushes

**The strongest objection to everything above:** I built the world and its 14 types, so I decided what is hard. So the same question goes to real recordings: [Dobot CR3A Push-T](https://huggingface.co/datasets/movensys/dobot_cr3a_pushT_task), 231 recordings of a real arm that slides a T-shaped block over a table (Apache-2.0). The block's place is known at every moment.

- **Cut into pieces of 1 second.** A small model sees where the block lies and where the hand is told to go, and predicts how the block will move.
- **7 types,** from the block's place and the hand's path only: the hand stays away from the block, or comes closest to it in one of six equal directions, seen from the point by which the block's place is recorded.
- **A lab** gets a third of the recordings as its neutral test. From the others it has 300 old pieces in an uneven mix and adds 200. The check takes 8 of each type. The fixed rule gives 80% to the six directions.
- **The error:** how far off the block's place and turn are after 1 second, in mm. A turn of 1 radian counts as 50 mm. The guess "the block stays where it is" is reported too.
- **It can only choose from recordings that exist.** Nobody went out to record the weak types. And there is no picture and no world model of the JEPA kind here.
- **The recordings:** 0 to 115 were for practice, 116 to 230 are the test.
- The weakest *two* of the seven types take the place of the weakest five.
- **The ways:** nothing, the even mix, a quarter more, fill the thin spots, the fixed rule, the idea (form 2), and error squared over count.
- **This is a result of its own.** In practice aimed brought nothing here, so it can hardly save the idea and is not meant as support for the verdict.

## The verdict

Two questions are answered in round 1, each with yes, no or open.

**1. Does aiming pay on average?** To pay means: it saves a fifth of the recordings and clearly beats the three ways that measure nothing. These are: fill the thin spots, the fixed rule, and a person's choice without measuring.
- **Yes:** aimed "saves a fifth", and it has clearly less error than each of the three.
- **No:** aimed is "worse" or "not better" than the even mix. Or at least one of the three has no more error than aimed, and the answer against the even mix isn't "too close to say".
- **Open:** anything else.

**2. Does aiming repair the weakest types better?**
- **Yes:** on the weakest five, aimed has clearly less error than the even mix and than each of the three.
- **No:** one of these four has no more error there than aimed.
- **Open:** anything else.

"No more error" is judged by the middle values.

**The one word** (applied by `code/round.py verdict`):
- **Holds:** yes to both. The other nine types are at most 5% worse. Aimed "saves a fifth" on average in at least 3 of the 6 settings of round 2a. And on real pushes it isn't "worse". *In plain words: measuring first saves about a fifth of the recordings on this simulated table.*
- **Fails:** no to the first question and no clear yes to the second. Aimed "saves a fifth" on average in at most one of the six settings, at most two settings are "too close to say", and it doesn't "save a fifth" on real pushes. *In plain words: counting your recordings, a simple rule or a person does as well.*
- **Mixed:** anything else. *The likeliest case: on average counting does as well or better, aiming is better on the weakest types, and the other types pay for it.*

**The word never stands alone.** The two answers stand beside it, for example: "Mixed. Pays on average: no. Repairs the weakest types better: yes."

**If aimed isn't clearly better than the same shares for every lab,** this sentence goes right under the verdict: "We didn't show that a lab has to measure its own model. Knowing what is hard in general did about as well."

None of the three says whether anybody would pay for it.

**The same rule is also applied to "error squared over count"** and reported beside it. It doesn't decide. If only that one does well, then measuring helps only together with counting.

## What I expect

Written down before any test. The practice files are in [results/practice](results/practice).

**Practice round P1, 24 labs.** Change in error against the even mix in %, with its interval. Minus is good. "Choosing" is in points, and there plus is good.

| | Error, mm | Average error | Weakest five | Other nine | As used | Choosing, points |
|---|---|---|---|---|---|---|
| Nothing | 25.3 | +11.9 [+10.3, +13.7] | +14.0 [+11.2, +17.2] | +10.1 [+8.3, +11.9] | +5.9 [+4.5, +7.4] | -2.6 [-3.6, -1.7] |
| **Even mix** | 22.6 | – | – | – | – | – |
| Even mix, a quarter more | 22.2 | -2.0 [-2.5, -1.5] | -2.1 [-2.9, -1.4] | -1.9 [-2.6, -1.3] | -1.3 [-2.1, -0.6] | +0.5 [-0.1, +1.0] |
| Even mix, twice as many | 21.2 | -6.4 [-7.2, -5.7] | -6.4 [-7.6, -5.2] | -6.4 [-7.4, -5.4] | -4.4 [-5.5, -3.4] | +1.7 [+1.1, +2.4] |
| **Aimed (the idea)** | 22.5 | -0.5 [-1.3, +0.3] | -3.9 [-5.9, -2.2] | +2.7 [+1.6, +4.1] | +1.0 [+0.2, +1.9] | -0.4 [-1.1, +0.3] |
| Error squared over count | 22.4 | -1.1 [-2.1, -0.1] | -4.9 [-7.1, -2.9] | +2.5 [+1.1, +4.1] | +1.5 [+0.5, +2.6] | -0.2 [-1.0, +0.5] |
| Fill the thin spots | 22.4 | -1.3 [-1.9, -0.6] | -2.7 [-4.0, -1.5] | +0.1 [-1.0, +1.2] | +1.3 [+0.4, +2.3] | +0.2 [-0.5, +0.8] |
| A person's choice, without measuring (AI stand-ins) | 22.5 | -0.8 [-1.5, -0.1] | -2.4 [-4.0, -0.9] | +0.8 [-0.3, +1.9] | +1.2 [+0.3, +2.2] | -0.1 [-0.8, +0.5] |
| A person's choice that sees the errors (AI stand-ins) | 22.4 | -1.0 [-1.8, -0.3] | -4.0 [-5.5, -2.5] | +1.7 [+0.7, +2.8] | +1.2 [+0.3, +2.1] | +0.1 [-0.6, +0.8] |
| Fixed rule | 23.0 | +1.7 [+0.7, +2.6] | -1.3 [-3.2, +0.8] | +4.4 [+3.3, +5.6] | +1.3 [+0.4, +2.3] | -1.3 [-2.1, -0.5] |
| The same shares for every lab | 22.6 | -0.3 [-0.9, +0.3] | -2.4 [-3.5, -1.4] | +1.7 [+0.8, +2.6] | +0.3 [-0.6, +1.2] | -0.5 [-1.2, +0.1] |
| Planner | 21.6 | -4.7 [-5.9, -3.6] | -8.1 [-10.4, -6.0] | -1.6 [-3.2, +0.2] | -1.3 [-2.6, +0.0] | +0.7 [-0.3, +1.7] |

- **The sizes:** on average the idea gained 0.1 of 22.6 mm. On the weakest five it gained 1.2 of 29.9 mm. Guessing that every push ends at its goal would be off by 34 mm.
- **Most of the gain on the weakest types came from one type.** Glancing hits on tall objects brought 0.8 of the 1.2 mm. The walls and the ball got a third of the recordings, and their error was at most about 0.5 mm smaller than with the even mix. So the results will show the gain of each type, and not only the average of the five.
- **The stand-ins:** in practice there were four of each kind. Each saw all 24 labs, and each lab used the answer of one of them. Their page named only the first goal, and added that there should be no bad weak spot. Without the errors they chose almost the same split as "fill the thin spots" (88% the same). So these two count as one kind of rival.
- **The same shares for every lab** and the planner were made from these very labs. So their numbers here may be too good. Round 1 has new labs.
- **There is room for a better split.** The planner had 4.7% less error with the same number of recordings. That is more than two times the pass mark. It gave 85% of the recordings to only three types, all of them pushes of tall objects. One of them, glancing hits, has the second largest error, and aimed gives it a lot too. The other two, plain pushes and pushes with a second object, have small errors. But by the planner's formula they teach the model the most about the other types. The walls have some of the largest errors, and the planner gave them almost nothing.
- **Against the same shares for every lab,** aimed had 0.2% less error on average [-1.1, +0.6] and 1.5% less on the weakest five [-3.3, +0.2]. Neither is clear.

So I expect for round 1:
- **Does it pay on average?** No. Aimed is about as good as the even mix. Filling the thin spots was clearly ahead of it in practice: aimed had 0.8% more error [0.1, 1.6].
- **Does it repair the weakest types better?** Probably yes, but the lead over filling the thin spots is small: 1.2% in practice [-0.1, 2.6], not clear.
- **The price:** the other nine types get clearly worse, by less than 5%.
- **Counted as used,** aimed is clearly worse than the even mix. Counting every type the same favours the idea.
- **Measuring and counting together** does a little better than the idea's entry, which only measures. It was clearly better in practice: 0.6% on average [0.1, 1.2] and 1.1% on the weakest five [0.3, 1.9]. I keep the entry that the written rule picked.
- **Simulated recordings beat every choice.** The even mix plus 1,920 recordings from the simulator set up by hand had 11% less error. That simulator alone, without any world model, had 55% less. It has it easy: it uses the same physics engine, it is told what stands where, and its situations come from the same generator as the test.

**The six harder settings in practice.** Change in error against the even mix, in %:

| Setting (8 labs each) | Aimed, average | Aimed, weakest five | Error squared over count, average | Fill the thin spots, average | A quarter more, average |
|---|---|---|---|---|---|
| Even old library | +0.3 [-0.7, +1.2] | -1.1 [-2.4, +0.1] | +0.3 [-0.7, +1.1] | +0.1 [-0.2, +0.4] | -1.1 [-1.8, -0.4] |
| Small old library | +0.9 [-1.0, +2.7] | -1.7 [-3.8, +0.6] | +1.2 [-0.5, +3.0] | -0.2 [-1.6, +1.3] | -2.4 [-3.5, -1.3] |
| Few new recordings | -0.5 [-1.4, +0.4] | -2.5 [-4.5, -0.8] | -0.9 [-2.0, +0.2] | -0.8 [-1.9, +0.3] | -0.7 [-1.3, -0.1] |
| Many new recordings | +0.0 [-2.0, +1.8] | -7.8 [-11.9, -3.8] | -1.4 [-3.8, +0.8] | -1.9 [-2.9, -0.8] | -2.3 [-3.0, -1.5] |
| Nothing hidden | -2.9 [-5.1, -0.9] | -7.2 [-11.4, -3.2] | -3.3 [-5.9, -1.0] | -1.3 [-2.5, +0.1] | -1.9 [-2.7, -1.1] |
| Much hidden | -0.3 [-1.5, +0.7] | -4.1 [-6.7, -1.6] | -1.6 [-2.8, -0.4] | -1.3 [-2.3, -0.2] | -1.5 [-2.3, -0.8] |

Only with nothing hidden did aimed save a fifth on average in practice. That fits the theory: there, large errors can be learned away. With many new recordings it repaired the weakest types the most, and the other nine paid the most for it (+7.6% [+4.9, +10.6]).

**The real pushes in practice** (100 labs, recordings 0 to 115). Aimed had 0.4% less error than the even mix [-1.4, +0.6], filling the thin spots 2.0% less [-2.7, -1.3], and a quarter more recordings 3.3% less [-3.8, -2.9]. Aimed had clearly more error than filling the thin spots: +1.7% [0.9, 2.5]. When the hand stays away, the guess "the block stays" beats the small model (2.0 against 4.0 mm).

**What the verdict rule would say.** 4,000 made-up tests, drawn from the practice labs ([code/chances.py](code/chances.py)):

| If the truth is | Holds | Fails | Mixed |
|---|---|---|---|
| as in practice | 0% | 8% | 92% |
| no difference anywhere | 0% | 93% | 7% |
| the planner in the idea's place | 100% | 0% | 0% |

So the rule can tell the cases apart. I expect "mixed", with "no" to the first question and "yes" to the second. The rule applied to the practice rounds themselves says "fails", because with only 24 labs the lead on the weakest types wasn't clear.

## How this plan came about

The parts that a reader should know before believing any result:
- **The first public draft had other pass marks.** On 28 December it asked for three things: aimed beats the fixed rule, it beats a person, and the other types don't get worse. If it didn't beat both, the idea was to be called wrong. The new marks are harder in one way: aimed has to save a fifth of the recordings, because a gain that is clear but tiny would have passed. They are softer in two ways: the other types may now get up to 5% worse, and a "no" on the average can still end as "mixed". In P1 aimed would have missed two of the three old marks, and the first draft would have called the idea wrong. The old marks are still worked out and reported.
- **The new marks were written down while P1 was running,** but that can't be checked in git. The same goes for the rule that picked the idea's form. Earlier practice had already shown about the same picture.
- **The verdict rule was changed after P1, because of a loophole check.** The first rule needed a rival that was as good as aimed on the average and on the weakest types at once. On the practice numbers it gave "fails" or "mixed" almost by chance. Now the two questions are answered one by one. With the practice numbers the new rule mostly says "mixed", while the old one said "fails" in about half of the made-up tests. So this change is kinder to the idea. The reason for it: on the weakest types aimed may really be better than counting, and then "fails" would be the wrong word.
- **The world was changed after the idea did nothing in the first one.** That one had 18 types: six objects, each with a usual push, a push far off the middle and a flick. In 8 labs the forms of aiming had 0.1 to 1.3% more error than the even mix, and even aiming with perfectly known errors gained nothing that was clear (-0.3%). Most pushes were easy there. So I built the world with 14 types, with walls, second objects, ice, balls and falls, to give the idea more room.
- **The score was changed in practice, too.** In the first rounds I looked at several averages side by side. One of them takes the change in % inside each type first, so every type weighs the same, even if its error is small. By that one the idea's form was no better than the even mix: +0.6% in 12 early labs, and +0.6% in P1. In plain mm it was 0.9% better in the same 12 labs. I took plain mm. It is what a user of the model notices, and it favours the idea, because a large error counts more. The dropped score is still worked out and reported.
- **In both worlds and in P1, filling the thin spots did better than aimed on average.**
- **The training settings come from the test before this one** ([same-start-different-actions](https://github.com/larcx-wm/same-start-different-actions)). No way got settings of its own. Twice as many steps were tried on 8 labs of P1, for five ways. That changed nothing with 960 new recordings (the even mix was at 22.4 mm both times). With 3,840 it gave 3.7% less error, so there every way now gets 1,600 steps. That made the idea look less good there: its gain on the weakest types went from 7.8% to 4.9%. The table above still shows the 800 steps.
- **Five forms of the idea were tried in P1, and one rival of each kind.** The form was picked by the rule above. The rivals were not tuned. The fixed rule was written down once. The engineer's simulator was set up once.
- **P1 ran before the last small repairs of the code.** Since then the training has other random numbers in every round. P1 wasn't repeated.
- **Round 1 was made larger after P1:** from 24 to 80 labs, because the lead over counting on the weakest types is small.
- **The planner learned in four passes.** It chose a split for each lab of P1, that split was trained, and it learned from the result. The first pass gave 2.5% less error, the last one 4.7%.
- **AI checkers looked for loopholes before the freeze.** Four reported 39 points. A fifth tried to refute them, kept 37 and added two of its own. After the repairs two more checked the plan and ran the whole test in miniature. They found 18 more points. One of them was a gap in the new verdict rule that could have called a failed idea "mixed". All of this is fixed or written down here.

## Training settings

| Part | Setting |
|---|---|
| Eye | 4 picture layers, 96 numbers out. 6,000 steps with 56 clips of 6 pictures, step size 0.0015 |
| Forecaster | one GRU with 256 numbers of memory, 8 steps of 0.2 seconds |
| First model of a lab | from nothing, 1,200 steps with 64 recordings each, step size 0.002 |
| Every way after that | goes on from the first model, 800 steps with 64 recordings each, step size 0.001, all recordings equally often. In one lab every way gets the same random numbers |
| Aimed training | the same, but recordings of a type are drawn in proportion to the error squared |
| Old and new recordings | the real start is off by about 3 mm in each direction. The model knows only the picture, the planned moves and where the paddle starts |

## How the numbers are worked out

- For each lab: the change in error against the even mix, in %. Then the plain average over the labs.
- Interval: the labs are drawn again 10,000 times, and inside each type the test starts too. A way that only 24 labs have is compared on these 24.
- Real pushes: 200 labs give the middle value. For the interval the recordings are drawn again 100 times, with 24 labs on each draw. In practice it was smaller: 100 labs, and 40 draws with 8 labs each.
- The weakest five of a lab are the five types where its first model has the largest error on the test. The check plays no part in that.
- The three eyes learned from the same 8,008 recordings. Only their random numbers differ.

## Limits known before the start

- It is one simulated table with short pushes and a small world model. A big model that has seen millions of videos may learn differently.
- **The types are given.** A real lab first has to find out what its types are. Finding a weak spot that nobody has a name for may be the better part of this idea, and it isn't tested.
- Every recording costs the same here. In reality a wall, a ball or a fall costs more than a plain push.
- The eye knows all 14 types already. It learned from an even mix of them. Only the forecaster has weak spots.
- Every type counts the same in the score. That favours the idea.
- The stand-ins are AI agents. They all come from the same model, so they may agree more than people do. The interval treats the ten labs of one stand-in as independent.
- The score is how far off the imagined end is. Whether a robot does its job better was not tested. "Choosing" comes closest.

## Changes after this was frozen

Each one is logged with the time and the reason. A run that dies before it saves a result is repeated with the same code and the same recordings, and logged.

**The rounds.** Each was opened once, by `code/round.py`, and the real pushes by `code/real.py`. 1 January 2027, UTC: even old library 16:43, small old library 17:13, round 1 20:29, nothing hidden 21:16, much hidden 22:04, few new recordings 23:20, many new recordings 00:16 (2 January), real pushes 00:16 (done at 02:31). The verdict followed at 02:31. No run died, and no pass mark, rule or test was changed.

**Wrong or missing in this plan**
- **"No simulated test recording exists" wasn't quite true.** About three hours before the freeze a checker had run the whole test in miniature, with round 1's own random numbers. That made 28 of round 1's 1,680 test starts. The run was far too small to tell anyone anything: its models were 77 mm off. Without these 28 starts both answers stay the same. Found by a checker after round 1.
  The same miniature also had a settings line with the real random numbers of "even old library" (3 labs, 2 starts of each type). We found no sign that it was run, but its folder is gone. At most 28 of that setting's 560 starts could be touched, and without them its numbers stay the same.
- **The fixed rule is harsher than it sounds.** "20% evenly" is spread over all 14 types, so the eight hard types get 91% of the recordings and not 80%.
- **Three things the plan didn't say.** An object that is pushed off the table counts as lying at most 4 cm beyond its edge. In "choosing", only pairs count where one push worked in at least 3 more of its 10 tries. And there an imagined fall counts as up to 50 mm further from the goal.

**The extra test. Planned on 1 January and written down here on 2 January 2027, 02:32 UTC, before it starts and after all frozen rounds had been opened.** It can't change the verdict. Round 1's "no" and "yes" already make it "mixed".

*Why:* the checkers of round 1 found two gaps.
- The world model is weak. Two simple formulas are 21.5 and 21.7 mm off, the model after 960 aimed recordings 22.9 mm. The formulas use the network's eye only to see where the object is. So the results may not hold for a better model.
- Aimed beat the same shares for every lab. But nobody had tried the obvious next step: know what is hard in general, *and* count your own old recordings.

*What:* 60 new labs and new test starts (60 of each type), with 2,000 old and 960 new recordings as in round 1. Each lab trains two models:
- **The old model,** exactly as in round 1.
- **A better model:** the average of the old model and a second network. The second one tells straight away where the object will be, and sees the push from the object's place. I tried nine forms on four practice labs and looked only at the error with the even mix. This one was 19.7 mm off, the old model 22.3. Adding a formula to the average was a little better still (19.4). I left that out, because the formula is a yardstick here.
- **Half of the better model is the old one.** So the second network is also scored alone, on the same recordings. This is only reported.

*The ways:* nothing, even mix, a quarter more, fill the thin spots, fixed rule, the same shares for every lab, aimed, error squared over count, and one new way. **Hard in general, over count:** what aimed gave each type on average in 24 practice labs, divided by the lab's own old recordings (plus 50). It needs measurements from other labs, but none from its own. The better model has its own checks, and its own shares from practice. The formula with 20 numbers, which isn't told the type, learns from the same recordings as the even mix. The five weakest types are chosen for each model separately, by its own error before any new recording.

*The questions,* each for both models. "Clearly" means the whole 95% interval. Questions 1 to 3 are answered for aimed. The same answers for error squared over count are reported beside it.
1. **Does it pay on average?** The plan's rule, without the person's choice, which wasn't asked again.
2. **Does it repair the weakest types better?** The plan's rule, again without the person's choice. So a "yes" is a little easier than in the plan.
3. **Does the "yes" hang on one type?** Question 2 again without tall glancing hits. Each lab's five weakest are then chosen from the other 13 types. The "yes" hangs on this type if question 2 is "yes" and this answer isn't. For aimed and the old model round 1 has already answered this: no lead over filling the thin spots. So "no" and "open" both mean "not shown".
4. **Does measuring add anything to knowing what is hard and counting?** Compared are "error squared over count", which uses the lab's own check, and "hard in general, over count", which uses the checks of 24 other labs. Yes: clearly less error. No: its middle value isn't smaller. Else open. The weakest five decide. The average, and aimed in its place, are reported too.

*What I will write:*
- If question 2 isn't "yes" for the old model: round 1's "yes" didn't repeat in 60 new labs. This goes right beside the verdict.
- If question 2 isn't "yes" for the better model: the good part of the verdict wasn't shown for a better model. This goes to the top of the results.
- If question 2 is "yes" but question 3 isn't: the same sentence says that the "yes" comes from tall glancing hits only.
- If question 2 is "yes" for the better model but not for the second network alone: the same sentence says so.
- If a model says "yes" to question 1: this is said, and that it doesn't change the verdict.
- If question 4 isn't "yes" for a model: we didn't show for that model that measuring your own model helps.
- "Open" is written as "too close to say", with the interval.
- The 60 new labs are not added to round 1's 80.

*What I expect,* from a rehearsal on 8 practice labs ([better.json](results/practice/better.json)). Change in error, in %:

| | Old model, average | Old model, weakest five | Better model, average | Better model, weakest five |
|---|---|---|---|---|
| Aimed against the even mix | -1.5 [-3.2, -0.1] | -6.4 [-10.8, -2.6] | -0.6 [-2.0, +0.5] | -3.5 [-6.9, -0.9] |
| A quarter more recordings against the even mix | -1.8 [-2.7, -0.9] | -1.9 [-3.4, -0.6] | -1.0 [-1.6, -0.5] | -0.9 [-1.8, -0.2] |
| Aimed against filling the thin spots | -0.1 [-1.3, +1.0] | -2.5 [-5.5, -0.1] | +0.5 [-0.6, +1.5] | -1.0 [-3.1, +0.7] |
| Error squared over count against "hard in general, over count" | -0.7 [-2.4, +0.7] | -1.9 [-5.0, +1.0] | -0.6 [-1.5, +0.2] | -1.5 [-3.6, +0.5] |
| Aimed against "hard in general, over count" | -0.8 [-2.0, +0.3] | -1.5 [-3.7, +0.6] | -0.3 [-1.1, +0.5] | -0.6 [-2.1, +0.9] |

- These eight labs were kinder to the idea than round 1 (there -0.7% and -4.3% against the even mix). The general shares were made from 24 labs that include these eight, and the better model was picked on four of them.
- With the even mix the better model was 19.8 mm off, the old one 22.5 and the formula 21.1. So the better model beats the formula on average, by 6% [4, 9]. On the five weakest types that isn't clear (3% [-1, 7]).
- By the rules the rehearsal says "open" on average for both models. On the weakest types it says "yes" for the old and "open" for the better one.
- I expect "no" on average for both models, because round 1 did. On the weakest types I expect "yes" for the old model. For the better one it is about a coin flip. Without tall glancing hits I expect no clear lead for aimed. If these eight labs are typical, question 4 will be "yes" for both models on the weakest types. They were kinder to the idea than round 1, so I am not sure.
- With 60 labs the intervals on the weakest types will be about ±1 point. So a true lead of half a percent would mostly be missed. "Not shown" will not mean that there is none.

*Checked before the run:* two AI checkers looked for mistakes and loopholes, and a third one checked what they found. Fixed since then: a seed that an earlier miniature had already used, a question that compared the wrong pair, an answer that the code didn't give, and a code file that could have been changed between the start and the opening.

*Limits:* the better model is still small, and it sees the object's place through the same eye. I wrote it after I had seen the results of round 1, so I chose what "better" means. "Hard in general, over count" is one simple form of knowing and counting. Another one, filling up the old recordings to the general shares, may do better on the weakest types. It wasn't trained.

**After the extra test** (2 January 2027)

- **Begun at 02:34 UTC and opened once, at 05:25 UTC.**
- **One restart.** The cloud machine was restarted at 03:32 UTC, when 8 of the extra test's 60 labs were done. The other 52 were trained with the same code and the same recordings. Nothing had been opened before.
- **The fixed rule on real pushes** is harsher than the plan says, too. The six directions get 97% of the new pieces, not 80%. An even mix gives them 86%.
- **The interval for real pushes** is made a little differently from the plan's words. The scatter of the labs inside one draw is taken out of the scatter between draws. Then the scatter of the 200 labs is added. The code did this from the start, and it is the better way. With the plain spread of the 100 draws, aimed stays "not better" on average. But its gain on the two weakest types would be "too close to say". So would be three smaller differences: how far aimed is behind filling the thin spots on those two types, the average gain of error squared over count, and its lead over aimed.
- **The old mixes on real pushes** are a little less uneven than drawn: at most half of a type's pieces can be old. The plan didn't say so.
- **The answers** are in [extra.json](results/extra.json). Aimed: 1. no for both models. 2. yes for the old model, open for the better one and for the second network alone. 3. no everywhere. 4. "Error squared over count" has clearly less error on the weakest five than "hard in general, over count" with the old and the better model. For the second network alone it is open. The verdict stays "mixed".
