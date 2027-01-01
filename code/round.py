"""round.py begin <round>     the old recordings of every lab, its first model and the check. Writes the sheets for the stand-ins
round.py finish <round>    everything that is recorded next and all the training. Shows no result
round.py open <round>      once: compares what the models imagined with what really happened. Saves results/round<X>.json and results/round<X>_raw.npz
round.py verdict           applies the plan's one rule
round.py show <round>      practice rounds only (names that start with P). Saves results/practice/<round>.json
A round opens only if the plan is frozen, the code is still the frozen code and it was never opened before. The opening is a commit of its own, made before any result is worked out."""
import os, sys, json, subprocess, hashlib, numpy as np; from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../results"; RUN = os.environ.get("RUN", "."); one = dict(old=2000, new=960, uneven=.4, hid=1., check=10)
SETTING = {"1": dict(one, seed=5000, labs=80, starts=120), "evenold": dict(one, seed=5100, labs=16, starts=40, uneven=None), "smallold": dict(one, seed=5200, labs=16, starts=40, old=500), "few": dict(one, seed=5300, labs=32, starts=40, new=240, check=5), "many": dict(one, seed=5400, labs=16, starts=40, new=3840, steps=1600), "none": dict(one, seed=5500, labs=16, starts=40, hid=0.), "much": dict(one, seed=5600, labs=16, starts=40, hid=2.),
           "P1": dict(one, seed=3100, labs=24, starts=40)}
HARDER = ("evenold", "smallold", "few", "many", "none", "much"); SETTING |= {f"P{k}": dict(SETTING[k], seed=SETTING[k]["seed"] - 1900, labs=8) for k in HARDER}; EVEN, MORE, TWICE, THIN, RULE = "even mix", "even mix, a quarter more", "even mix, twice as many", "fill the thin spots", "fixed rule"
BLIND, SEES = "a person's choice, without measuring", "a person's choice that sees the errors"; FORMS = ["aimed: by error", "aimed: by error squared", "aimed: worst third", "aimed: half to the worst third"]; LITERAL = ["aimed: worst type only", "aimed: copies of the worst cases"]; SMART = ["falls fastest", "error over count", "error squared over count"]; COUNT, COMMON = SMART[2], "the same shares for every lab"; FREE = (THIN, RULE, BLIND); TRAIN = ["more training", "aimed training, no new recordings", "even mix, aimed training"]
ALL = [EVEN, "even mix, half as many", MORE, TWICE, "more of the same", THIN, RULE, *FORMS, *LITERAL, "aimed, three rounds", COMMON, "shuffled", *SMART, *TRAIN, "engineer: even mix, and simulated weak spots"]
def run(f, J):
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as p:                      # stops with an error if a worker dies. Finished labs are kept
        for x in as_completed([p.submit(f, j) for j in J]): yield x.result()
def begin(q):
    from lab import begin as b, make_test; S = SETTING[q]
    if not os.path.exists(f"{RUN}/{q}_test.npz"): make_test(q, S)
    for x in run(b, [(q, S, L) for L in range(S["labs"]) if not os.path.exists(f"{RUN}/{q}_{L}.pt")]): print("lab", x["lab"], x["s"], "s", flush=True)
def git(*a):
    r = subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True)
    if r.returncode: sys.exit(f"git gave no answer: {r.stderr.strip()}")
    return r.stdout.strip()
def frozen():
    """The commit that froze the plan. Stops if there is none, or if any code changed since then."""
    c = git("log", "--reverse", "--format=%H", "-SFrozen: 20", "--", "../PLAN.md").split()
    if not c or not any(l.startswith("Frozen: 20") for l in open(f"{HERE}/../PLAN.md")): sys.exit("the plan is not frozen")
    if git("status", "--porcelain", "--", ".", "../PLAN.md"): sys.exit("code or plan are not committed")
    changed = [f for f in git("diff", "--name-only", c[0], "HEAD", "--", ".").split() if os.path.basename(f) not in ("charts.py", "afterwards.py")]
    if changed: sys.exit(f"changed after freezing: {changed}")
    top = lambda x: x.split("## Changes after this was frozen")[0]
    if top(git("show", f"{c[0]}:./../PLAN.md")) != top(open(f"{HERE}/../PLAN.md").read()): sys.exit("the plan's text was changed after freezing")
    if git("status", "--porcelain", "--", "../results/planner.json") or git("diff", "--name-only", c[0], "HEAD", "--", "../results/planner.json"): sys.exit("planner.json was changed after freezing")
def guard(q, what):
    """Marks a round as opened, for good. Only a run that died before it saved a result may be repeated, with the same predictions."""
    frozen(); f, old = f"{OUT}/{q}_opened.txt", lambda x: git("log", "--all", "--format=%h", "--", os.path.abspath(f"{OUT}/{x}")).split()
    if os.path.exists(f"{OUT}/{q}.json") or old(f"{q}.json"): sys.exit(f"{q} was already opened")
    n = len(old(f"{q}_opened.txt"))
    if n and what not in git("log", "--all", "--format=", "-p", "--", os.path.abspath(f)): sys.exit(f"{q} was already opened, with other predictions")
    os.makedirs(OUT, exist_ok=True); open(f, "a").write(f"'{q}' was opened with commit {git('rev-parse', 'HEAD')}, try {n + 1}. {what}\n"); git("add", os.path.abspath(f)); git("commit", "-q", "-m", f"Open '{q}', once" + f" (try {n + 1}: the one before died without saving a result)" * (n > 0), *(["-m", os.environ["COMMIT_FOOTER"]] if "COMMIT_FOOTER" in os.environ else []), "--", os.path.abspath(f)); return git("rev-parse", "HEAD")
sha = lambda *f: hashlib.sha256(b"".join(open(x, "rb").read() for x in f)).hexdigest()
def eyes():
    for l in open(f"{HERE}/eyes.sha256"): assert sha(f"{RUN}/{l.split()[1]}") == l.split()[0], "these are not the eyes named in eyes.sha256"
def finish(q, ways, more={}, tag=""):
    from lab import finish as f; S = SETTING[q]
    for x in run(f, [(q, S, L, ways(L) if callable(ways) else ways, more(L) if callable(more) else more, tag) for L in range(S["labs"])]): print("lab", x["lab"], x["s"], "s", flush=True)
def load(q, tags=("",)): return [{k: v for t in tags for k, v in np.load(f"{RUN}/{q}_{L}{t}.npz").items()} for L in range(SETTING[q]["labs"]) if os.path.exists(f"{RUN}/{q}_{L}.npz")]
def extra(q, people=True, plan=True):
    """What the choices need that don't come from the lab itself: the stand-ins' answers and the planner's split."""
    from lab import library; from planner import best; A = {k: json.load(open(f"{OUT}/people_{q}_{f}.json")) for k, f in ((BLIND, "blind"), (SEES, "sees"))} if people else {}; S = SETTING[q]
    return lambda L: dict(planner=best(library(S, L)[0], S["new"]) if plan else None, people={k: next(x for a in v for l, x in zip(a["labs"], a["recordings"]) if l == L + 1) for k, v in A.items() if any(L + 1 in a["labs"] for a in v)})
def show(q, tags=("",)):
    r, L = judge(q, tags); os.makedirs(f"{OUT}/practice", exist_ok=True); json.dump(r, open(f"{OUT}/practice/{q}.json", "w"), indent=1); f = lambda v: "%+5.1f [%+.1f, %+.1f]" % tuple(v); print(len(L), "labs")
    for w, x in r["ways"].items(): print(w.ljust(44), *(f"| {k} {f(x['against the even mix, %'][k])}" for k in ("all", "weakest five", "other nine", "as used")), *(["| choosing", f(x["choosing against the even mix, points"])] if "choosing, % right" in x else []), flush=True)
# ---------- judging ----------
LIMIT = 5.                                                                              # how much worse, in %, the other nine types may get
def answer(x, more):
    """x: change in error against the even mix, in %, with its interval. more: the same for the even mix with a quarter more recordings."""
    return ("saves a fifth" if x[0] <= more[0] else "a little better") if x[2] < 0 else "worse" if x[1] > 0 else "not better" if x[1] > more[0] else "too close to say"
def price(x): return ("clearly worse, but by less than 5%" if x[1] > 0 else "at most 5% worse") if x[2] <= LIMIT else "clearly worse, maybe by more than 5%" if x[1] > 0 else "not shown"
def judge(q, tags=("",)):
    from marks import Round, GOAL, STAY; L = load(q, tags); R = Round(L, np.load(f"{RUN}/{q}_test.npz")); W = ("all", "weakest five", "other nine", "as used"); r = {"ways": {}}
    for w in R.ways:
        r["ways"][w] = {"labs": len(R.has[w]), "error, mm": {k: float(R.part(w, k)[0].mean()) for k in W}, "error of the even mix on the same labs, mm": {k: float(R.part(EVEN, k, R.has[w])[0].mean()) for k in W}, "gain of a quarter more on the same labs, %": {k: R.against(MORE, EVEN, k, R.has[w]) for k in W}, "against the even mix, %": {k: R.against(w, EVEN, k) for k in W} | {"all, in % inside each type": R.inside(w, EVEN)}, "against a quarter more, %": {k: R.against(w, MORE, k) for k in W}} | {f"{f} against it, %": {k: R.against(f, w, k) for k in W} for f in (IDEA, COUNT)} | {"error of each type, mm": (R.miss[w] @ R.by.T).mean(0).tolist()}
        if w not in (GOAL, STAY): r["ways"][w] |= {"choosing, % right": R.choosing(w), "choosing against the even mix, points": R.choosing(w, EVEN)}
        if f"n|{w}" in L[0]: r["ways"][w]["new recordings of each type"] = np.mean([l[f"n|{w}"] for l in L if f"n|{w}" in l], 0).tolist()
    g = lambda w, k: r["ways"][w]["against the even mix, %"][k]; r["answers"] = {w: {k: answer(g(w, k), r["ways"][w]["gain of a quarter more on the same labs, %"][k]) for k in W[:2]} | {"other nine": price(g(w, "other nine"))} for w in R.ways if w not in (EVEN, MORE, GOAL, STAY)}; return r, L
def verdict(R, real, form):
    """R: round -> result. form: the way that is judged. The idea's entry decides, the other form that measures is judged by the same rule and only reported."""
    one = R["1"]; a = one["answers"][form]; b = lambda w, k: one["ways"][w][f"{form} against it, %"][k]; A = {q: R[q]["answers"][form]["all"] for q in HARDER}; saves, still = ([q for q in HARDER if A[q] == x] for x in ("saves a fifth", "too close to say")); real = real["answers"][form]["all"]
    average = "yes" if a["all"] == "saves a fifth" and all(b(w, "all")[2] < 0 for w in FREE) else "no" if a["all"] in ("worse", "not better") or a["all"] != "too close to say" and any(b(w, "all")[0] >= 0 for w in FREE) else "open"
    weakest = "yes" if b(EVEN, "weakest five")[2] < 0 and all(b(w, "weakest five")[2] < 0 for w in FREE) else "no" if any(b(w, "weakest five")[0] >= 0 for w in (EVEN, *FREE)) else "open"
    holds = average == weakest == "yes" and a["other nine"] in ("at most 5% worse", "clearly worse, but by less than 5%") and len(saves) >= 3 and real != "worse"; fails = average == "no" and weakest != "yes" and len(saves) <= 1 and len(still) <= 2 and real != "saves a fifth"
    return dict(verdict="holds" if holds else "fails" if fails else "mixed", form=form, pays_on_average=average, repairs_the_weakest_types_better=weakest, round_1=a, against_each_way_that_measures_nothing={w: {k: b(w, k) for k in ("all", "weakest five", "other nine")} for w in (EVEN, *FREE)}, against_a_quarter_more_recordings={k: one["ways"][form]["against a quarter more, %"][k] for k in ("all", "weakest five")}, against_the_same_shares_for_every_lab={k: b(COMMON, k) for k in ("all", "weakest five")}, settings=A, saves_a_fifth_in=saves, still_open_in=still, real_pushes=real, marks_of_the_first_draft={"beats the fixed rule": b(RULE, "all")[2] < 0, "beats the person's choice": b(BLIND, "all")[2] < 0, "no damage to the other types": b(EVEN, "other nine")[1] <= 0})
IDEA = "aimed: by error squared"                                                                             # the idea's form, chosen on practice round P1. Set before freezing
MAIN = [EVEN, MORE, THIN, RULE, BLIND, IDEA, COUNT, COMMON]                                # what the verdict of round 1 needs, and two more. Labs 25 to 80 of round 1 train only these
TAG = sys.argv[3] if len(sys.argv) > 3 and sys.argv[1] == "finish" else ""
def ways(q, L=0):
    if q == "1": return [*ALL, BLIND, SEES, "planner"] if L < 24 else MAIN
    if q == "P1": return {"": ALL, "b": [BLIND, SEES, "planner"], "c": ["planner", COMMON]}.get(TAG, ["planner"])      # in practice the planner first had to learn from the others, and then from its own choices
    return [EVEN, MORE, THIN, RULE, IDEA, COUNT, COMMON]
def done(q, r, L):
    """The result, and the raw numbers: for every way the error of each test start (1/100 mm) and how many pairs of pushes it put in the right order. What was imagined for each single push is kept for the deciding ways of the first 8 labs, because all of it would be too large."""
    from marks import Round; T = np.load(f"{RUN}/{q}_test.npz"); R = Round(L, T, n=2); D = {f"test|{k}": T[k] for k in ("type", "start", "act", "end", "simple")}
    for w in R.ways: D |= {f"error|{w}": np.round(100 * R.miss[w]).astype(np.uint16), f"right|{w}": R.right[w].astype(np.uint8), f"labs|{w}": R.has[w] + 1}
    for i, l in enumerate(L): D |= {f"lab{i + 1}|{k}": v for k, v in l.items() if not k.startswith("p|") or i < 8 and k[2:] in ("nothing", EVEN, MORE, THIN, RULE, BLIND, IDEA)}
    np.savez_compressed(f"{OUT}/round{q}_raw.npz", **D); json.dump(r, open(f"{OUT}/round{q}.json", "w"), indent=1); print("saved", q)
if __name__ == "__main__":
    c, q = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None; real = q and not q.startswith("P")
    if c == "begin": real and (frozen(), eyes()); begin(q)
    if c == "finish":
        if real: frozen(); eyes()
        if q == "1" and not all(git("log", "-1", "--format=%h", "--", f"../results/people_1_{k}.json") and not git("status", "--porcelain", "--", f"../results/people_1_{k}.json") for k in ("blind", "sees")): sys.exit("the stand-ins' answers have to be committed first")
        finish(q, lambda L: ways(q, L), extra(q, people=BLIND in ways(q), plan="planner" in ways(q)), TAG)
    if c == "show" and not real: show(q, [t for t in ("", "b", "c", "d", "e") if os.path.exists(f"{RUN}/{q}_0{t}.npz")])
    if c == "open": assert real and len(load(q)) == SETTING[q]["labs"]; guard(f"round{q}", f"{SETTING[q]['labs']} labs: {sha(*[f'{RUN}/{q}_{L}.npz' for L in range(SETTING[q]['labs'])])}, test: {sha(f'{RUN}/{q}_test.npz')}"); r, L = judge(q); done(q, r, L)
    if c == "verdict":
        R, X = {q: json.load(open(f"{OUT}/round{q}.json")) for q in ("1", *HARDER)}, json.load(open(f"{OUT}/real.json")); v = {"the idea": verdict(R, X, IDEA), "measuring and counting together (reported only)": verdict(R, X, COUNT)}; json.dump(v, open(f"{OUT}/verdict.json", "w"), indent=1); print(json.dumps(v, indent=1))
