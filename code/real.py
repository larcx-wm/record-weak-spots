"""real.py facts | practice [labs] | rehearse <labs> <draws> <labs per draw> | test      Real robot pushes: a Dobot CR3A arm slides a T-shaped block over a table (231 recordings, Apache-2.0). Cut into pieces of 1 second. A small model learns from the block's place and the hand's path how the block will move. The same question: which pieces should a lab add to the ones it has?
practice: recordings 0 to 115. test: recordings 116 to 230, once."""
import os, sys, json, glob, numpy as np, torch, torch.nn as nn; from concurrent.futures import ProcessPoolExecutor as Pool
torch.set_num_threads(1); HERE = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get("DOBOT", "."); H, NT, CHECK, OLD, NEW = 10, 7, 8, 300, 200; PRACTICE, TEST = range(0, 116), range(116, 231)
TYPES = ["hand stays away", *(f"side {k}" for k in range(1, 7))]
def pieces(numbers):
    """Pieces of 1 second in the block's own frame: the hand's commanded path (11 points), how the block moves (10 points: two directions and turn, 5 cm for each radian), the type. The type comes from the block's place and the hand's path only."""
    import pandas as pd; X = []
    for e in numbers:
        T = pd.read_parquet(f"{D}/d{e:03d}.parquet", columns=["block_pose", "observation.state", "action"]); b, s, a = (np.stack(T[k]) for k in T.columns)
        for i in range(0, len(T) - H, H): X.append((e, b[i:i + H + 1], np.r_[s[i:i + 1], a[i:i + H]]))
    e, b, p = (np.array([x[j] for x in X]) for j in range(3)); th = b[:, 0, 2]; R = np.stack([np.stack([np.cos(th), np.sin(th)], -1), np.stack([-np.sin(th), np.cos(th)], -1)], 1); rel = lambda q: np.einsum("nij,ntj->nti", R, q - b[:, :1, :2]); p = rel(p); y = np.concatenate([rel(b[:, 1:, :2]), .05 * np.angle(np.exp(1j * (b[:, 1:, 2:] - th[:, None, None])))], -1); d = np.linalg.norm(p, axis=-1); q = p[np.arange(len(p)), d.argmin(1)]; t = np.floor((np.arctan2(q[:, 1], q[:, 0]) + np.pi) / (np.pi / 3)).astype(int) % 6 + 1; t[d.min(1) > .085] = 0
    return dict(rec=e, x=torch.tensor(np.concatenate([p[:, 0] / .05, ((p[:, 1:] - p[:, :1]) / .02).reshape(len(p), -1)], 1)).float(), y=torch.tensor(y / .01).float(), type=t)
class Net(nn.Module):
    def __init__(s, h=256): super().__init__(); s.f = nn.Sequential(nn.Linear(22, h), nn.SiLU(), nn.Linear(h, h), nn.SiLU(), nn.Linear(h, h), nn.SiLU(), nn.Linear(h, 30)); nn.init.zeros_(s.f[-1].weight); nn.init.zeros_(s.f[-1].bias)
    def forward(s, x): return torch.cumsum(s.f(x).view(-1, 10, 3), 1)
def train(P, i, seed, start=None, steps=600, weight=None):
    torch.manual_seed(seed); g = np.random.default_rng(seed); m = Net(); start and m.load_state_dict(start.state_dict()); o = torch.optim.AdamW(m.parameters(), 2e-3, weight_decay=.05); sch = torch.optim.lr_scheduler.LambdaLR(o, lambda k: min(1, (k + 1) / 50) * (.5 + .5 * np.cos(np.pi * min(1, k / steps)))); pr = None if weight is None else weight / weight.sum()
    for _ in range(steps): j = g.choice(i, 128, p=pr); l = nn.functional.smooth_l1_loss(m(P["x"][j]), P["y"][j], beta=.1); o.zero_grad(); l.backward(); o.step(); sch.step()
    return m
def miss(m, P, i):
    """How far off the imagined place and turn after 1 second are, mm (a turn of 1 radian counts as 50 mm). No model: the block stays."""
    with torch.no_grad(): return 10 * torch.linalg.norm((m(P["x"][i])[:, -1] if m else 0) - P["y"][i][:, -1], dim=1).numpy()
def split(w, n, cap):
    """n pieces in shares w, but never more than there are."""
    w = np.maximum(np.asarray(w, float), 0) + 1e-9; x = np.zeros(len(w)); cap = cap.astype(float); n = int(min(n, cap.sum())); left = float(n)
    while left > 1e-6: free = x < cap - 1e-9; x[free] += left * w[free] / w[free].sum(); left = np.maximum(x - cap, 0).sum(); x = np.minimum(x, cap)
    k = np.floor(x + 1e-9).astype(int); k[np.argsort(-(x - k), kind="stable")[:n - k.sum()]] += 1; return k
def level(old, n):
    lo, hi = 0., 1e6
    for _ in range(80): m = (lo + hi) / 2; lo, hi = (m, hi) if np.maximum(0, m - old).sum() < n else (lo, m)
    return np.maximum(0, lo - old)
def lab(a):
    """A third of the recordings is the neutral test. From the others the lab gets its old pieces, an uneven mix, and adds new ones. w: how often each recording is there (None: once). A recording that is there twice stays on one side."""
    P, seed, w, ways = a; g = np.random.default_rng(seed); t = P["type"]; rec = np.unique(P["rec"]); w = np.ones(len(rec), int) if w is None else w; part = g.permutation(len(rec)); cut = part < len(rec) // 3; where = {e: np.flatnonzero(P["rec"] == e) for e in rec}; pool = np.concatenate([np.tile(where[e], k) for e, k, c in zip(rec, w, cut) if k and not c]); test = np.concatenate([np.tile(where[e], k) for e, k, c in zip(rec, w, cut) if k and c]); pool = [g.permutation(pool[t[pool] == k]) for k in range(NT)]; have = np.array([len(x) for x in pool])
    mix = g.dirichlet(np.full(NT, .5)); old = split(mix, OLD, have * .5 // 1); i0 = np.concatenate([x[:k] for x, k in zip(pool, old)]); left = have - old; new = lambda n: np.concatenate([x[o:o + k] for x, o, k in zip(pool, old, n)]); s = int(g.integers(1 << 30)); base = train(P, i0, s); c0 = np.minimum(CHECK, left); i1 = new(c0); by = lambda m: np.array([miss(m, P, i1)[t[i1] == k].mean() for k in range(NT)]); err = by(base); half = by(train(P, np.concatenate([x[:k][::2] for x, k in zip(pool, old)]), s + 1)) if "falls fastest" in ways else err; first = lambda w: c0 + split(w, NEW - c0.sum(), left - c0); third = err >= np.sort(err)[-2]; side = np.arange(NT) > 0
    W = {"even mix": split(np.ones(NT), NEW, left), "even mix, a quarter more": split(np.ones(NT), NEW + NEW // 4, left), "even mix, twice as many": split(np.ones(NT), 2 * NEW, left), "more of the same": split(mix, NEW, left), "fill the thin spots": split(level(old, NEW), NEW, left), "fixed rule": split(side * .8 / 6 + .2 / 7, NEW, left), "aimed: by error": first(err), "aimed: by error squared": first(err ** 2), "aimed: worst third": first(third), "aimed: half to the worst third": first(third / 2 + 1 / NT), "aimed: worst type only": first(err == err.max()), "shuffled": first(g.permutation(err ** 2)), "falls fastest": first(np.maximum(half - err, 0) + .02 * err), "error squared over count": first(err ** 2 / (old + 50.))}
    res = lambda m: np.array([miss(m, P, test)[t[test] == k].mean() for k in range(NT)]); out = {STAY: res(None), "nothing": res(base)} | {k: res(train(P, np.r_[i0, new(n)], s + 2, base)) for k, n in W.items() if k in ways}; i = np.r_[i0, new(W["even mix"])]
    if "even mix, aimed training" in ways: out["even mix, aimed training"] = res(train(P, i, s + 2, base, weight=err[t[i]] ** 2))
    return out
WAYS = ["even mix", "even mix, a quarter more", "fill the thin spots", "fixed rule", "aimed: by error squared", "error squared over count"]; STAY = "guess: the block stays where it is"
def change(R, a, b="even mix"):
    """Change in error in %: over all types, over the two that were worst before, over the other five. One row for each lab."""
    x, y, z = (np.array([r[k] for r in R]) for k in (a, b, "nothing")); o = np.argsort(-z, 1); pick = lambda v, i: np.take_along_axis(v, i, 1).mean(1); return np.stack([100 * (x.mean(1) / y.mean(1) - 1), *(100 * (pick(x, i) / pick(y, i) - 1) for i in (o[:, :2], o[:, 2:]))], 1)
def study(P, ways, seed, labs=200, draws=100, each=24):
    """Point: the average over many labs. Interval: the recordings are drawn again, with several labs on each draw. What the labs of one draw scatter is taken out of the scatter between draws, so that few labs per draw don't make the interval too wide."""
    with Pool(int(os.environ.get("JOBS", 4))) as p: A = list(p.map(lab, [(P, [seed, 1, i], None, ways) for i in range(labs)], chunksize=4)); C = list(p.map(drawn, [(P, seed, d, each, ways) for d in range(draws)]))
    def span(a, b): x = change(A, a, b); c = np.array([change(r, a, b) for r in C]); within = c.var(1, ddof=1).mean(0) / each; between = np.maximum(c.mean(1).var(0, ddof=1) - within, 0); h = 1.96 * np.sqrt(between + x.var(0, ddof=1) / labs); m = x.mean(0); return {w: [float(m[j]), float(m[j] - h[j]), float(m[j] + h[j])] for j, w in enumerate(("all", "weakest two", "other five"))}
    from round import MORE, IDEA; every = (STAY, "nothing", *ways); raw = {f"labs|{k}": np.array([r[k] for r in A], np.float32) for k in A[0]} | {f"draws|{k}": np.array([[r[k] for r in c] for c in C], np.float32) for k in A[0]}
    return {k: span(k, "even mix") for k in every} | {"against a quarter more, %": {k: span(k, MORE) for k in every}, "the idea against it, %": {k: span(IDEA, k) for k in every}, "error, mm": {k: np.mean([r[k] for r in A], 0).round(2).tolist() for k in A[0]}, "size": f"{labs} labs, {draws} draws of the recordings with {each} labs each"}, raw
def drawn(a): P, seed, d, each, ways = a; r = np.random.default_rng([seed, 3, d]); rec = np.unique(P["rec"]); w = np.bincount(r.integers(len(rec), size=len(rec)), minlength=len(rec)); return [lab((P, [seed, 4, d, i], w, ways)) for i in range(each)]
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "facts": P = pieces(range(0, 231)); print(len(P["type"]), "pieces; practice", np.bincount(P["type"][P["rec"] < 116], minlength=NT), "test", np.bincount(P["type"][P["rec"] >= 116], minlength=NT))
    if c == "practice":
        P = pieces(PRACTICE); n = int(sys.argv[2])
        with Pool(int(os.environ.get("JOBS", 4))) as p: R = list(p.map(lab, [(P, [1, i], None, WAYS) for i in range(n)]))
        print("even mix:", np.mean([r["even mix"] for r in R], 0).round(1), "mm")
        for k in R[0]: d = change(R, k); print(k.ljust(34), " | ".join("%+.1f ± %.1f" % (d[:, j].mean(), d[:, j].std(ddof=1) / n ** .5) for j in range(3)))
    if c == "rehearse": import time; t0 = time.time(); R, _ = study(pieces(PRACTICE), WAYS, 7, *map(int, sys.argv[2:5])); os.makedirs(f"{HERE}/../results/practice", exist_ok=True); json.dump(R, open(f"{HERE}/../results/practice/real_rehearsal.json", "w"), indent=1); print(json.dumps(R, indent=1), round(time.time() - t0), "s")
    if c == "test":
        from round import guard, answer, price, OUT, MORE; import hashlib; files = [f"{D}/d{e:03d}.parquet" for e in TEST]; guard("real", f"{len(files)} recordings, checksum {hashlib.sha256(b''.join(open(f, 'rb').read() for f in files)).hexdigest()}"); R, raw = study(pieces(TEST), WAYS, 11); np.savez_compressed(f"{OUT}/real_raw.npz", **raw); R["answers"] = {w: {k: answer(R[w][k], R[MORE][k]) for k in ("all", "weakest two")} | {"other five": price(R[w]["other five"])} for w in WAYS[2:]}; json.dump(R, open(f"{OUT}/real.json", "w"), indent=1); print("saved")
