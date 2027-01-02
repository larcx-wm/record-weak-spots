# Record what the model gets wrong

A world model is an AI that imagines what will happen when a robot acts. It learns from recordings, and those cost time. So we asked: should you first measure what the model predicts worst, and then record more of exactly that?

| | |
|---|---|
| Status | **Done, 2 January 2027. Verdict: mixed.** It doesn't pay on average: counting the old recordings and filling the gaps did better, without any measuring. But it made the types of push that the model knew worst a bit better, and there it beat counting too. That lead comes from one of 14 types, and the other types got a bit worse. With a better model the lead was too close to say. On real robot pushes counting was clearly better |
| Has anyone done it? | In simulation, mostly. We found nobody who compared it with counting or with a person's choice |
| Score as a business idea, given on 28 December before the test | 2 out of 5 |
| How it is tested | In simulation: 80 made-up robot labs choose what to record next, then 60 more with a better model. Plus 231 real robot recordings that a company published |

- [PLAN.md](PLAN.md): the question, the pass marks and how the plan came about
- [EVIDENCE.md](EVIDENCE.md): who is already close, with sources
- [RESULTS.md](RESULTS.md): what came out, what did better, and the check by other AI agents
- `code/` and `results/`

Idea 004 of 124 in [larcx-wm](https://github.com/larcx-wm). The research was done by AI agents between 28 December 2026 and 2 January 2027, so check a source before you quote it.
