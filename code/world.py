"""The world model. An eye turns a picture into 96 numbers (a small JEPA: it learns by guessing its own later codes). A forecaster imagines from these numbers what a push does.
world.py recordings        8,008 released recordings, the same number of each type
world.py eye <seed>        trains a released eye on them"""
import os, sys, time, copy, numpy as np, torch, torch.nn as nn, torch.nn.functional as F, sim as E
RUN = os.environ["RUN"]; DZ, H, A_, P_ = 96, 256, .03, .09; torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", 1)))


class Eye(nn.Module):
    def __init__(s, c=(24, 48, 64, 64)):
        super().__init__(); L, i = [], 5
        for o in c: L += [nn.Conv2d(i, o, 4, 2, 1), nn.GroupNorm(8, o), nn.SiLU()]; i = o
        s.c = nn.Sequential(*L); s.o = nn.Sequential(nn.Flatten(), nn.Linear(i * 16, 256), nn.SiLU(), nn.Linear(256, DZ)); g = torch.linspace(-1, 1, 64); s.register_buffer("xy", torch.stack(torch.meshgrid(g, g, indexing="ij"))[None])
    def forward(s, x):
        x = x.permute(0, 3, 1, 2).float() / 127.5 - 1
        with torch.autocast("cpu", torch.bfloat16): y = s.c(torch.cat([x, s.xy.expand(len(x), -1, -1, -1)], 1))
        return s.o(y.float())
class Roll(nn.Module):
    """Code and hand position now + move -> code and hand position next. o: what the read-out says now."""
    def __init__(s): super().__init__(); s.i = nn.Sequential(nn.Linear(DZ + 11, H), nn.LayerNorm(H), nn.SiLU()); s.g = nn.GRUCell(H, H); s.o = nn.Sequential(nn.Linear(2 * H, H), nn.SiLU(), nn.Linear(H, H), nn.SiLU(), nn.Linear(H, DZ + 2)); nn.init.zeros_(s.o[-1].weight); nn.init.zeros_(s.o[-1].bias)
    def forward(s, z, p, a, h, o=None): i = s.i(torch.cat([z, p, a, torch.zeros(len(z), 6) if o is None else torch.cat([(o[:, :2] - p) * 4, ((o[:, :2] - p) * 12).clamp(-3, 3), o[:, 2:4]], -1)], -1)); h = s.g(i, h); d = s.o(torch.cat([i, h], -1)); return z + d[:, :DZ], p + d[:, DZ:], h
def reader(): return nn.Sequential(nn.Linear(DZ, 128), nn.SiLU(), nn.Linear(128, 4))
def adam(ps, lr, n): o = torch.optim.AdamW(ps, lr, weight_decay=1e-4); return o, torch.optim.lr_scheduler.LambdaLR(o, lambda i: min(1, (i + 1) / 100) * (.5 + .5 * np.cos(np.pi * min(1, i / n))))
def codes(e, I):
    with torch.no_grad(): return torch.cat([e(torch.from_numpy(np.array(I[i:i + 512]))) for i in range(0, len(I), 512)])
def target(P): return np.concatenate([P[..., :2] / P_, np.clip(P[..., 2:3], -.05, .1) / .05, P[..., 3:4]], -1).astype(np.float32)


# ---------- the eye ----------
def labels(D):
    """What the recordings also tell: place, height, does it stand, size, how it is turned (a bar looks the same after half a turn, a box nearly after a quarter), kind, and what else is on the table."""
    P, S = D["pose"], D["start"]; k = S[:, 0].astype(int); y = P[..., 4]; turn = np.concatenate([np.stack([np.sin(m * y), np.cos(m * y)], -1) for m in (1, 2, 4)], -1); longer = np.abs(S[:, 1] - S[:, 2]) / (S[:, 1] + S[:, 2]) * 3; w = np.stack([k == 3, np.where(k == 2, 1, np.where(k == 0, np.minimum(1, longer), 0)), k == 0], 1).astype(np.float32)
    return np.concatenate([target(P), np.repeat(S[:, None, 1:3] / .03, P.shape[1], 1), turn], -1).astype(np.float32), k, np.repeat(w, 2, 1), S[:, 14].astype(int), np.concatenate([S[:, 15:17] / P_, np.sin(2 * S[:, 17:18]), np.cos(2 * S[:, 17:18])], 1).astype(np.float32)
def see(u, w, x, first):
    """What else is on the table (a wall, a second object, ice, a ball) and where. The place of the second object only counts in the first picture, because it moves."""
    on = ((w == 3) | (w == 5) | ((w == 4) & first)).float()[:, None]; wall = (w == 3).float()[:, None]; return .3 * F.cross_entropy(u[:, :8], w) + 3 * (F.smooth_l1_loss(u[:, 8:10], x[:, :2], beta=.1, reduction="none") * on).mean() + .5 * ((u[:, 10:12] - x[:, 2:4]) ** 2 * wall).mean()
def eye(seed, n=6000, B=56, K=5):
    torch.manual_seed(seed); np.random.seed(seed); D = np.load(f"{RUN}/released.npz"); I = np.load(f"{RUN}/released_img.npy", mmap_mode="r"); e, f, w = Eye(), Roll(), nn.Linear(DZ, 32); t = copy.deepcopy(e); o, sch = adam([*e.parameters(), *f.parameters(), *w.parameters()], 1.5e-3, n); Y, kind, long, what, extra = labels(D); Y, kind, what, extra = (torch.tensor(v) for v in (Y, kind, what, extra)); pose, act = torch.tensor(D["pose"][..., 5:7] / P_), torch.tensor(D["act"] / np.array([A_, A_, A_], np.float32)); T = act.shape[1]; T0 = time.time()
    for it in range(n):
        r = np.random.randint(len(I), size=B); s = np.random.randint(0, T - K + 1, B); s = np.where(np.random.rand(B) < .5, np.minimum(s, 4), s); x = torch.from_numpy(np.stack([I[i, j:j + K + 1] for i, j in zip(r, s)])).reshape(-1, 64, 64, 3); x = (x.float() * (1 + .1 * (torch.rand(B, 1, 1, 1).repeat_interleave(K + 1, 0) - .5))).clamp(0, 255); ix = s[:, None] + np.arange(K + 1)
        z = e(x).view(B, K + 1, DZ)
        with torch.no_grad(): zt = t(x).view(B, K + 1, DZ)
        p, a = pose[r[:, None], ix], act[r[:, None], ix[:, :K]]; h = torch.zeros(B, H); q, qp = z[:, 0], p[:, 0]; l = 0
        for k in range(K):
            if k and np.random.rand() < .3: q, qp = z[:, k], p[:, k]
            q, qp, h = f(q, qp, a[:, k], h); l = l + F.smooth_l1_loss(q, zt[:, k + 1]) + F.smooth_l1_loss(qp, p[:, k + 1])
        zz = z.reshape(-1, DZ); u = w(zz); y = Y[r[:, None], ix].reshape(-1, 12); more = lambda v: v[r].repeat_interleave(K + 1, 0); lo = torch.tensor(long[r]).repeat_interleave(K + 1, 0)
        lab = 5 * F.smooth_l1_loss(u[:, :2], y[:, :2], beta=.05) + F.mse_loss(u[:, 2:6], y[:, 2:6]) + 3 * ((u[:, 6:12] - y[:, 6:12]) ** 2 * lo).mean() + .3 * F.cross_entropy(u[:, 12:20], more(kind)) + see(u[:, 20:], more(what), more(extra), torch.as_tensor(ix.reshape(-1) == 0)); zz = zz - zz.mean(0); v = F.relu(1 - (zz.var(0) + 1e-4).sqrt()).mean(); c = zz.T @ zz / (len(zz) - 1); c = (c - torch.diag(torch.diag(c))).pow(2).sum() / DZ; loss = l / K + v + .04 * c + lab
        o.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_([*e.parameters(), *f.parameters()], 1.); o.step(); sch.step(); m = .99 + .009 * it / n
        with torch.no_grad():
            for old, new in zip(t.parameters(), e.parameters()): old.lerp_(new, 1 - m)
        if it % 200 == 0 or it == n - 1: print(it, f"pred {l.item() / K:.4f} labels {lab.item():.3f} place off {1000 * P_ * (u[:, :2] - y[:, :2]).norm(dim=1).median().item():.1f} mm {time.time() - T0:.0f}s", flush=True)
    t.eval(); z = codes(t, I.reshape(-1, 64, 64, 3)).numpy().reshape(*I.shape[:2], -1); torch.save(dict(eye=t.state_dict(), mean=z.mean((0, 1)).round(4), std=(z.std((0, 1)) + 1e-3).round(4)), f"{RUN}/eye_s{seed}.pt")
def released(seed): q = torch.load(f"{RUN}/eye_s{seed}.pt", weights_only=False); m = Eye(); m.load_state_dict(q["eye"]); m.eval(); return m, q["mean"], q["std"]


# ---------- the forecaster ----------
def rollout(f, r, z, p, act):
    """From the first code and hand position through all moves. Returns codes, hand positions and read-outs for steps 1 to T."""
    h, q, qp, Z, Q, O = torch.zeros(len(z), H), z, p, [], [], []
    for t in range(act.shape[1]): q, qp, h = f(q, qp, act[:, t], h, r(q)); Z.append(q); Q.append(qp); O.append(r(q))
    return torch.stack(Z, 1), torch.stack(Q, 1), torch.stack(O, 1)
def train(R, idx, seed, start=None, steps=800, lr=1e-3, B=64, weight=None):
    """R: recordings as tensors z, p, a, y. idx: which of them. start: the forecaster to go on from (none: from nothing). weight: how often each recording is shown (none: all alike)."""
    torch.manual_seed(seed); g = np.random.default_rng(seed); f, r = Roll(), reader()
    if start: f.load_state_dict(start[0].state_dict()); r.load_state_dict(start[1].state_dict())
    ps = [*f.parameters(), *r.parameters()]; o, sch = adam(ps, lr, steps); o.param_groups[0]["weight_decay"] = .2; pr = None if weight is None else weight / weight.sum(); hub = F.smooth_l1_loss
    for _ in range(steps):
        i = g.choice(idx, B, p=pr); z, p, a, y = (x[i] for x in R); Z, Q, O = rollout(f, r, z[:, 0], p[:, 0], a); u = r(z[:, ::2]); on = (y[:, 1:, 2:3] > -.5).float()
        l = hub(Z, z[:, 1:]) + 3 * hub(Q, p[:, 1:]) + 10 * (hub(O[..., :2], y[:, 1:, :2], reduction="none", beta=.05) * on).mean() + ((O[..., 2:] - y[:, 1:, 2:]) ** 2).mean() + 10 * hub(u[..., :2], y[:, ::2, :2], beta=.05) + F.mse_loss(u[..., 2:], y[:, ::2, 2:])
        o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(ps, 1.); o.step(); sch.step()
    return f, r
def imagine(m, z, p, a):
    """Where each push ends, says the model: place (m) and does it stand."""
    with torch.no_grad(): _, _, O = rollout(*m, z, p, a)
    return np.concatenate([O[:, -1, :2].numpy() * P_, O[:, -1, 3:4].numpy()], 1)


if __name__ == "__main__":
    if sys.argv[1] == "recordings": from lab import make; X = make([(1, 0, 0, t, j, 1.) for j in range(572) for t in range(E.NT)], pictures=True); np.savez(f"{RUN}/released.npz", start=X[0], pose=X[1], act=X[2]); np.save(f"{RUN}/released_img.npy", X[3])
    if sys.argv[1] == "eye": eye(int(sys.argv[2]))
