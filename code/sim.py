"""A table, an object, one push per recording, in 14 types of situation. What nobody can see (how slippery and heavy things are, where the weight sits) belongs to the scene."""
import numpy as np, mujoco, functools
KINDS = ["box", "disc", "bar", "tee", "can", "cup", "ball", "tower"]; DT, CTRL, HALF, RP, GOAL, T, PAD = .004, .2, .16, .006, .020, 8, .018
WHAT = ["plain", "glance", "flick", "wall", "second", "ice"]; TYPES = [f"{a}, {b}" for a in WHAT for b in ("flat", "tall")] + ["ball", "topple"]; NT = len(TYPES)
f = lambda v: " ".join("%.6g" % x for x in np.atleast_1d(v))
def new_object(r, k):
    w = r.uniform; s = {0: lambda: [w(.018, .032), w(.018, .032), .015], 1: lambda: [w(.018, .032), .015, 0], 2: lambda: [w(.012, .018), w(.036, .054), .015], 3: lambda: [w(.012, .016), w(.028, .042), .015], 4: lambda: [w(.014, .020), w(.032, .050), 0], 5: lambda: [w(.020, .028), w(.028, .040), 0], 6: lambda: [w(.014, .021), 0, 0], 7: lambda: [w(.012, .016), w(.012, .016), w(.042, .056)]}[k](); return dict(kind=k, size=np.array(s), rgb=np.array([w(.25, 1) for _ in range(3)]))
def parts(o):
    k, s = o["kind"], o["size"]
    if k in (0, 2, 7): return [("box", s, (0, 0, 0))], s[2]
    if k == 3: return [("box", s, (0, -.412 * s[1], 0)), ("box", (s[1] * .7, s[0], s[2]), (0, .588 * s[1], 0))], s[2]
    if k == 6: return [("sphere", s[:1], (0, 0, 0))], s[0]
    return [("cylinder", (s[0], s[1]), (0, 0, 0))], s[1]
def reach(o): s = o["size"]; return {0: max(s[0], s[1]), 1: s[0], 2: s[1], 3: s[1] * 1.2, 4: s[0], 5: s[0], 6: s[0], 7: max(s[0], s[1])}[o["kind"]]
def new_hidden(r, hid=1.):
    e = r.normal(size=6); c = np.clip(e[2:5], -1.8, 1.8) / 1.8; return dict(mu=float(np.clip(.35 * np.exp(.45 * hid * e[0]), .1, 1.)), dens=float(np.exp(.35 * hid * e[1])), load=np.clip(.8 * hid * c[:2], -.9, .9), high=float(np.clip(.8 * hid * c[2], -.85, .85)), roll=float(.0012 * np.exp(.45 * hid * e[5])))
def new_start(r, t, hid=1.):
    """t: the type of situation."""
    what = t // 2 if t < 12 else 6 + t - 12; k = [int(r.choice([0, 1, 2, 3])), int(r.choice([4, 5]))][t % 2] if t < 12 else [6, int(r.choice([4, 7]))][t - 12]; o = new_object(r, k)
    while True:
        a, b = r.uniform(-.085, .085, 2), r.uniform(-.11, .11, 2)
        if .045 < np.linalg.norm(a - b) < .11: break
    if what == 7 and k == 4: o["size"][1] = r.uniform(.042, .056)
    s = dict(type=t, what=what, obj=o, hid=new_hidden(r, hid), at=a, goal=b, yaw=float(r.uniform(-np.pi, np.pi)), light=r.uniform(.3, .6), table=np.clip(np.array([.72, .68, .60]) + r.normal(0, .05, 3), .3, .95), cam=r.normal(0, 1, 2) * .003); d = b - a; L = np.linalg.norm(d); w = d / L; n = np.array([-w[1], w[0]]); R = reach(o)
    if what == 3: s["wall"] = np.r_[a + w * (R + L * r.uniform(.35, .85)) + n * r.uniform(-.03, .03), np.arctan2(w[1], w[0]) + r.normal() * .5, .006, r.uniform(.02, .035)]
    if what == 4: q = new_object(r, int(r.choice([0, 1, 4]))); q["rgb"] = np.full(3, .08); s["second"] = dict(obj=q, hid=new_hidden(r, hid), at=a + w * (R + reach(q) + L * r.uniform(.15, .6)) + n * r.uniform(-.02, .02), yaw=float(r.uniform(-np.pi, np.pi)))
    if what == 5: s["ice"] = np.r_[np.clip(a + w * L * r.uniform(.3, .7), -.10, .10), r.uniform(.03, .05, 2)]
    return s
def near(s, r, hid=1.):
    """Almost the same start again: the object a little bigger or smaller, moved by about 8 mm and turned by about 15 degrees. What nobody can see is drawn again."""
    o = s["obj"]; d = r.normal(0, .008, 2); q = dict(s, obj=dict(o, size=o["size"] * r.normal(1, .07, 3), rgb=np.clip(o["rgb"] + r.normal(0, .1, 3), .2, 1)), at=np.clip(s["at"] + d, -.10, .10), goal=np.clip(s["goal"] + r.normal(0, .008, 2), -.12, .12), yaw=s["yaw"] + r.normal(0, .26), hid=new_hidden(r, hid), light=r.uniform(.3, .6), table=np.clip(np.array([.72, .68, .60]) + r.normal(0, .05, 3), .3, .95), cam=r.normal(0, 1, 2) * .003)
    if "second" in s: q["second"] = dict(s["second"], at=s["second"]["at"] + d, hid=new_hidden(r, hid))
    if "wall" in s: q["wall"] = np.r_[s["wall"][:2] + d, s["wall"][2:]]
    if "ice" in s: q["ice"] = np.r_[s["ice"][:2] + d, s["ice"][2:]]
    return q
def by_hand(s, r):
    """The same kind of start in an ordinary simulator that an engineer set up by hand: sizes 5% off, place 2 mm and 2 degrees off, friction guessed from a range that is too high on average, no load inside, a paddle that grips more, and ice that is less slippery than the real one."""
    guess = lambda: dict(mu=float(r.uniform(.3, .8)), dens=1., load=np.zeros(2), high=0., roll=.002); q = dict(s, obj=dict(s["obj"], size=s["obj"]["size"] * r.normal(1, .05, 3)), at=s["at"] + r.normal(0, .002, 2), yaw=s["yaw"] + r.normal(0, .035), hid=guess(), grip=.6, slick=.08)
    if "second" in s: q["second"] = dict(s["second"], hid=guess())
    return q
def row(s):
    """What is known about a start, as numbers: object, place, goal, the hidden things, what else is on the table and where."""
    x = s["wall"][:3] if "wall" in s else np.r_[s["second"]["at"], s["second"]["yaw"]] if "second" in s else np.r_[s["ice"][:2], 0] if "ice" in s else np.zeros(3); h = s["hid"]; return np.r_[s["obj"]["kind"], s["obj"]["size"], s["at"], s["yaw"], s["goal"], h["mu"], h["dens"], h["load"], h["high"], s["what"], x]
def push(s, q, wide=1.):
    """Four numbers q (standard normal) -> angle, side (where it touches), speed (metres per step), how far, how high the paddle is."""
    d = s["goal"] - s["at"]; L = np.linalg.norm(d); R = reach(s["obj"]); a = np.arctan2(d[1], d[0]) + wide * .14 * q[0]; side = wide * .22 * q[1] * R; v = np.clip(.040 + wide * .009 * q[2], .026, .06); far = L * np.exp(wide * .18 * q[3]); w = s["what"]
    if w == 1: side = np.sign(q[1] + 1e-9) * (.018 + R * (.35 + .25 * min(abs(q[1]), 2)) * .9)
    if w == 2: v, far = np.clip(.115 + .012 * q[2], .09, .14), max(.02, (.03 + .25 * L) * np.exp(.18 * q[3]))
    if w == 5: far = L * .75 * np.exp(.18 * q[3])
    if w == 6: v, far = np.clip(.030 + .006 * q[2], .018, .045), L * .35 * np.exp(.25 * q[3])
    if w == 7: v, far = np.clip(.045 + .01 * q[2], .028, .065), L * .5 * np.exp(.25 * q[3])
    return np.array([a, side, v, far, .030 if w == 7 else 0.])
def body(name, o, h, at, yaw):
    g, z = parts(o); rgb = f([*o["rgb"], 1]); ball = o["kind"] == 6; fr = f'friction="{h["mu"]:.5g} .003 {h["roll"] if ball else .0002:.5g}" condim="{6 if ball else 4}"'; lx, ly = h["load"] * (o["size"][:2] if o["kind"] in (0, 2, 3, 7) else o["size"][:1] * .7); vol = sum({"box": lambda: 8 * np.prod(q), "cylinder": lambda: 2 * np.pi * q[0] ** 2 * q[1], "sphere": lambda: 4 / 3 * np.pi * q[0] ** 3}[t]() for t, q, _ in g); d = 250 * h["dens"]
    return f'<body name="{name}" pos="{at[0]:.6g} {at[1]:.6g} {z + .0003:.6g}" quat="{np.cos(yaw / 2):.6g} 0 0 {np.sin(yaw / 2):.6g}"><freejoint/>' + "".join(f'<geom type="{t}" size="{f(q)}" pos="{f(p)}" density="{d:.6g}" rgba="{rgb}" {fr}/>' for t, q, p in g) + ("" if ball else f'<geom type="sphere" size=".004" pos="{lx:.6g} {ly:.6g} {h["high"] * z * .8:.6g}" mass="{d * vol:.6g}" contype="0" conaffinity="0" rgba="0 0 0 0"/>') + '</body>'
def table(s):
    c = f"{f(s['table'])} 1"; H = HALF; tile = lambda x0, x1, y0, y1, rgba, extra: f'<geom type="box" size="{(x1 - x0) / 2:.6g} {(y1 - y0) / 2:.6g} .02" pos="{(x0 + x1) / 2:.6g} {(y0 + y1) / 2:.6g} -.02" rgba="{rgba}" {extra}/>' if x1 - x0 > 1e-4 and y1 - y0 > 1e-4 else ""; N = 'friction=".1 .003 .0002"'
    if "ice" not in s: return tile(-H, H, -H, H, c, N)
    x, y, a, b = s["ice"]; x0, x1, y0, y1 = max(-H, x - a), min(H, x + a), max(-H, y - b), min(H, y + b); return tile(-H, x0, -H, H, c, N) + tile(x1, H, -H, H, c, N) + tile(x0, x1, -H, y0, c, N) + tile(x0, x1, y1, H, c, N) + tile(x0, x1, y0, y1, ".75 .92 1 1", f'friction="{s.get("slick", .04)} .002 .0001" priority="1" condim="4"')
def xml(s):
    l = s["light"]; w = s.get("wall"); wall = "" if w is None else f'<geom type="box" size="{w[3]:.6g} {w[4]:.6g} .02" pos="{w[0]:.6g} {w[1]:.6g} .02" quat="{np.cos(w[2] / 2):.6g} 0 0 {np.sin(w[2] / 2):.6g}" rgba=".1 .15 .7 1" friction=".3 .003 .0002" condim="4"/>'; q = s.get("second")
    return f'''<mujoco><compiler angle="radian"/><option timestep="{DT}" integrator="Euler" cone="pyramidal" iterations="30" ls_iterations="20"/><visual><global offwidth="64" offheight="64"/><headlight ambient="{l:.3g} {l:.3g} {l:.3g}" diffuse=".5 .5 .5" specular="0 0 0"/><quality shadowsize="0"/></visual>
<worldbody><light pos=".2 .1 1" dir="-.2 -.1 -1" diffuse=".3 .3 .3" castshadow="false"/><camera name="top" pos="{s["cam"][0]:.5g} {-.075 + s["cam"][1]:.5g} .49" xyaxes="1 0 0 0 .988 .152" fovy="42"/>
{table(s)}{wall}<geom type="plane" size="2 2 .1" pos="0 0 -.4" rgba=".12 .12 .14 1"/>
<body name="hand" pos="0 0 0" gravcomp="1"><joint name="x" type="slide" axis="1 0 0" damping="8"/><joint name="y" type="slide" axis="0 1 0" damping="8"/><body name="pad"><geom type="box" pos="0 0 .034" size=".006 {PAD} .026" mass=".4" rgba=".85 .1 .1 1" friction="{s.get("grip", .3)} .003 .0002" condim="4"/></body></body>{body("obj", s["obj"], s["hid"], (0, 0), 0)}{body("second", q["obj"], q["hid"], q["at"], q["yaw"]) if q else ""}</worldbody>
<actuator><position joint="x" kp="400" dampratio="1" forcerange="-6 6"/><position joint="y" kp="400" dampratio="1" forcerange="-6 6"/></actuator></mujoco>'''
@functools.lru_cache(32)
def _model(key): return mujoco.MjModel.from_xml_string(key)
def works(miss, z, up): return (miss < GOAL) & (z > -.02) & (up > .8)
def run(s, u, r, slip=0., draw=False):
    o = s["obj"]; m = _model(xml(s)); d = mujoco.MjData(m); bid = m.body("obj").id; R = reach(o); z = parts(o)[1]; at = s["at"] + r.normal(size=2) * slip; yaw = s["yaw"] + r.normal() * slip * 15; ang, side, v, far, up = u; w = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-w[1], w[0]]); p0 = s["at"] - w * (R + RP + .02) + n * side; qa = m.jnt_qposadr[m.body("obj").jntadr[0]]; pb = m.body("pad").id
    m.body_quat[pb] = [np.cos(ang / 2), 0, 0, np.sin(ang / 2)]; m.body_pos[pb] = [0, 0, up]; d.qpos[:2] = p0; d.qpos[qa:qa + 7] = [*at, z + .0003, np.cos(yaw / 2), 0, 0, np.sin(yaw / 2)]; d.ctrl[:] = p0; mujoco.mj_forward(m, d); N = int(CTRL / DT); P, A, I = [], [], []; left = far + .02; hg = m.body_geomadr[pb]; m.geom_contype[hg] = m.geom_conaffinity[hg] = 1
    for t in range(T + 1):
        M = d.xmat[bid].reshape(3, 3); ball = o["kind"] == 6; P.append(np.r_[d.xpos[bid], 1. if ball else M[2, 2], 0. if ball else np.arctan2(M[1, 0], M[0, 0]), d.qpos[:2]])
        if P[-1][2] < z * .3 - .01 or np.abs(P[-1][:2]).max() > HALF + .004: m.geom_contype[hg] = m.geom_conaffinity[hg] = 0
        if draw is True or (draw == 2 and t == 0): I.append(_draw(m, d))
        if t == T: break
        st = min(v, left); left -= st; A.append(np.r_[w * st, up]); new = np.clip(d.ctrl[:2] + w * st + r.normal(0, .001, 2) * (st > 0), -.3, .3); old = d.ctrl[:2].copy()
        for i in range(5): d.ctrl[:] = old + (new - old) * min(1, (i + 1) / 4); mujoco.mj_step(m, d, N // 5)
    return np.array(P, np.float32), np.array(A, np.float32), np.array(I, np.uint8)
class _View:
    """One drawing context for all models. A new one for each recording would take most of the time."""
    ctx = m = None
def _draw(m, d):
    V = _View; rect = mujoco.MjrRect(0, 0, 64, 64)
    if V.ctx is None: V.ctx = mujoco.GLContext(64, 64); V.ctx.make_current()
    if V.m is not m: V.m = m; V.scene = mujoco.MjvScene(m, maxgeom=100); V.con = mujoco.MjrContext(m, mujoco.mjtFontScale.mjFONTSCALE_50); mujoco.mjr_setBuffer(mujoco.mjtFramebuffer.mjFB_OFFSCREEN, V.con); V.cam = mujoco.MjvCamera(); V.cam.type = mujoco.mjtCamera.mjCAMERA_FIXED; V.cam.fixedcamid = m.camera("top").id; V.opt = mujoco.MjvOption()
    mujoco.mjv_updateScene(m, d, V.opt, None, V.cam, mujoco.mjtCatBit.mjCAT_ALL, V.scene); mujoco.mjr_render(rect, V.scene, V.con); I = np.empty((64, 64, 3), np.uint8); mujoco.mjr_readPixels(I, None, rect, V.con); return I[::-1].copy()
