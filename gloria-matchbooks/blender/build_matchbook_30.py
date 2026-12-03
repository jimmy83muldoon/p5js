"""
30-strike specialty matchbook: procedural model for Blender 5.x

Builds a real-scale (metres) 30-strike paper matchbook:
  - one continuous folded cover strip (flap, back, saddle, front) with
    UVs laid out exactly as the flat printed cover
  - two die-cut card combs of 15 matches each, with dipped heads
  - a back striker pad and a wire staple (crown on the flap, clinch on the back)
  - studio lighting and audit cameras

Run inside Blender, or headless with the `bpy` module:
    python build_matchbook_30.py --out Matchbook30_v01.blend [--state closed|open|half] [--audit-texture]

Every dimension is a named constant in mm below. Values marked SOURCED come
from vendor listings; ESTIMATE values should be checked against a physical sample.
"""

import argparse
import math
import random
import sys

import bpy  # must load before bmesh when run as a Python module
import bmesh
from mathutils import Matrix, Vector

# --------------------------------------------------------------------------
# Dimensions (mm)
# --------------------------------------------------------------------------
W = 53.975          # closed width, 2-1/8"                      SOURCED
H = 47.625          # closed height, 1-7/8"                     SOURCED
FLAP = 9.525        # tuck flap height, 3/8"                     ESTIMATE (industry standard dieline)
C = 0.45            # cover caliper, ~18 pt board               ESTIMATE (vendors quote 14-18 pt)
TS = 0.80           # match stem board thickness                ESTIMATE
COMB_GAP = 0.25     # gap between the two combs                 ESTIMATE
STEMS_PER_ROW = 15  # two rows of 15                            SOURCED
COMB_INSET = 1.0    # comb side inset from cover edge           ESTIMATE
STEM_W = 3.0        # stem width (slit = pitch - STEM_W)        ESTIMATE
COMB_BASE_TOP = 8.6 # height of the solid comb base (under flap) ESTIMATE
REAR_TIP = H - C - 0.9   # top of rear-row heads                ESTIMATE
FRONT_DROP = 6.0    # front row sits lower so its heads clear the rear heads  ESTIMATE, check sample
HEAD_H = 5.0        # head height                               ESTIMATE
HEAD_W = 3.15       # head width, a hair wider than the 3.0 stem; pitch is 3.47 so neighbours never touch     ESTIMATE
HEAD_T = 2.1        # head thickness (book-match heads are flattish) ESTIMATE
ROW_CLEAR = 1.5     # stem-centre spacing between rows at the heads ESTIMATE
STRIKER_Z0 = 11.0   # striker bottom on back panel              ESTIMATE
STRIKER_H = 6.35    # striker height, 1/4"                      ESTIMATE
STRIKER_MARGIN = 2.5
STRIKER_T = 0.10    # grit layer thickness                      ESTIMATE
STAPLE_Z = FLAP * 0.5
STAPLE_CROWN = 12.7 # 1/2" crown                                ESTIMATE
STAPLE_WIRE_W = 0.75
STAPLE_WIRE_T = 0.45
STAPLE_CLINCH = 3.6 # each clinched leg on the back             ESTIMATE
R_TOP = 0.7         # fold radius at saddle folds               ESTIMATE

TIP_COLOURS = {     # promotionalmatches tip palette (names SOURCED, RGB approximations)
    "Red PMS 032": (0.937, 0.169, 0.176),
    "Black": (0.03, 0.03, 0.03),
    "Burgundy": (0.45, 0.08, 0.14),
    "Dark Blue": (0.07, 0.12, 0.35),
    "Dark Brown": (0.25, 0.14, 0.08),
    "Dark Green": (0.05, 0.25, 0.14),
    "Dark Pink": (0.82, 0.22, 0.47),
    "Lavender": (0.70, 0.60, 0.85),
    "Light Blue (Cyan)": (0.0, 0.65, 0.88),
    "Light Green": (0.55, 0.80, 0.35),
    "Orange": (0.98, 0.45, 0.10),
    "Purple": (0.38, 0.17, 0.55),
    "Rust": (0.62, 0.24, 0.11),
    "White": (0.93, 0.92, 0.89),
    "Yellow": (0.98, 0.84, 0.12),
}

MM = 0.001  # build in mm, store in metres


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin(rgb):
    return tuple(srgb_to_lin(v) for v in rgb) + (1.0,)


def hexc(h):
    h = h.lstrip("#")
    return lin(tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


# --------------------------------------------------------------------------
# Cover profile (side view, y = depth toward the front, z = height)
# --------------------------------------------------------------------------
def fillet_polyline(pts, radii, seg=10):
    """pts: list of (y,z); radii: per point (ignored at ends)."""
    out = [Vector(pts[0])]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[i + 1])
        r = radii[i]
        a = (p1 - p0).normalized()
        b = (p2 - p1).normalized()
        cross = a.x * b.y - a.y * b.x
        dot = max(-1.0, min(1.0, a.dot(b)))
        theta = math.acos(dot)
        if r <= 0 or theta < 1e-4:
            out.append(p1)
            continue
        t = r * math.tan(theta / 2)
        s = p1 - a * t
        n = Vector((-a.y, a.x)) if cross > 0 else Vector((a.y, -a.x))
        centre = s + n * r
        v0 = s - centre
        ang0 = math.atan2(v0.y, v0.x)
        sweep = theta if cross > 0 else -theta
        for k in range(seg + 1):
            ang = ang0 + sweep * k / seg
            out.append(centre + Vector((math.cos(ang), math.sin(ang))) * r)
    out.append(Vector(pts[-1]))
    # drop near-duplicates
    clean = [out[0]]
    for p in out[1:]:
        if (p - clean[-1]).length > 1e-5:
            clean.append(p)
    return clean


def cover_layout():
    """Depth positions of each layer, derived from the stack-up."""
    y_back = C / 2
    rear_c = C + 0.10 + TS / 2                 # rear comb base, flat on the back cover
    front_c = rear_c + TS + COMB_GAP           # front comb base
    rear_top = C + 0.12 + HEAD_T / 2           # rear stem centre at the head
    front_top = rear_top + ROW_CLEAR           # front stem centre at the head
    y_front_bot = front_c + TS / 2 + 0.10 + C / 2
    y_flap = y_front_bot + C
    y_front_top = front_top + HEAD_T / 2 + 0.15 + C / 2
    return dict(y_back=y_back, rear_c=rear_c, front_c=front_c, rear_top=rear_top,
                front_top=front_top, y_front_bot=y_front_bot, y_flap=y_flap, y_front_top=y_front_top)


def cover_profile(open_deg):
    L = cover_layout()
    zt = H - C / 2
    rb = (L["y_flap"] - L["y_back"]) / 2 * 0.999
    hinge = Vector((L["y_front_top"], zt))
    end_closed = Vector((L["y_front_bot"], 1.2))
    v = end_closed - hinge
    a = math.radians(open_deg)
    v_rot = Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a)))
    pts = [
        (L["y_flap"], FLAP),            # flap free edge
        (L["y_flap"], 0.0),             # bottom fold (front side)
        (L["y_back"], 0.0),             # bottom fold (back side)
        (L["y_back"], zt),              # back to saddle fold
        tuple(hinge),                   # saddle to front fold (hinge)
        tuple(hinge + v_rot),           # front panel free edge
    ]
    radii = [0, rb, rb, R_TOP, R_TOP if open_deg < 120 else 1.2, 0]
    return fillet_polyline(pts, radii, seg=14)


# --------------------------------------------------------------------------
# Scene helpers
# --------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.length_unit = "MILLIMETERS"
    return sc


def new_obj(name, mesh, coll=None):
    ob = bpy.data.objects.new(name, mesh)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def principled(name, base, rough, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = base
    p.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        p.inputs[k].default_value = v
    return m, nt, p


def add_bump(nt, p, scale, strength, detail=6.0, distortion=0.0, noise_type="FBM", dist=0.0005):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Distortion"].default_value = distortion
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = dist
    nt.links.new(n.outputs["Fac"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return n, b


# --------------------------------------------------------------------------
# Materials
# --------------------------------------------------------------------------
def make_materials(tip_name, cover_hex, stem_hex, audit_img):
    mats = {}

    # Outer printed cover: coated SBS board with UV gloss
    m, nt, p = principled("Cover_Print_UVGloss", hexc(cover_hex), 0.42,
                          **{"Coat Weight": 0.55, "Coat Roughness": 0.12, "Specular IOR Level": 0.5})
    add_bump(nt, p, 900.0, 0.08, dist=0.00005)          # paper fibre under gloss
    if audit_img is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = audit_img
        uv = nt.nodes.new("ShaderNodeUVMap")
        nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    mats["print"] = m

    # Inside of cover: unprinted, uncoated face of the board
    m, nt, p = principled("Cover_Inside_Unprinted", hexc("#EAE6DD"), 0.85, **{"Sheen Weight": 0.15})
    add_bump(nt, p, 700.0, 0.12, dist=0.00008)
    mats["inside"] = m

    # Cut edge / board core (white SBS core, slightly darker and fibrous)
    m, nt, p = principled("Cover_CutEdge_Core", hexc("#D9D3C6"), 0.92)
    add_bump(nt, p, 2500.0, 0.25, dist=0.00005)
    mats["edge"] = m

    # Match stems: die-cut paperboard
    m, nt, p = principled("Stem_Card", hexc(stem_hex), 0.82, **{"Sheen Weight": 0.1})
    add_bump(nt, p, 1200.0, 0.15, dist=0.00005)
    mats["stem"] = m

    # Match heads: dyed chlorate/sulfur/glass composition, satin and sandy
    rgb = TIP_COLOURS[tip_name]
    m, nt, p = principled("Head_" + tip_name.replace(" ", "_"), lin(rgb), 0.68,
                          **{"Subsurface Weight": 0.03, "Specular IOR Level": 0.45})
    # per-object value jitter
    info = nt.nodes.new("ShaderNodeObjectInfo")
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Color"].default_value = lin(rgb)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.90
    mr.inputs["To Max"].default_value = 1.06
    nt.links.new(info.outputs["Random"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], hsv.inputs["Value"])
    nt.links.new(hsv.outputs["Color"], p.inputs["Base Color"])
    add_bump(nt, p, 900.0, 0.5, detail=8.0, dist=0.00015)
    mats["head"] = m

    # Striker: red phosphorus + powdered glass + binder
    m, nt, p = principled("Striker_RedPhosphorus", hexc("#3A2620"), 0.95)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 6000.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hexc("#5B4A42")      # glass grit specks
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = hexc("#33221D")
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    add_bump(nt, p, 5000.0, 0.6, detail=10.0, dist=0.0001)
    mats["striker"] = m

    # Staple: zinc-plated (galvanised) steel wire
    m, nt, p = principled("Staple_ZincPlated", hexc("#C9CDD1"), 0.26,
                          **{"Metallic": 1.0, "Anisotropic": 0.5})
    add_bump(nt, p, 3000.0, 0.05, dist=0.00002)
    mats["staple"] = m

    # Backdrop
    m, nt, p = principled("Backdrop_Paper", hexc("#8E8A84"), 0.9)
    mats["backdrop"] = m
    return mats


def fold_positions():
    """Fold lines as arc length (mm) from the flap edge, measured on the closed profile."""
    prof = cover_profile(0)
    s = [0.0]
    for i in range(1, len(prof)):
        s.append(s[-1] + (prof[i] - prof[i - 1]).length)
    L = cover_layout()
    zt = H - C / 2
    corners = {"bf": Vector((L["y_flap"], 0.0)), "bb": Vector((L["y_back"], 0.0)),
               "tb": Vector((L["y_back"], zt)), "tf": Vector((L["y_front_top"], zt))}
    near = {k: s[min(range(len(prof)), key=lambda i: (prof[i] - c).length)] for k, c in corners.items()}
    return {"bottom": (near["bf"] + near["bb"]) / 2, "top_back": near["tb"],
            "top_front": near["tf"], "total": s[-1]}


def make_audit_image():
    """Flat-cover UV test texture: each panel a distinct tint plus a 5 mm grid."""
    import numpy as np
    prof = cover_profile(0)
    seglen = [(prof[i + 1] - prof[i]).length for i in range(len(prof) - 1)]
    total = sum(seglen)
    res_u, res_v = 540, int(540 * total / W)
    img = bpy.data.images.new("AuditCover", res_u, res_v, alpha=False)
    arr = np.zeros((res_v, res_u, 4), dtype=np.float32)
    arr[..., 3] = 1
    # panel boundaries along the strip: the same arc-length folds the dieline uses
    f = fold_positions()
    b_flap, b_back, b_sad = f["bottom"], f["top_back"], f["top_front"]
    tints = [((0, b_flap), (0.95, 0.55, 0.2)), ((b_flap, b_back), (0.3, 0.55, 0.95)),
             ((b_back, b_sad), (0.9, 0.9, 0.2)), ((b_sad, total), (0.35, 0.8, 0.45))]
    vv = (np.arange(res_v) + 0.5) / res_v * total
    uu = (np.arange(res_u) + 0.5) / res_u * W
    for (a, b), col in tints:
        rows = (vv >= a) & (vv < b)
        arr[rows, :, 0:3] = col
    grid = ((np.abs((vv[:, None] % 5) - 2.5) > 2.35) | (np.abs((uu[None, :] % 5) - 2.5) > 2.35))
    arr[grid, 0:3] *= 0.55
    # image rows go bottom-up; v=0 is the flap edge, so flip
    img.pixels.foreach_set(arr[::-1].ravel() if False else arr.ravel())
    img.pack()
    return img


# --------------------------------------------------------------------------
# Geometry builders
# --------------------------------------------------------------------------
def build_cover(mats, open_deg, coll):
    prof = cover_profile(open_deg)
    lengths = [0.0]
    for i in range(1, len(prof)):
        lengths.append(lengths[-1] + (prof[i] - prof[i - 1]).length)
    total = lengths[-1]
    nx = 12
    me = bpy.data.meshes.new("Cover")
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = []
    for i, p in enumerate(prof):
        row = []
        for j in range(nx + 1):
            x = -W / 2 + W * j / nx
            row.append(bm.verts.new((x * MM, p.x * MM, p.y * MM)))
        grid.append(row)
    for i in range(len(prof) - 1):
        for j in range(nx):
            f = bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
            uvs = [(j / nx, lengths[i] / total), ((j + 1) / nx, lengths[i] / total),
                   ((j + 1) / nx, lengths[i + 1] / total), (j / nx, lengths[i + 1] / total)]
            for loop, uv in zip(f.loops, uvs):
                loop[uvl].uv = uv
            f.smooth = True
    bm.normal_update()
    # make normals face outward: a back-panel face must point to -y
    back_face = min(bm.faces, key=lambda f: abs(f.calc_center_median().z - H * MM / 2) + f.calc_center_median().y * 10)
    if back_face.normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    ob = new_obj("Cover", me, coll)
    for k in ("print", "inside", "edge"):
        ob.data.materials.append(mats[k])
    sol = ob.modifiers.new("Caliper", "SOLIDIFY")
    sol.thickness = C * MM
    sol.offset = 0.0
    sol.use_rim = True
    sol.material_offset = 1
    sol.material_offset_rim = 2
    sol.use_even_offset = True
    ob["flat_cover_mm"] = (W, total)
    return ob, total


def comb_mesh(name, tip_z, y_centre, y_top, base_z0=0.6):
    pitch = (W - 2 * COMB_INSET) / STEMS_PER_ROW
    x0 = -W / 2 + COMB_INSET
    bm = bmesh.new()

    def box(xa, xb, za, zb):
        r = bmesh.ops.create_cube(bm, size=1.0)
        vs = r["verts"]
        for v in vs:
            v.co.x = (xa if v.co.x < 0 else xb) * MM
            v.co.z = (za if v.co.z < 0 else zb) * MM
            v.co.y = (y_centre + (TS / 2 if v.co.y > 0 else -TS / 2)) * MM
        return vs

    box(x0, x0 + pitch * STEMS_PER_ROW, base_z0, COMB_BASE_TOP)
    stem_top = tip_z - 1.1
    stems = []
    for i in range(STEMS_PER_ROW):
        cx = x0 + pitch * (i + 0.5)
        box(cx - STEM_W / 2, cx + STEM_W / 2, COMB_BASE_TOP - 0.01, stem_top)
        stems.append(cx)
    # lean: comb base lies flat, stems bend forward so heads clear their neighbours
    for v in bm.verts:
        z = v.co.z / MM
        if z > COMB_BASE_TOP:
            f = (z - COMB_BASE_TOP) / (stem_top - COMB_BASE_TOP)
            v.co.y += (y_top - y_centre) * f * MM
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me, stems, stem_top


def head_mesh(seed=0):
    """Dipped head: teardrop, with low-frequency lumps so no two dips match."""
    rnd = random.Random(1000 + seed)
    lumps = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(),
              rnd.uniform(0.015, 0.045)) for _ in range(5)]
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.5)
    for v in bm.verts:
        # teardrop: fuller at the top, tapering into the stem
        t = v.co.z + 0.5            # 0 bottom .. 1 top
        taper = 0.72 + 0.28 * math.sin(min(1.0, t * 1.25) * math.pi / 2)
        v.co.x *= taper
        v.co.y *= taper
        n = v.co.normalized() if v.co.length > 1e-6 else Vector((0, 0, 1))
        bump = sum(a * max(0.0, n.dot(d)) ** 3 for d, a in lumps)
        v.co += n * bump
    me = bpy.data.meshes.new(f"HeadShape_{seed}")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def build_combs(mats, coll, seed=7):
    rnd = random.Random(seed)
    L = cover_layout()
    hmeshes = [head_mesh(k) for k in range(6)]
    rows = [("Comb_Rear", REAR_TIP, L["rear_c"], L["rear_top"]),
            ("Comb_Front", REAR_TIP - FRONT_DROP, L["front_c"], L["front_top"])]
    heads = []
    for name, tip, yc, ytop in rows:
        me, stems, stem_top = comb_mesh(name, tip, yc, ytop)
        ob = new_obj(name, me, coll)
        ob.data.materials.append(mats["stem"])
        bev = ob.modifiers.new("EdgeSoften", "BEVEL")
        bev.width = 0.08 * MM
        bev.segments = 1
        for i, cx in enumerate(stems):
            h = new_obj(f"{name}_Head_{i + 1:02d}", rnd.choice(hmeshes), coll)
            sx = HEAD_W * (1 + rnd.uniform(-0.05, 0.05))
            sy = HEAD_T * (1 + rnd.uniform(-0.06, 0.06))
            sz = HEAD_H * (1 + rnd.uniform(-0.04, 0.04))
            h.scale = (sx * MM, sy * MM, sz * MM)
            h.location = ((cx + rnd.uniform(-0.08, 0.08)) * MM, ytop * MM, (tip - sz / 2) * MM)
            h.rotation_euler = (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.04, 0.04), rnd.uniform(-0.05, 0.05))
            h.parent = ob
            h.matrix_parent_inverse = ob.matrix_world.inverted()
            heads.append(h)
    for hm in hmeshes:
        hm.materials.clear()
        hm.materials.append(mats["head"])
    return heads


def build_striker(mats, coll):
    bm = bmesh.new()
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co.x = (W / 2 - STRIKER_MARGIN if v.co.x > 0 else -W / 2 + STRIKER_MARGIN) * MM
        v.co.z = (STRIKER_Z0 + STRIKER_H if v.co.z > 0 else STRIKER_Z0) * MM
        v.co.y = (-0.002 if v.co.y > 0 else -STRIKER_T) * MM
    me = bpy.data.meshes.new("Striker")
    bm.to_mesh(me)
    bm.free()
    ob = new_obj("Striker", me, coll)
    ob.data.materials.append(mats["striker"])
    return ob


def build_staple(mats, coll):
    L = cover_layout()
    y_front = L["y_flap"] + C / 2 + STAPLE_WIRE_T / 2      # crown sits on the flap
    y_back = -STAPLE_WIRE_T / 2                             # clinch sits on the back
    half = STAPLE_CROWN / 2
    pts = [
        (-half + STAPLE_CLINCH, y_back), (-half, y_back),   # left clinch
        (-half, y_front), (half, y_front),                  # legs + crown
        (half, y_back), (half - STAPLE_CLINCH, y_back),     # right clinch
    ]
    cu = bpy.data.curves.new("StapleWire", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts):
        p.co = (x * MM, y * MM, STAPLE_Z * MM, 1.0)
    # rectangular wire section
    prof = bpy.data.curves.new("StapleSection", "CURVE")
    prof.dimensions = "2D"
    s2 = prof.splines.new("POLY")
    s2.points.add(3)
    hw, ht = STAPLE_WIRE_W / 2 * MM, STAPLE_WIRE_T / 2 * MM
    for p, (a, b) in zip(s2.points, [(-ht, -hw), (ht, -hw), (ht, hw), (-ht, hw)]):
        p.co = (a, b, 0, 1)
    s2.use_cyclic_u = True
    prof_ob = new_obj("StapleSection", prof, coll)
    prof_ob.hide_render = True
    prof_ob.hide_viewport = True
    cu.bevel_mode = "OBJECT"
    cu.bevel_object = prof_ob
    ob = new_obj("Staple", cu, coll)
    ob.data.materials.append(mats["staple"])
    return ob


def build_backdrop(mats, coll):
    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, -0.0006))
    ob = bpy.context.active_object
    ob.name = "Backdrop"
    ob.data.materials.append(mats["backdrop"])
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)
    return ob


# --------------------------------------------------------------------------
# Lighting and cameras
# --------------------------------------------------------------------------
def add_light(name, loc, target, power, size, coll):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.size = size
    ob = new_obj(name, ld, coll)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def add_camera(name, loc, target, lens=100.0, ortho=None, coll=None):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    cd.clip_start = 0.005
    cd.clip_end = 10
    ob = new_obj(name, cd, coll)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


LIGHT_SCALE = 0.3  # calibrated: off-white cover lands near sRGB 190-215 under Standard


def build_studio(coll, k=None):
    k = LIGHT_SCALE if k is None else k
    c = (0, 0.002, H * MM / 2)
    world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = hexc("#BFBCB6")
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.18
    bpy.context.scene.world = world
    add_light("Key", (-0.22, -0.30, 0.32), c, 9.0 * k, 0.25, coll)
    add_light("Fill", (0.30, -0.18, 0.12), c, 2.5 * k, 0.35, coll)
    add_light("Rim", (0.10, 0.30, 0.25), c, 6.0 * k, 0.15, coll)
    add_light("Graze", (-0.35, 0.02, 0.03), c, 1.2 * k, 0.08, coll)


def audit_cameras(state, coll):
    cz = H * MM / 2
    cams = {}
    d = 0.36
    if state == "closed":
        cams["closed_front_34"] = add_camera("closed_front_34", (-0.16, -0.30, 0.13), (0, 0.002, cz), 100, coll=coll)
        cams["closed_back_34"] = add_camera("closed_back_34", (0.17, 0.30, 0.12), (0, 0.002, cz * 0.9), 100, coll=coll)
        cams["front_ortho"] = add_camera("front_ortho", (0, -d, cz), (0, 0, cz), ortho=0.072, coll=coll)
        cams["back_ortho"] = add_camera("back_ortho", (0, d, cz), (0, 0, cz), ortho=0.072, coll=coll)
        cams["side_ortho"] = add_camera("side_ortho", (d, 0.002, cz), (0, 0.002, cz), ortho=0.058, coll=coll)
        cams["top_ortho"] = add_camera("top_ortho", (0, 0.002, d), (0, 0.002, 0), ortho=0.064, coll=coll)
        cams["bottom_34"] = add_camera("bottom_34", (-0.08, -0.20, -0.05), (0, 0.002, 0.004), 100, coll=coll)
        cams["macro_staple"] = add_camera("macro_staple", (-0.03, -0.09, 0.02), (0, 0.003, STAPLE_Z * MM), 100, coll=coll)
        cams["macro_striker"] = add_camera("macro_striker", (0.05, 0.10, 0.04), (0, 0, (STRIKER_Z0 + 2) * MM), 100, coll=coll)
    else:
        cams["open_front_34"] = add_camera("open_front_34", (-0.15, -0.30, 0.17), (0, 0.002, cz * 1.25), 100, coll=coll)
        cams["open_front_ortho"] = add_camera("open_front_ortho", (0, -d, cz * 1.3), (0, 0, cz * 1.3), ortho=0.11, coll=coll)
        cams["open_side_ortho"] = add_camera("open_side_ortho", (d, 0.01, cz * 1.3), (0, 0.01, cz * 1.3), ortho=0.11, coll=coll)
        cams["macro_heads"] = add_camera("macro_heads", (-0.035, -0.085, 0.075), (0, 0.002, (REAR_TIP - 3) * MM), 100, coll=coll)
        cams["inside_cover"] = add_camera("inside_cover", (0.0, -0.20, 0.20), (0, 0.01, 0.06), 100, coll=coll)
    return cams


def render_settings(sc, res=1000, samples=96):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.film_transparent = False
    # Standard keeps PMS colours (e.g. tip red 032) true; AgX desaturates bright reds toward pink
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.35
    sc.render.image_settings.file_format = "PNG"


# --------------------------------------------------------------------------
def build(state="closed", tip="Red PMS 032", cover_hex="#F3EFE7", stem_hex="#F2F0EA",
          audit_texture=False):
    sc = reset_scene()
    coll = bpy.data.collections.new("Matchbook30")
    sc.collection.children.link(coll)
    studio = bpy.data.collections.new("Studio")
    sc.collection.children.link(studio)
    img = make_audit_image() if audit_texture else None
    mats = make_materials(tip, cover_hex, stem_hex, img)
    open_deg = {"closed": 0.0, "half": 95.0, "open": 150.0}[state]
    cover, flat_len = build_cover(mats, open_deg, coll)
    build_combs(mats, coll)
    build_striker(mats, coll)
    build_staple(mats, coll)
    root = bpy.data.objects.new("Matchbook_Root", None)
    coll.objects.link(root)
    root.rotation_euler = (0, 0, math.pi)       # front cover faces -Y
    for ob in list(coll.objects):
        if ob is not root and ob.parent is None:
            ob.parent = root
    build_backdrop(mats, studio)
    build_studio(studio)
    cams = audit_cameras("closed" if state == "closed" else "open", studio)
    sc.camera = next(iter(cams.values()))
    render_settings(sc)
    sc["flat_cover_mm"] = (W, flat_len)
    return sc, cams, flat_len


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--state", default="closed", choices=["closed", "half", "open"])
    ap.add_argument("--tip", default="Red PMS 032")
    ap.add_argument("--audit-texture", action="store_true")
    ap.add_argument("--render-dir", default="")
    ap.add_argument("--res", type=int, default=1000)
    ap.add_argument("--samples", type=int, default=96)
    ap.add_argument("--only", default="")
    ap.add_argument("--light-scale", type=float, default=0.3)
    a = ap.parse_args(argv)
    LIGHT_SCALE = a.light_scale
    sc, cams, flat_len = build(a.state, a.tip, audit_texture=a.audit_texture)
    render_settings(sc, a.res, a.samples)
    bpy.ops.wm.save_as_mainfile(filepath=a.out)
    print(f"flat cover: {W:.2f} x {flat_len:.2f} mm")
    if a.render_dir:
        import os
        os.makedirs(a.render_dir, exist_ok=True)
        for name, cam in cams.items():
            if a.only and name not in a.only.split(","):
                continue
            sc.camera = cam
            # underside views look up through the floor: drop the floor, lift the world for that shot
            under = name.startswith("bottom")
            bd = bpy.data.objects.get("Backdrop")
            if bd:
                bd.hide_render = under
            sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9 if under else 0.18
            sc.render.filepath = os.path.join(a.render_dir, f"{a.state}_{name}.png")
            bpy.ops.render.render(write_still=True)
            print("rendered", name, flush=True)
    print("DONE")
