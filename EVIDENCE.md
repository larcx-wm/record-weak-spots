# What was found: Record what the model gets wrong

## Update, 1 January 2027: searched again before the test

Five AI agents searched and a sixth tried to prove them wrong. arxiv.org and several other sites can't be opened from here, so papers were read as text copies on huggingface.co, as project pages or code, or only as search summaries. The last column says which.

**Has anyone done it? In simulation, mostly yes.** The first search had missed the closest paper. [WAKER](https://huggingface.co/papers/2306.09205.md) (2024) gave scene types a larger share of the recordings where its world model was unsure. It compared that with an even mix and with a hand-made rule, at the same number of steps. On the worst 10% of the scenes the aimed way won on 13 of 14 tasks. On the average over all scenes the gain was small.

**What we found nowhere:** all of these side by side for a world model at the same number of recordings: aimed by measured error, an even mix, a fixed rule, and a person's choice. Also missing are few recordings, types of *action*, and a JEPA model. That is not proof that nobody has done it.

| Work | What it did | What it leaves open | How it was read |
|---|---|---|---|
| [WAKER](https://huggingface.co/papers/2306.09205.md) (ICLR 2024, [code](https://github.com/marc-rigter/waker)) | World model in simulation. Scene types with high model doubt got more recordings, and 20% always stayed even. Worst 10% of scenes, block pushing: aimed 0.716, even mix 0.590, a rule with 80% hard scenes 0.596, only the hardest scene 0.262. "Record where the error falls fastest" lost to "record where the error is highest" on 12 of 14 tasks | No person choosing. Types of scene only, not of action. Millions of steps. Doubt between copies of the model, not measured error. Not a JEPA model | Main tables and method read |
| [MMBench2](https://huggingface.co/papers/2606.27326.md) (June 2026) | World model, simulated, 50 recordings per task. New tasks: human play 0.362, error-aimed 0.325, random 0.228 | Every task got the same number. Few test runs. People played, they did not choose what to record | Tables read |
| [World Action Verifier](https://arxiv.org/abs/2604.01985) (NeurIPS 2026) | Picks recordings by likely error. Uses "largest true error" as the best possible way | No fixed rule, no person | Project page; rivals from a search summary |
| [OnlineWM](https://huggingface.co/papers/2609.23753.md) (September 2026) | Minecraft world model. A balanced choice beat random. Always taking the worst-predicted case lost to random on all six measures | No fixed rule, no person | Parts read |
| [ConfAL-WM](https://arxiv.org/abs/2608.25572) (August 2026) | Larger shares for weak tasks beat the worst-predicted picks on 8 of 9 measures. Clearly better than random only at the smallest budget | No rule, no person. One run for the worst-predicted picks | Search summary |
| [Curiosity-Critic](https://huggingface.co/papers/2604.18701.md) (April 2026) | Toy grid, half of it pure noise. Lower is better: chasing raw error 7.1, random 2.3, chasing only the error that can be learned away 1.9 | A toy world | Parts read |
| [AIM](https://github.com/princeton-prism/action-influence-maximization) (CoRL 2026) | World model for simulated table pushing. Aims where actions change the outcome, not at error | One run per setting. No person | Second-hand notes |
| [RoboLineage](https://arxiv.org/abs/2606.22142) (June 2026) | Real robots. Stacking: random 36.7%, fixed rule 66.7%, software 83.3%, person 86.7%. Software and person are too close to tell apart | Robot control models, not world models | Second-hand notes |
| [Factored Scaling Curves](https://huggingface.co/papers/2505.07728.md) (May 2025) | Spending where success rises fastest beat "everything to the weakest type" | Control models. No person | Parts read |
| [BudgetMix](https://arxiv.org/abs/2612.39999) (December 2026) | A planned mix, equal numbers and failure-aimed recording each won somewhere | Control models. How "failure-aimed" is defined is unknown to us | Search summary |
| [Mulligan](https://huggingface.co/papers/2610.05882.md) (October 2026) | Real arm. Recordings aimed at earlier failures against random starts, same number: +11.7, +10.9 and +6.0 points | The aimed set also holds extra full demonstrations. Aimed at failures of a control model | Parts read, files checked |
| [CureWM](https://huggingface.co/papers/2610.09134.md) and [WorldReforge](https://huggingface.co/papers/2611.33925.md) (October and November 2026) | Robot world models. The *kind* of failure matters: near-copies of good recordings that fail helped far more than ordinary failures. Half failed contact cut the error on objects by 10 to 12% | No error-aimed way, no person | Parts read |

**What theory says**
- **What counts is how much a type improves per recording, not how wrong it is now.** If a type's error shrinks as more is recorded, the best share grows more slowly than the error ([Rolf and others, 2021](https://arxiv.org/abs/2103.03399), read in part). On their five data sets the average error hardly changed over a wide range of shares, while the error of single groups changed a lot.
- **Error that can't be learned away is a trap.** If the outcome depends on things nobody can see, recording more of it is wasted.
- **Expect little on the average and more on the worst type.** Carefully tuned random choice is often as good as clever choice, with usual gains of 1 to 3%.

**What people do in practice**
- **A believable fixed rule:** half of the new recordings go to contact that goes wrong, the other half to clean ones. Three papers on robot world models used about that share.
- **Who sells it:** XDOF, Encord, Shuixiang and now Boden Intelligence (funding reported in November 2026) describe "test, find what fails, record that, test again". None of them says that it measures a world model's errors.
- **In self-driving** it is standard to pick hard or rare cases, and Nvidia reports that this beats random choice and its own experts' picks (search summary only).

**Real recordings that fit**
- [Dobot CR3A Push-T](https://huggingface.co/datasets/movensys/dobot_cr3a_pushT_task): 231 real recordings of an arm that pushes a T-shaped block, with the block's place at every moment (Apache-2.0).
- [Mulligan](https://huggingface.co/mulligan): real recordings that were aimed at failures, and as many that were not (MIT).

**Corrections to what stands below**
- The first search called the gap "no comparison with a fixed rule". WAKER has one.
- RoboLineage had a fixed rule too. It closed more than half of the gap between random choice and the software.
- DySCOVER's 47.3% is about a picture model, not a world model.
- The humanoid paper's "16.5 hours plus 4.4 hours, seven rounds" is not in the copy we could open. Check it before quoting it.

---

*Below: the first search, 28 December 2026, unchanged.*

From the sweep on 28 December 2026. AI agents did the searching and judging, and nobody was interviewed. Only a few of these sources were reopened by hand, so check one before you quote it.

**Verdict:** Research question, not a business, 2 out of 5. How sure: medium.

## The version worth testing
Measure a robot world model's errors by type of scene and action, then give the weak types a larger share of the next recording hours, with varied play and deliberate failures inside each type, instead of recording the single worst-predicted cases. Treat this first as a research question: on real robots, does it beat the same hours of ordinary varied play, and an experienced person simply choosing what to record?

## Closest company or paper
Closest company: XDOF. Its Product Manager, Evaluation ad describes building the loop from evaluation results to targeted data for partners (https://jobs.ashbyhq.com/XDOF/47d147e4-81c2-43cb-9b8f-8e2031243f2a). Its Evaluations engineer ad covers 'WAMs', which I read as world-action models. The difference is that XDOF tests how models do on physical tasks, not what a world model predicts wrongly, and the ads read as work in progress. Closest paper: https://arxiv.org/html/2602.06219, which already ran the full loop on a real humanoid. It did so for the authors' own model, and I found no comparison with the same hours of ordinary data.

## Who might pay
Nobody has been shown paying for this exact service. The nearest believable payers are:
- Data sellers without a model-testing team, such as Claru, which says a world-modelling lab bought 386,000 clips from it and changed its specifications weekly. This is a vendor claim, and those clips followed an agreed activity list, not model errors.
- Smaller robot companies that train a world model but have no recording staff. This is a guess; I have no named example.

The largest labs look like poor customers. Figure says it tried buying data and then built its own system.

## Biggest risk
It may be no better than plain varied play. In the one direct comparison found, which was simulated, human play matched or beat error-aimed recording for the same number of recordings. If aiming does help, companies that already own robots, operators and customers (XDOF, Encord, Shuixiang) can add it as a feature.

## The judge's reasons
All three attacks wound the idea and none kills it. Together they take away the business case but leave a real open question.

**Is it new?** Not as a method. The humanoid paper did the full loop on a real robot. What I did not find is a company selling recordings aimed at a customer's world-model errors. That gap is narrow. XDOF's job ads describe the loop from test results to targeted data. Encord says its collection plans update around what is failing. Shuixiang says it can do targeted collection for a failing step and then retest. None of the three says it measures a world model's prediction errors.

**Does the simple fix win?** Not clearly, but it is ahead on the most direct evidence.
- MMBench2 (simulated, 50 recordings per task) scored human play at 0.362 and error-aimed collection at 0.325. Human play also lowered the model's own error signal more. The authors still count the targeted result as a success, because it used no human skill.
- ConfAL-WM (simulated) shows the literal wording is weak. Training on the worst-predicted recordings lost on 8 of 9 measures to giving weak tasks a larger share. It also fell below random choice on all three motion measures, though it beat random on the other six. That was a single run.
- The same paper gives the idea its best support. With only 10% of the data, giving weak tasks a larger share clearly beat random choice. At 20% and 40% the results were mixed.
- RoboLineage, on real robots, shows aiming beats random recording by a wide margin (83% against 37% on stacking). A human expert did slightly better still (87%). That study is about robot control models, not world models.

I found no real-robot test for a world model that compares aimed recording with equal hours of varied play or an expert's choice.

**Is there a buyer?** People buy recordings, but I found nobody buying this. One correction to the buyer attack: Rhoda's ad about 'systematic weaknesses' refers to its deployed robot control models, not its world model, so it is weaker proof that labs already do this in house. The main point still stands, because Figure left outside vendors and XDOF is building the nearest version.

I lowered promise from 3 to 2 because the literal version did badly, plain play is a strong rival, and the paid version is close to being absorbed by funded sellers. A signed order set by a world model's measured errors, or a clear real-robot win over varied play and expert choice, would raise it.

**Not checked:** XDOF's evaluations page returned a 404 at the address I tried, so whether the loop is on sale today is unknown. Physis's article gave no text, so round 2's claim about it is unconfirmed. An article on WorldOracle, a benchmark that compares world-model predictions with real robot runs, was blocked. I used 3 searches, all standard mode, and none was refused.

## The three attacks
### It isn't new: wounds it

As a method, this is not new. A CoRL 2026 paper (arXiv 2602.06219) did both halves on real robots. People explored the world model in a headset to find badly modelled areas, then recorded extra data there. On a Unitree G1 humanoid, the team also ran control models that exploited the world model's errors on the real robot and retrained on what was recorded. That took seven rounds and 4.4 hours of targeted data on top of 16.5 hours of ordinary play.

At least one world-model company already does this for itself. Odyssey's PROWL-1 (May 2026) and PROWL-2 (October 2026) search the source environment for cases the world model gets wrong and retrain on them. So far this is only in games and robot simulators.

The paid service is also close to taken:
- Shuixiang (水巷科技, seed round reported 17 December 2026) says its customers include leading world-model companies. It says it can test a model, find the step that fails, record data for that step, and retest under the same conditions.
- Encord already sells recording services and says its collection plans update according to what is failing.
- Labelbox Terra already sends collectors to wherever its data is thin.

For any of these three, adding a world-model error score looks like a feature rather than a new company. That is my inference; none of them has announced it.

It does not kill the idea because none of the three says it measures a world model's prediction errors. Shuixiang tests whether a task gets done and words the service as something it can do, not something it has delivered. Encord describes robot models failing in the field. Labelbox steers by coverage, not by model error. I found no company selling real recordings aimed at what a customer's world model predicts worst.

### A simpler fix works: wounds it

The plain alternative is: have people play with the robot in varied ways, include deliberate and logged failures, make hard cases in a simulator, and let an experienced person choose what to record. Published results put this level with, or close to, error-targeted recording. The literal wording 'record exactly what it predicts worst' does poorly in one direct test. No source I opened shows the plain approach matching targeting for a world model on a real robot, so this wounds the idea and does not kill it.

1. Picking the literal worst cases did badly in one direct test. ConfAL-WM ranked 18,244 existing robot episodes by the world model's true prediction error and trained on the worst 7,298. That lost on 8 of 9 measures to giving weak tasks a larger share and then choosing at random inside each task. It also scored below plain random choice on all three robot-motion measures (0.0985/0.0587/0.1396 against 0.1067/0.0725/0.1518), though it beat random on the other six. In a separate short-training test, the paper's own targeting clearly beat uniform random at a 10% data budget. At 20% and 40% the results were mixed, and random won on picture reconstruction at both. Limits: simulated data, choosing among existing recordings, and one random seed for the worst-case run.

2. Ordinary human play kept up with targeting at equal budget. In MMBench2, with 50 recordings per task, human play and expert data both scored 0.362 on task performance against 0.325 for targeted collection. Human play also lowered the model's own error signal more than collection aimed at that signal (1.002 against 1.144, lower is better). Limits: simulation, 3 test runs per task, and half the offline test set was human play. On the expert-only test set, targeting slightly beat human play on picture and rollout quality.

3. The company that does this for itself reports modest average gains over plain play. Odyssey's PROWL paper compares against the same training effort using recordings from an ordinary human-imitating player. On held-out Minecraft tasks the targeted version was better by 2.5%, 3.9% and 0.8% on the three error measures. The gain reached 8.9% on deliberately hard cases. Each setting was run once. The paper also says prediction error alone is not a sufficient signal: without a leash, the agent found high error by thrashing the camera, and that data transferred weakly.

4. Untargeted play already gives large gains. RoboWorld100 matched 100 episodes and equal training. Human play, with no measurement of the model first, cut a video-quality error score from 30.99 to 16.01 against task demonstrations. In a separate test it cut the gap between predicted and real robot success from 40 to 15 percentage points. PlayWorld found that 6 hours of unsupervised robot play beat 6 hours of human demonstrations on most contact and failure categories, and most scores improved further at 30 hours.

5. The main weak spot is already known and can partly be simulated. WorldReforge found five pretrained models from three families all weak on failed grasps, so a buyer may not need a custom measurement to learn that. Training only on simulated failures raised real-video reconstruction for its main model by 1.04 dB and 0.68 dB on two real sets. Real object-motion accuracy was not reported in the parts I read.

6. A person choosing may be enough. In RoboLineage, on a real robot, a human expert reached 87% and 81% against 83% and 79% for the software. This is about robot control models, not world models.

Evidence against my side: aiming clearly beats random recording. RoboLineage's random recording reached only 37% and 38%. World Action Verifier, DySCOVER and the CVPR 2025 exploration paper also report that error- or uncertainty-guided collection beats unguided collection. GUILD's software beat the average of 8 roboticists in simulation and had a higher average than 2 experts on a real robot, which cuts against point 6. The argument that world models are too inaccurate for this to work also fails: their errors are what the idea feeds on, and MMBench2 could detect them well.

### Nobody would pay: wounds it

People do pay for recording. I found nobody paying separately for recording aimed at a world model's worst predictions, and the likely buyers either do it themselves or can get it as a feature from a funded supplier.

1. THE BIGGEST BUYERS ARE LEAVING VENDORS. Figure says it tried buying data, vendors could not meet its throughput, diversity or quality bar, and it built its own Figure-only network. It commits over $1B to data and compute in the next 12 months. 1X's World Model Lab says 'you must own the entire stack', calls data the only durable moat, and says fleet scale is no longer its bottleneck for real-world collection.
World-model makers staff the loop themselves. AMI Labs advertises for robot operators who collect data, mark failures and label failure reasons. Rhoda (its ads say over $450M raised) hires robot pilots to collect, a data-and-evaluation team to measure prediction quality and long rollouts, and post-training staff to find 'systematic weaknesses' and 'drive targeted improvements'. Odyssey runs its error-hunting loop in-house, in games and simulators.

2. THE OUTSOURCED PART IS ALREADY BEING BUILT BY THE SUPPLIER THESE LABS USE. Round 2 left XDOF unchecked. Its job ads answer that. The Evaluations engineer ad (17 Nov 2026) covers world-action models and lists 'analyzing failures across runs to find capability gaps, and turning them into targeted data collection'. The Product Manager, Evaluation ad (26 Nov 2026) says 'building the loop from evaluation results to targeted data'. XDOF has $70M and about 20 customers, including frontier AI labs. Labelbox Terra already sells a version aimed at coverage: where coverage is thin, collection is steered there next. Encord says it updates collection around captured failures. RoboMetrics lists the same thing as in development. A newcomer would sell one feature against firms that already own the robots, operators and contracts.

3. THE PRODUCT SHRINKS ITS OWN INVOICE. Recording is sold by the hour, and good targeting means fewer hours. The closest real-robot example needed only 4.4 hours over seven rounds. At a reported $50 to $200 per teleoperated hour, that is about $220 to $880 of recording (my arithmetic; a custom project would add set-up fees). First-person video is reported at $2 to $5 an hour, and one Indian report says rates fell 30% in the first half of 2026. A lab can buy a lot of varied footage for the price of one careful diagnosis.

4. THE DIAGNOSIS ALONE IS HARD TO CHARGE FOR. In RoboLineage a human expert choosing what to record did slightly better than the software (86.7% against 83.3%, and 81.1% against 78.9%). The software's clear gain was time: 54 minutes of active work per session instead of 130. That is useful, but it is an internal tool. It is also about robot control models, not world models.

5. A CLOSE PRECEDENT CHANGED DIRECTION. Aquarium Learning, started by ex-Cruise engineers, sold tools to find a model's failure patterns and fix them by 'adding the right data'. In July 2023 it launched product analytics for AI text apps instead, and Y Combinator now lists it as acquired. It did not say the first product failed, so this is a warning, not proof. Eidon AI, which gathered first-person home video, shut down in 2026 and gave away 1,274 hours free; I found no stated reason.

BUYER COUNT. The project's own list of 219 companies holds very roughly 80 that build video, robot or driving world models (counted by eye, not verified). Many are Chinese robot makers or labs founded this year, and about 20 others on the list already sell data. Remove those with their own robots and operators, and those training mainly on games or web video, and I can name only one outside purchase of real footage by a world-modelling lab: Claru's unnamed customer.

WHY THIS DOES NOT KILL IT. That Claru customer had tried collecting internally and stalled, then paid an outsider and changed its specifications weekly. XDOF hiring for this exact loop suggests a well-funded firm expects customers to want it. So 'nobody would pay' is too strong. The supported claim is that nobody has been shown paying for it separately, and a standalone company would be squeezed from both sides.


## Sources
- https://arxiv.org/html/2602.06219: The full loop on a real Unitree G1 humanoid: control models that exploited the world model's errors were run on the real robot, recorded, and used for retraining. Seven rounds added 4.4 hours to 16.5 hours of play data. A search of the page found no comparison with the same hours of ordinary data.
- https://arxiv.org/html/2606.27326: MMBench2, simulated. With 50 recordings per task, task score was 0.362 for human play, 0.362 for expert data, 0.325 for error-aimed collection, 0.228 for random and 0.390 for all combined. Human play lowered the model's own error signal more (1.002 against 1.144). The authors say transfer to real robot data is an open question.
- https://arxiv.org/html/2608.25572: ConfAL-WM, choosing among existing recordings. Picking the 7,298 worst-predicted recordings lost on 8 of 9 measures to giving weak tasks a larger share (Table 12, one run). It was below random on the three motion measures and above it on the other six. Giving weak tasks a larger share clearly beat random at a 10% budget and was mixed at 20% and 40% (Tables 13 and 14).
- https://arxiv.org/html/2606.22142: RoboLineage, real robots, control models rather than world models. Final success on stacking and drawer opening: random 36.7% and 37.8%, software 83.3% and 78.9%, human expert 86.7% and 81.1%.
- https://arxiv.org/html/2605.18803: PROWL paper, in Minecraft. Gains over a matched-compute baseline reached 8.9% on deliberately hard cases. It says prediction error alone is not a sufficient training signal and that each setting was run once.
- https://arxiv.org/abs/2611.33925: WorldReforge abstract. When grasps go wrong, five pretrained robot world models had object-motion error at most 10.4% lower than copying the first frame, and two did worse. Training only on simulated failures also improved reconstruction on real videos.
- https://jobs.ashbyhq.com/XDOF/47d147e4-81c2-43cb-9b8f-8e2031243f2a: XDOF Product Manager, Evaluation ad, 26 Nov 2026, read through the public job-board feed. The role builds the loop from evaluation results to targeted data for partners and sets pricing, so the product looks planned or in progress.
- https://jobs.ashbyhq.com/XDOF/eb508f6e-26fe-40f4-8fd8-1fc429d6eef1: XDOF Evaluations engineer ad, 17 Nov 2026, read through the public job-board feed. It covers LLMs, VLAs and WAMs on physical tasks and lists turning failures into targeted data collection. It does not mention measuring a world model's prediction errors.
- https://xdof.ai/evaluations (not opened): Returned a 404 page at the address I tried, so XDOF's current evaluation product could not be read directly.
- https://sacra.com/chat/h/593e8088-ca69-4663-9503-b43ac6ab54f4/: Secondary summary of XDOF's evaluations page: customers send a model and get back scores, failure breakdowns and recorded trials.
- https://news.pedaily.cn/202612/573360.shtml: Shuixiang (水巷科技), 17 Dec 2026. It says it can test a model, find the failing step, do targeted collection for it and retest under the same conditions. It lists leading world-model companies as customers. The test is task completion, and no delivered example is given.
- https://encord.com/data-collection/: Encord sells real-world recording and says collection and annotation policies update based on what is failing in deployment. World-model prediction error is not mentioned.
- https://www.labelbox.com/products/terra: Labelbox Terra steers recording to where coverage is thin against a target mix. The steering is by coverage, not by model error.
- https://claru.ai/case-studies/egocentric-video-collection: Vendor case study. A lab doing world modelling tried to collect internally, stalled, and used Claru for over 386,000 clips with weekly specification changes. The clips followed an agreed activity list, not model errors.
- https://figure.ai/news/introducing-index: Figure says it tried buying data, vendors missed its throughput, diversity or quality bar, and it built its own exclusive system.
- https://jobs.ashbyhq.com/rhoda-ai/2be00e8d-a7dd-44a8-86f8-94a2b848c40e: Rhoda post-training ad, read through the public job-board feed. The 'systematic weaknesses' it wants found are in deployed robot control models, not the world model, which corrects the buyer attack's reading.
- https://www.robometrics.ai/: Lists mapping failure patterns to targeted recollection as in development, not on sale.
- https://www.therobotreport.com/worldoracle-tests-whether-world-models-can-reliably-predict-real-world-executions/ (not opened): Blocked when opened. The search summary says it describes a benchmark comparing world-model predictions with real robot runs. Not relied on for the verdict.
- https://arxiv.org/abs/2602.06219: Submitted 5 February 2026, last revised 11 October 2026, accepted at CoRL 2026.
- https://odyssey.ml/introducing-prowl-1: 12 May 2026. A world-model company trains an agent to find its world model's failures and fine-tunes on them, in Minecraft. Real-world robot testing is named only as a possible route.
- https://odyssey.ml/introducing-prowl-2: 1 October 2026. A developer agent explores the source environment for trajectories the world model mispredicts, and those are used to repair it. Tested in StarCraft and a simulated multi-robot environment, not on physical robots.
- https://encord.com/blog/world-models-webinar-recap/: 30 April 2026. Encord's chief executive describes the new loop as running policy evaluations and letting the model say what new data to collect. The recap also lists data collection guides as one use of world models. It shows a large data seller already thinks this way, not that it sells the exact service.
- https://encord.com/glossary/world-model-definition/: Encord says world-model training sets need deliberate edge-case mining, not just volume. This is general advice, not a product.
- https://www.appen.com/world-model-ai-data: Appen has a product page for world-model data collection, so large vendors already sell recordings to this buyer. It promises variety to prevent blind spots but describes no measurement of the customer's model.
- https://claru.ai/: Vendor claim of more than 1.5 million egocentric videos captured for a world-modelling lab. No error-targeted recording is described.
- https://www.infiforce.cn/news-detail?id=2105915932055683073: Yuanli Wuxian's crowdsourced recording system tracks gaps across skills, scenes and conditions to decide what to record next. In the passages I read, gaps are found from data coverage, not from model error.
- https://1x.tech/discover/1x-world-model-lab: 4 June 2026. 1X says it will connect world-model pretraining, evaluation, deployment and recording of data from its own robots. This makes in-house targeted recording likely, but the page does not say it targets the world model's errors.
- https://arxiv.org/abs/2608.22421: 23 August 2026. BasinLens searches for valid inputs that make world models fail badly and checks that the failures repeat. It covers the finding half only, not recording.
- https://arxiv.org/html/2603.09030: PlayWorld, a boring alternative: robots play unattended, including overnight, and the resulting world model is reported to beat ones trained on human-collected data. In the parts I read, collection aims at broad coverage, not at measured model errors.
- https://aws.amazon.com/blogs/physical-ai/bringing-a-frontier-world-model-to-the-convenience-store-inside-telexistences-dreamzero-experiment-on-aws: In a test of a model that predicts both video and robot actions, lower average offline error (measured per robot joint) did not reliably mean better task success. This is a warning that the worst-predicted cases may not be the ones worth recording.
- https://arxiv.org/html/2612.11069: RoboWorld100. With 100 matched episodes per source and equal training, untargeted task-relevant human play beat task-centred demonstrations on every listed measure (video error 30.99 to 16.01). In a separate test on four real-robot tasks it cut the average gap to real success from 40 to 15 percentage points. There is no error-targeted arm.
- https://arxiv.org/html/2603.09030v2: PlayWorld. Six hours of unsupervised robot play beat six hours of human demonstrations on most contact and failure categories, and most scores improved further at 30 hours. The data was varied by a language model proposing tasks, not by measuring the world model's errors. There is no error-targeted arm.
- https://arxiv.org/html/2611.33925: WorldReforge. Five pretrained models from three families did at most 10.4% better than a frozen first frame on object motion in simulated grasps, and two did worse. Training only on simulated interactions, about 45% failure-related, raised Cosmos3 Nano's reconstruction on two real video sets by 1.04 dB and 0.68 dB. One other model, DreamDojo, got slightly worse on real failed interactions by the same measure.
- https://arxiv.org/html/2611.05368: GUILD, evidence against my side. Software-guided collection beat the average of 8 roboticists in simulation and had a higher average than 2 experts on a real robot. A plain language-model suggestion with no measurement roughly matched the average human. It concerns robot control models, not world models.
- https://arxiv.org/html/2604.01985: World Action Verifier, evidence against my side. Choosing data by the model's likely errors gave lower prediction error than several other selection methods on six simulated robot tasks. In a small grid world, choosing the true highest-error cases was among the best, which conflicts with ConfAL-WM.
- https://arxiv.org/html/2610.14302: DySCOVER, evidence against my side. In simulation, random data collection gave 47.3% worse image error than exploration guided partly by a world model's prediction error. Using world-model error alone gave only 3.7% over simple visual curiosity.
- https://arxiv.org/html/2504.02515v1: CVPR 2025 exploration paper, evidence against my side. In video games, collecting where the world model was most uncertain improved picture quality by up to 7.4 PSNR over random-agent pretraining. The comparison is with random play, not human play.
- https://arxiv.org/html/2607.02642: GigaWorld-1. Adding broad internet and physics video to the lab's own robot data gave a better overall average (0.6144) than adding more open robot data (0.5940) or none (0.5654), though trajectory accuracy fell slightly. This is another plain option, but it was not compared with targeting.
- https://arxiv.org/html/2612.11851: WorldTruth. A published list of 14 failure types with 506 task templates for testing world models. It shows that ready-made tests for common weak spots already exist.
- https://arxiv.org/html/2403.02877v1: ActiveAD, driving planners and not world models. General-purpose active learning showed no significant advantage over random selection. A simple rule using weather, turns and speed cut the collision rate at 10% data from 0.67% to 0.41%. Selection tuned to driving errors still did best, so this cuts both ways.
- https://www.1x.tech/discover/1x-world-model-lab: 4 Jun 2026. 1X says it must own the entire stack, calls data the only durable moat, and says scaling the fleet for real-world collection is no longer the bottleneck.
- https://siliconangle.com/2026/06/17/robotic-teleoperation-data-startup-xdof-launches-70m-funding/: XDOF launched with $70M, about 20 active customers including frontier AI labs, and more than 60 employees. Its chief executive expects labs to outsource because running hundreds of robots is hard. This counts partly against my side.
- https://jobs.ashbyhq.com/ami/51fb97ed-e0fc-4702-ba02-c2c916e1b7fe: AMI Labs Robot Operator ad, 5 Nov 2026, read through the public job-board feed. In-house staff test models, teleoperate robots to collect data, and label failures and their reasons.
- https://jobs.ashbyhq.com/rhoda-ai/56f6d647-0867-485b-ab0d-2f30c8aedffa: Rhoda AI Data & Evaluation ad, read through the public job-board feed. An in-house team measures prediction quality and long-rollout fidelity and chooses the data mix. The ad says over $450M raised.
- https://jobs.ashbyhq.com/rhoda-ai/d6c32998-602a-4054-98b1-741bbbec2f9b: Rhoda AI Robot Pilot ad, read through the public job-board feed. Rhoda employs its own operators to record robot training data.
- https://www.meticulousresearch.com/meticulous-next/egocentric-robot-training-data-outlook-2026-2034: Market-research sales page. Third-party first-person robot data market estimated at $0.20B to $0.40B in 2026, excluding in-house work. Reports $2 to $5 per hour for first-person video against $50 to $200 for teleoperation, and says the largest buyers building their own networks limits third-party share.
- https://startupfeed.in/egocentric-data-india-robot-training-boom/: 1 Jul 2026. Raw first-person data at $1 to $10 per hour, packaged data at $15 to $50, and rates down 30% from January to June 2026, per an industry executive.
- https://ai2.work/blog/the-robot-data-gold-rush-filming-human-labor-to-train-machines: Reports Micro1's chief executive estimating robotics companies spend over $100M a year on real-world data. Seller's claim, secondhand. Shows real recording budgets, not budgets for error-targeted recording.
- https://www.ycombinator.com/companies/aquarium-learning: Aquarium Learning, founded by ex-Cruise engineers, sold tools to find failure patterns and fix them by adding the right data. Listed as acquired.
- https://www.ycombinator.com/launches/J5E-tidepool-product-analytics-for-ai-apps: 24 Jul 2023. Aquarium launched Tidepool, product analytics for AI text apps, citing the boom in language-model apps. It does not say the earlier product failed.
- https://runtimewire.com/article/eidon-ai-shuts-down-open-sources-robot-training-video: Sep 2026. Eidon AI shut down and released 1,274 hours of first-person home video free for commercial use. The part I could read gives no reason.
- https://www.ycombinator.com/companies/one-robot/jobs/LDM2P6d-founding-machine-learning-eval-layer: One Robot, a two-person YC Winter 2026 company, says it tells customers where their robot control model will fail and what data to collect. Another neighbour selling the diagnosis.
