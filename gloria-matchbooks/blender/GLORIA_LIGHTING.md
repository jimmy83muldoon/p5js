# Gloria evening lighting: audit and relight

This file records how the Gloria evening look was measured and how it was applied to the matchbook drop as Drop v03. The drop's physics are reused from v02 unchanged; only the lights, world and colour settings change.

## References

| Reference | Source | Saved as |
|---|---|---|
| Booth photo (sconces, glass block, marble table, tealights) | Gloria Instagram, @gloriabklyn | `reference/instagram_booth.jpg` |
| Website hero video, captured at 1440 x 900 | [gloriabk.com](https://gloriabk.com/) | `reference/gloriabk_hero_1440.jpg` |

- **Instagram.** The profile only serves a login wall to automated access, so the audit uses the booth photo you sent from the feed.
- **Copy of the .blend:** Google Drive, Gloria / 3D / `Gloria_Matchbook_Drop_v03.blend`.
- **Website.** The address is gloriabk.com, not gloriabklyn.com. I found it through The Infatuation's listing.

## What the light is doing

### Booth photo
1. **Sources.** The only real light comes from small, hot, warm practicals:
   - three square paper wall sconces;
   - tealights in glass holders on the table and on the ledge.
2. **Wall.** It falls off fast with distance from the sconces: 44% lightness next to them, 31% mid-wall, 13% low down.
3. **Low half of the frame.** It is near black but still warm: marble 8%, leather 4%, shadows #0D0503.
4. **Glass block.** It picks up warm reflections, plus a ribbed highlight on each block.
5. **Exposure.** Luma percentiles (0 to 255) are p5 4, p25 11, p50 57, p75 88, p95 119, p99 158. Only the practicals clip.

### Website hero (shot through the front window at night)
1. **Practicals.** The same paper practicals appear, plus a big rice-paper lantern. They're the only near-white values: sconce #D9C283 to #CBA260.
2. **Interior.** Warm brown, #4C331C to #543923.
3. **Split tone.** Cool green-teal comes from the street side and the trees: #2A3224, with shadows at #3F4328. That's the hero's split tone, warm inside against cool outside.
4. **Haze.** Window reflections and haze lift the blacks a little, with soft bloom around the lamps.
5. **Exposure.** Luma percentiles are p5 17, p25 28, p50 41, p75 59, p95 115, p99 152. The brightest 2% of pixels are almost all lamps.

### Shared recipe
- Low key; median luma about 40 to 57.
- A few small warm sources that read as objects, not as studio fill.
- Highlights are cream or peach, not orange.
- Shadows stay warm brown down to near black.
- A faint cool counter-light.

## How v03 applies it (`relight_gloria_evening.py`)

The v02 studio lights (Under_Key, Under_Fill, Top_Back) and the grey world are removed. In their place:

| Light | What it stands for | Type and setting | Colour |
|---|---|---|---|
| Tealight_A, Tealight_B | Table candles beside the camera, just under the glass plane | Small point lights, 1.1 W and 0.45 W, grazing angle, keyed flicker | #FFA866 |
| Paper_Lantern + Lantern_Glow | Overhead rice-paper lantern | Visible emissive sphere at 2.3 m (soft bokeh through the gaps before the pile closes) plus a 140 W point light | #FFC59A |
| Sconce_Key | Square paper wall sconce | 45 W area light, high and to the side; rakes the books' edges as they fall | #FFC59A |
| Street_Spill | Cool window spill from the hero | 14 W large area light | #7FA89A |
| Walnut_Bounce | Bounce off the dark walnut and marble | 0.12 W | #8F674F |
| World | The room and ceiling | #302013 at strength 0.10 | |

The light colours come from the photo samples, not from a blackbody formula.
- I tried blackbody first, at 1850 K and 2600 K. Uncorrected it renders a flat orange; white-balanced to 3000 K it turns mustard.
- The lit wall #8F674F normalises to about #FFB88D, so the paper shades use #FFC59A and the candles go a touch deeper.

Other settings:
- **Colour.** Standard view with the Medium High Contrast look, so Red 032 tips stay red (AgX pushes them toward pink).
- **Lens.** f/2.8 instead of f/5.6, for a shallower, candlelit depth of field.
- **Flicker.** Each candle's energy is keyed every 2 frames: a slow sine breath plus small random gusts, at ±18% depth.

## Check against the references

Luma percentiles of the v03 test renders (405 px wide, 24 samples):

| Frame | p5 | p25 | p50 | p75 | p95 | p99 |
|---|---|---|---|---|---|---|
| 25 (falling, gaps open) | 1 | 2 | 3 | 60 | 121 | 254 (lantern) |
| 80 (pile forming) | 2 | 22 | 47 | 74 | 115 | 143 |
| 210 (settled) | 4 | 27 | 41 | 60 | 102 | 136 |
| Booth photo | 4 | 11 | 57 | 88 | 119 | 158 |
| Website hero | 17 | 28 | 41 | 59 | 115 | 152 |

- The settled frame sits between the two references.
- Frame 25 is mostly open dark room, so its median is near black.
- The lantern is the only clipped value, like the sconces in the photos.

## Grade: lifted blacks and film grain (in the .blend)

The grade lives in the .blend's compositor, in a node group called `Gloria_Grade`. It shows in Blender's compositor and viewport, and it's baked into every render.

1. **Lifted blacks.** An additive olive-brown veil (#1C1A10), like the window haze in the hero. It raises the darkest tenth of the frame from luma about 1 to 5 up to 13 to 17; the hero sits at 17. Midtones and highlights barely move.
2. **Film grain.** Per-pixel noise that changes every frame, softened by a 1 px blur. It's applied multiplicatively after the lift, so the lifted blacks carry grain too, as on film.

To adjust by hand, open the Compositor in Blender and change two Value nodes:
- `Lift amount`: 1.0 is the default and 0 turns it off.
- `Grain amount`: 0.06 is the default and 0 turns it off.

The compositor device is set to CPU because these renders run headless. In Blender you can switch it to GPU under Render Properties > Performance > Compositor.

Measured on the full-res stills:

| Frame | p5 | p25 | p50 | p75 | p95 | p99 |
|---|---|---|---|---|---|---|
| 25 | 13 | 15 | 17 | 64 | 124 | 254 (lantern) |
| 210 | 17 | 34 | 47 | 64 | 105 | 138 |
| Website hero | 17 | 28 | 41 | 59 | 115 | 152 |

**Still open:** a soft bloom or halation around the lantern, like the hero's lamps. It's a Glare node in the same group if wanted.

## Reproduce
```
python relight_gloria_evening.py -- --src Drop_v02/Drop_v02.blend --out Drop_v03/Drop_v03.blend \
    --stills 10,25,40,60,80,100,130,170,210 --still-dir Drop_v03/stills --samples 32 [--lift 1.0 --grain 0.06]
# re-grade an already relit file only:
python relight_gloria_evening.py -- --src Drop_v03/Drop_v03.blend --out Drop_v03/Drop_v03.blend --grade-only --grain 0.04
```

## v04: paper-globe light and a matte paper cover

### Light: from candle spots to the paper globe
- **v03 read as spotlit.** The visible faces were lit by two small candle points and a small sconce, so light fell off hard and made hot spots.
- **The v04 reference** is a large paper-globe pendant that is the centrepiece of the room. Its light wraps the whole space softly.
- **How v04 gets it.** The camera is the floor looking up, so the faces we see only get the globe's light after it bounces off the floor and walls. The main light is therefore a 0.3 m radius soft source (`Lantern_Bounce_Key`, #FFC28C), placed low and to one side so a gentle gradient still runs across the frame. A large, dim area light (`Wall_Bounce_Fill`) stands in for the far wall.
- **The globe itself** (`Paper_Lantern`) hangs 1.6 m overhead and is invisible to the camera. It warms the edges of the falling books.
- **Candles, sconce and street spill** are now small accents.
- **Settings.** The room above is #5A3820 at 0.10. The view stays Standard with Medium High Contrast. The light scale is 0.48.
- **v03 can still be rebuilt** with `--look candle`.

### Cover material: from plastic to matte paperboard
Why v03 looked plastic:
1. **A mirror-like clear coat** (coat 0.55 at roughness 0.12) drew long, clean highlight streaks.
2. **The fibre texture was 0.05 mm deep**, too small to show at this distance.
3. **One flat colour** on every book.
4. **Perfectly flat panels.**
5. **No light passed through the thin board.**

`Cover_Matte_Paperboard` (built by `matte_paper()`):

| Property | v03 (UV gloss) | v04 (matte board) |
|---|---|---|
| Clear coat | 0.55, roughness 0.12 | none |
| Roughness | 0.42, uniform | 0.66 to 0.80, varying across the sheet; rougher in creases |
| Specular level | 0.5 | 0.32 |
| Sheen (paper fuzz) | none | 0.28 |
| Subsurface | none | 0.10, radius 0.8 mm (thin edges glow warm) |
| Surface relief | 0.05 mm noise | 0.2 mm tooth plus about 3 mm cockle that breaks up highlights |
| Colour | flat #F3EFE7 | #E9E3D8 to #F6F2EA mottling, different per book |
| Folds | smooth geometry only | scored crease on all three folds: paler crushed fibre, rougher, a slight groove |
| Panels | flat | a shading bow on front and back, as the covers pillow over the combs |

Notes:
- The bow and creases are shading only, at about 0.25 mm. Geometry and physics are unchanged from v02.
- The inside face and the stems also get a little subsurface and stronger tooth.
- The original gloss cover can still be used with `--cover gloss`.

### Reproduce
```
python relight_gloria_evening.py -- --src Drop_v02/Drop_v02.blend --out Drop_v04/Drop_v04.blend \
    --stills 10,25,40,60,80,100,130,170,210 --still-dir Drop_v04/stills --samples 32
```

## v05: surface audit (why v04 still read as plastic)

The audit renders a 2x close-up of frame 210 (`Drop_v05_tests/surface_audit_v04_vs_v05_crop.png`, v04 on top, v05 below). A 256-sample render without the denoiser looked the same as the denoised 32-sample one, so the denoiser was not the cause. The plastic cues were in the geometry and the bump.

| Plastic cue in v04 | Why it reads as plastic | v05 fix |
|---|---|---|
| Round 3 mm bottom fold (a semicircle) | Paperboard can't bend that round; a round, glossy-shaded bead reads as moulded | Squared U fold: two 0.6 mm bends with a flat 0.9 mm spine, like a scored and folded board |
| Smooth-shaded cut edges | The 0.45 mm thickness was shaded as a soft rounded band, like an injection-moulded rim | Thickness baked into the mesh; shading split sharp at 30 degrees, so the die-cut edge is a crisp, separate face |
| Pebbled 80 µm bump | Uniform round blobs read as vinyl or leatherette | 0.1 mm fine tooth plus fibre streaks stretched along the board's grain |
| Lumpy 3 mm cockle | Dented, like soft plastic | A slow, very shallow 15 mm cockle |
| Subsurface 0.10 at 0.8 mm | Light soaked in and glowed, so it looked waxy | 0.03 at 0.3 mm: a hint of translucency only on the thin edges |
| Roughness 0.66 to 0.80, specular 0.32 | Still enough of a sheet highlight to look coated | Roughness 0.76 to 0.90, specular 0.25, sheen 0.40 for the soft fuzz paper has at grazing angles |
| Clean, even colour | Paper has fibre flecks | Darker #D6CEC0 fibre flecks mixed into the mottled stock |
| Cut edge the same as the face | Board edges are rough and dull | Edge material: roughness 0.95, specular 0.2, sheen 0.5 |

Notes:
- The new fold shape is render-only. The physics hull from v02 is unchanged; the squared corners sit within about 0.4 mm of it.
- The crease lines are recomputed for the new fold positions.
- `--cover matte` (the default) applies both `paper_geometry()` and `matte_paper()`.

### Reproduce
```
python relight_gloria_evening.py -- --src Drop_v02/Drop_v02.blend --out Drop_v05/Drop_v05.blend \
    --stills 10,25,40,60,80,100,130,170,210 --still-dir Drop_v05/stills --samples 32
```

## Branded cover artwork (Figma dieline to Blender)

**Figma dieline.** It lives in the Gloria Logo file, Case Study page, under the GLORIA 5A and 5B frames, as "Matchbook Dieline (Gloria 30-strike)". It has three artboards, each drawn as the face looks on the closed book, upright:

| Artboard | Trim | Notes |
|---|---|---|
| Matchbook FRONT | 53.98 x 47.63 mm | Art below the dashed line prints on the tuck flap (bottom 9.53 mm). The staple crown sits over it. |
| Matchbook BACK | 53.98 x 47.63 mm | The striker (6.35 mm tall, 11 mm up from the bottom fold) prints over the art. The staple clinch is near the bottom. |
| Matchbook SPINE | 53.98 x 4.0 mm | The top fold, seen from above, with the front edge at the bottom. |

- **Scale and bleed:** 10 px = 1 mm, with 3.175 mm (1/8 in) bleed on every side.
- **Layers:** the art goes in each artboard's `Artwork` layer. `Guides` is locked reference.

**Pulling the art into Blender:**
1. Export each `Artwork` layer on its own, without the guides, at 2x (20 px per mm). Through the Figma MCP this is `get_screenshot` with `contentsOnly: true` and `maxDimension: 1207`.
2. Run `apply_cover_art.py`. It works out where each row of the cover's printed strip sits (flap, bottom fold, back, top fold, front) from the model's own geometry. It mirrors the front, flap and spine as the UVs need, writes `cover_print_texture.png` next to the output, and packs it into the .blend.
3. The texture is multiplied over the paper colour in the cover material, so white areas keep the paper's mottle and fibre.

```
python apply_cover_art.py -- --src Drop_v06/Drop_v06.blend --out Drop_v07/Drop_v07.blend \
    --front art/front.png --back art/back.png --spine art/spine.png
```
