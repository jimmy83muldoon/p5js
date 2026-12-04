"""Gloria evening relight for a finished drop scene (no re-simulation).

Loads a Drop_vNN.blend, swaps the neutral studio light for the low-key evening
look measured from Gloria's booth photo and the gloriabk.com hero video, and
saves a new .blend (optionally rendering stills).

What the references show (see GLORIA_LIGHTING.md):
  * small hot paper practicals (square sconces, a rice-paper lantern), ~2600 K
  * candle tealights on the table, ~1850 K, the only light low in the frame
  * everything else falls to near-black warm brown; median luma ~45 to 57 / 255
  * the hero adds a cool green-teal spill from the street side of the glass

Usage:
  python relight_gloria_evening.py -- --src Drop_v02/Drop_v02.blend \
      --out Drop_v03/Drop_v03.blend [--stills 10,40,80,130,210 --still-dir DIR --res 540 --samples 32]
"""
import sys, math, argparse, random
import bpy
from mathutils import Vector


def kelvin_rgb(k):
    """Approximate blackbody colour (linear-ish RGB, max channel = 1)."""
    t = k / 100.0
    if t <= 66:
        r = 255.0
        g = 99.4708025861 * math.log(t) - 161.1195681661
        b = 0.0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * (t - 60) ** -0.1332047592
        g = 288.1221695283 * (t - 60) ** -0.0755148492
        b = 255.0
    c = [max(0.0, min(255.0, v)) / 255.0 for v in (r, g, b)]
    # sRGB-encoded approximation -> linear
    return tuple(v ** 2.2 for v in c)


def wb(k, ref=3000.0):
    """Light colour as a camera white-balanced to `ref` kelvin would record it,
    which is how the reference photos read: warm, but whites stay cream."""
    a, b = kelvin_rgb(k), kelvin_rgb(ref)
    c = [x / max(y, 1e-4) for x, y in zip(a, b)]
    m = max(c)
    return tuple(v / m for v in c)


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (a,)


def aim(ob, loc, target):
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def light(coll, name, kind, loc, target, power, colour, size=0.1, visible=False):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = power
    ld.color = colour[:3]
    if kind == "AREA":
        ld.size = size
    else:
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    aim(ob, loc, target)
    ob.visible_camera = visible
    coll.objects.link(ob)
    return ob


def emissive(name, colour, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = colour
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def flicker(ob, base, fps, frames, seed, depth=0.18):
    """Candle flicker: slow breathing plus small random gusts, keyed every 2 frames."""
    rnd = random.Random(seed)
    ld = ob.data
    ph = rnd.uniform(0, 6.28)
    for f in range(1, frames + 1, 2):
        t = f / fps
        v = 1.0 + depth * (0.55 * math.sin(2.1 * t + ph) + 0.3 * math.sin(5.3 * t + 2 * ph)
                           + 0.35 * rnd.uniform(-1, 1))
        ld.energy = base * v
        ld.keyframe_insert("energy", frame=f)


def relight(sc, k=1.0, look="lantern"):
    old = [o for o in sc.objects if o.type == "LIGHT"]
    for o in old:
        bpy.data.objects.remove(o, do_unlink=True)
    coll = bpy.data.collections.get("Gloria_Evening") or bpy.data.collections.new("Gloria_Evening")
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)

    # colours sampled from the booth photo: lit wall #8F674F -> #FFB88D normalised,
    # tealight glass #E5BD91; candle pushed a little deeper than the paper shades
    candle = hexc("#FFA866")
    paper = hexc("#FFC59A")
    fps = sc.render.fps
    nfr = sc.frame_end

    if look == "candle":
        # v03: candle-led, small hard sources (reads as spotlit)
        # 1. Tealights: two small, low, warm sources just under the glass near the
        #    frame edges, as if the table's candles sit beside the camera. The only
        #    strong light on the faces that point at the camera.
        c1 = light(coll, "Tealight_A", "POINT", (-0.12, -0.19, -0.012), (0, 0, 0), 1.1 * k, candle, 0.012)
        c2 = light(coll, "Tealight_B", "POINT", (0.17, 0.10, -0.02), (0, 0, 0), 0.45 * k, candle, 0.012)
        flicker(c1, c1.data.energy, fps, nfr, 3)
        flicker(c2, c2.data.energy, fps, nfr, 11)

        # 2. Paper lantern overhead: visible, soft, out of focus through the gaps
        #    before the pile closes, and the warm rim on the books' top edges.
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(0.34, 0.52, 2.3), segments=48, ring_count=24)
        lan = bpy.context.active_object
        lan.name = "Paper_Lantern"
        lan.scale = (1.0, 1.0, 0.82)
        lan.data.materials.append(emissive("PaperLantern_Emit", paper[:3] + (1.0,), 5.0 * k))
        for c in lan.users_collection:
            c.objects.unlink(lan)
        coll.objects.link(lan)
        lan.visible_shadow = False
        light(coll, "Lantern_Glow", "POINT", (0.34, 0.52, 2.3), (0, 0, 0), 140 * k, paper, 0.22)

        # 3. Square paper sconce off to one side, high: warm raking key on the
        #    falling books' sides, the "wall" light in the booth photo.
        light(coll, "Sconce_Key", "AREA", (-1.1, 0.2, 1.1), (0, 0, 0.3), 45 * k, paper, 0.16)

        # 4. Street spill: faint cool green-teal from the window side (the hero's split tone).
        light(coll, "Street_Spill", "AREA", (1.4, -0.9, 0.9), (0, 0, 0.2), 14 * k, hexc("#7FA89A"), 1.6)

        # 5. Bounce from the dark walnut / marble below: very low warm fill so the
        #    shadow sides read as deep brown rather than dead black.
        light(coll, "Walnut_Bounce", "AREA", (0.0, 0.0, -0.30), (0, 0, 0), 0.12 * k, hexc("#8F674F"), 0.8)
        room_hex, room_k, contrast = "#302013", 0.10, "Medium High Contrast"
    else:
        # v04: lantern-led. A large paper globe (~60 cm) is the main light and it
        # wraps the room: soft, broad, low-contrast warm light with gentle
        # gradients rather than hot spots. The camera is the floor looking up,
        # so the faces we see only receive the globe's light as it comes back
        # off the floor and walls: that bounce is the key here. No lamp is
        # visible to the camera.
        def soft(name, loc, power, colour, radius):
            ob = light(coll, name, "POINT", loc, (0, 0, 0), power * k, colour, radius)
            ob.visible_glossy = True      # soft warm sheen on the UV-coated covers
            return ob
        # globe light reads more golden and saturated than the small paper
        # shades: the reference's plaster wall sits around #C8915E
        globe = hexc("#FFC28C")
        soft("Lantern_Bounce_Key", (0.50, -0.36, -0.30), 22.0, globe, 0.30)
        light(coll, "Wall_Bounce_Fill", "AREA", (-0.55, 0.40, -0.35), (0, 0, 0), 0.3 * k, hexc("#FFB88D"), 1.2)
        # the globe itself, overhead and out of frame: glow on the falling
        # books' edges and through the gaps before the pile closes
        soft("Paper_Lantern", (0.10, 0.20, 1.6), 260.0, globe, 0.30)
        # candles and sconce become small accents
        c1 = light(coll, "Tealight_A", "POINT", (-0.12, -0.19, -0.012), (0, 0, 0), 0.30 * k, candle, 0.012)
        c2 = light(coll, "Tealight_B", "POINT", (0.17, 0.10, -0.02), (0, 0, 0), 0.12 * k, candle, 0.012)
        flicker(c1, c1.data.energy, fps, nfr, 3)
        flicker(c2, c2.data.energy, fps, nfr, 11)
        light(coll, "Sconce_Key", "AREA", (-1.1, 0.2, 1.1), (0, 0, 0.3), 18 * k, paper, 0.16)
        light(coll, "Street_Spill", "AREA", (1.4, -0.9, 0.9), (0, 0, 0.2), 10 * k, hexc("#7FA89A"), 1.6)
        # the room above, lit by the globe: warm plaster rather than a black void
        room_hex, room_k, contrast = "#5A3820", 0.10, "Medium High Contrast"

    # Room: dark warm ceiling, falls off to near black.
    w = sc.world.node_tree.nodes["Background"]
    w.inputs["Color"].default_value = hexc(room_hex)
    w.inputs["Strength"].default_value = room_k

    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = contrast
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    # shallower depth of field: candlelit, wide open
    cam = sc.camera
    cam.data.dof.aperture_fstop = 2.8
    sc.cycles.blur_glossy = 0.5
    return coll


def paper_geometry(bottom_r=0.6, sharp_deg=30.0):
    """Rebuild the cover strip so its edges read as pressed board, not moulding.

    * bottom fold: v03/v04 used a full half-round (~3 mm across). A stapled
      matchbook is pressed flat there: a squared U with two tight bends.
    * die-cut edges: the Solidify rim was smooth-shaded into the faces, so cut
      edges read as soft rounded bands. The board is now baked and shaded
      sharp at the cut (bends of < 30 degrees per segment stay smooth).
    Returns (crease positions in mm along the strip, strip length, panel spans)
    for matte_paper(), measured on the new profile.
    Render-only: the physics in v02 used the old hull; the squared corners
    sit within about 0.4 mm of it.
    """
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import bmesh
    import build_matchbook_30 as mb
    ob = bpy.data.objects.get("Cover")
    if ob is None:
        return None
    L_ = mb.cover_layout()
    zt = mb.H - mb.C / 2
    hinge = Vector((L_["y_front_top"], zt))
    pts = [(L_["y_flap"], mb.FLAP), (L_["y_flap"], 0.0), (L_["y_back"], 0.0), (L_["y_back"], zt),
           tuple(hinge), (L_["y_front_bot"], 1.2)]
    prof = mb.fillet_polyline(pts, [0, bottom_r, bottom_r, mb.R_TOP, mb.R_TOP, 0], seg=10)
    lengths = [0.0]
    for i in range(1, len(prof)):
        lengths.append(lengths[-1] + (prof[i] - prof[i - 1]).length)
    total = lengths[-1]
    # arc length at each bend (profile point nearest each corner)
    folds = []
    for c in pts[1:5]:
        cv = Vector(c)
        i = min(range(len(prof)), key=lambda j: (prof[j] - cv).length)
        folds.append(lengths[i])
    nx = 12
    me = bpy.data.meshes.new("Cover_v04b")
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = [[bm.verts.new(((-mb.W / 2 + mb.W * j / nx) * mb.MM, p.x * mb.MM, p.y * mb.MM)) for j in range(nx + 1)] for p in prof]
    for i in range(len(prof) - 1):
        for j in range(nx):
            f = bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
            uvs = [(j / nx, lengths[i] / total), ((j + 1) / nx, lengths[i] / total),
                   ((j + 1) / nx, lengths[i + 1] / total), (j / nx, lengths[i + 1] / total)]
            for loop, uv in zip(f.loops, uvs):
                loop[uvl].uv = uv
            f.smooth = True
    bm.normal_update()
    back_face = min(bm.faces, key=lambda f: abs(f.calc_center_median().z - mb.H * mb.MM / 2) + f.calc_center_median().y * 10)
    if back_face.normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    old = ob.data
    for m in old.materials:
        me.materials.append(m)
    ob.data = me
    # bake the board thickness so the cut edge can be shaded sharp
    dg = bpy.context.evaluated_depsgraph_get()
    baked = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    baked.name = "Cover_Board"
    ob.data = baked
    baked.set_sharp_from_angle(angle=math.radians(sharp_deg))
    bpy.data.meshes.remove(me)
    panels = ((folds[1], folds[2]), (folds[3], total))
    return tuple(folds), total, panels


def matte_paper(fold_mm=(10.37, 58.46, 62.46), total_mm=108.53, panels=((10.37, 58.46), (62.46, 108.53))):
    """v04: rebuild the outer cover as matte, uncoated paperboard.

    Why v03 read as plastic: a mirror-like clear coat (coat 0.55, roughness
    0.12) drew long unbroken highlight streaks; the fibre bump was 0.05 mm deep,
    invisible at this distance; one flat colour per book; perfectly flat
    panels; no light through the thin board.

    Paperboard instead:
      * diffuse-led, roughness ~0.72 that varies across the sheet, low specular
      * a soft sheen at grazing angles (paper fuzz), no coat
      * visible tooth (~0.2 mm) plus slow cockling (~3 mm) that breaks highlights
      * faint mottling, different on every book (per-instance random)
      * a little subsurface so thin edges glow warm
      * scored creases along the three folds: pale crushed fibre, rougher, a groove
      * a shading bow on the front and back panels, as covers pillow over the combs
    """
    m = bpy.data.materials.get("Cover_Print_UVGloss")
    if m is None:
        return
    m.name = "Cover_Matte_Paperboard"
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    p = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    for n in list(N):
        if n not in (p,) and n.type != "OUTPUT_MATERIAL":
            N.remove(n)

    def nd(t, x, y, **inputs):
        n = N.new(t)
        n.location = (x, y)
        for k, v in inputs.items():
            n.inputs[k].default_value = v
        return n

    def math(op, a, b=None, x=0, y=0, clamp=False):
        n = N.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        n.location = (x, y)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    # BSDF: matte uncoated board. Very rough, low specular, paper fuzz at
    # grazing angles, only a trace of light through the board (more reads waxy).
    p.inputs["Roughness"].default_value = 0.80
    p.inputs["Specular IOR Level"].default_value = 0.25
    p.inputs["Coat Weight"].default_value = 0.0
    p.inputs["Sheen Weight"].default_value = 0.40
    p.inputs["Sheen Roughness"].default_value = 0.60
    p.inputs["Subsurface Weight"].default_value = 0.03
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.75, 0.5)
    p.inputs["Subsurface Scale"].default_value = 0.0003
    p.subsurface_method = "RANDOM_WALK"

    tc = nd("ShaderNodeTexCoord", -1600, 0)
    oi = nd("ShaderNodeObjectInfo", -1600, -250)
    uvn = nd("ShaderNodeUVMap", -1600, 250)
    uvn.uv_map = "UVMap"
    sep = nd("ShaderNodeSeparateXYZ", -1400, 250)
    L.new(uvn.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    seed = math("MULTIPLY", oi.outputs["Random"], 100.0, -1400, -250)
    # fibre coordinates: stretched along the board's grain (across the width)
    fib = nd("ShaderNodeMapping", -1400, -500)
    fib.inputs["Scale"].default_value = (1.0, 4.0, 4.0)
    L.new(tc.outputs["Object"], fib.inputs["Vector"])

    def noise(scale, detail, x, y, rough=0.55, vec=None):
        n = nd("ShaderNodeTexNoise", x, y, Scale=scale, Detail=detail, Roughness=rough)
        n.noise_dimensions = "4D"
        L.new(vec if vec is not None else tc.outputs["Object"], n.inputs["Vector"])
        L.new(seed, n.inputs["W"])
        return n.outputs["Fac"]

    fine = noise(9000.0, 4.0, -1100, -350, 0.5)                     # ~0.1 mm tooth
    fibre = noise(2500.0, 3.0, -1100, -500, 0.6, fib.outputs[0])     # fibre streaks ~0.4 x 0.1 mm
    cockle = noise(60.0, 1.0, -1100, -650, 0.4)                       # slow ~15 mm wave

    # colour: faint per-book mottling (+-3 %) plus darker fibre flecks
    mott = noise(160.0, 3.0, -1100, 500)
    base = nd("ShaderNodeMix", -800, 500)
    base.data_type = "RGBA"
    base.blend_type = "MIX"
    base.inputs[6].default_value = hexc("#E9E3D8")
    base.inputs[7].default_value = hexc("#F6F2EA")
    L.new(mott, base.inputs[0])
    fleck = nd("ShaderNodeMix", -550, 500)
    fleck.data_type = "RGBA"
    fleck.blend_type = "MIX"
    fleck.inputs[7].default_value = hexc("#D6CEC0")
    L.new(math("MULTIPLY", math("MAXIMUM", math("SUBTRACT", fibre, 0.56, -800, 650), 0.0, -700, 650), 2.5, -600, 650, clamp=True), fleck.inputs[0])
    L.new(base.outputs[2], fleck.inputs[6])

    # creases: distance (in mm) to the nearest fold line along the strip
    dmin = None
    for f in fold_mm:
        d = math("ABSOLUTE", math("SUBTRACT", math("MULTIPLY", v, total_mm, -1200, 100), f, -1050, 100), None, -900, 100)
        dmin = d if dmin is None else math("MINIMUM", dmin, d, -750, 100)
    crease = math("SUBTRACT", 1.0, math("DIVIDE", dmin, 0.35, -600, 100), -450, 100, clamp=True)  # 1 on the score line
    pale = nd("ShaderNodeMix", -300, 500)
    pale.data_type = "RGBA"
    pale.blend_type = "SCREEN"
    pale.inputs[7].default_value = hexc("#FFFDF8")
    L.new(math("MULTIPLY", crease, 0.30, -450, 350), pale.inputs[0])
    L.new(fleck.outputs[2], pale.inputs[6])
    L.new(pale.outputs[2], p.inputs["Base Color"])

    # roughness: 0.76 to 0.90, following the tooth, rougher in the crease
    rvar = noise(40.0, 2.0, -1100, -50)
    r = math("ADD", math("MULTIPLY", rvar, 0.10, -800, -50), 0.76, -650, -50)
    r = math("ADD", r, math("MULTIPLY", fine, 0.06, -650, 0), -550, -50)
    L.new(math("ADD", r, math("MULTIPLY", crease, 0.10, -650, -150), -450, -80), p.inputs["Roughness"])

    # bow: sin(pi u) * sin(pi s) over each panel, s = position within the panel
    def panel_bow(a_mm, b_mm, y):
        s = math("DIVIDE", math("SUBTRACT", math("MULTIPLY", v, total_mm, -1200, y), a_mm, -1050, y), b_mm - a_mm, -900, y, clamp=True)
        return math("MULTIPLY", math("SINE", math("MULTIPLY", s, math_pi, -750, y), None, -600, y),
                    math("SINE", math("MULTIPLY", u, math_pi, -750, y - 60), None, -600, y - 60), -450, y)
    bow = math("ADD", panel_bow(panels[0][0], panels[0][1], -800), panel_bow(panels[1][0], panels[1][1], -950), -300, -850)

    # height in units of 10 um: tooth 25 um, fibre 18 um, cockle 40 um,
    # bow 250 um, crease groove 100 um
    h = math("ADD", math("MULTIPLY", fine, 2.5, -800, -350), math("MULTIPLY", fibre, 1.8, -800, -500), -650, -420)
    h = math("ADD", h, math("MULTIPLY", cockle, 4.0, -800, -650), -500, -500)
    h = math("ADD", h, math("MULTIPLY", bow, 25.0, -150, -850), -150, -500)
    h = math("SUBTRACT", h, math("MULTIPLY", crease, 10.0, -300, -300), 0, -450)
    bump = nd("ShaderNodeBump", 200, -400, Strength=1.0, Distance=0.00001)
    L.new(h, bump.inputs["Height"])
    L.new(bump.outputs["Normal"], p.inputs["Normal"])

    # die-cut edge: fibrous core, dead matte
    me_ = bpy.data.materials.get("Cover_CutEdge_Core")
    if me_:
        pe = next(n for n in me_.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        pe.inputs["Roughness"].default_value = 0.95
        pe.inputs["Specular IOR Level"].default_value = 0.2
        pe.inputs["Sheen Weight"].default_value = 0.5

    # inside face and stems: same per-book tooth, a little translucency
    for name in ("Cover_Inside_Unprinted", "Stem_Card"):
        mi = bpy.data.materials.get(name)
        if not mi:
            continue
        pi_ = next(n for n in mi.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        pi_.inputs["Subsurface Weight"].default_value = 0.03
        pi_.inputs["Subsurface Radius"].default_value = (1.0, 0.75, 0.5)
        pi_.inputs["Subsurface Scale"].default_value = 0.0003
        pi_.inputs["Sheen Weight"].default_value = 0.35
        for n in mi.node_tree.nodes:
            if n.type == "BUMP":
                n.inputs["Distance"].default_value = max(n.inputs["Distance"].default_value, 0.00006)


math_pi = math.pi


def grade(sc, lift=1.0, grain=0.06, lift_hex="#1C1A10"):
    """Compositor grade, saved in the .blend so it shows in Blender's viewport
    compositor and in every render:
      1. Lifted blacks: an additive olive-brown veil, like the window haze in the
         gloriabk.com hero (its darkest tenth sits around #16170F, not black).
      2. Film grain: per-pixel, per-frame noise, softened by a 1 px blur and
         applied multiplicatively so it rides on the lifted blacks too.
    Both are exposed as named Value nodes ("Lift amount", "Grain amount") to
    tweak by hand in the Compositor.
    """
    ng = bpy.data.node_groups.get("Gloria_Grade") or bpy.data.node_groups.new("Gloria_Grade", "CompositorNodeTree")
    ng.nodes.clear()
    if not any(i.in_out == "OUTPUT" for i in ng.interface.items_tree):
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = ng.nodes, ng.links

    def node(t, x, y, label=None):
        n = N.new(t)
        n.location = (x, y)
        if label:
            n.label = n.name = label
        return n

    rl = node("CompositorNodeRLayers", -900, 0)
    out = node("NodeGroupOutput", 900, 0)

    # 1. lift: image + veil * amount
    lift_amt = node("ShaderNodeValue", -900, -300, "Lift amount")
    lift_amt.outputs[0].default_value = lift
    veil = node("CompositorNodeRGB", -900, -450, "Lift colour")
    veil.outputs[0].default_value = hexc(lift_hex)
    vscaled = node("ShaderNodeMix", -650, -350)
    vscaled.data_type = "RGBA"
    vscaled.blend_type = "MULTIPLY"
    vscaled.inputs["Factor"].default_value = 1.0
    L.new(veil.outputs[0], vscaled.inputs[6])
    L.new(lift_amt.outputs[0], vscaled.inputs[7])
    add = node("ShaderNodeMix", -400, 0, "Lift blacks")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs["Factor"].default_value = 1.0
    L.new(rl.outputs["Image"], add.inputs[6])
    L.new(vscaled.outputs[2], add.inputs[7])

    # 2. grain: white noise over (pixel x, pixel y), seeded by frame
    ic = node("CompositorNodeImageCoordinates", -900, 400)
    L.new(rl.outputs["Image"], ic.inputs[0])
    tm = node("CompositorNodeSceneTime", -900, 250)
    wn = node("ShaderNodeTexWhiteNoise", -650, 350)
    wn.noise_dimensions = "4D"
    L.new(ic.outputs["Pixel"], wn.inputs["Vector"])
    L.new(tm.outputs["Frame"], wn.inputs["W"])
    soft = node("CompositorNodeBlur", -450, 350, "Grain softness")
    soft.inputs["Size"].default_value = (1, 1) if soft.inputs["Size"].type == "VECTOR" else 1
    L.new(wn.outputs["Value"], soft.inputs["Image"])
    gamt = node("ShaderNodeValue", -450, 150, "Grain amount")
    gamt.outputs[0].default_value = grain
    # factor = 1 + (noise - 0.5) * amount * 3.5   (3.5 restores amplitude lost to the blur)
    m1 = node("ShaderNodeMath", -250, 350); m1.operation = "SUBTRACT"; m1.inputs[1].default_value = 0.5
    L.new(soft.outputs[0], m1.inputs[0])
    m2 = node("ShaderNodeMath", -50, 350); m2.operation = "MULTIPLY"
    L.new(m1.outputs[0], m2.inputs[0]); L.new(gamt.outputs[0], m2.inputs[1])
    m3 = node("ShaderNodeMath", 150, 350); m3.operation = "MULTIPLY_ADD"
    m3.inputs[1].default_value = 3.5; m3.inputs[2].default_value = 1.0
    L.new(m2.outputs[0], m3.inputs[0])
    mul = node("ShaderNodeMix", 400, 0, "Apply grain")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L.new(add.outputs[2], mul.inputs[6])
    L.new(m3.outputs[0], mul.inputs[7])
    L.new(mul.outputs[2], out.inputs[0])

    sc.compositing_node_group = ng
    sc.render.use_compositing = True
    sc.render.compositor_device = "CPU"   # headless: no GPU context here; Blender UI users can switch to GPU
    return ng


def flip_books(sc, names, settle_frame=210):
    """Turn books over (180 deg about their own height axis) so the other face shows.

    Each baked rotation key q becomes q * flip, a rotation in the book's own frame.
    Right-multiplying by a fixed quaternion is linear in q, so the linear key
    interpolation stays consistent. (Blender's delta rotation would spin the book
    in world space instead, so it can't be used here.) The cover's thickness isn't
    centred on the body's centre of mass, so a small vertical delta location puts
    the flipped book back on the glass at the settle frame.
    """
    from mathutils import Quaternion
    asset = bpy.data.collections["Matchbook30"]
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for ob in asset.all_objects:
        if ob.type == "MESH":
            mw = ob.matrix_world
            pts += [mw @ v.co for v in ob.evaluated_get(dg).data.vertices]
    off = asset.instance_offset
    flip = Quaternion((0, 0, 1), math.pi)
    for n in names:
        e = bpy.data.objects[n]
        sc.frame_set(settle_frame)
        before = min((e.matrix_world @ (p - off)).z for p in pts)
        act = e.animation_data.action
        fcs = {}
        for fc in act.fcurves if hasattr(act, "fcurves") else []:
            if fc.data_path == "rotation_quaternion":
                fcs[fc.array_index] = fc
        if len(fcs) != 4:  # layered actions (Blender 4.4+)
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path == "rotation_quaternion":
                                fcs[fc.array_index] = fc
        keys = len(fcs[0].keyframe_points)
        for k in range(keys):
            q = Quaternion([fcs[c].keyframe_points[k].co[1] for c in range(4)])
            q2 = q @ flip
            for c in range(4):
                fcs[c].keyframe_points[k].co[1] = q2[c]
        for fc in fcs.values():
            fc.update()
        sc.frame_set(settle_frame)
        after = min((e.matrix_world @ (p - off)).z for p in pts)
        e.delta_location = (0.0, 0.0, before - after)
        sc.frame_set(settle_frame)
        fixed = min((e.matrix_world @ (p - off)).z for p in pts)
        print(f"flipped {n} ({keys} keys): lowest point {before * 1000:.2f} mm -> {after * 1000:.2f} mm, "
              f"after correction {fixed * 1000:.2f} mm")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--look", default="lantern", choices=["lantern", "candle"],
                    help="lantern = v04 soft paper-globe fill; candle = v03 candle-led")
    ap.add_argument("--cover", default="matte", choices=["matte", "gloss"],
                    help="matte = v04 uncoated paperboard; gloss = original UV gloss cover")
    ap.add_argument("--k", type=float, default=None, help="overall light scale (default 0.48 lantern, 1.0 candle)")
    ap.add_argument("--stills", default="")
    ap.add_argument("--still-dir", default="")
    ap.add_argument("--res", type=int, default=0)
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--lift", type=float, default=1.0, help="lifted-blacks veil strength (0 = off)")
    ap.add_argument("--grain", type=float, default=0.06, help="film grain strength (0 = off)")
    ap.add_argument("--grade-only", action="store_true", help="src is already relit: only (re)build the grade")
    ap.add_argument("--flip", default="", help="comma-separated book names to turn over, e.g. Matchbook_05")
    a = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=a.src)
    sc = bpy.context.scene
    if not a.grade_only:
        relight(sc, a.k if a.k is not None else (0.48 if a.look == "lantern" else 1.0), a.look)
        if a.cover == "matte":
            g = paper_geometry()
            if g:
                matte_paper(*g)
            else:
                matte_paper()
    if a.flip:
        flip_books(sc, [n.strip() for n in a.flip.split(",") if n.strip()])
    grade(sc, a.lift, a.grain)
    if a.samples:
        sc.cycles.samples = a.samples
    if a.res:
        asp = sc.render.resolution_x / sc.render.resolution_y
        sc.render.resolution_x = a.res
        sc.render.resolution_y = int(round(a.res / asp / 2)) * 2
    bpy.ops.wm.save_as_mainfile(filepath=a.out)
    if a.stills:
        import os
        os.makedirs(a.still_dir, exist_ok=True)
        for f in [int(x) for x in a.stills.split(",")]:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(a.still_dir, "f%04d.png" % f)
            bpy.ops.render.render(write_still=True)
            print("RENDERED", sc.render.filepath, flush=True)


if __name__ == "__main__":
    main()
