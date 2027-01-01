"""charts.py <folder with the result files> <folder for the pictures> [scene]"""
import os, sys, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
SRC, OUT = sys.argv[1], sys.argv[2]; INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"; BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"; EVEN = "against the even mix, %"
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0, "ytick.major.pad": 9, "legend.frameon": False, "savefig.dpi": 200})
read = lambda f: json.load(open(f"{SRC}/{f}.json")) if os.path.exists(f"{SRC}/{f}.json") else None; num = lambda v: f"{v:+.1f}".replace("-", "\u2212")
def title(fig, head, sub): h = fig.get_figheight(); fig.text(.02, 1 - .12 / h, head, fontsize=14, weight="bold", va="top"); fig.text(.02, 1 - .42 / h, sub, fontsize=10.5, color=SOFT, va="top", linespacing=1.35)
def save(fig, name): os.makedirs(OUT, exist_ok=True); fig.savefig(f"{OUT}/{name}.png", facecolor="white"); plt.close(fig)
def dot(ax, y, v, c, r=8): ax.plot(v[1:], [y, y], color=c, lw=2, solid_capstyle="round", clip_on=True); ax.plot(v[0], y, "o", color=c, ms=r, mec="white", mew=2, zorder=3)
def sides(ax): [ax.annotate(t, (0, 0), (d, -24), xycoords=("data", "axes fraction"), textcoords="offset points", ha=a, va="center", color=SOFT, fontsize=10.5) for t, d, a in (("\u2190 less error, %", -7, "right"), ("more, % \u2192", 7, "left"))]; ax.xaxis.set_major_formatter(lambda v, _: f"{abs(v):g}"); ax.grid(axis="x", color=GRID, lw=1); ax.axvline(0, color=SOFT, lw=1)


NAMES = [[("aimed: by error squared", "Aimed at the weak spots (the idea)")],
         [("error squared over count", "Measuring and counting together"), ("fill the thin spots", "Fill the thin spots"), ("a person's choice, without measuring", "A person's choice (AI stand-ins)"), ("a person's choice that sees the errors", "A person who sees the errors (AI)"), ("fixed rule", "Fixed rule: 80% to hard types"), ("the same shares for every lab", "The same shares for every lab"), ("aimed: worst third", "All to the worst third"), ("aimed: worst type only", "All to the worst type"), ("more of the same", "More of the same mix"), ("shuffled", "Uneven, but without aim"), ("planner", "Planner (knows earlier runs)")],
         [("even mix, half as many", "Even mix, half as many"), ("even mix, a quarter more", "Even mix, a quarter more"), ("even mix, twice as many", "Even mix, twice as many"), ("engineer: even mix, and simulated weak spots", "Even mix + 1,920 simulated"), ("nothing", "No new recordings")]]
def ways(f, head, sub):
    """Round 1: each way against the even mix, on all types and on the weakest five."""
    R = read(f)["ways"]; rows, y = [], []
    for g, c in zip(NAMES, (BLUE, ORANGE, AQUA)):
        for w, n in sorted((x for x in g if x[0] in R), key=lambda x: R[x[0]][EVEN]["all"][0]): y.append(len(rows) + .45 * (c != BLUE) + .45 * (c == AQUA)); rows.append((w, n, c))
    fig, A = plt.subplots(1, 2, figsize=(10.6, 2.35 + .37 * len(rows)), sharey=True); h = fig.get_figheight(); fig.subplots_adjust(.272, .62 / h, .985, 1 - 1.62 / h, .07)
    for ax, k, t in ((A[0], "all", "Average over all 14 types"), (A[1], "weakest five", "The five weakest types of each lab")):
        sides(ax); ax.set_title(t, loc="left", fontsize=11, color=INK, pad=6); m = R["even mix, a quarter more"][EVEN][k][0]; ax.axvline(m, color=SOFT, lw=1.5, dashes=(4, 2.7)); ax.text(m, -.95, "pass mark", color=SOFT, fontsize=9.5, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5))
        for i, (w, n, c) in zip(y, rows): v = R[w][EVEN][k]; dot(ax, i, v, c); ax.text(v[2] + .45, i, num(v[0]), va="center", fontsize=9.5, color=INK, bbox=dict(fc="white", ec="none", pad=.8))
        ax.set_ylim(max(y) + .6, -1.4); ax.set_xlim(min(R[w][EVEN][k][1] for w, *_ in rows) - .8, max(R[w][EVEN][k][2] for w, *_ in rows) + 2.6)
    A[0].set_yticks(y, [r[1] for r in rows], color=INK); title(fig, head, sub); save(fig, "round1_ways")
SETS = [("1", "Round 1"), ("evenold", "Even old library"), ("smallold", "Small old library (500)"), ("few", "Few new recordings (240)"), ("many", "Many new recordings (3,840)"), ("none", "Nothing hidden"), ("much", "Much hidden")]
def settings(pre=""):
    """Aimed and filling the thin spots against the even mix, in every setting. The short upright line: an even mix with a quarter more recordings."""
    S = [(n, read(f"{pre}{q}")["ways"]) for q, n in SETS if read(f"{pre}{q}")]; y = [i + .35 * (i > 0) for i in range(len(S))]; fig, A = plt.subplots(1, 3, figsize=(11.6, 2.3 + .56 * len(S)), sharey=True); h = fig.get_figheight(); fig.subplots_adjust(.198, .62 / h, .985, 1 - 1.75 / h, .07)
    for ax, k, t in zip(A, ("all", "weakest five", "other nine"), ("Average over all 14 types", "The five weakest types", "The other nine types")):
        sides(ax); ax.set_title(t, loc="left", fontsize=11, color=INK, pad=6)
        for i, (n, R) in zip(y, S):
            m = R["even mix, a quarter more"][EVEN][k][0]; ax.plot([m, m], [i - .34, i + .34], color=INK, lw=2, zorder=2); dot(ax, i - .15, R["aimed: by error squared"][EVEN][k], BLUE); dot(ax, i + .15, R["fill the thin spots"][EVEN][k], ORANGE)
        ax.set_ylim(max(y) + .65, -.65); lo, hi = ax.get_xlim(); ax.set_xlim(min(lo, -.55 * hi), max(hi, -.55 * lo))
    A[0].set_yticks(y, [s[0] for s in S], color=INK); H = [plt.Line2D([], [], color=c, marker="o", ms=8, mec="white", mew=2, lw=2, label=l) for c, l in ((BLUE, "aimed at the weak spots (the idea)"), (ORANGE, "fill the thin spots (only counting)"))] + [plt.Line2D([], [], color=INK, marker="|", ms=12, mew=2, lw=0, label="even mix with a quarter more: the pass mark")]; fig.legend(handles=H, loc="upper left", bbox_to_anchor=(.01, 1 - .92 / h), ncol=3, fontsize=10.5, handletextpad=.5, columnspacing=1.8)
    title(fig, "Aimed recordings against an even mix, with the same number of new recordings", "In simulation. Zero: as good as the even mix. Line: 95% interval. To pass, the whole line has to be left of zero, and the dot has to reach the black mark."); save(fig, "settings")
def scene():
    """One example of each type. Drawn larger than what the world model gets (64 x 64 dots)."""
    import mujoco, sim as E
    def draw(m, d): m.vis.global_.offwidth = m.vis.global_.offheight = 360; q = mujoco.Renderer(m, 360, 360); q.update_scene(d, camera="top"); x = q.render().copy(); q.close(); return x
    E._draw = draw; fig = plt.figure(figsize=(10.6, 7.35)); title(fig, "The 14 types of situation", "In simulation, drawn larger than what the world model sees. Left: before the push. Right: after it. The small red block is the paddle.")
    for t in range(E.NT): r = np.random.default_rng([3900, t, 3]); s = E.new_start(r, t); I = E.run(s, E.push(s, .5 * r.normal(size=4)), r, 0., True)[2]; x, y = .02 + (t % 4) * .245, .685 - (t // 4) * .225; [(lambda a: (a.imshow(i), a.axis("off")))(fig.add_axes([x + j * .111, y, .108, .156])) for j, i in enumerate((I[0], I[-1]))]; fig.text(x, y + .163, E.TYPES[t][0].upper() + E.TYPES[t][1:], fontsize=10.5, va="bottom")
    save(fig, "types")


if __name__ == "__main__":
    if read("round1"): ways("round1", "What each way of choosing 960 new recordings brings", "In simulation, 80 labs. Change in the model's error against an even mix of new recordings. Blue: the idea. Orange: other ways with\nthe same number of real recordings. Green: for comparison, with more, fewer or simulated ones. Line: 95% interval."); settings("round")
    if "scene" in sys.argv: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("RUN", "."); scene()
