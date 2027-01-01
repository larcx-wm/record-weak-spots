"""chances.py       how often would each verdict come out? Made-up tests, drawn from the labs of the practice rounds. Saves results/practice/chances.json
as in practice: the labs of practice are drawn again. no difference anywhere: the same scatter around zero, only the even mix with a quarter more stays better. the planner in the idea's place: round 1 with the planner's own labs, and in the other rounds its gain from round P1."""
import json, numpy as np; from marks import Round; from round import *
W = ("all", "weakest five", "other nine"); CASES = ("as in practice", "no difference anywhere", "the planner in the idea's place")
def table(q, tags=("",), form=IDEA):
    """For each lab the change in %, for each comparison and each part. And how much the draw of the test starts adds to the scatter."""
    R = Round(load(q, tags), np.load(f"{RUN}/{q}_test.npz"), n=400); out, more = {}, {}
    for a, b in [(MORE, EVEN), *((form, w) for w in (EVEN, *FREE) if w in R.ways)]:
        for k in W: (x, X), (y, Y) = R.part(a, k), R.part(b, k); c = (a == MORE, b, k); out[c] = 100 * (x / y - 1); more[c] = float((100 * (X / Y - 1)).mean(1).std())
    return out, more
def draw(T, g, S, shift=lambda c, v: 0.):
    out, more = T; i = g.integers(len(next(iter(out.values()))), size=S["labs"]); r = {}
    for c, v in out.items(): x, e = v[i] + shift(c, v), more[c] * (40 / S["starts"]) ** .5; m = x.mean() + g.normal() * e; h = 1.96 * np.hypot(x.std(ddof=1) / S["labs"] ** .5, e); r[c] = [m, m - h, m + h]
    return r
def one(r): return {k: answer(r[False, EVEN, k], r[True, EVEN, k]) for k in W[:2]} | {"other nine": price(r[False, EVEN, "other nine"])}
def test(T, case, g):
    flat = lambda c, v: 0. if c[0] else -v.mean(); plan = lambda c, v: 0. if c[0] else T["planner"][0][False, EVEN, c[2]].mean() - v.mean(); s = [lambda c, v: 0., flat, plan][CASES.index(case)]; r = draw(T["planner" if case == CASES[2] else "P1"], g, SETTING["1"], flat if case == CASES[1] else lambda c, v: 0.)
    R = {"1": dict(answers={IDEA: one(r)}, ways={w: {f"{IDEA} against it, %": {k: r[False, w, k] for k in W}} for w in (EVEN, *FREE)} | {w: {k: dict.fromkeys(W, [0., 0., 0.]) for k in (f"{IDEA} against it, %", "against a quarter more, %")} for w in (IDEA, COMMON)})}      # the last two are only printed by the verdict
    for q in HARDER: R[q] = dict(answers={IDEA: one(draw(T[f"P{q}"], g, SETTING[q], s))})
    m, h = {CASES[0]: REAL[0], CASES[1]: 0., CASES[2]: T["planner"][0][False, EVEN, "all"].mean()}[case], REAL[1]; x = g.normal(m, h); return verdict(R, dict(answers={IDEA: {"all": answer([x, x - 1.96 * h, x + 1.96 * h], [REAL[2]] * 3)}}), IDEA)
if __name__ == "__main__":
    f = json.load(open(f"{OUT}/practice/real_rehearsal.json")); w = f[IDEA]["all"]; REAL = w[0], (w[2] - w[1]) / 3.92, f[MORE]["all"][0]; T = {"P1": table("P1", ("", "b")), "planner": table("P1", ("", "b", "c", "d", "e"), "planner"), **{f"P{q}": table(f"P{q}") for q in HARDER}}; res = {}
    for case in CASES: g = np.random.default_rng(0); V = [test(T, case, g) for _ in range(4000)]; share = lambda f: {a: round(float(np.mean([f(x) == a for x in V])), 3) for a in sorted({f(x) for x in V})}; res[case] = dict(verdict=share(lambda x: x["verdict"]), pays_on_average=share(lambda x: x["pays_on_average"]), repairs_the_weakest_types_better=share(lambda x: x["repairs_the_weakest_types_better"]), settings_where_it_saves_a_fifth=share(lambda x: str(len(x["saves_a_fifth_in"]))), settings_still_open=share(lambda x: str(len(x["still_open_in"]))), **{f"round 1, {k}": share(lambda x: x["round_1"][k]) for k in W})
    json.dump(res, open(f"{OUT}/practice/chances.json", "w"), indent=1); print(json.dumps(res, indent=1))
