"""Every number that decides. Errors are plain averages of distances in mm: from the imagined end of a push to the average of its ten real ends. Intervals are 95%, from drawing the labs and, inside each type, the test starts again 10,000 times."""
import numpy as np, sim as E
NT = E.NT; SIM, GOAL, STAY = "hand-made simulator, no world model", "guess: it ends at the goal", "guess: it stays"
class Round:
    """labs: for each lab a dict with p|way (what the model imagined), err, old. test: what really happened. A way that only some labs have is compared on those labs."""
    def __init__(s, labs, test, seed=1, n=10000):
        s.type = test["type"]; e = test["end"]; xy = np.clip(e[..., :2], -.2, .2); goal = test["start"][:, None, 7:9]; s.mean = 1000 * xy.mean(2); s.ok = E.works(np.linalg.norm(e[..., :2] - goal[:, :, None], axis=-1), e[..., 2], e[..., 3]).mean(2); s.goal = 1000 * goal; d = s.ok[:, :, None] - s.ok[:, None]; s.on = d >= .3 - 1e-9
        full = lambda x, up: np.concatenate([1e4 * np.broadcast_to(x, (*s.type.shape, 8, 2)), 1e3 * np.broadcast_to(up, (*s.type.shape, 8, 1))], -1); own = {SIM: full(test["simple"][..., :2], test["simple"][..., 2:]), GOAL: full(goal, 1.), STAY: full(test["start"][:, None, 4:6], 1.)}; s.labs = labs = [{**l, **{f"p|{k}": v for k, v in own.items()}} for l in labs]; s.ways = list(dict.fromkeys(k[2:] for l in labs for k in l if k.startswith("p|"))); s.miss, s.right, s.has = {}, {}, {}
        for w in s.ways: s.has[w] = np.array([i for i, l in enumerate(labs) if f"p|{w}" in l]); p = np.array([labs[i][f"p|{w}"] for i in s.has[w]]).astype(float); xy = p[..., :2] / 10; s.miss[w] = np.linalg.norm(xy - s.mean, axis=-1).mean(-1); look = np.linalg.norm(xy - s.goal, axis=-1) + 50 * np.clip(.8 - p[..., 2] / 1000, 0, 1); s.right[w] = np.array([((l[:, None] > l[:, :, None]) * s.on).sum((1, 2)) for l in look])
        s.by = np.stack([(s.type == t) / (s.type == t).sum() for t in range(NT)]); base = s.miss["nothing"] @ s.by.T; order = np.argsort(-base, 1); s.weak = np.zeros_like(base); np.put_along_axis(s.weak, order[:, :5], 1 / 5, 1); s.rest = np.where(s.weak > 0, 0, 1 / (NT - 5)); s.n, s.seed = n, seed; g = np.random.default_rng(seed)
        s.tw = np.zeros((n, len(s.type)), np.float32)                                    # weight of each test start in each draw: inside its type
        for t in range(NT): i = np.flatnonzero(s.type == t); s.tw[:, i] = g.multinomial(len(i), np.full(len(i), 1 / len(i)), n) / len(i)
        s.memo = {}
    def types(s, x):
        """Averages of x (labs, starts) inside each type: the plain one, (labs, types), and one for each draw, (draws, labs, types)."""
        T = np.stack([s.type == t for t in range(NT)]); return x @ s.by.T, np.stack([s.tw[:, k] @ x[:, k].T for k in T], -1)
    def part(s, w, what, labs=None):
        """Average error over all types, over each lab's five weakest types, over its other nine, or as often as the lab's old recordings have each type."""
        if w not in s.memo: s.memo[w] = s.types(s.miss[w])
        one, many = s.memo[w]; labs = s.has[w] if labs is None else labs; i = np.searchsorted(s.has[w], labs); W = {"all": np.full_like(s.weak, 1 / NT), "weakest five": s.weak, "other nine": s.rest, "as used": np.array([l["old"] / l["old"].sum() for l in s.labs])}[what][labs]; return (one[i] * W).sum(1), (many[:, i] * W).sum(2)
    def span(s, x, X):
        """Average over the labs, and its interval. X: (draws, labs)."""
        n = len(x); w = np.random.default_rng([s.seed, n]).multinomial(n, np.full(n, 1 / n), s.n) / n; return [float(x.mean()), *(float(q) for q in np.quantile((X * w).sum(1), (.025, .975)))]
    def both(s, a, b): return np.intersect1d(s.has[a], s.has[b])
    def against(s, a, b, what="all", labs=None):
        """Change in error, in %, of way a against way b: worked out for each lab, then averaged over the labs that have both (or over the labs asked for). Minus is good."""
        i = s.both(a, b) if labs is None else np.asarray(labs); (x, X), (y, Y) = s.part(a, what, i), s.part(b, what, i); return s.span(100 * (x / y - 1), 100 * (X / Y - 1))
    def inside(s, a, b):
        """The same, but the change in % is taken inside each type first. Every type then weighs the same, even if its error is small."""
        i = s.both(a, b); f = lambda w: (s.part(w, "all"), s.memo[w])[1]; (x, X), (y, Y) = f(a), f(b); p, q = (np.searchsorted(s.has[w], i) for w in (a, b)); return s.span(100 * (x[p] / y[q] - 1).mean(1), 100 * (X[:, p] / Y[:, q] - 1).mean(2))
    def choosing(s, a, b=None):
        """Of two pushes from the same start: does the model see which one works better? Points, every type counts the same. Only pairs where one works at least 3 times in 10 more often."""
        n = s.on.sum((1, 2)).astype(float); i = s.both(a, b or a)
        def f(w):
            k = np.searchsorted(s.has[w], i); (o, O), (m, M) = s.types(s.right[w][k]), s.types(np.broadcast_to(n, (len(i), len(n))))
            with np.errstate(invalid="ignore", divide="ignore"): return np.nanmean(o / m, 1), np.nanmean(O / M, 2)
        x, X = f(a)
        if b: y, Y = f(b); x, X = x - y, X - Y
        return s.span(100 * x, 100 * X)
