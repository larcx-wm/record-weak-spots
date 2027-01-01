"""One lab: its old recordings, its first model, what it decides to record next, and what the model knows afterwards. Nothing here looks at the test set's outcomes."""
import os, json, time, numpy as np, torch, mujoco, sim as E; from world import *
mujoco.set_mju_user_warning(lambda m: None); NT = E.NT; HERE = os.path.dirname(os.path.abspath(__file__)); SIZE = np.array([A_, A_, .03], np.float32); _eye = {}


# ---------- recordings ----------
def one(key):
    """key: seed, lab, part (0 old, 1 new, 2 copies of a case, 3 made in a hand-made simulator), type, number, how much is hidden. The same key always gives the same recording."""
    seed, L, part, t, j, hid = key; r = np.random.default_rng([seed, L, part, t, j])
    if part == 2: r0 = np.random.default_rng([seed, L, 1, t, j // 1000]); s = E.near(E.new_start(r0, t, hid), r, hid); q = r0.normal(size=4) + .4 * r.normal(size=4)
    else: s = E.new_start(r, t, hid); q = r.normal(size=4)
    if part == 3: s = E.by_hand(s, r)
    return (E.row(s), *E.run(s, E.push(s, q), r, .003, True))
def make(keys, pictures=False):
    from concurrent.futures import ProcessPoolExecutor as Pool
    with Pool(int(os.environ.get("JOBS", 4))) as p: X = list(p.map(one, keys, chunksize=14))
    return [np.array([x[j] for x in X]) for j in range(4 if pictures else 3)]
class Recordings:
    """All recordings of a lab, as the codes of its eye."""
    def __init__(s, eye): s.eye = eye; s.net, s.m, s.s = released(eye); s.at = {}; s.R = None; s.type = np.zeros(0, int); s.end = np.zeros((0, 2))
    def add(s, keys):
        keys = [k for k in dict.fromkeys(keys) if k not in s.at]
        for b in range(0, len(keys), 250):
            X = [one(k) for k in keys[b:b + 250]]; P, A, I = (np.array([x[j] for x in X]) for j in (1, 2, 3)); z = (codes(s.net, I.reshape(-1, 64, 64, 3)).numpy().reshape(*I.shape[:2], -1) - s.m) / s.s; new = (torch.tensor(z).float(), torch.tensor(P[..., 5:7] / P_).float(), torch.tensor(A / SIZE).float(), torch.tensor(target(P))); s.R = new if s.R is None else tuple(torch.cat(v) for v in zip(s.R, new)); s.end = np.r_[s.end, np.clip(P[:, -1, :2], -.2, .2)]
            for k in keys[b:b + 250]: s.at[k] = len(s.at); s.type = np.r_[s.type, k[3]]
    def index(s, keys): return np.array([s.at[k] for k in keys], int)
    def miss(s, m, i): z, p, a, _ = (x[i] for x in s.R); return 1000 * np.linalg.norm(imagine(m, z[:, 0], p[:, 0], a)[:, :2] - s.end[i], axis=1)      # how far off the imagined end is, mm


# ---------- deciding ----------
def split(w, n):
    """n recordings in shares w, in whole numbers."""
    w = np.maximum(np.asarray(w, float), 0) + 1e-12; x = n * w / w.sum(); k = np.floor(x + 1e-9).astype(int); k[np.argsort(-(x - k), kind="stable")[:n - k.sum()]] += 1; return k
def library(S, L):
    """The old recordings of a lab. uneven: how far the mix is from even (small: some types hardly ever recorded, None: even)."""
    r = np.random.default_rng([S["seed"], L, 9]); mix = np.full(NT, 1 / NT) if S["uneven"] is None else r.dirichlet(np.full(NT, S["uneven"])); return split(mix, S["old"]), mix
def level(old, n):
    """Fills up the thinnest types until all n are used."""
    lo, hi = 0., 1e6
    for _ in range(80): m = (lo + hi) / 2; lo, hi = (m, hi) if np.maximum(0, m - old).sum() < n else (lo, m)
    return np.maximum(0, lo - old)
HARD = np.array([any(w in t for w in ("glance", "flick", "wall", "ball", "topple")) for t in E.TYPES])       # the fixed rule: 80% for what looks hard to an engineer before anything is measured, because contact is short, sudden or unstable. 20% spread evenly
COMMON = [53, 68, 76, 111, 41, 41, 82, 151, 46, 44, 38, 39, 94, 76]                      # what "aimed: by error squared" gave each type on average in the 24 labs of practice round P1
def decide(S, L, err, half, old, mix, planner=None, people={}):
    """Each way -> how many new recordings of each type. Ways that measure: S["check"] of each type first, the rest by what was measured."""
    N = S["new"]; rest = N - S["check"] * NT; first = lambda w: S["check"] + split(w, rest); g = np.random.default_rng([S["seed"], L, 8]); third = err >= np.sort(err)[-5]; W = {"even mix": split(np.ones(NT), N), "even mix, half as many": split(np.ones(NT), N // 2), "even mix, a quarter more": split(np.ones(NT), N + N // 4), "even mix, twice as many": split(np.ones(NT), 2 * N), "more of the same": split(mix, N), "fill the thin spots": split(level(old, N), N), "fixed rule": split(np.where(HARD, .8 / HARD.sum(), 0) + .2 / NT, N),
         "the same shares for every lab": split(COMMON, N), "aimed: by error": first(err), "aimed: by error squared": first(err ** 2), "aimed: worst third": first(third), "aimed: half to the worst third": first(third / third.sum() + 1 / NT), "aimed: worst type only": first(err == err.max()), "shuffled": first(g.permutation(err ** 2)), "falls fastest": first(np.maximum(half - err, 0) + .02 * err), "error over count": first(err / (old + 50.)), "error squared over count": first(err ** 2 / (old + 50.))}
    if planner is not None: W["planner"] = split(planner, N)
    for k, v in people.items(): W[k] = split(v, N) if "without" in k else first(np.maximum(np.asarray(v, float) - S["check"], 0))           # who sees the errors has already used the check
    return W


# ---------- a lab from start to end ----------
def begin(a):
    """Old recordings, first model, and the check: a few new recordings of each type."""
    q, S, L = a; torch.set_num_threads(1); t0 = time.time(); eye = L % 3 + 1; old, mix = library(S, L); R = Recordings(eye); k0 = [(S["seed"], L, 0, t, j, S["hid"]) for t in range(NT) for j in range(old[t])]; k1 = [(S["seed"], L, 1, t, j, S["hid"]) for t in range(NT) for j in range(S["check"])]; R.add(k0 + k1); i0, i1 = R.index(k0), R.index(k1); steps = dict(steps=1200, lr=2e-3); seed0 = 1000 * S["seed"] + 100 * L; base = train(R.R, i0, seed0, **steps); half = train(R.R, np.concatenate([i0[R.type[i0] == t][::2] for t in range(NT)]), seed0 + 1, **steps); by = lambda m: R.miss(m, i1); miss = by(base); err, eh = (np.array([x[R.type[i1] == t].mean() for t in range(NT)]) for x in (miss, by(half)))
    f = f"{os.environ['RUN']}/{q}_{L}.pt"; torch.save(dict(R=R.R, at=R.at, type=R.type, end=R.end, base=[x.state_dict() for x in base], err=err, half=eh, miss=miss, old=old, mix=mix), f + ".part"); os.replace(f + ".part", f); return dict(lab=L, old=old.tolist(), measured=err.round(1).tolist(), s=round(time.time() - t0))
def finish(a):
    """Everything that is recorded next, all the training, and what each model imagines for the test pushes."""
    q, S, L, ways, more, tag = a; torch.set_num_threads(1); t0 = time.time(); RUN = os.environ["RUN"]; f = f"{RUN}/{q}_{L}{tag}.npz"
    if os.path.exists(f): return dict(lab=L, s=0)
    D = torch.load(f"{RUN}/{q}_{L}.pt", weights_only=False); eye = L % 3 + 1; R = Recordings(eye); R.R, R.at, R.type, R.end = D["R"], D["at"], D["type"], D["end"]; base = Roll(), reader(); [m.load_state_dict(s) for m, s in zip(base, D["base"])]; old, err = D["old"], D["err"]; seed, hid, N = S["seed"], S["hid"], S["new"]; seed2 = 1000 * seed + 100 * L + 2; steps = S.get("steps", 800); new = lambda n: [(seed, L, 1, t, j, hid) for t in range(NT) for j in range(n[t])]; i0 = R.index([(seed, L, 0, t, j, hid) for t in range(NT) for j in range(old[t])])
    T = np.load(f"{RUN}/{q}_test.npz"); sh = T["act"].shape[:2]; tz = (torch.tensor((T[f"z{eye}"].reshape(-1, DZ) - R.m) / R.s).float(), torch.tensor(T["hand"].reshape(-1, 2) / P_).float(), torch.tensor(T["act"].reshape(-1, E.T, 3) / SIZE).float()); out, many = {}, {}
    def say(way, m, n): x = imagine(m, *tz).reshape(*sh, 3); out[way] = np.round(np.concatenate([1e4 * np.clip(x[..., :2], -3, 3), 1e3 * np.clip(x[..., 2:], -3, 3)], -1)).astype(np.int16); many[way] = np.asarray(n, int)
    W = {k: n for k, n in decide(S, L, err, D["half"], old, D["mix"], **more).items() if k in ways}; R.add([k for n in W.values() for k in new(n)]); C = S["check"]; zero = np.zeros(NT, int); weak = lambda i: (err / err.mean())[R.type[i]]
    say("nothing", base, zero)
    if "more training" in ways: say("more training", train(R.R, i0, seed2, base, steps), zero)
    if "aimed training, no new recordings" in ways: say("aimed training, no new recordings", train(R.R, i0, seed2, base, steps, weight=weak(i0) ** 2), zero)
    for k, n in W.items(): say(k, train(R.R, np.r_[i0, R.index(new(n))], seed2, base, steps), n)
    if "even mix, aimed training" in ways: i = np.r_[i0, R.index(new(W["even mix"]))]; say("even mix, aimed training", train(R.R, i, seed2, base, steps, weight=weak(i) ** 2), W["even mix"])
    if "engineer: even mix, and simulated weak spots" in ways: n = split(err ** 2, 2 * N); K = [(seed, L, 3, t, j, hid) for t in range(NT) for j in range(n[t])]; R.add(K); say("engineer: even mix, and simulated weak spots", train(R.R, np.r_[i0, R.index(new(W["even mix"])), R.index(K)], seed2, base, steps), W["even mix"])
    if "aimed: copies of the worst cases" in ways:
        worst = np.argsort(-D["miss"])[:14]; each = split(np.ones(14), N - C * NT); K = [(seed, L, 2, int(w) // C, int(w) % C * 1000 + j, hid) for w, n in zip(worst, each) for j in range(n)]; R.add(K); i = np.r_[i0, R.index(new(np.full(NT, C))), R.index(K)]; say("aimed: copies of the worst cases", train(R.R, i, seed2, base, steps), C + np.bincount([k[3] for k in K], minlength=NT))
    if "aimed, three rounds" in ways:                                                   # measures again after each third. Each time 5 fresh ones of each type are the check
        m, n, c = base, np.zeros(NT, int), 5; part = split(np.ones(3), N)
        for p in part: n = n + c; R.add(new(n)); fresh = [(seed, L, 1, t, j, hid) for t in range(NT) for j in range(n[t] - c, n[t])]; x = R.miss(m, R.index(fresh)); e = np.array([x[R.type[R.index(fresh)] == t].mean() for t in range(NT)]); n = n + split((e >= np.sort(e)[-5]) / 5 + 1 / NT if S.get("form") == "half" else e ** 2, p - c * NT); R.add(new(n)); m = train(R.R, np.r_[i0, R.index(new(n))], seed2, base, steps)
        say("aimed, three rounds", m, n)
    np.savez_compressed(f + ".part.npz", err=err, half=D["half"], old=old, mix=D["mix"], miss=D["miss"], **{f"p|{k}": v for k, v in out.items()}, **{f"n|{k}": v for k, v in many.items()}); os.replace(f + ".part.npz", f); return dict(lab=L, s=round(time.time() - t0))


# ---------- the test ----------
def trial(a):
    """A new start with 8 pushes, each really done 10 times. And where the hand-made simulator says that they end (the average of 4 runs)."""
    seed, t, j, hid = a; r = np.random.default_rng([seed, 99, t, j]); s = E.new_start(r, t, hid); out = []
    for _ in range(8): u = E.push(s, r.normal(size=4)); X = [E.run(s, u, r, 0., draw=(i == 0) * 2) for i in range(10)]; H = np.array([E.run(E.by_hand(s, r), u, r)[0][-1] for _ in range(4)]); out.append((X[0][0][0][5:7], X[0][1], np.array([x[0][-1][:4] for x in X]), np.r_[np.clip(H[:, :2], -.2, .2).mean(0), H[:, 3].mean()], X[0][2][0]))
    return E.row(s), *(np.array([o[i] for o in out]) for i in range(5))
def make_test(q, S):
    from concurrent.futures import ProcessPoolExecutor as Pool; J = [(S["seed"], t, j, S["hid"]) for j in range(S["starts"]) for t in range(NT)]
    with Pool(int(os.environ.get("JOBS", 4))) as p: X = list(p.map(trial, J, chunksize=7))
    c = lambda i: np.array([x[i] for x in X]); I = c(5); Z = {}
    for e in (1, 2, 3): net, _, _ = released(e); Z[f"z{e}"] = codes(net, I.reshape(-1, 64, 64, 3)).numpy().reshape(*I.shape[:2], -1)
    f = f"{os.environ['RUN']}/{q}_test.npz"; np.savez(f + ".part.npz", type=np.array([j[1] for j in J]), start=c(0).astype(np.float32), hand=c(1).astype(np.float32), act=c(2).astype(np.float32), end=c(3).astype(np.float32), simple=c(4).astype(np.float32), **Z); os.replace(f + ".part.npz", f)
