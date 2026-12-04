"""
Matchbooks dropping onto the camera: physics sim (MuJoCo) baked into Blender.

The camera lies under an invisible glass floor at z = 0, looking straight up.
Closed 30-strike matchbooks fall from above, flutter through the air, land on
the glass (the lens plane) and pile up until the frame is covered.

Why MuJoCo and not Blender's Bullet rigid bodies:
  - Bullet is unreliable for objects a few cm across (needs scene scaling hacks).
  - Bullet has no aerodynamics, so a 4 g card falls like a brick. MuJoCo's
    ellipsoid fluid model gives drag, Kutta lift and rotational damping, which is
    what makes a falling card flutter, glide and tumble.
The result is baked to keyframes, so the .blend plays without any simulation.

    python sim_matchbook_drop.py --out Drop_v01/Drop_v01.blend [--count 20] [--seed 7] [--search N]
                                 [--render-stills 20,45,70,179 --res 540]

Physical values (all SI):
  mass and inertia : computed from the real model parts and material densities
  air              : density 1.204 kg/m3, viscosity 1.81e-5 Pa s (20 C)
  friction         : coated board on glass 0.35, board on board 0.45
  contact          : stiff, slightly under-damped (paperboard barely bounces)
"""
import argparse
import math
import os
import random
import sys

import bpy  # noqa: F401  load before bmesh
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_matchbook_30 as mb  # noqa: E402

# material densities, kg/m3 (ESTIMATES from typical board/steel/match data)
DENSITY = {
    "cover": 667.0,     # 18 pt SBS: about 300 g/m2 at 0.45 mm
    "stem": 650.0,      # recycled chipboard
    "head": 1600.0,     # chlorate/sulfur/glass/glue dip
    "striker": 1800.0,  # red phosphorus + glass grit coating
    "staple": 7850.0,   # steel
}

AIR_DENSITY = 1.204
AIR_VISCOSITY = 1.81e-5
MU_GLASS = 0.35
MU_BOARD = 0.45

CAM_DEPTH = 0.15        # camera sits this far below the glass, m
COVER_Z = None          # if set, coverage only counts books whose centre is this close to the glass, m
LENS = 30.0
SENSOR_H = 24.0
FPS = 30


def part_kind(name):
    n = name.lower()
    if "head" in n:
        return "head"
    if "comb" in n:
        return "stem"
    if "striker" in n:
        return "striker"
    if "staple" in n:
        return "staple"
    return "cover"


# --------------------------------------------------------------------------
# Asset: one closed matchbook, kept as a collection for instancing
# --------------------------------------------------------------------------
def build_asset(tip):
    sc, cams, _ = mb.build("closed", tip)
    studio = bpy.data.collections["Studio"]
    for ob in list(studio.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.collections.remove(studio)
    asset = bpy.data.collections["Matchbook30"]
    return sc, asset


def mesh_mass_props(asset):
    """Mass, COM and inertia (about COM, in the asset frame) from every part's
    closed evaluated mesh and its material density. Also returns hull points."""
    dg = bpy.context.evaluated_depsgraph_get()
    M = 0.0
    S1 = np.zeros(3)
    S2 = np.zeros((3, 3))  # second moment  sum m * r r^T
    pts = []
    parts = {}
    for ob in asset.all_objects:
        if ob.type not in {"MESH", "CURVE"}:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        rho = DENSITY[part_kind(ob.name)]
        vol = 0.0
        s1 = np.zeros(3)
        s2 = np.zeros((3, 3))
        for f in bm.faces:
            a, b, c = (np.array(mw @ v.co) for v in f.verts)
            v6 = np.dot(a, np.cross(b, c))          # 6 x signed tet volume (origin apex)
            vol += v6 / 6.0
            s1 += v6 / 24.0 * (a + b + c)
            # second moment of tet (0,a,b,c): v/20 * (sum xx^T + (sum x)(sum x)^T)
            ssum = a + b + c
            s2 += v6 / 120.0 * (np.outer(a, a) + np.outer(b, b) + np.outer(c, c) + np.outer(ssum, ssum))
        pts.extend([tuple(mw @ v.co) for v in bm.verts])
        bm.free()
        ev.to_mesh_clear()
        if vol < 0:
            vol, s1, s2 = -vol, -s1, -s2
        m = rho * vol
        kind = part_kind(ob.name)
        parts[kind] = parts.get(kind, 0.0) + m
        M += m
        S1 += rho * s1
        S2 += rho * s2
    com = S1 / M
    C = S2 - M * np.outer(com, com)                 # covariance about COM
    I = np.trace(C) * np.eye(3) - C                 # inertia tensor
    return M, com, I, np.array(pts), parts


def hull_points(pts, com):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    keep = {v for v in res["geom"] if isinstance(v, bmesh.types.BMVert)}
    out = np.array([tuple(v.co) for v in bm.verts if v in keep])
    bm.free()
    return out - com  # body frame origin = COM


# --------------------------------------------------------------------------
# MuJoCo model
# --------------------------------------------------------------------------
def mjcf(n, hull, mass, I):
    vtx = " ".join(f"{v:.6f}" for v in hull.ravel())
    fi = f"{I[0,0]:.4e} {I[1,1]:.4e} {I[2,2]:.4e} {I[0,1]:.4e} {I[0,2]:.4e} {I[1,2]:.4e}"
    bodies = []
    for i in range(n):
        bodies.append(f"""
    <body name="mb{i}" pos="{50 + i} 0 1">
      <freejoint/>
      <inertial pos="0 0 0" mass="{mass:.6f}" fullinertia="{fi}"/>
      <geom type="mesh" mesh="hull" class="book"/>
    </body>""")
    return f"""<mujoco model="matchbook_drop">
  <option timestep="0.0004" gravity="0 0 -9.81" density="{AIR_DENSITY}" viscosity="{AIR_VISCOSITY}"
          integrator="implicitfast" cone="elliptic" impratio="10" noslip_iterations="3"/>
  <asset><mesh name="hull" vertex="{vtx}"/></asset>
  <default>
    <default class="book">
      <geom condim="4" friction="{MU_BOARD} 0.004 0.0001" solref="0.003 0.7" solimp="0.95 0.99 0.0005"
            fluidshape="ellipsoid" group="1"/>
    </default>
  </default>
  <worldbody>
    <geom name="glass" type="plane" size="5 5 0.01" priority="1" condim="4"
          friction="{MU_GLASS} 0.004 0.0001" solref="0.003 0.7" solimp="0.95 0.99 0.0005"/>{''.join(bodies)}
  </worldbody>
</mujoco>"""


def random_quat(rnd):
    u1, u2, u3 = rnd.random(), rnd.random(), rnd.random()
    return (math.sqrt(1 - u1) * math.sin(2 * math.pi * u2), math.sqrt(1 - u1) * math.cos(2 * math.pi * u2),
            math.sqrt(u1) * math.sin(2 * math.pi * u3), math.sqrt(u1) * math.cos(2 * math.pi * u3))


def plan_drops(n, seed, frame_w, frame_h, duration, heights=(0.8, 1.8), spread=0.9):
    rnd = random.Random(seed)
    # targets: jittered grid covering the frame plus a margin so edges fill too
    cols, rows = 3, max(2, math.ceil(n / 3))
    tw, th = frame_w * spread, frame_h * spread
    cells = [((c + 0.5) / cols - 0.5, (r + 0.5) / rows - 0.5) for r in range(rows) for c in range(cols)]
    rnd.shuffle(cells)
    drops = []
    t_first, t_last = 0.15, duration
    for i in range(n):
        cx, cy = cells[i % len(cells)]
        tx = cx * tw + rnd.uniform(-0.35, 0.35) * tw / cols
        ty = cy * th + rnd.uniform(-0.35, 0.35) * th / rows
        t = t_first + (t_last - t_first) * (i / max(1, n - 1)) ** 1.15 + rnd.uniform(-0.08, 0.08)
        drops.append({
            "t": max(0.0, t),
            "target": (tx, ty),
            "z": rnd.uniform(*heights),
            "quat": random_quat(rnd),
            "w": tuple(rnd.gauss(0, 4.0) for _ in range(3)),          # rad/s, off a hand
            "v": (rnd.gauss(0, 0.08), rnd.gauss(0, 0.08), -rnd.uniform(0.0, 0.4)),
        })
    drops.sort(key=lambda d: d["t"])
    return drops


def set_body(m, d, i, pos, quat, v, w):
    j = m.jnt_qposadr[m.body_jntadr[i + 1]]
    dv = m.jnt_dofadr[m.body_jntadr[i + 1]]
    d.qpos[j:j + 3] = pos
    d.qpos[j + 3:j + 7] = quat
    # freejoint velocity: linear (world), angular (body frame)
    d.qvel[dv:dv + 3] = v
    d.qvel[dv + 3:dv + 6] = w


def park(m, d, i):
    set_body(m, d, i, (50.0 + 3 * i, 0.0, 1.0), (1, 0, 0, 0), (0, 0, 0), (0, 0, 0))


def simulate(xml, drops, release_xy, t_end, sample_hz, only=None):
    import mujoco
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    n = len(drops)
    for i in range(n):
        park(m, d, i)
    mujoco.mj_forward(m, d)
    released = [False] * n
    land_xy = [None] * n
    samples = []
    dt = m.opt.timestep
    steps = int(round(t_end / dt))
    every = max(1, int(round(1.0 / (sample_hz * dt))))
    for k in range(steps + 1):
        t = k * dt
        for i, dr in enumerate(drops):
            if only is not None and i != only:
                continue
            if not released[i] and t >= dr["t"]:
                x, y = release_xy[i]
                set_body(m, d, i, (x, y, dr["z"]), dr["quat"], dr["v"], dr["w"])
                released[i] = True
                mujoco.mj_forward(m, d)
        for i in range(n):
            if not released[i]:
                park(m, d, i)
            elif land_xy[i] is None:
                p = d.xpos[i + 1]
                if p[2] < 0.03:
                    land_xy[i] = (p[0], p[1], t)
        if k % every == 0:
            samples.append((t, d.xpos[1:n + 1].copy(), d.xquat[1:n + 1].copy(), list(released)))
        mujoco.mj_step(m, d)
    ke = 0.5 * float(np.sum(d.qvel ** 2))
    return samples, land_xy, ke


def hull2d(pts):
    """Counter-clockwise 2D convex hull (monotone chain)."""
    pts = sorted(map(tuple, np.round(pts, 7)))
    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) -
                                     (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out
    lo, up = half(pts), half(reversed(pts))
    return np.array(lo[:-1] + up[:-1])


def coverage(hull, pos, quat, frame_w, frame_h, grid=120):
    """Fraction of the camera frame (on the glass) hidden by books, from below."""
    gx, gy = np.meshgrid(np.linspace(-frame_w / 2, frame_w / 2, grid),
                         np.linspace(-frame_h / 2, frame_h / 2, int(grid * frame_h / frame_w)))
    P = np.stack([gx.ravel(), gy.ravel()], 1)
    hit = np.zeros(len(P), bool)
    for p, q in zip(pos, quat):
        if COVER_Z is not None and p[2] > COVER_Z:
            continue
        R = np.array(Quaternion(q).to_matrix())
        w = hull @ R.T + p
        # perspective from the camera below: scale xy by depth ratio
        k = CAM_DEPTH / (CAM_DEPTH + np.maximum(w[:, 2], 0))
        xy = w[:, :2] * k[:, None]
        H = hull2d(xy)
        inside = np.ones(len(P), bool)
        for i in range(len(H)):
            a, b = H[i], H[(i + 1) % len(H)]
            inside &= (b[0] - a[0]) * (P[:, 1] - a[1]) - (b[1] - a[1]) * (P[:, 0] - a[0]) >= 0
        hit |= inside
    return hit.mean(), P[~hit], P[hit]


def solve_releases(xml, drops):
    """Run each book alone, measure its air drift, and aim so it lands on target."""
    rel = [dr["target"] for dr in drops]
    for it in range(2):
        for i, dr in enumerate(drops):
            solo = [dict(dr, t=0.0) if j == i else dict(dr, t=1e9) for j, dr in enumerate(drops)]
            _, land, _ = simulate(xml, solo, rel, t_end=2.2, sample_hz=10, only=i)
            if land[i] is None:
                continue
            ex, ey = land[i][0] - dr["target"][0], land[i][1] - dr["target"][1]
            rel[i] = (rel[i][0] - ex, rel[i][1] - ey)
    return rel


# --------------------------------------------------------------------------
# Blender scene
# --------------------------------------------------------------------------
def make_scene(sc, asset, com, samples, n, res, aspect):
    # hide the source asset; instances still render
    lc = bpy.context.view_layer.layer_collection.children[asset.name]
    lc.exclude = True
    asset.instance_offset = Vector(com)  # instance origin = body COM

    drop = bpy.data.collections.new("Drop")
    sc.collection.children.link(drop)
    empties = []
    for i in range(n):
        e = bpy.data.objects.new(f"Matchbook_{i + 1:02d}", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = asset
        e.rotation_mode = "QUATERNION"
        e.empty_display_size = 0.02
        drop.objects.link(e)
        empties.append(e)

    # bake keys: location, quaternion, and render visibility from release
    frames = np.array([s[0] * FPS + 1 for s in samples])
    for i, e in enumerate(empties):
        e.animation_data_create()
        act = bpy.data.actions.new(e.name + "_Drop")
        e.animation_data.action = act
        pos = np.array([s[1][i] for s in samples])
        quat = np.array([s[2][i] for s in samples])
        rel = np.array([s[3][i] for s in samples])
        # keep quaternion sign continuous so interpolation never flips
        for k in range(1, len(quat)):
            if np.dot(quat[k], quat[k - 1]) < 0:
                quat[k] = -quat[k]
        first = int(np.argmax(rel)) if rel.any() else len(rel) - 1
        # hold the release pose from frame 0 so nothing evaluates before the first key
        # (otherwise motion blur at the reveal frame smears back to the origin)
        frames_i = np.concatenate([[0.0], frames[first:]])
        pos = np.concatenate([pos[first:first + 1], pos[first:]])
        quat = np.concatenate([quat[first:first + 1], quat[first:]])
        keep = slice(None)
        curves = [("location", c, pos[keep, c]) for c in range(3)] + \
                 [("rotation_quaternion", c, quat[keep, c]) for c in range(4)]
        for path, idx, vals in curves:
            fc = _fcurve(act, e, path, idx)
            fc.keyframe_points.add(len(vals))
            co = np.empty(2 * len(vals))
            co[0::2] = frames_i
            co[1::2] = vals
            fc.keyframe_points.foreach_set("co", co)
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.update()
        # invisible until its release sample
        f_rel = frames[first]
        for prop in ("hide_render", "hide_viewport"):
            setattr(e, prop, True)
            e.keyframe_insert(prop, frame=1)
            setattr(e, prop, False)
            e.keyframe_insert(prop, frame=max(1.0, f_rel))
        if f_rel <= 1:
            e.hide_render = e.hide_viewport = False
    sc.frame_start = 1
    sc.frame_end = int(frames[-1])
    sc.render.fps = FPS

    # invisible glass floor (reference only: the sim already happened)
    bpy.ops.mesh.primitive_plane_add(size=0.6, location=(0, 0, 0))
    gl = bpy.context.active_object
    gl.name = "GlassFloor_Collider_REF"
    gl.hide_render = True
    gl.display_type = "WIRE"
    for c in gl.users_collection:
        c.objects.unlink(gl)
    drop.objects.link(gl)

    # camera under the glass, looking up
    cd = bpy.data.cameras.new("FloorCam")
    cd.lens = LENS
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = SENSOR_H
    cd.clip_start = 0.01
    cd.clip_end = 20
    cd.dof.use_dof = True
    cd.dof.focus_distance = CAM_DEPTH + 0.008
    cd.dof.aperture_fstop = 5.6
    cam = bpy.data.objects.new("FloorCam", cd)
    cam.location = (0, 0, -CAM_DEPTH)
    cam.rotation_euler = (math.pi, 0, 0)   # look +Z
    drop.objects.link(cam)
    sc.camera = cam

    # light: soft sources below the glass (camera side) plus a high backlight
    def area(name, loc, target, power, size):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = power
        ld.size = size
        ob = bpy.data.objects.new(name, ld)
        ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        ob.visible_camera = False
        drop.objects.link(ob)
        return ob
    area("Under_Key", (-0.35, -0.25, -0.18), (0, 0, 0.02), 7.0, 0.45)
    area("Under_Fill", (0.40, 0.20, -0.22), (0, 0, 0.02), 2.5, 0.6)
    area("Top_Back", (0.2, 0.4, 3.0), (0, 0, 0), 600.0, 1.5)

    world = sc.world
    world.node_tree.nodes["Background"].inputs["Color"].default_value = mb.hexc("#CFCAC2")
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55

    mb.render_settings(sc, res, 32)
    sc.render.resolution_x = res
    sc.render.resolution_y = int(round(res / aspect))
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return empties, cam


def _fcurve(act, ob, path, idx):
    try:
        return act.fcurves.new(path, index=idx)
    except (AttributeError, TypeError):
        # Blender 5 layered actions: go through a channelbag for this object's slot
        slot = act.slots.new(id_type="OBJECT", name=ob.name) if not act.slots else act.slots[0]
        ob.animation_data.action_slot = slot
        if not act.layers:
            act.layers.new("Layer").strips.new(type="KEYFRAME")
        strip = act.layers[0].strips[0]
        cb = strip.channelbag(slot, ensure=True)
        return cb.fcurves.new(path, index=idx)


# --------------------------------------------------------------------------
def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--count", type=int, default=20)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--tip", default="Red PMS 032")
    ap.add_argument("--drop-window", type=float, default=2.6, help="seconds over which books are released")
    ap.add_argument("--length", type=float, default=6.0, help="clip length, s")
    ap.add_argument("--aspect", type=float, default=0.8, help="width / height (0.8 = 4:5 portrait)")
    ap.add_argument("--res", type=int, default=1080, help="render width, px")
    ap.add_argument("--render-stills", default="")
    ap.add_argument("--still-dir", default="")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--heights", type=lambda v: tuple(float(x) for x in v.split(",")), default=(0.8, 1.8),
                    help="release height range above the glass, m")
    ap.add_argument("--spread", type=float, default=0.9, help="landing targets span this fraction of the frame")
    ap.add_argument("--cam-depth", type=float, default=0.15, help="camera distance below the glass, m")
    ap.add_argument("--refine", type=int, default=0, help="re-aim passes toward gaps")
    ap.add_argument("--search", type=int, default=1, help="try this many seeds, keep best coverage")
    ap.add_argument("--cover-z", type=float, default=None,
                    help="score coverage only with books resting within this height of the glass, m (e.g. 0.012)")
    a = ap.parse_args(argv)

    global CAM_DEPTH, COVER_Z
    CAM_DEPTH = a.cam_depth
    COVER_Z = a.cover_z
    sc, asset = build_asset(a.tip)
    mass, com, I, pts, parts = mesh_mass_props(asset)
    print(f"matchbook mass {mass * 1000:.2f} g  parts(g): " +
          ", ".join(f"{k} {v * 1000:.2f}" for k, v in parts.items()))
    print("COM (mm, asset frame):", np.round(com * 1000, 2))
    hull = hull_points(pts, com)

    frame_h = CAM_DEPTH * SENSOR_H / LENS
    frame_w = frame_h * a.aspect
    print(f"floor frame {frame_w * 100:.1f} x {frame_h * 100:.1f} cm")
    xml = mjcf(a.count, hull, mass, I)
    best = None
    for seed in range(a.seed, a.seed + a.search):
        drops = plan_drops(a.count, seed, frame_w, frame_h, a.drop_window, a.heights, a.spread)
        rel = solve_releases(xml, drops)
        samples, land, ke = simulate(xml, drops, rel, t_end=a.length, sample_hz=FPS * 2)
        cov = coverage(hull, samples[-1][1], samples[-1][2], frame_w, frame_h)[0]
        if COVER_Z is not None:
            # glass-layer coverage, minus a heavy penalty for any hole through the whole pile
            COVER_Z, cz = None, COVER_Z
            full = coverage(hull, samples[-1][1], samples[-1][2], frame_w, frame_h)[0]
            COVER_Z = cz
            print(f"seed {seed}: glass layer {cov * 100:.1f}%, whole pile {full * 100:.2f}%", flush=True)
            cov = cov - 4.0 * (1.0 - full)
        if best is None or cov > best[0]:
            best = (cov, seed, drops, rel, samples, land, ke)
    cov, a.seed, drops, rel, samples, land, ke = best
    print(f"using seed {a.seed}: covered {cov * 100:.1f}%")
    # refine: re-aim books that ended outside the frame at the biggest gaps
    rnd = random.Random(a.seed)
    best_drops = drops
    for it in range(a.refine):
        c, gaps, covered = coverage(hull, samples[-1][1], samples[-1][2], frame_w, frame_h)
        if len(gaps) == 0:
            break
        final = samples[-1][1]
        out = [i for i in range(a.count)
               if abs(final[i][0]) > frame_w / 2 * 0.9 or abs(final[i][1]) > frame_h / 2 * 0.9]
        if not out:
            out = list(range(a.count))[-3:]
        trial = [dict(d) for d in drops]
        free = gaps.copy()
        for i in sorted(out, key=lambda j: trial[j]["t"])[-6:]:
            if len(free) == 0:
                break
            # gap point farthest from any covered point = centre of the largest hole
            if len(covered):
                dist = np.min(np.linalg.norm(free[:, None, :] - covered[None, ::7, :], axis=2), axis=1)
                g = free[int(np.argmax(dist))]
            else:
                g = free[rnd.randrange(len(free))]
            trial[i]["target"] = (float(g[0]), float(g[1]))
            free = free[np.linalg.norm(free - g, axis=1) > 0.03]
        rel2 = solve_releases(xml, trial)
        s2, l2, k2 = simulate(xml, trial, rel2, t_end=a.length, sample_hz=FPS * 2)
        c2 = coverage(hull, s2[-1][1], s2[-1][2], frame_w, frame_h)[0]
        print(f"refine {it + 1}: covered {c2 * 100:.1f}% (was {cov * 100:.1f}%)", flush=True)
        if c2 > cov:
            cov, drops, rel, samples, land, ke = c2, trial, rel2, s2, l2, k2
    miss = [math.hypot(l[0] - dr["target"][0], l[1] - dr["target"][1]) for l, dr in zip(land, drops) if l]
    for i, (l, dr) in enumerate(zip(land, drops)):
        if l:
            drift = math.hypot(rel[i][0] - dr["target"][0], rel[i][1] - dr["target"][1])
            tf = l[2] - dr["t"]
            print(f"  book {i:2d}: drop {dr['z']:.2f} m, fall {tf:.2f} s "
                  f"(vacuum {math.sqrt(2 * dr['z'] / 9.81):.2f} s), air drift {drift * 100:.1f} cm")
    print(f"landed {sum(l is not None for l in land)}/{a.count}; first-touch miss vs target "
          f"median {np.median(miss) * 100:.1f} cm; final kinetic proxy {ke:.2e}")
    in_frame = sum(abs(p[0]) < frame_w / 2 and abs(p[1]) < frame_h / 2 for p in samples[-1][1])
    print(f"books resting inside frame: {in_frame}/{a.count}")

    empties, cam = make_scene(sc, asset, com, samples, a.count, a.res, a.aspect)
    sc.cycles.samples = a.samples
    sc["sim"] = {"engine": "MuJoCo", "mass_g": float(mass * 1000), "seed": a.seed, "count": a.count}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    print("saved", a.out)

    if a.render_stills:
        od = a.still_dir or os.path.join(os.path.dirname(os.path.abspath(a.out)), "stills")
        os.makedirs(od, exist_ok=True)
        for f in [int(x) for x in a.render_stills.split(",")]:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(od, f"f{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print("rendered frame", f, flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
