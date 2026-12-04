"""Put branded front / back / spine artwork on the matchbook cover.

The artwork comes from the Figma dieline ("Matchbook Dieline (Gloria 30-strike)"):
export each face's "Artwork" layer as PNG, including the 3.175 mm bleed. Each face
is drawn as it looks on the closed book, upright; this script works out where every
row of the cover's printed strip sits (flap, bottom fold, back, top fold, front) from
the model's own geometry, then composes the flat UV texture and multiplies it over
the paper colour of the cover material, so unprinted areas keep the paper.

    python apply_cover_art.py -- --src Drop_v06/Drop_v06.blend --out Drop_v07/Drop_v07.blend \
        --front art/front.png --back art/back.png [--spine art/spine.png]
"""
import argparse
import os
import sys

import bpy
import numpy as np
from PIL import Image

W, H, BLEED = 53.975, 47.625, 3.175  # mm, matches the Figma dieline
PX_MM = 20                            # texture resolution, px per mm


def cover_object():
    asset = bpy.data.collections["Matchbook30"]
    for ob in asset.all_objects:
        if ob.type == "MESH" and ob.name == "Cover":
            return ob
    raise RuntimeError("no Cover object in Matchbook30")


def strip_rows(ob):
    """For the outer printed surface: arc fraction v -> (panel, height z mm, depth y mm)."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).data
    uv = me.uv_layers.active.data
    vs, zs, ys, ns = [], [], [], []
    for p in me.polygons:
        if p.material_index != 0:
            continue
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            vs.append(uv[li].uv[1]); zs.append(co.z * 1000); ys.append(co.y * 1000); ns.append(p.normal.y)
    return np.array(vs), np.array(zs), np.array(ys), np.array(ns)


def load_face(path, h_mm):
    """Face art as float RGB, resampled to PX_MM over trim + bleed."""
    im = Image.open(path).convert("RGB")
    w = int(round((W + 2 * BLEED) * PX_MM))
    h = int(round((h_mm + 2 * BLEED) * PX_MM))
    return np.asarray(im.resize((w, h), Image.LANCZOS), dtype=np.float32) / 255.0


def sample(face, h_mm, x_mm, z_from_top_mm):
    """Nearest sample of face art at trim coordinates (mm from left, mm from top)."""
    hh, ww = face.shape[:2]
    xi = np.clip(np.round((x_mm + BLEED) * PX_MM).astype(int), 0, ww - 1)
    yi = np.clip(np.round((z_from_top_mm + BLEED) * PX_MM).astype(int), 0, hh - 1)
    return face[yi[:, None], xi[None, :]] if np.ndim(yi) else face[yi, xi]


def build_texture(ob, front, back, spine, total_mm, out_png):
    v, z, y, ny = strip_rows(ob)
    tex_w = int(round(W * PX_MM))
    tex_h = int(round(total_mm * PX_MM))
    order = np.argsort(v)
    v, z, y, ny = v[order], z[order], y[order], ny[order]
    rows_v = (np.arange(tex_h) + 0.5) / tex_h          # image row 0 is the top = v 1 (Blender UV origin bottom-left)
    rows_v = 1.0 - rows_v
    zr = np.interp(rows_v, v, z)
    yr = np.interp(rows_v, v, y)
    nr = np.interp(rows_v, v, ny)
    u = (np.arange(tex_w) + 0.5) / tex_w
    x_back = u * W                  # back is seen from -y: u runs left to right
    x_front = (1.0 - u) * W         # front, flap and spine are seen from the other side: mirrored
    img = np.ones((tex_h, tex_w, 3), np.float32)
    spine_lo, spine_hi = H - 1.0, 99.0
    y_back, y_front = y.min(), y.max()
    for r in range(tex_h):
        if zr[r] > spine_lo and spine is not None and abs(nr[r]) < 0.7:
            # top fold: seen from above, back edge at the top of the spine art
            t = (yr[r] - y_back) / max(y_front - y_back, 1e-6)
            img[r] = sample(spine, 4.0, x_front, np.full(1, t * 4.0))[0]
        elif nr[r] < 0:
            img[r] = sample(back, H, x_back, np.full(1, H - zr[r]))[0]
        else:
            img[r] = sample(front, H, x_front, np.full(1, H - zr[r]))[0]
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out_png)
    return out_png


def hook_material(ob, png):
    mat = ob.material_slots[0].material
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for n in [n for n in nt.nodes if n.name.startswith("Cover_Art")]:
        nt.nodes.remove(n)
    base = bsdf.inputs["Base Color"]
    src = base.links[0].from_socket if base.is_linked else None
    img = bpy.data.images.load(os.path.abspath(png), check_existing=False)
    img.name = "Gloria_Cover_Print"
    img.pack()
    uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.name = "Cover_Art_UV"; uvn.uv_map = "UVMap"
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.name = "Cover_Art_Image"; tx.image = img
    tx.interpolation = "Cubic"; tx.extension = "EXTEND"
    mix = nt.nodes.new("ShaderNodeMix"); mix.name = "Cover_Art_Multiply"
    mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    x0, y0 = bsdf.location
    uvn.location = (x0 - 900, y0 + 400); tx.location = (x0 - 700, y0 + 400); mix.location = (x0 - 300, y0 + 300)
    nt.links.new(uvn.outputs["UV"], tx.inputs["Vector"])
    if src is not None:
        nt.links.new(src, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    nt.links.new(tx.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], base)
    return mat.name


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--front", required=True)
    ap.add_argument("--back", required=True)
    ap.add_argument("--spine", default="")
    ap.add_argument("--total-mm", type=float, default=0.0, help="printed strip length; default from the mesh UVs")
    a = ap.parse_args(argv)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.src))
    ob = cover_object()
    total = a.total_mm or float(ob.get("strip_total_mm", 109.28))
    front, back = load_face(a.front, H), load_face(a.back, H)
    spine = load_face(a.spine, 4.0) if a.spine else None
    png = os.path.join(os.path.dirname(os.path.abspath(a.out)), "cover_print_texture.png")
    os.makedirs(os.path.dirname(png), exist_ok=True)
    build_texture(ob, front, back, spine, total, png)
    print("material", hook_material(ob, png), "texture", png)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    print("saved", a.out)


if __name__ == "__main__":
    main()
