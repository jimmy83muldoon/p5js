"""Draw the flat cover dieline from the model's own fold geometry.

    python make_dieline.py out.png

Lengths are measured along the cover's mid-surface, the same values the model's
UVs use, so artwork laid on this dieline lands where the model expects it.
"""
import math
import sys

import bpy  # noqa: F401  (build module expects it loaded)
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

import build_matchbook_30 as mb


def fold_positions():
    f = mb.fold_positions()
    total = f.pop("total")
    return f, total


def main(out):
    folds, total = fold_positions()
    W = mb.W
    PX = 14  # px per mm
    m = 60
    img = Image.new("RGB", (int(W * PX) + 2 * m + 330, int(total * PX) + 2 * m), "white")
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("DejaVuSans.ttf", 16)
        fs = ImageFont.truetype("DejaVuSans.ttf", 13)
    except OSError:
        f = fs = ImageFont.load_default()

    def Y(mm):
        return m + mm * PX

    x0, x1 = m, m + W * PX
    b = 3.175 * PX  # 1/8" bleed
    d.rectangle([x0 - b, Y(0) - b, x1 + b, Y(total) + b], outline=(230, 80, 80), width=1)
    d.rectangle([x0, Y(0), x1, Y(total)], outline="black", width=2)
    for name, sv in folds.items():
        yy = Y(sv)
        for xx in range(int(x0), int(x1), 12):
            d.line([xx, yy, min(xx + 6, x1), yy], fill=(40, 90, 200), width=2)

    zt_back = folds["top_back"] - folds["bottom"]
    panels = [
        ("FLAP (outside, reads upright)", 0, folds["bottom"]),
        ("BACK (printed upside down)", folds["bottom"], folds["top_back"]),
        ("SADDLE / SPINE", folds["top_back"], folds["top_front"]),
        ("FRONT (bottom tucks under flap)", folds["top_front"], total),
    ]
    tx = x1 + b + 24
    for label, a, bb in panels:
        mid = (Y(a) + Y(bb)) / 2
        d.text((tx, mid - 18), label, fill="black", font=f)
        d.text((tx, mid + 2), f"{bb - a:.2f} mm ({(bb - a) / 25.4:.3f} in)", fill=(90, 90, 90), font=fs)

    # striker on back panel: z measured up from the bottom fold
    s0 = folds["bottom"] + mb.STRIKER_Z0
    d.rectangle([x0 + mb.STRIKER_MARGIN * PX, Y(s0), x1 - mb.STRIKER_MARGIN * PX, Y(s0 + mb.STRIKER_H)],
                fill=(70, 45, 38))
    d.text((x0 + 8, Y(s0 + mb.STRIKER_H) + 4), "striker (no print)", fill=(70, 45, 38), font=fs)
    # staple: crown on flap, clinch on back (same height above the bottom fold)
    for sv, lab in [(folds["bottom"] - mb.STAPLE_Z, "staple crown"), (folds["bottom"] + mb.STAPLE_Z, "staple clinch")]:
        cx = (x0 + x1) / 2
        d.rectangle([cx - mb.STAPLE_CROWN / 2 * PX, Y(sv) - 4, cx + mb.STAPLE_CROWN / 2 * PX, Y(sv) + 4],
                    fill=(150, 155, 160))
        d.text((cx + mb.STAPLE_CROWN / 2 * PX + 8, Y(sv) - 8), lab, fill=(110, 110, 110), font=fs)

    d.text((x0, 12), f"30-strike cover, flat: {W:.2f} x {total:.2f} mm "
           f"({W / 25.4:.3f} x {total / 25.4:.3f} in) - black trim, blue folds, red 1/8\" bleed",
           fill="black", font=fs)
    img.save(out)
    print(f"flat {W:.2f} x {total:.2f} mm; folds at", {k: round(v, 2) for k, v in folds.items()})


if __name__ == "__main__":
    main(sys.argv[1])
