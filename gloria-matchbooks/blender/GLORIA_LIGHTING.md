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
