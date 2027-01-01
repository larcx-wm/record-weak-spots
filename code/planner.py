"""planner.py fit <practice rounds ...>      learns from practice labs how the error of each type falls with the recordings of every type. Saves results/planner.json
The planner then looks for the split that should give the lowest average error for a lab. It is no fair rival: it knows hundreds of earlier training runs from the same table. It shows how much room there is at all."""
import os, sys, json, numpy as np, torch, torch.nn.functional as F; HERE = os.path.dirname(os.path.abspath(__file__)); FILE = f"{HERE}/../results/planner.json"
def curve(W, x):
    """Error of each type (mm) after x recordings of the 14 types: a floor that no recording removes, and a part that shrinks with all recordings that help this type."""
    return F.softplus(W["floor"]) + F.softplus(W["size"]) * (1 + x @ torch.exp(W["help"]).T / 100) ** -torch.sigmoid(W["bend"])
def fit(rounds, steps=8000):
    from round import load, RUN; from marks import Round; X, Y = [], []
    for q in rounds:
        for tag in ("", "b", "c", "d", "e"):                                            # b to e: the planner's own earlier choices, among others
            if not os.path.exists(f"{RUN}/{q}_0{tag}.npz"): continue
            L = load(q, ("", tag)); own = np.load(f"{RUN}/{q}_0{tag}.npz").files; R = Round(L, np.load(f"{RUN}/{q}_test.npz"), n=2)
            for w in R.ways:
                if f"n|{w}" in own and not w.startswith(("engineer", "aimed training", "nothing", "more training", "even mix, aimed")): X += [l["old"] + l[f"n|{w}"] for l in L]; Y += list(R.miss[w] @ R.by.T)
    X, Y = torch.tensor(np.array(X)).double(), torch.tensor(np.array(Y)); n = Y.shape[1]; W = dict(floor=Y.min(0)[0] * .7, size=Y.mean(0), help=torch.full((n, n), -3.).double().fill_diagonal_(0.), bend=torch.zeros(n).double()); W = {k: v.clone().requires_grad_(True) for k, v in W.items()}; o = torch.optim.Adam(W.values(), .02); g = torch.randperm(len(X), generator=torch.Generator().manual_seed(0))
    for _ in range(steps): l = ((torch.log(curve(W, X)) - torch.log(Y)) ** 2).mean() + 3e-4 * torch.exp(W["help"]).sum() / n; o.zero_grad(); l.backward(); o.step()
    print(len(X), "runs, typical error of the fit: %.1f%%" % (100 * (torch.log(curve(W, X)) - torch.log(Y)).pow(2).mean().sqrt().item())); json.dump({k: v.detach().numpy().round(4).tolist() for k, v in W.items()}, open(FILE, "w"))
def best(old, N, steps=800):
    """The split (shares) with the lowest average error, says the fit. At least 1% for each type."""
    W = {k: torch.tensor(v).double() for k, v in json.load(open(FILE)).items()}; old = torch.tensor(np.asarray(old, float)); u = torch.zeros(len(old)).double().requires_grad_(True); o = torch.optim.Adam([u], .05); n = len(old); share = lambda: .01 + (1 - .01 * n) * torch.softmax(u, 0)
    for _ in range(steps): l = curve(W, (old + N * share())[None]).mean(); o.zero_grad(); l.backward(); o.step()
    return share().detach().numpy()
if __name__ == "__main__": fit(sys.argv[2:])
