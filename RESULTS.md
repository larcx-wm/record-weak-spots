# Results: Record what the model gets wrong

Verdict: mixed

**In short:** you can afford a fixed number of new recordings for a robot's world model. Should you measure first what the model predicts worst, and then record more of that? In our simulation this made the worst types a little better and the others a little worse. On average it was hardly better than the same number of each type. Counting the old recordings and filling the gaps did better on average, without any measuring. If you do measure, count as well.

**Pays on average: no. Repairs the weakest types better: yes, but only shown for a weak model.**

- **The model in round 1 is weak.** Two simple formulas beat it. They are 21.5 and 21.7 mm off, and the model 23.0 mm with the even mix.
- **The "yes" hangs on one of the 14 types of push.** Without that type, aiming is no better on the weakest types than simply filling the gaps.
- **With a better model** aiming still beats an even mix on the weakest types, by 2.7%. But its lead over filling the gaps is too close to say: 0.4%, and it may be anything from 1.1% ahead to 0.2% behind. This comes from [an extra test](#the-extra-test-a-better-model), which can't change the verdict.

**The numbers** are changes in error, in %. The even mix has the same number of new recordings of each type.

- **On average:** 0.7% less error than an even mix. The pass mark was what a quarter more recordings bring: 1.9%.
- **On each lab's five weakest types:** 4.3% less error than the even mix. A quarter more recordings bring 2.0% there, and filling the gaps 2.8%.
- **The price:** 2.7% more error on the other nine types.
- **One type carries the lead over filling the gaps: tall glancing hits.** There the paddle hits a can or a cup far off its middle. Without this type the lead is gone, and on average aiming is worse than the even mix.
- **The gains are small.** On the weakest types the model is 28.9 mm off. With the even mix it is 30.3, and with filling the gaps 29.4. A push counts as a success if the object ends less than 20 mm from its goal.
- **Filling the gaps is a small win too.** It had 1.2% less error than the even mix on average, which also misses the pass mark. With the better model it just reached the mark.
- **All this counts every type the same.** If a robot will mostly do what it did before, filling the gaps and aiming are both about 1% worse than the even mix. Simply going on with the old mix was best then: 1.5% less error than the even mix, in 24 labs.
- **Measuring and counting together** did better than measuring alone. On average it was about as good as filling the gaps. On the weakest types it was ahead of it, with the better model too, but there only because of tall glancing hits. On real pushes it was behind.
- **Six other settings:** aiming passed on average in none of them. On the weakest types it beat the even mix in all six, but filling the gaps clearly in only two. Filling the gaps was clearly better than the even mix on average in three of the six, and passed in one.
- **On real robot pushes** aiming brought nothing on average. Filling the gaps had 1.8% less error, half of what a quarter more recordings bring there. It was ahead of aiming on the weakest types too.
- **What helped much more:** twice as many recordings (6% less error), or 1,920 simulated ones on top (12%). But that simulator uses the same physics engine as our "reality", so expect less in real life.

## What was tested

A world model is an AI that looks at a picture and a planned push, and imagines what will happen. It learns from recordings, and those cost time.

**This is in simulation,** except for [round 2b](#2b-real-robot-pushes). A physics simulator plays reality: a paddle pushes an object over a small table. There are 14 types of situation, for example a plain push, a hit far off the middle ("glancing hit"), a wall in the way, ice, or a ball. "Tall" means a can or a cup. "Flat" means a box, a disc, a bar or a T-shape.

![The 14 types of situation](results/charts/types.png)

**80 made-up labs.** Each has 2,000 old recordings in its own uneven mix, and a model trained on them. Each can afford 960 new ones. The ways to spend them:

- **Aimed (the idea):** try the model on 10 new pushes of each type. Then give the other 820 recordings to the types where it was far off, in proportion to the error squared. So a type with twice the error gets four times as many.
- **Even mix (the main rival):** the same number of each type.
- **Filling the gaps:** count the old recordings and fill up the types that have the fewest. Nothing is measured. The plan calls it "fill the thin spots".
- **Fixed rule:** most recordings go to the eight types that look hard to an engineer.
- **A person's choice:** we can't ask people, so AI agents stand in for them. They see how many old recordings each type has.
- **Measuring and counting:** like aimed, but types with many old recordings get less. The plan calls it "error squared over count".
- **The same shares for every lab:** fixed shares from 24 practice labs. They know what is hard in general, but nothing about this lab.

**The score** is how far the imagined end of a push is from the real one, in mm, averaged over the 14 types. "Less error" is the change against the even mix, unless it says otherwise. Square brackets are 95% intervals: the true number most likely lies in there. "Clearly" means that the whole interval is on one side of zero.

**The pass mark:** aimed has to do as well with 960 recordings as an even mix with 1,200. Then it would save a fifth of the recordings. The [plan](PLAN.md) was frozen before the test.

**"Afterwards"** marks numbers I thought of when the results were known. Trust them a little less. Most of them are in [checks.json](results/checks.json).

**"I"** is the AI agent that planned the test, ran it and wrote this page.

## Round 1

**The plain question, in 80 labs.** Change in error against the even mix. Minus is good.

| | Error, mm | Average over all types | Five weakest types | Other nine types |
|---|---|---|---|---|
| No new recordings | 25.5 | +10.7% [10.0, 11.5] | +12.1% [10.8, 13.5] | +9.4% [8.6, 10.2] |
| **Even mix** | 23.0 | – | – | – |
| Even mix, a quarter more: the pass mark | 22.6 | −1.9% [−2.0, −1.7] | −2.0% [−2.3, −1.8] | −1.7% [−1.9, −1.5] |
| **Aimed (the idea)** | 22.9 | −0.7% [−1.1, −0.3] | −4.3% [−5.3, −3.4] | +2.7% [2.1, 3.3] |
| Measuring and counting | 22.7 | −1.3% [−1.8, −0.9] | −5.7% [−6.9, −4.5] | +2.7% [2.1, 3.4] |
| Filling the gaps | 22.8 | −1.2% [−1.5, −0.9] | −2.8% [−3.4, −2.2] | +0.3% [−0.1, 0.7] |
| A person's choice (AI stand-ins) | 22.9 | −0.5% [−0.8, −0.2] | −1.9% [−2.6, −1.3] | +0.8% [0.4, 1.3] |
| Fixed rule | 23.4 | +1.4% [1.0, 1.9] | −1.7% [−2.7, −0.6] | +4.4% [3.8, 5.0] |
| The same shares for every lab | 23.0 | +0.0% [−0.2, 0.3] | −2.0% [−2.5, −1.5] | +1.9% [1.6, 2.3] |

**The plan's two questions.** To get a "yes", aimed also has to beat the three ways that measure nothing. So here it stands directly against them:

| Aimed against | Average over all types | Five weakest types |
|---|---|---|
| Filling the gaps | **+0.5% [0.1, 0.9]** | −1.6% [−2.4, −0.8] |
| A person's choice | −0.2% [−0.6, 0.1] | −2.5% [−3.2, −1.8] |
| Fixed rule | −2.1% [−2.5, −1.8] | −2.6% [−3.5, −1.8] |

1. **Does it pay on average? No.** Aimed is a little better than the even mix, but misses the pass mark. And filling the gaps has less error.
2. **Does it repair the weakest types better? Yes.** It is clearly ahead of the even mix and of all three. There it is even clearly better than an even mix with a quarter more recordings: 2.3% less error [1.3, 3.4].

By the plan's rule, one "no" and one "yes" give "mixed". Round 2 could not change that any more.

- **The same rule for measuring and counting:** on average it misses the pass mark, but its lead over filling the gaps is too close to say (−0.1% [−0.5, 0.2]). On the weakest types it gets a "yes". So also "mixed".
- **By the pass marks of our first public draft** the idea would have been called wrong. It beats the fixed rule, but not clearly the person's choice, and the other types get worse.

![What each way brings](results/charts/round1_ways.png)

### One type carries the lead over filling the gaps

![The gain of each type](results/charts/by_type.png)

Tall glancing hits bring 60% of aimed's gain over the even mix on the weakest types, and 92% of its lead over filling the gaps. So I left this type out of the score and chose each lab's five weakest from the other 13 (afterwards):

| Without tall glancing hits, aimed against | Average | Five weakest types |
|---|---|---|
| Even mix | +0.6% [0.2, 0.9] | −1.7% [−2.1, −1.3] |
| Filling the gaps | +1.4% [1.0, 1.8] | +0.1% [−0.3, 0.6] |
| A person's choice | +0.6% [0.3, 1.0] | −0.7% [−1.2, −0.3] |
| Fixed rule | −2.2% [−2.7, −1.7] | −2.3% [−3.1, −1.6] |

With this the second answer would be "no" as well. Leaving out any other single type keeps the "yes". The cut is a bit hard on aimed, because it had already spent 12% of its recordings on this type.

**Measuring and counting keeps a small lead without this type:** on the weakest types 0.8% less error than filling the gaps [0.4, 1.2]. On average it has 0.9% more [0.6, 1.2].

Even on this type the model stays poor. With aimed recordings it is 25.0 mm off. The guess "the object doesn't move" is 26.4 mm off, which is no clear difference.

### Why aiming didn't pay more

- **A large error doesn't mean that more recordings help.** The two wall types and the ball got a third of all aimed recordings. Their error ended only 0.2 to 0.4 mm lower than with the even mix. Friction and weight are hidden, so a part of every error can't be learned away. But for walls that is the smaller part. This small model just hardly learns walls.
- **The other types lose.** Aimed made plain pushes of tall objects 8% worse. Most labs gave them fewer recordings, and the many extra glancing hits seem to have hurt them too (afterwards).
- **There was room for a better split.** In 24 labs a planner that knew hundreds of earlier training runs had 4.6% less error than the even mix, and aimed 1.2%. No real lab could know what it knew. It gave most recordings to three types of pushes with tall objects.
- **The measuring isn't the problem.** Ten tries per type find 3.7 of a lab's 5 weakest types.

### More ways, in labs 1 to 24

These 24 labs were kinder to the idea: here aimed had 1.2% less error than the even mix, and 5.6% on the weakest types. Half of the extra ways are in the chart above, all are in [round1.json](results/round1.json).

- **Twice as many recordings:** 6.2% less error.
- **Just going on with the old mix was poor:** 4.7% more error than the even mix, and 8.0% more on the weakest types. On average an even mix with half as many recordings did as well. Only if each type counts as often as in the old recordings, going on was better than the even mix, by 1.5%.
- **Simulated recordings:** the even mix plus 1,920 recordings of the lab's weak types from a simulator set up by hand had 11.8% less error. They were aimed with the same check. Whether aiming matters there wasn't tested. This simulator uses the same physics engine as our "reality", so expect less in real life.
- **That simulator alone,** without any world model, had 55% less error than the even mix. It had it easy: it is also told almost exactly what stands where.
- **The aim does something.** The same uneven shares, given to random types, brought nothing. Aimed had 1.5% less error than that [0.6, 2.4], and 5.7% on the weakest types [3.4, 8.5].
- **Stand-ins for people who also saw the errors** did about as well as aimed. They were clearly better than stand-ins who didn't see them: 0.8% on average [0.3, 1.4], and 3.7% on the weakest types [2.5, 5.0].
- **Going all in was worse on average.** Everything to the single worst type had 2.0% more error than the even mix. Copies of the 14 worst single cases had 5.2% more.
- **Showing the weak types more often in training,** with an even mix of recordings, doesn't replace aimed recordings. It had 1.5% more error than without.

### Does a lab have to measure its own model?

**Partly shown.** Aimed was clearly better than the same shares for every lab, which was the plan's test for this: 0.8% on average [0.5, 1.1] and 2.4% on the weakest types [1.6, 3.2].

But those shares don't look at what a lab has already recorded. Aimed's lead is mostly in labs with few old tall glancing hits: 4.2% on the weakest types, against 0.9% in the other labs (afterwards). So maybe it is enough to know what is hard in general *and* to count. [The extra test](#the-extra-test-a-better-model) tried that. Aimed alone was clearly worse than that on average, and no better on the weakest types. Measuring and counting was better, by a little and only on the weakest types.

### Other scores

The main score helps the idea a little, because mm are averaged and so types with large errors weigh more. By these three, aimed is clearly *worse* than the even mix:

- **Each type's change in %, averaged:** +0.4% [0.1, 0.7].
- **Counted as used,** with each type as often as in the lab's old recordings: +0.8% error [0.5, 1.2]. This isn't special to the idea. Filling the gaps has 1.0% more [0.6, 1.3], and measuring and counting 1.4% more [1.0, 1.8]. So if a robot will mostly do what it did before, the even mix is better than all three, and simply going on with the old mix is better still (1.5% less error than the even mix, in 24 labs).
- **Choosing the better of two pushes:** 0.3 fewer pairs right out of 100 [0.1, 0.5]. On the weakest types 0.6 more [0.2, 1.1], but no more than with filling the gaps (afterwards).

## Round 2

### 2a. Six other settings, in simulation

The same question with other libraries, other budgets and another world. 16 labs each, 32 with few new recordings.

| Setting | Pass mark, average | Aimed, average | Filling the gaps, average | Aimed, weakest five | Filling the gaps, weakest five |
|---|---|---|---|---|---|
| **Even old library:** the same number of each type | −1.3% | 0.0% [−0.7, 0.7] | +0.1% [−0.2, 0.4] | −2.1% [−3.3, −0.9] | +0.1% [−0.3, 0.5] |
| **Small old library:** 500 recordings | −2.7% | +0.7% [−0.3, 1.7] | −0.2% [−1.1, 0.7] | −2.8% [−5.1, −0.6] | −2.7% [−4.2, −1.2] |
| **Few new recordings:** 240 | −0.6% | −0.2% [−0.6, 0.2] | −1.0% [−1.5, −0.4] | −1.7% [−2.6, −0.9] | −2.0% [−2.9, −1.1] |
| **Many new recordings:** 3,840, and every way trains twice as long | −2.4% | +0.5% [−0.5, 1.6] | −0.5% [−1.3, 0.3] | −3.9% [−5.6, −2.2] | −1.1% [−2.4, 0.1] |
| **Nothing hidden:** friction and weight are always the same | −2.3% | −1.3% [−2.4, −0.2] | −1.9% [−2.9, −0.8] | −6.8% [−10.1, −3.9] | −4.4% [−6.6, −2.1] |
| **Much hidden:** they differ more | −1.7% | +0.5% [−0.3, 1.3] | −1.0% [−1.7, −0.3] | −1.5% [−2.8, −0.4] | −1.9% [−3.1, −0.7] |

![Aimed and filling the gaps in every setting](results/charts/settings.png)

- **On average aiming passes in none of the six.** It is clearly better than the even mix only when nothing is hidden. It is clearly worse than filling the gaps in two: with few new recordings and with much hidden.
- **The weakest types get better every time.** Aimed is clearly ahead of the even mix there in all six.
- **Against filling the gaps the picture is mixed.** On the weakest types aimed is clearly ahead with many new recordings, and with the even old library, where there are no gaps to fill. With nothing hidden it is ahead too, but not clearly. In the other three there is no clear difference.
- **The other nine types pay every time:** 1.2% to 4.7% more error. In three settings it may be more than 5%.
- **Without tall glancing hits** (afterwards) aimed is clearly ahead on the weakest types in four of six against the even mix. Against filling the gaps it is clearly ahead only with the even old library.
- **With the even old library, counting can't find the weak spots.** Measuring could, but on the weakest types the fixed rule and the same shares for every lab did as well.
- **Measuring and counting** was clearly ahead of filling the gaps on the weakest types in three of six. On average it was clearly ahead in none and clearly behind in two: with few new recordings and with much hidden.

### 2b. Real robot pushes

**Here aiming brought nothing on average, and filling the gaps did clearly better.** I had made up the simulated world and its 14 types, so I had decided what is hard. So the same question went to [231 public recordings](https://huggingface.co/datasets/movensys/dobot_cr3a_pushT_task) of a real arm that slides a T-shaped block over a table.

They are cut into pieces of one second. A small model predicts where the block ends up. There are 7 types: the hand stays away from the block, or comes at it from one of six sides. A lab has 300 old pieces in an uneven mix and adds 200. Recordings 116 to 230 were the test.

| | Error, mm | Average over the 7 types | Two weakest types | Other five |
|---|---|---|---|---|
| No new pieces | 12.1 | +34.9% [31.0, 38.9] | +46.0% [37.7, 54.4] | +30.1% [26.9, 33.2] |
| **Even mix** | 9.0 | – | – | – |
| Even mix, a quarter more: the pass mark | 8.7 | −3.6% [−4.1, −3.1] | −4.2% [−5.3, −3.0] | −3.3% [−3.7, −3.0] |
| **Aimed (the idea)** | 9.0 | +0.1% [−0.6, 0.7] | −2.0% [−2.9, −1.1] | +1.3% [0.8, 1.8] |
| Measuring and counting | 8.9 | −0.7% [−1.2, −0.1] | −3.6% [−4.6, −2.6] | +1.1% [0.5, 1.6] |
| Filling the gaps | 8.8 | −1.8% [−2.7, −0.9] | −5.0% [−6.4, −3.5] | 0.0% [−0.7, 0.6] |
| Fixed rule | 9.0 | +0.3% [−0.0, 0.7] | −0.1% [−0.8, 0.7] | +0.7% [0.3, 1.1] |

- **Directly against filling the gaps,** aimed has 2.0% more error on average [1.0, 3.0], and 3.5% more on the two weakest types [1.4, 5.6]. In round 1 it was ahead on the weakest types.
- **Measuring and counting** is behind filling the gaps too: 1.2% more error [0.7, 1.8]. But it is better than measuring alone: aimed has 0.7% more error than it on average [0.4, 1.1], and 1.8% more on the two weakest types [0.9, 2.8].
- **All of this is tiny.** The lead of filling the gaps over the even mix is less than 0.2 mm, and half of the pass mark.
- **The intervals** here are made a little differently from the plan's words. What that changes stands [at the end](#changed-after-the-plan-was-frozen).

**Why does counting win here?** The checkers of this round looked into it (afterwards):

- **The check is too small.** It tries 8 pieces of each type, and single pieces differ a lot. So it finds only about one of the two weakest types. In the ten labs they looked at, a type's old count said more about its error than this check did. That probably holds for the other labs too, but it isn't certain.
- **A large error doesn't mean that more pieces help.** Three of the six sides stay bad with any number of pieces, and aiming keeps sending pieces there. So a perfect check would probably not have beaten counting on average either. That is only an estimate.
- **The set-up is kind to counting.** The old mixes are very uneven. In the most uneven third of the labs aimed is 2.9% behind, in the most even third 1.1%.
- **It is hard on aimed.** The check takes 28% of the new pieces. In round 1 it took 15%.

**Limits.** A lab could only pick from recordings that exist. Nobody went out to record the weak types. There is no picture here, and the model is small: when the hand stays away, the guess "the block stays" is better than it (3.2 against 4.2 mm). Without this type the picture is the same.

## The extra test: a better model

**Why one more test?** The checkers of round 1 found two gaps.

- **The model was weak.** It is 23.0 mm off with the even mix. Two simple formulas are 21.5 and 21.7 mm off. They only need to know where the object is and how the paddle will move, and learn at most 20 numbers. The better one is also told the type of push.
- **Nobody had tried the obvious next step:** knowing what is hard in general *and* counting.

I planned this test after I had seen round 1, and the plan was public before it started. It can't change the verdict.

**60 new labs in simulation,** each with 2,000 old and 960 new recordings as before. Each trained two models:

- **The old model,** as in round 1. With the even mix it is 23.2 mm off.
- **A better model,** 20.4 mm off. It is the average of the old model and a second network, which tells straight away where the object will end up. The formula with 20 numbers has 7.5% more error than this model [5.9, 9.2].

**Knowing and counting** is the new way. Which types are hard in general comes from 24 other labs. Types with many old recordings get less. The lab's own model is never measured. The plan calls it "hard in general, over count".

| Change in error | Old model, average | Old model, weakest five | Better model, average | Better model, weakest five |
|---|---|---|---|---|
| A quarter more against the even mix: the pass mark | −1.9% | −1.8% | −1.3% | −1.3% |
| **Aimed (the idea)** against the even mix | −0.8% [−1.3, −0.4] | −3.8% [−4.9, −2.8] | −0.6% [−1.1, −0.2] | −2.7% [−3.8, −1.7] |
| Filling the gaps against the even mix | −1.4% [−1.9, −1.0] | −2.7% [−3.6, −1.9] | −1.3% [−1.8, −0.9] | −2.3% [−3.1, −1.6] |
| **Aimed against filling the gaps** | +0.6% [0.1, 1.2] | −1.1% [−2.0, −0.3] | +0.8% [0.4, 1.2] | **−0.4% [−1.1, 0.2]** |
| The same without tall glancing hits | +1.5% [1.0, 2.0] | +0.2% [−0.4, 0.8] | +1.3% [0.9, 1.6] | +0.2% [−0.1, 0.6] |
| Aimed against knowing and counting | +0.6% [0.2, 1.0] | +0.4% [−0.3, 1.1] | +0.5% [0.2, 0.8] | +0.4% [−0.1, 0.9] |
| Measuring and counting against filling the gaps | −0.3% [−0.8, 0.2] | −2.7% [−3.7, −1.8] | 0.0% [−0.3, 0.4] | −1.5% [−2.3, −0.9] |
| Knowing and counting against filling the gaps | 0.0% [−0.3, 0.4] | −1.5% [−2.2, −0.9] | +0.3% [0.01, 0.52] | −0.8% [−1.2, −0.4] |
| Measuring and counting against knowing and counting | −0.3% [−0.69, 0.05] | −1.2% [−2.0, −0.5] | −0.2% [−0.55, 0.05] | −0.7% [−1.3, −0.2] |

![The extra test](results/charts/extra.png)

**The plan's four questions:**

1. **Does it pay on average? No,** with both models. Filling the gaps has less error. With the better model it even reaches the pass mark, and aimed doesn't.
2. **Does it repair the weakest types better?** With the old model **yes,** as in round 1, but this "yes" comes from tall glancing hits only. With the better model it is **too close to say** (−0.4% [−1.1, 0.2] against filling the gaps). Aimed is clearly ahead of the even mix and of the fixed rule there, but not of filling the gaps. So the good part of the verdict wasn't shown for a better model. The person's choice wasn't asked again, which makes a "yes" a little easier than in round 1.
3. **Does a "yes" hang on one type?** The old model's does. Without tall glancing hits its lead over filling the gaps is gone again.
4. **Does it help to measure your own model, if you already know what is hard and count? Yes, a little, on the weakest types:** 1.2% less error with the old model and 0.7% with the better one. This is about measuring *and* counting. Aimed alone is no better than knowing and counting, and on average clearly worse. With the better model the small lead hangs on tall glancing hits too. Without them it is −0.2% [−0.5, 0.2] (afterwards).

**The second network alone** is 21.0 mm off. On question 1 it agrees. On question 2 it has almost no lead over filling the gaps: −0.1% [−0.5, 0.3]. So what is left of the lead in the better model seems to come mostly from its old half. On question 4 it is too close to say: −0.3% [−0.7, 0.1].

**Measuring and counting holds up better than the idea itself.** It has less error than aimed with both models, on average and on the weakest types.

- **On average** it isn't better than filling the gaps. With the old model that is too close to say, with the better one it is a "no". With the better model it just reaches the pass mark, but so does filling the gaps.
- **On the weakest types** it gets a "yes" with both models. Without tall glancing hits that stays a "yes" with the old model. With the better one it is then too close to say: −0.3% [−0.71, 0.02] against filling the gaps.
- **The price:** on the other nine types it has more error than filling the gaps, 2.0% with the old model [1.3, 2.8] and 1.5% with the better one [1.0, 2.0].

**More than half of its lead on the weakest types comes without measuring your own model.** Knowing and counting beats filling the gaps there as well, with both models. But it needs measurements from other labs, and its lead hangs on tall glancing hits too. On average it is no better than filling the gaps, and with the better model even a little worse.

**Limits.** The better model is still small, and it finds the object with the same picture part. I chose what "better" means, and half of it is the old model. With 60 labs, a true lead of half a percent would mostly be missed.

## Independent check

Five AI agents checked round 1, two checked round 2a and a first version of this page, and two the real pushes. Then four more checked the extra test and the whole page, and two fresh ones read the corrected page. They are the same kind of AI that ran the test, so this is no outside review. No human has checked it.

**The numbers are right, and "mixed" is what the plan's rule gives.**

- **Worked out again** from the raw files with their own code: round 1, all six settings, the real pushes and the extra test. All middle values agree, and the intervals nearly.
- **Made again from nothing:** one lab of round 1, seven labs of the real pushes, and two labs of the extra test with all of its test pushes. Everything came out the same down to the last bit, on the same machine.
- **Leaks:** none found. Every way got the same number of new recordings and training steps. Nothing that chooses or trains saw how the test pushes end.

**What they changed here:**

- **They found the two weak points that matter most:** one type carries the lead, and simple formulas beat the model. The second one led to the extra test.
- **Earlier versions of this page** had ten numbers rounded wrongly and about a dozen sentences that were wrong or too strong, in both directions. For example, the page said that the six other settings "said the same" as round 1. That was true only for the average.

**Not checked:** another way of looking at the picture (that part of the model was trained three times, always in the same way), a big model, another robot, and another machine.

[afterwards.py](code/afterwards.py) works out most of the numbers marked "afterwards". The reasons under round 2b and the one about walls in round 1 come from the checkers' own sums and have no file there.

## What this does not show

- **It is one simulated table with short pushes and small models.** A big model that has seen millions of videos may learn differently.
- **Only half of the model had weak spots.** The part that looks at the picture had already learned all 14 types evenly, from 8,008 other recordings. Only the part that imagines the push was weak. In a real lab both would be.
- **The types were given.** A real lab first has to find out what its types are. Finding a weak spot that nobody has a name for may be the better part of this idea, and it wasn't tested.
- **With other types the answer may differ.** I made up the 14 types.
- **Every recording costs the same here.** In reality a wall, a ball or a fall costs more than a plain push.
- **The "people" are AI agents,** all from the same model.
- **Whether a robot does its job better was not tested.** Choosing between two pushes comes closest.

**How it fits with others' work.** This is partly a repeat of [WAKER](https://huggingface.co/papers/2306.09205.md) (2024, also in simulation). It gave scene types more recordings where its world model was unsure. Robots that had learned inside that model then did clearly better on the worst scenes, and a little but clearly better on average. We see the same pattern with smaller gains. WAKER didn't compare with counting or with a person's choice. In our test counting did better than aiming on average.

## Changed after the plan was frozen

Frozen on 1 January 2027, 15:15 UTC. Every test was opened once. No run of the frozen test died. **No pass mark, rule or test was changed.** The full log is at the end of the [plan](PLAN.md#changes-after-this-was-frozen). In short:

- **One sentence of the plan wasn't quite true.** It said that no simulated test recording existed. But a checker's miniature run, three hours before the freeze, had already made 28 of round 1's 1,680 test starts. Without them both answers stay the same. Up to 28 of the 560 starts of the even old library may have been touched in the same way. Without them its numbers stay the same too.
- **The plan left out or misworded seven small things,** for example what counts as the end of an object that falls off the table. One touches the real pushes: their intervals are made a little differently from the plan's words. With the plain way, more would be too close to say there: aimed's gain on the two weakest types, how far it is behind filling the gaps on them, the average gain of measuring and counting, and its lead over aimed. That filling the gaps beats aimed on average stays clear.
- **The extra test was added** after round 1 was known. Its plan was published before it started, and it can't change the verdict. The cloud machine was restarted in the middle of it, when 8 of 60 labs were done. The others were trained with the same code and recordings, and nothing had been opened before.
