"""charts.py <folder with the result files> <folder for the pictures> [scene]"""
import os, sys, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
SRC, OUT = sys.argv[1], sys.argv[2]; INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"; BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"; EVEN = "against the even mix, %"
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0, "ytick.major.pad": 9, "legend.frameon": False, "savefig.dpi": 200})
read = lambda f: json.load(open(f"{SRC}/{f}.json")) if os.path.exists(f"{SRC}/{f}.json") else None; num = lambda v: f"{v:+.1f}".replace("-", "\u2212")
def title(fig, head, sub): h = fig.get_figheight(); fig.text(.02, 1 - .12 / h, head, fontsize=14, weight="bold", va="top"); fig.text(.02, 1 - .42 / h, sub, fontsize=10.5, color=SOFT, va="top", linespacing=1.35)
def save(fig, name): os.makedirs(OUT, exist_ok=True); fig.savefig(f"{OUT}/{name}.png", facecolor="white"); plt.close(fig)
def dot(ax, y, v, c, r=7.5): ax.plot(v[1:], [y, y], color=c, lw=2, solid_capstyle="round", clip_on=True); ax.plot(v[0], y, "o", color=c, ms=r, mec="white", mew=1, zorder=3)
def sides(ax, unit="%"): [ax.annotate(t, (0, 0), (d, -24), xycoords=("data", "axes fraction"), textcoords="offset points", ha=a, va="center", color=SOFT, fontsize=10.5) for t, d, a in ((f"\u2190 less error, {unit}", -7, "right"), (f"more, {unit} \u2192", 7, "left"))]; ax.xaxis.set_major_formatter(lambda v, _: f"{abs(v):g}"); ax.grid(axis="x", color=GRID, lw=1); ax.axvline(0, color=SOFT, lw=1)


AIMED, COUNT, SAME = "aimed: by error squared", "error squared over count", "labs 1 to 24"
NAMES = {AIMED: "Aimed at the weak spots (the idea)", COUNT: "Measuring and counting together", "fill the thin spots": "Filling the gaps (only counting)", "a person's choice, without measuring": "A person's choice (AI stand-ins)", "fixed rule": "Fixed rule: most to hard types", "the same shares for every lab": "The same shares for every lab", "a person's choice that sees the errors": "A person who sees the errors (AI)", "aimed: worst third": "All to the worst third", "aimed: worst type only": "All to the worst type", "more of the same": "More of the same mix", "shuffled": "Uneven, but without aim", "planner": "Planner (knows earlier runs)", "even mix, half as many": "Even mix, half as many", "even mix, a quarter more": "Even mix, a quarter more", "even mix, twice as many": "Even mix, twice as many", "engineer: even mix, and simulated weak spots": "Even mix + 1,920 simulated, aimed", "nothing": "No new recordings"}
OTHER = ("even mix, half as many", "even mix, a quarter more", "even mix, twice as many", "engineer: even mix, and simulated weak spots", "nothing")
def ways(head, sub):
    """Round 1: each way against the even mix, on all types and on the weakest five. Ways that only 24 labs ran stand in a block of their own, with the idea on the same 24 labs."""
    R, C = read("round1")["ways"], read("checks")["aimed against the even mix, %"]; few = [w for w in NAMES if R[w]["labs"] == 24]; V = [(w, R[w][EVEN]) for w in NAMES if w not in few], [(AIMED, C[SAME])] + [(w, R[w][EVEN]) for w in few]; rows, y, marks = [], [], []; at = 0
    for block, t in zip(V, ("All 80 labs", "Only labs 1 to 24")):
        marks.append((at, t)); at += .95
        for w, v in sorted(block, key=lambda x: (x[0] != AIMED, x[0] in OTHER, x[1]["all"][0])): rows.append((NAMES[w], v, BLUE if w == AIMED else AQUA if w in OTHER else ORANGE)); y.append(at); at += 1
        at += .35
    fig, A = plt.subplots(1, 2, figsize=(10.6, 1.95 + .36 * at), sharey=True); h = fig.get_figheight(); fig.subplots_adjust(.272, .62 / h, .985, 1 - 1.3 / h, .07)
    for ax, k, t in ((A[0], "all", "Average over all 14 types"), (A[1], "weakest five", "The five weakest types of each lab")):
        sides(ax); ax.set_title(t, loc="left", fontsize=11, color=INK, pad=6); m = R["even mix, a quarter more"][EVEN][k][0]; ax.axvline(m, color=SOFT, lw=1.5, dashes=(4, 2.7)); ax.text(m, -.75, "pass mark", color=SOFT, fontsize=9.5, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5))
        for i, (n, v, c) in zip(y, rows): v = v[k]; dot(ax, i, v, c); ax.text(v[2] + .45, i, num(v[0]), va="center", fontsize=9.5, color=INK, bbox=dict(fc="white", ec="none", pad=.8))
        ax.set_ylim(max(y) + .6, -1.2); ax.set_xlim(min(v[k][1] for _, v, _ in rows) - .8, max(v[k][2] for _, v, _ in rows) + 2.6)
    A[0].set_yticks(y, [r[0] for r in rows], color=INK); [fig.text(.02, A[0].transData.transform((0, i + .12))[1] / fig.bbox.height, t, fontsize=10.5, weight="bold", va="center") for i, t in marks]; title(fig, head, sub); save(fig, "round1_ways")
name = lambda t: {"plain": "Plain push", "glance": "Glancing hit", "flick": "Flick", "wall": "Wall", "second": "Second object", "ice": "Ice"}.get(t.split(",")[0], t.capitalize()) + (", " + t.split(", ")[1] if "," in t else "")
def types(head, sub):
    """Round 1, type by type: what aiming changes, and how many recordings it gives."""
    C = read("checks")["each type"]; K = sorted(C, key=lambda t: C[t]["aimed against the even mix, mm"][0]); y = range(len(K)); fig, A = plt.subplots(1, 2, figsize=(10.6, 6.3), sharey=True, width_ratios=(1.5, 1)); h = fig.get_figheight(); fig.subplots_adjust(.155, .62 / h, .985, 1 - 1.3 / h, .07); ax = A[0]; sides(ax, "mm"); ax.set_title("Change in error, aimed against the even mix", loc="left", fontsize=11, color=INK, pad=6)
    for i, t in zip(y, K): v = C[t]["aimed against the even mix, mm"]; dot(ax, i, v, BLUE); ax.text(v[2] + .15, i, num(v[0]), va="center", fontsize=9.5, color=INK)
    ax.set_xlim(-5.6, 2.9); ax.set_ylim(len(K) - .4, -.6); ax.set_yticks(y, [name(t) for t in K], color=INK)
    ax = A[1]; n = [C[t]["new recordings"][AIMED] for t in K]; e = np.mean([C[t]["new recordings"]["even mix"] for t in K]); ax.barh(y, n, .56, color=BLUE); ax.axvline(e, color=INK, lw=1.5, dashes=(4, 2.7)); ax.set_title("New recordings with aimed", loc="left", fontsize=11, color=INK, pad=6); ax.annotate(f"even mix:\n{e:.0f} of each", (e, 8), (100, 8), fontsize=9.5, color=INK, va="center", arrowprops=dict(arrowstyle="-", color=SOFT, lw=1)); ax.set_xlim(0, 145); ax.set_xticks([]); [ax.text(v + 2, i, f"{v:.0f}", va="center", fontsize=9.5, color=INK, bbox=dict(fc="white", ec="none", pad=.8)) for i, v in zip(y, n)]; title(fig, head, sub); save(fig, "by_type")
SETS = [("1", "Round 1"), ("evenold", "Even old library"), ("smallold", "Small old library (500)"), ("few", "Few new recordings (240)"), ("many", "Many new recordings (3,840)"), ("none", "Nothing hidden"), ("much", "Much hidden")]
def settings(pre=""):
    """Aimed and filling the gaps (the plan calls it "fill the thin spots") against the even mix, in every setting. The short upright line: an even mix with a quarter more recordings."""
    S = [(n, read(f"{pre}{q}")["ways"]) for q, n in SETS if read(f"{pre}{q}")]; y = [i + .35 * (i > 0) for i in range(len(S))]; fig, A = plt.subplots(1, 3, figsize=(11.6, 2.3 + .56 * len(S)), sharey=True); h = fig.get_figheight(); fig.subplots_adjust(.198, .62 / h, .985, 1 - 1.75 / h, .07)
    for ax, k, t in zip(A, ("all", "weakest five", "other nine"), ("Average over all 14 types", "The five weakest types", "The other nine types")):
        sides(ax); ax.set_title(t, loc="left", fontsize=11, color=INK, pad=6)
        for i, (n, R) in zip(y, S):
            m = R["even mix, a quarter more"][EVEN][k][0]; ax.plot([m, m], [i - .34, i + .34], color=INK, lw=2, zorder=2); dot(ax, i - .15, R["aimed: by error squared"][EVEN][k], BLUE); dot(ax, i + .15, R["fill the thin spots"][EVEN][k], ORANGE)
        ax.set_ylim(max(y) + .65, -.65); lo, hi = ax.get_xlim(); ax.set_xlim(min(lo, -.55 * hi), max(hi, -.55 * lo))
    A[0].set_yticks(y, [s[0] for s in S], color=INK); H = [plt.Line2D([], [], color=c, marker="o", ms=8, mec="white", mew=2, lw=2, label=l) for c, l in ((BLUE, "aimed at the weak spots (the idea)"), (ORANGE, "filling the gaps (only counting)"))] + [plt.Line2D([], [], color=INK, marker="|", ms=12, mew=2, lw=0, label="even mix with a quarter more: the pass mark")]; fig.legend(handles=H, loc="upper left", bbox_to_anchor=(.01, 1 - .92 / h), ncol=3, fontsize=10.5, handletextpad=.5, columnspacing=1.8)
    title(fig, "Aimed recordings against an even mix, with the same number of new recordings", "In simulation. Zero: as good as the even mix. Line: 95% interval. To pass, the whole line has to be left of zero, and the dot has to reach the black mark."); save(fig, "settings")
def extra(f="extra"):
    """The extra test: for each model, the idea against three ways that don't measure, and measuring against knowing."""
    D = read(f); KNOW, THIN, rows, y, heads, at = "hard in general, over count", "fill the thin spots", [], [], [], 0
    for m, n in (("old model", "The old model"), ("better model", "The better model"), ("second network alone", "Its second network alone")):
        if m not in D: continue
        c, g = D[m]["change in error, %: way, against"], D[m]["without tall glancing hits, %"]; heads.append((at, f"{n}: {D[m]['error, mm']['even mix']['all']:.1f} mm off")); at += .95
        for t, v, k, col in (("Aimed against the even mix", c[AIMED]["even mix"], c["even mix, a quarter more"]["even mix"], BLUE), ("Aimed against filling the gaps", c[AIMED][THIN], None, BLUE), ("   the same, without tall glancing hits", g[AIMED][THIN], None, BLUE), ("Measuring and counting against\nknowing and counting", c[COUNT][KNOW], None, ORANGE)): rows.append((t, v, k, col)); y.append(at); at += 1
        at += .4
    fig, A = plt.subplots(1, 2, figsize=(10.6, 1.95 + .4 * at), sharey=True); h = fig.get_figheight(); fig.subplots_adjust(.29, .62 / h, .985, 1 - 1.3 / h, .07)
    for ax, k, t in ((A[0], "all", "Average over all 14 types"), (A[1], "weakest five", "The five weakest types of each lab")):
        sides(ax); ax.set_title(t, loc="left", fontsize=11, color=INK, pad=6); lo, hi = min(min(v[k][1], m[k][0] if m else 0) for _, v, m, _ in rows), max(v[k][2] for _, v, _, _ in rows); ax.set_xlim(min(lo, 0) - .1 * (hi - lo), max(hi, 0) + .18 * (hi - lo))
        for i, (_, v, m, col) in zip(y, rows):
            if m: ax.plot([m[k][0]] * 2, [i - .33, i + .33], color=INK, lw=2, zorder=2)
            v = v[k]; dot(ax, i, v, col); ax.text(max(v[2], m[k][0] if m else v[2]) + .025 * (hi - lo), i, num(v[0]), va="center", fontsize=9.5, color=INK, bbox=dict(fc="white", ec="none", pad=.8))
        ax.set_ylim(max(y) + .7, -.6)
    A[0].set_yticks(y, [r[0] for r in rows], color=INK, fontsize=10); A[0].set_yticklabels([r[0] for r in rows], ha="left"); A[0].tick_params(axis="y", pad=.27 * 10.6 * 72 - 8); [fig.text(.02, A[0].transData.transform((0, i + .12))[1] / fig.bbox.height, t, fontsize=10.5, weight="bold", va="center") for i, t in heads]
    title(fig, "The extra test: the idea with a better model", "In simulation, 60 new labs, planned after round 1 had been seen. Change in error. Left of zero: the first way is better. Line: 95% interval.\nBlack mark: what a quarter more recordings bring. \u201cKnowing\u201d: which types are hard in general, from 24 other labs."); save(fig, "extra")
def scene():
    """One example of each type. Drawn larger than what the world model gets (64 x 64 dots)."""
    import mujoco, sim as E
    def draw(m, d): m.vis.global_.offwidth = m.vis.global_.offheight = 360; q = mujoco.Renderer(m, 360, 360); q.update_scene(d, camera="top"); x = q.render().copy(); q.close(); return x
    E._draw = draw; fig = plt.figure(figsize=(10.6, 7.35)); title(fig, "The 14 types of situation", "In simulation, drawn larger than what the world model sees. Left: before the push. Right: after it. The small red block is the paddle.")
    for t in range(E.NT): r = np.random.default_rng([3900, t, 3]); s = E.new_start(r, t); I = E.run(s, E.push(s, .5 * r.normal(size=4)), r, 0., True)[2]; x, y = .02 + (t % 4) * .245, .685 - (t // 4) * .225; [(lambda a: (a.imshow(i), a.axis("off")))(fig.add_axes([x + j * .111, y, .108, .156])) for j, i in enumerate((I[0], I[-1]))]; fig.text(x, y + .163, name(E.TYPES[t]), fontsize=10.5, va="bottom")
    save(fig, "types")


if __name__ == "__main__":
    if read("round1"): ways("What each way of choosing 960 new recordings brings", "In simulation. Change in the model's error against an even mix of new recordings. Blue: the idea. Orange: other ways with the same\nnumber of real recordings. Green: for comparison, with more, fewer or simulated ones. Line: 95% interval."); types("Most of the gain comes from one type of push", "In simulation, 80 labs, round 1. Five types gain and nine lose. Line: 95% interval. \u201cTall\u201d is a can or a cup, \u201cflat\u201d a box, a disc, a bar or\na T-shape."); settings("round")
    if read("extra"): extra()
    if "scene" in sys.argv: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("RUN", "."); scene()
