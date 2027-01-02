"""The extra test. It was planned after round 1 had been seen, and it doesn't touch the verdict. New labs, new test starts, and a better world model beside the old one.
afterwards.py practice      8 labs of practice round P1, and the shares "hard in general" for the better model from all 24
afterwards.py begin|finish|open
afterwards.py formulas      two formulas without a network on round 1's test, for comparison
afterwards.py checks        looks back at round 1: what carries the result, and how good the model is. Saves results/checks.json"""
import os, sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ.get("CODE", HERE)); OUT, RUN = os.environ.get("OUT", f"{HERE}/../results"), os.environ["RUN"]
from lab import *; from world import *
S_ = dict(old=2000, new=960, uneven=.4, hid=1., check=10, seed=8000, labs=60, starts=60); P_1 = dict(S_, seed=3100, labs=24, starts=40)
EVEN, MORE, THIN, RULE, GENERAL, AIMED, COUNT, KNOW = "even mix", "even mix, a quarter more", "fill the thin spots", "fixed rule", "the same shares for every lab", "aimed: by error squared", "error squared over count", "hard in general, over count"


# ---------- the second model: it tells straight away where the object will be after each of the 8 moves ----------
def frame(o, p, a):
    """The push as seen from the object: how far off the middle, how far away, how long, and the moves, turned so that the push goes along the first axis."""
    mv = a[..., :2] * A_ / P_; e = mv.sum(1); far = e.norm(dim=1, keepdim=True).clamp_min(1e-4); u = e / far; w = torch.stack([-u[:, 1], u[:, 0]], 1); d = p - o[:, :2]; turn = torch.stack([(mv * u[:, None]).sum(-1), (mv * w[:, None]).sum(-1)], -1); s, b = (d * w).sum(1, keepdim=True), (d * u).sum(1, keepdim=True)
    return u, w, torch.cat([s * 4.5, (s * 9).clamp(-3, 3), s.abs() * 4.5, b * 1.8, far * 1.1, (turn * 6).flatten(1), a[..., 2]], 1)
class Straight(nn.Module):
    def __init__(s, h=256, drop=.3): super().__init__(); s.r = reader(); D = nn.Dropout; s.n = nn.Sequential(nn.Linear(DZ + 33, h), nn.LayerNorm(h), nn.SiLU(), D(drop), nn.Linear(h, h), nn.LayerNorm(h), nn.SiLU(), D(drop), nn.Linear(h, h), nn.SiLU(), nn.Linear(h, 24))
    def forward(s, z, p, a): o = s.r(z).detach(); u, w, x = frame(o, p, a); y = s.n(torch.cat([z, x, o], 1)).view(-1, 8, 3); return o[:, None, :2] + y[..., :1] * u[:, None] + y[..., 1:2] * w[:, None], y[..., 2]
def train2(R, idx, seed, start=None, steps=1600, lr=1e-3, B=64):
    torch.manual_seed(seed); g = np.random.default_rng(seed); m = Straight(); start and m.load_state_dict(start.state_dict()); o, sch = adam(list(m.parameters()), lr, steps); o.param_groups[0]["weight_decay"] = 1.; m.train(); hub = F.smooth_l1_loss
    for _ in range(steps):
        i = g.choice(idx, B); z, p, a, y = (x[i] for x in R); xy, up = m(z[:, 0], p[:, 0], a); u = m.r(z[:, ::2]); on = (y[:, 1:, 2:3] > -.5).float()
        l = 10 * (hub(xy, y[:, 1:, :2], reduction="none", beta=.05) * on).mean() + ((up - y[:, 1:, 3]) ** 2).mean() + 10 * hub(u[..., :2], y[:, ::2, :2], beta=.05) + F.mse_loss(u[..., 2:], y[:, ::2, 2:]); o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step(); sch.step()
    return m.eval()
def imagine2(m, z, p, a):
    with torch.no_grad(): xy, up = m(z, p, a)
    return np.concatenate([xy[:, -1].numpy() * P_, up[:, -1:].numpy()], 1)


# ---------- a simple formula, without a network ----------
def solve(X, y): return torch.linalg.solve(X.T @ X + torch.eye(X.shape[1]), X.T @ y)
def feats(o, p, a):
    mv = a[..., :2] * A_ / P_; e = mv.sum(1); far = e.norm(dim=1).clamp_min(1e-4); u = e / far[:, None]; w = torch.stack([-u[:, 1], u[:, 0]], 1); d = p - o[:, :2]; s, b = (d * w).sum(1) * 4.5, (d * u).sum(1) * 1.8; k, v = far * 1.125, (a[:, 0, :2] * A_ / P_).norm(dim=1) * P_ / .05; up = (a[:, 0, 2] * .03 > .01).float(); n = s.abs(); big = (n - .6).clamp_min(0); one = torch.ones_like(k)
    return u, w, torch.stack([one, k, n, big, v, v * v, up, b, k * n, k * big, k * v, k * v * v, k * up, big * v, n * n], 1), torch.stack([s, s * k, s * n, s * v, s * (1 - big).clamp_min(0)], 1)
def formula(r, R, i, to):
    """Least squares with 20 numbers, from where the eye sees the object, where the paddle starts and where it goes. It isn't told the type."""
    z, p, a, y = (x[i] for x in R)
    with torch.no_grad(): o = r(z[:, 0]); u, w, X, Y = feats(o, p[:, 0], a); d = y[:, -1, :2] - o[:, :2]; c, k = solve(X, (d * u).sum(1)), solve(Y, (d * w).sum(1)); o = r(to[0]); u, w, X, Y = feats(o, *to[1:]); return np.concatenate([((o[:, :2] + (X @ c)[:, None] * u + (Y @ k)[:, None] * w) * P_).numpy(), np.ones((len(o), 1))], 1)


# ---------- a lab ----------
def shares(S, L, err, old, mix, general):
    W = decide(S, L, err, err, old, mix); W[GENERAL] = split(general, S["new"]); W[KNOW] = split(np.asarray(general, float) / (old + 50), S["new"]); return {k: W[k] for k in (EVEN, MORE, THIN, RULE, GENERAL, AIMED, COUNT, KNOW)}
def first(R, i0, seed): return train2(R.R, i0, seed, None, 2400, 2e-3)
def check(a):
    """The better model before any new recording, and its check: how far off it is on 10 new recordings of each type."""
    q, S, L = a; torch.set_num_threads(1); D = torch.load(f"{RUN}/{q}_{L}.pt", weights_only=False); n0 = int(D["old"].sum()); seed0 = 1000 * S["seed"] + 100 * L; base = Roll(), reader(); [m.load_state_dict(s) for m, s in zip(base, D["base"])]; i = np.arange(n0, n0 + S["check"] * NT); z, p, a_, _ = (x[i] for x in D["R"]); to = z[:, 0], p[:, 0], a_; two = first(type("x", (), dict(R=D["R"])), np.arange(n0), seed0)
    x = (imagine(base, *to)[:, :2] + imagine2(two, *to)[:, :2]) / 2; e = 1000 * np.linalg.norm(x - D["end"][i], axis=1); return L, np.array([e[D["type"][i] == t].mean() for t in range(NT)]), two
def finish2(a):
    q, S, L, general, out = a; torch.set_num_threads(1); t0 = time.time(); f = f"{RUN}/{out}_{L}.npz"
    if os.path.exists(f): return L, 0
    D = torch.load(f"{RUN}/{q}_{L}.pt", weights_only=False); eye = L % 3 + 1; R = Recordings(eye); R.R, R.at, R.type, R.end = D["R"], D["at"], D["type"], D["end"]; base = Roll(), reader(); [m.load_state_dict(s) for m, s in zip(base, D["base"])]; old, n0 = D["old"], int(D["old"].sum()); i0, seed0 = np.arange(n0), 1000 * S["seed"] + 100 * L; T = np.load(f"{RUN}/{q}_test.npz"); sh = T["act"].shape[:2]; to = (torch.tensor((T[f"z{eye}"].reshape(-1, DZ) - R.m) / R.s).float(), torch.tensor(T["hand"].reshape(-1, 2) / P_).float(), torch.tensor(T["act"].reshape(-1, E.T, 3) / SIZE).float())
    _, err2, two = check((q, S, L)); W = {"old model": shares(S, L, D["err"], old, D["mix"], COMMON), "better model": shares(S, L, err2, old, D["mix"], general)}; new = lambda n: [(S["seed"], L, 1, t, j, S["hid"]) for t in range(NT) for j in range(n[t])]; R.add([k for w in W.values() for n in w.values() for k in new(n)]); X, N, memo = {}, {}, {}
    def put(k, x, n): x = x.reshape(*sh, 3); X[k] = np.round(np.concatenate([1e4 * np.clip(x[..., :2], -3, 3), 1e3 * np.clip(x[..., 2:], -3, 3)], -1)).astype(np.int16); N[k] = np.asarray(n, int)
    a0, b0 = imagine(base, *to), imagine2(two, *to); put("old model|nothing", a0, 0 * old); put("better model|nothing", (a0 + b0) / 2, 0 * old); put("second network alone|nothing", b0, 0 * old)
    for m, w in W.items():
        for k, n in w.items():
            i = np.r_[i0, R.index(new(n))]; c = tuple(n)
            if c not in memo: memo[c] = imagine(train(R.R, i, seed0 + 2, base, 800), *to)
            if m == "old model": put(f"{m}|{k}", memo[c], n); continue
            x2 = imagine2(t2 := train2(R.R, i, seed0 + 2, two), *to); put(f"{m}|{k}", (memo[c] + x2) / 2, n); put(f"second network alone|{k}", x2, n)
            if k == EVEN: put(f"{m}|a simple formula", formula(t2.r, R.R, i, to), n)
    np.savez_compressed(f + ".part.npz", old=old, err1=D["err"], err2=err2, **{f"p|{k}": v for k, v in X.items()}, **{f"n|{k}": v for k, v in N.items()}); os.replace(f + ".part.npz", f); return L, round(time.time() - t0)


# ---------- judging: with the same file as the rounds ----------
def judge(q, out, labs):
    from marks import Round; from round import answer, price; T = np.load(f"{RUN}/{q}_test.npz"); L = [dict(np.load(f"{RUN}/{out}_{i}.npz")) for i in range(labs)]; r, raw = {}, {f"test|{k}": T[k] for k in ("type", "start", "act", "end", "simple")}; part = ("all", "weakest five", "other nine", "as used")
    for m in ("old model", "better model", "second network alone"):
        if f"p|{m}|nothing" not in L[0]: continue
        l = [dict(old=x["old"]) | {"p|" + k.split("|")[2]: v for k, v in x.items() if k.startswith(f"p|{m}")} for x in L]; R = Round(l, T); w = [k for k in R.ways if not k.startswith(("guess", "hand-made"))]; c = {a: {b: {p: R.against(a, b, p) for p in part} for b in w if b != a} for a in w}
        r[m] = {"error, mm": {a: {p: float(R.part(a, p)[0].mean()) for p in part} for a in w}, "error of each type, mm": {a: (R.miss[a] @ R.by.T).mean(0).round(2).tolist() for a in w}, "how often among the weakest five": (R.weak > 0).sum(0).tolist(), "new recordings of each type": {a: np.mean([x[f"n|{m}|{a}"] for x in L], 0).round(1).tolist() for a in w}, "choosing, points against the even mix": {a: R.choosing(a, EVEN) for a in w if a != EVEN}, "change in error, %: way, against": c, "answers": {a: {p: answer(c[a][EVEN][p], c[MORE][EVEN][p]) for p in part[:2]} | {"other nine": price(c[a][EVEN]["other nine"])} for a in w if a not in (EVEN, MORE)}}
        x = R.first = R.miss["nothing"] @ R.by.T; x = x.copy(); t = list(E.TYPES).index("glance, tall"); x[:, t] = -1; most = np.full_like(x, 1 / (NT - 1)); most[:, t] = 0; r[m]["without tall glancing hits, %"] = {a: {b: {p: compare(R, a, b, v) for p, v in (("all", most), ("weakest five", weakest(x)))} for b in w if b != a} for a in (AIMED, COUNT, KNOW)}
        raw |= {f"{m}|error|{a}": np.round(100 * R.miss[a]).astype(np.uint16) for a in w} | {f"{m}|right|{a}": R.right[a].astype(np.uint8) for a in w}
        free = (THIN, RULE); yes = lambda a, p, B: "yes" if all(c[a][b][p][2] < 0 for b in B) else "no" if any(c[a][b][p][0] >= 0 for b in B) else "open"
        r[m]["the questions"] = {a: {"pays on average": "yes" if r[m]["answers"][a]["all"] == "saves a fifth" and yes(a, "all", free) == "yes" else "no" if r[m]["answers"][a]["all"] in ("worse", "not better") or yes(a, "all", free) == "no" and r[m]["answers"][a]["all"] != "too close to say" else "open", "repairs the weakest types better": yes(a, "weakest five", (EVEN, *free)), "repairs the weakest types better, without tall glancing hits": (lambda v: "yes" if all(x[2] < 0 for x in v) else "no" if any(x[0] >= 0 for x in v) else "open")([r[m]["without tall glancing hits, %"][a][b]["weakest five"] for b in (EVEN, *free)]), "beats knowing and counting, on average": yes(a, "all", (KNOW,)), "beats knowing and counting, on the weakest five": yes(a, "weakest five", (KNOW,))} for a in (AIMED, COUNT)}
    raw |= {"old": np.array([x["old"] for x in L]), "check|old model": np.array([x["err1"] for x in L]), "check|better model": np.array([x["err2"] for x in L])} | {k: np.array([x[k] for x in L]) for k in L[0] if k.startswith("n|")}; return r, raw
def show(r):
    f = lambda v: "%+5.1f [%+.1f, %+.1f]" % tuple(v)
    for m, x in r.items():
        print("==", m); c = x["change in error, %: way, against"]
        for a in x["error, mm"]: print(a.ljust(32), "%.1f mm" % x["error, mm"][a]["all"], *([f"| {p} {f(c[a][EVEN][p])}" for p in ("all", "weakest five", "other nine")] if a != EVEN else []))
        print("without tall glancing hits, aimed against", *(f"| {b}: {f(v['all'])}, {f(v['weakest five'])}" for b, v in x["without tall glancing hits, %"][AIMED].items() if b in (EVEN, THIN, RULE, GENERAL, KNOW)))
        for a in (AIMED, COUNT): print(a, "against", *(f"| {b}: {f(c[a][b]['all'])}, {f(c[a][b]['weakest five'])}" for b in (THIN, RULE, GENERAL, KNOW))); print("  ", x["the questions"][a])
# ---------- looking back at round 1, from its saved file: what carries the result, and how good the model is ----------
FLAT = [1 / NT] * NT
def saved(q="1", drop=()):
    """Round 1 as it was scored, without the single imagined pushes. Same draws, so the same intervals. drop: test starts to leave out."""
    from marks import Round; D = np.load(f"{OUT}/round{q}_raw.npz"); keep = np.setdiff1d(np.arange(len(D["test|type"])), drop); R = object.__new__(Round); R.ways = [k[6:] for k in D.files if k.startswith("error|")]; R.has = {w: D[f"labs|{w}"] - 1 for w in R.ways}; R.miss = {w: D[f"error|{w}"][:, keep] / 100. for w in R.ways}; R.right = {w: D[f"right|{w}"][:, keep].astype(float) for w in R.ways}; R.type = D["test|type"][keep]; e, goal = D["test|end"][keep], D["test|start"][keep][:, None, 7:9]
    ok = E.works(np.linalg.norm(e[..., :2] - goal[:, :, None], axis=-1), e[..., 2], e[..., 3]).mean(2); R.on = ok[:, :, None] - ok[:, None] >= .3 - 1e-9; R.by = np.stack([(R.type == t) / (R.type == t).sum() for t in range(NT)]); R.first = R.miss["nothing"] @ R.by.T; R.weak = weakest(R.first); R.rest = np.where(R.weak > 0, 0, 1 / (NT - 5)); R.n, R.seed, R.memo = 10000, 1, {}; g = np.random.default_rng(1); R.tw = np.zeros((R.n, len(R.type)), np.float32)
    for t in range(NT): i = np.flatnonzero(R.type == t); R.tw[:, i] = g.multinomial(len(i), np.full(len(i), 1 / len(i)), R.n) / len(i)
    R.labs = [dict(old=D[f"lab{i + 1}|old"]) | {k.split("|", 1)[1]: D[k] for k in D.files if k.startswith(f"lab{i + 1}|n|")} for i in range(len(R.first))]; R.test = D; return R
def weakest(x, k=5): W = np.zeros_like(x); np.put_along_axis(W, np.argsort(-x, 1)[:, :k], 1 / k, 1); return W
def compare(R, a, b, W, labs=None, mm=False):
    """Way a against way b, in % or in mm, with any weights for the types (labs, types)."""
    R.part(a, "all"), R.part(b, "all"); i = R.both(a, b) if labs is None else np.asarray(labs); f = lambda w: (lambda k: ((R.memo[w][0][k] * W[i]).sum(1), (R.memo[w][1][:, k] * W[i]).sum(2)))(np.searchsorted(R.has[w], i)); (x, X), (y, Y) = f(a), f(b); return R.span(x - y, X - Y) if mm else R.span(100 * (x / y - 1), 100 * (X / Y - 1))
def choose_on(R, a, b, W):
    """Choosing, in points, on some types only."""
    n = R.on.sum((1, 2)).astype(float); m, M = R.types(np.broadcast_to(n, (len(W), len(n)))); f = lambda w: (lambda o, O: ((o / m * W).sum(1), (O / M * W).sum(2)))(*R.types(R.right[w])); (x, X), (y, Y) = f(a), f(b); return R.span(100 * (x - y), 100 * (X - Y))
def worth(R, a):
    """How many recordings on top of the 960 the even mix needs to get as good as way a. Straight line between 960 and 1,200, so only for small gains."""
    (e, E_), (m, M), (x, X) = (R.part(w, "all") for w in (EVEN, MORE, a)); n = len(e); w = np.random.default_rng([R.seed, n]).multinomial(n, np.full(n, 1 / n), R.n) / n; f = lambda e, m, x: 240 * (e - x) / (e - m); return [float(f(e.mean(), m.mean(), x.mean())), *(float(q) for q in np.quantile(f(*((w * v).sum(1) for v in (E_, M, X))), (.025, .975)))]
def formulas():
    """Two formulas without a network, for the 80 labs of round 1. They see the object's place as the lab's first model reads it from the picture. Needs the lab files in RUN. Saves results/formula_raw.npz."""
    T = np.load(f"{RUN}/1_test.npz"); ty = T["type"]; real = 1000 * np.clip(T["end"][..., :2].astype(float), -.2, .2).mean(2); sh = T["act"].shape[:2]; act = torch.tensor(T["act"].reshape(-1, E.T, 3) / SIZE).float(); hand = torch.tensor(T["hand"].reshape(-1, 2) / P_).float(); path = 1000 * T["act"][..., :2].sum(2); X = {FIXED: [], LINE: []}; grid = np.linspace(0, 1.6, 81); far = lambda a, b: np.linalg.norm(a - b, axis=-1)
    for L in range(80):
        D = torch.load(f"{RUN}/1_{L}.pt", weights_only=False); _, m, s = released(L % 3 + 1); r = reader(); r.load_state_dict(D["base"][1]); z = torch.tensor((T[f"z{L % 3 + 1}"].reshape(-1, DZ) - m) / s).float(); n0 = int(D["old"].sum())
        with torch.no_grad(): sees, seesT = (1000 * P_ * r(x).numpy()[:, :2] for x in (D["R"][0][:, 0], z))
        go = 1000 * (D["R"][2].numpy()[..., :2] * A_).sum(1); o = np.zeros((*sh, 2)); seesT = seesT.reshape(*sh, 2)
        for t in range(NT): c = np.flatnonzero(D["type"] == t); c = c[c >= n0]; k = grid[np.argmin([far(sees[c] + x * go[c], 1000 * D["end"][c]).mean() for x in grid])]; o[ty == t] = seesT[ty == t] + k * path[ty == t]
        X[FIXED].append(far(o, real).mean(1)); X[LINE].append(far(1000 * formula(r, D["R"], np.arange(len(D["type"])), (z, hand, act))[:, :2].reshape(*sh, 2), real).mean(1))
    np.savez_compressed(f"{OUT}/formula_raw.npz", **{k: np.round(100 * np.array(v)).astype(np.uint16) for k, v in X.items()})
FIXED, LINE, BLIND = "a formula with one number per type, from the 140 check recordings", "a formula that isn't told the type, from the old recordings and the check", "a person's choice, without measuring"
def checks():
    R = saved(); all_, tall = np.tile(FLAT, (80, 1)), list(E.TYPES).index("glance, tall"); W5 = R.weak; one = lambda t: np.tile(np.eye(NT)[t], (80, 1)); part = {"all": all_, "weakest five": W5, "other nine": R.rest}; F = np.load(f"{OUT}/formula_raw.npz"); own = (EVEN, THIN, RULE, BLIND); first24, rest56 = np.arange(24), np.arange(24, 80); o = {}
    for k in F.files: R.miss[k] = F[k] / 100.; R.has[k] = np.arange(80)
    o["aimed against the even mix, %"] = {n: {p: compare(R, AIMED, EVEN, w, i) for p, w in part.items()} for n, i in (("all 80 labs", None), ("labs 1 to 24", first24), ("labs 25 to 80", rest56))}
    five = (EVEN, AIMED, THIN, COUNT, "nothing"); o["each type"] = {n: {"labs where it is among the weakest five": int((W5[:, t] > 0).sum()), "error, mm": {w: float((R.miss[w] @ R.by[t]).mean()) for w in five}, "new recordings": {w: float(np.mean([l[f"n|{w}"][t] for l in R.labs])) for w in five[:4]}, "aimed against the even mix, mm": compare(R, AIMED, EVEN, one(t), mm=True), "aimed against the even mix, %": compare(R, AIMED, EVEN, one(t))} for t, n in enumerate(E.TYPES)}
    share = lambda b, t: float(((R.miss[b] - R.miss[AIMED]) @ R.by.T * W5)[:, t].sum() / ((R.miss[b] - R.miss[AIMED]) @ R.by.T * W5).sum() * 100); o["share of aimed's lead on the weakest five that comes from tall glancing hits, %"] = {b: share(b, tall) for b in own}
    def without(t, a=AIMED): x = R.first.copy(); x[:, t] = -1; w = weakest(x); f = all_.copy() * NT / (NT - 1); f[:, t] = 0; return {"all": {b: compare(R, a, b, f) for b in own}, "weakest five": {b: compare(R, a, b, w) for b in own}}
    o["without one type: aimed against the ways that measure nothing, %"] = {n: without(t) for t, n in enumerate(E.TYPES)}; o["without tall glancing hits: measuring and counting together against them, %"] = without(tall, COUNT)
    o["weakest five, mm: aimed minus"] = {b: compare(R, AIMED, b, W5, mm=True) for b in own}; o["weakest five, choosing, points: aimed minus"] = {b: choose_on(R, AIMED, b, W5) for b in own}; old = np.array([l["old"][tall] for l in R.labs]); o["weakest five, %: aimed against the same shares for every lab"] = {"fewer than 50 old tall glancing hits": [int((old < 50).sum()), *compare(R, AIMED, GENERAL, W5, np.flatnonzero(old < 50))], "50 or more": [int((old >= 50).sum()), *compare(R, AIMED, GENERAL, W5, np.flatnonzero(old >= 50))]}
    o["worth in recordings, on top of the 960"] = {a: worth(R, a) for a in (AIMED, THIN, COUNT, BLIND)}; o["tall glancing hits: aimed minus the guess 'it stays', mm"] = compare(R, AIMED, "guess: it stays", one(tall), mm=True)
    o["the model against a formula, %"] = {k: {"error of the formula, mm": float((R.miss[k] @ R.by.T).mean())} | {w: {p: compare(R, w, k, x) for p, x in part.items()} for w in ("nothing", EVEN, MORE, AIMED, "even mix, twice as many", "planner")} for k in F.files}
    Q = saved(drop=np.arange(28)); w = {"all": all_, "weakest five": Q.weak}; o["without the 28 test starts that a small trial run had already made, %"] = {b: {p: compare(Q, AIMED, b, x) for p, x in w.items()} for b in own}
    SEES = "a person's choice that sees the errors"; o["24 labs: a person who sees the errors against, %"] = {b: {p: compare(R, SEES, b, w) for p, w in part.items()} for b in (AIMED, BLIND)}; o["round 2a: aimed against, %"] = {}
    for q in ("evenold", "smallold", "few", "many", "none", "much"):
        S = saved(q); x = S.first.copy(); x[:, tall] = -1; f = np.full_like(x, 1 / (NT - 1)); f[:, tall] = 0; w = {"all": np.full_like(x, 1 / NT), "weakest five": S.weak, "all, without tall glancing hits": f, "weakest five, without tall glancing hits": weakest(x)}; o["round 2a: aimed against, %"][q] = {b: {p: compare(S, AIMED, b, v) for p, v in w.items()} for b in (EVEN, THIN, RULE, GENERAL)}
    return o
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor; c = sys.argv[1]; pool = lambda: ProcessPoolExecutor(int(os.environ.get("JOBS", 4))); GEN = f"{OUT}/practice/better_general.json"
    if c == "practice":
        if not os.path.exists(GEN):
            with pool() as p: e = np.array([x[1] for x in p.map(check, [("P1", P_1, L) for L in range(24)])])
            g = np.mean([10 + split(x ** 2, 820) for x in e], 0).round().astype(int); json.dump({"hard in general: recordings of each type": g.tolist(), "check, mm, average": e.mean(0).round(1).tolist()}, open(GEN, "w"), indent=1); print(dict(zip(E.TYPES, g)), flush=True)
        g = json.load(open(GEN))["hard in general: recordings of each type"]
        with pool() as p: [print("lab", *x, flush=True) for x in p.map(finish2, [("P1", P_1, L, g, "Pbetter") for L in range(8)])]
        r, _ = judge("P1", "Pbetter", 8); json.dump(r, open(f"{OUT}/practice/better.json", "w"), indent=1); show(r)
    elif c == "formulas": formulas()
    elif c == "checks": json.dump(checks(), open(f"{OUT}/checks.json", "w"), indent=1)
    else:
        if c not in ("begin", "finish", "open") or {"CODE", "OUT"} & set(os.environ): sys.exit("practice, begin, finish, open, formulas or checks. Begin, finish and open run without CODE and OUT")
        import round as Q; Q.SETTING["better"] = S_; J = [L for L in range(S_["labs"])]; g = json.load(open(GEN))["hard in general: recordings of each type"]; written = lambda: Q.git("status", "--porcelain", "--", ".", "../PLAN.md", "../results/practice") and sys.exit("not committed")
        written(); Q.frozen(); Q.eyes(); B, now = os.path.abspath(f"{OUT}/extra_begun.txt"), "afterwards.py and better_general.json: " + Q.sha(os.path.abspath(__file__), GEN)
        if c == "begin" and not os.path.exists(B): open(B, "w").write(now + "\n"); Q.git("add", B); Q.git("commit", "-q", "-m", "Begin the extra test", *(["-m", os.environ["COMMIT_FOOTER"]] if "COMMIT_FOOTER" in os.environ else []), "--", B)
        if Q.git("show", "HEAD:./../results/extra_begun.txt").splitlines()[-1] != now: sys.exit("afterwards.py or the shares were changed after the start")
        if c == "begin": Q.begin("better")
        if c == "finish":
            with pool() as p: [print("lab", *x, flush=True) for x in p.map(finish2, [("better", S_, L, g, "betterdone") for L in J])]
        if c == "open": Q.guard("extra", f"{S_['labs']} labs: {Q.sha(*[f'{RUN}/betterdone_{L}.npz' for L in J])}, test: {Q.sha(f'{RUN}/better_test.npz')}"); r, raw = judge("better", "betterdone", S_["labs"]); json.dump(r, open(f"{OUT}/extra.json", "w"), indent=1); np.savez_compressed(f"{OUT}/extra_raw.npz", **raw); show(r)
