"""Add a few late matchbooks to an existing drop, aimed at the gaps it leaves.

The first N books keep v02's plan exactly (same seed, window and heights), so
their fall is identical until the extra books arrive. Extra books are released
after the last original book, each aimed at the biggest remaining gap: first
holes through the whole pile (where the roof shows), then gaps in the layer of
books lying on the glass. Several variants of the extra drops are simulated and
the one leaving the fewest holes is kept, then the normal sim script builds the
Blender scene.

    python add_books_drop.py -- --out Drop_v06/Drop_v06_sim.blend --base-count 40 --extra 5 \
        --seed 4 --aspect 0.77 --drop-window 3.4 --length 7
"""
import argparse
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_matchbook_drop as sim  # noqa: E402


def pick_targets(hull, final_pos, final_quat, frame_w, frame_h, k, rnd):
    """k landing targets in the biggest gaps: whole-pile holes first, then glass-layer gaps."""
    sim.COVER_Z = None
    _, holes, covered = sim.coverage(hull, final_pos, final_quat, frame_w, frame_h)
    sim.COVER_Z = 0.012
    _, low_gaps, low_cov = sim.coverage(hull, final_pos, final_quat, frame_w, frame_h)
    sim.COVER_Z = None
    targets = []
    for gaps, cov in ((holes, covered), (low_gaps, low_cov)):
        free = gaps.copy()
        while len(targets) < k and len(free):
            if len(cov):
                dist = np.min(np.linalg.norm(free[:, None, :] - cov[None, ::5, :], axis=2), axis=1)
                g = free[int(np.argmax(dist + 0.002 * np.array([rnd.random() for _ in range(len(free))])))]
            else:
                g = free[rnd.randrange(len(free))]
            targets.append((float(g[0]), float(g[1])))
            free = free[np.linalg.norm(free - g, axis=1) > 0.035]
    while len(targets) < k:  # frame already full: spread over the middle
        targets.append((rnd.uniform(-0.3, 0.3) * frame_w, rnd.uniform(-0.3, 0.3) * frame_h))
    return targets


def extra_drops(targets, t0, gap, heights, rnd):
    out = []
    for j, (tx, ty) in enumerate(targets):
        out.append({
            "t": t0 + gap * j + rnd.uniform(-0.04, 0.04),
            "target": (tx, ty),
            "z": rnd.uniform(*heights),
            "quat": sim.random_quat(rnd),
            "w": tuple(rnd.gauss(0, 4.0) for _ in range(3)),
            "v": (rnd.gauss(0, 0.08), rnd.gauss(0, 0.08), -rnd.uniform(0.0, 0.4)),
        })
    return out


def score(hull, samples, frame_w, frame_h):
    pos, quat = samples[-1][1], samples[-1][2]
    sim.COVER_Z = None
    full = sim.coverage(hull, pos, quat, frame_w, frame_h)[0]
    sim.COVER_Z = 0.012
    low = sim.coverage(hull, pos, quat, frame_w, frame_h)[0]
    sim.COVER_Z = None
    return full, low


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--base-count", type=int, default=40)
    ap.add_argument("--extra", type=int, default=5)
    ap.add_argument("--seed", type=int, default=4)
    ap.add_argument("--aspect", type=float, default=0.77)
    ap.add_argument("--drop-window", type=float, default=3.4)
    ap.add_argument("--length", type=float, default=7.0)
    ap.add_argument("--extra-gap", type=float, default=0.16, help="seconds between extra releases")
    ap.add_argument("--variants", type=int, default=6, help="extra-drop variants to try")
    ap.add_argument("--variant-seed", type=int, default=1000, help="first random seed for the variants")
    ap.add_argument("--polish", type=int, default=0,
                    help="then re-aim only the last extra book at the remaining holes, trying this many times")
    a, rest = ap.parse_known_args(argv)

    heights = (0.8, 1.8)
    frame_h = sim.CAM_DEPTH * sim.SENSOR_H / sim.LENS
    frame_w = frame_h * a.aspect
    sc, asset = sim.build_asset("Red PMS 032")
    mass, com, I, pts, parts = sim.mesh_mass_props(asset)
    hull = sim.hull_points(pts, com)

    base = sim.plan_drops(a.base_count, a.seed, frame_w, frame_h, a.drop_window, heights, 0.9)
    xml0 = sim.mjcf(a.base_count, hull, mass, I)
    rel0 = sim.solve_releases(xml0, base)
    s0, _, _ = sim.simulate(xml0, base, rel0, t_end=a.length, sample_hz=sim.FPS * 2)
    full0, low0 = score(hull, s0, frame_w, frame_h)
    print(f"base {a.base_count}: whole pile {full0 * 100:.2f}%, glass layer {low0 * 100:.1f}%", flush=True)

    n = a.base_count + a.extra
    xml = sim.mjcf(n, hull, mass, I)
    t0 = max(d["t"] for d in base) + 0.15
    best = None
    for v in range(a.variants):
        rnd = random.Random(a.variant_seed + v)
        targets = pick_targets(hull, s0[-1][1], s0[-1][2], frame_w, frame_h, a.extra, rnd)
        drops = base + extra_drops(targets, t0, a.extra_gap, heights, rnd)
        rel = sim.solve_releases(xml, drops)
        s, _, _ = sim.simulate(xml, drops, rel, t_end=a.length, sample_hz=sim.FPS * 2)
        full, low = score(hull, s, frame_w, frame_h)
        print(f"variant {v}: whole pile {full * 100:.2f}%, glass layer {low * 100:.1f}%", flush=True)
        key = (round(full, 4), low)
        if best is None or key > best[0]:
            best = (key, drops)
        if full >= 0.99995:  # no holes left
            break
    print(f"using whole pile {best[0][0] * 100:.2f}%, glass layer {best[0][1] * 100:.1f}%", flush=True)

    chosen = best[1]
    if a.polish and best[0][0] < 0.99995:
        # holes left by everything except the last extra book
        held = [dict(d) for d in chosen]
        held[-1]["t"] = 1e9
        relh = sim.solve_releases(xml, held[:-1] + [dict(chosen[-1])])
        sh, _, _ = sim.simulate(xml, held, relh, t_end=a.length, sample_hz=sim.FPS * 2)
        last_t = chosen[-1]["t"]
        for p_ in range(a.polish):
            rnd = random.Random(5000 + p_)
            tgt = pick_targets(hull, sh[-1][1], sh[-1][2], frame_w, frame_h, 1, rnd)
            drops = chosen[:-1] + extra_drops(tgt, last_t, 0.0, heights, rnd)
            rel = sim.solve_releases(xml, drops)
            s, _, _ = sim.simulate(xml, drops, rel, t_end=a.length, sample_hz=sim.FPS * 2)
            full, low = score(hull, s, frame_w, frame_h)
            print(f"polish {p_}: whole pile {full * 100:.2f}%, glass layer {low * 100:.1f}%", flush=True)
            if (round(full, 4), low) > best[0]:
                best = ((round(full, 4), low), drops)
            if full >= 0.99995:
                break
        chosen = best[1]
        print(f"after polish: whole pile {best[0][0] * 100:.2f}%, glass layer {best[0][1] * 100:.1f}%", flush=True)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=False)  # sim.main() rebuilds the asset from scratch
    sim.plan_drops = lambda *args, **kw: [dict(d) for d in chosen]
    sys.argv = [sys.argv[0], "--", "--out", a.out, "--count", str(n), "--seed", str(a.seed),
                "--aspect", str(a.aspect), "--drop-window", str(a.drop_window),
                "--length", str(a.length)] + rest
    sim.main()


if __name__ == "__main__":
    main()
