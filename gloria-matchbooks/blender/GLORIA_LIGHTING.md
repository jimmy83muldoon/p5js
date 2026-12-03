# Gloria evening lighting: audit and relight

This file records how the Gloria evening look was measured and how it was applied to the matchbook drop as Drop v03. The drop's physics are reused from v02 unchanged; only the lights, world and colour settings change.

## References

| Reference | Source | Saved as |
|---|---|---|
| Booth photo (sconces, glass block, marble table, tealights) | Gloria Instagram, @gloriabklyn | `reference/instagram_booth.jpg` |
| Website hero video, captured at 1440 x 900 | [gloriabk.com](https://gloriabk.com/) | `reference/gloriabk_hero_1440.jpg` |

- **Instagram.** The profile only serves a login wall to automated access, so the audit uses the booth photo you sent from the feed.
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

## Not done yet (options)
- **Film grain and halation.** The hero has visible grain and bloom around the lamps. This is better added in the edit or in Framer than baked into the render.
- **Lift the blacks.** The hero sits at p5 17 because of window haze. Lifting the blacks about 10 levels in the grade gets that look; the render keeps them deep so the grade has room.

## Reproduce
```
python relight_gloria_evening.py -- --src Drop_v02/Drop_v02.blend --out Drop_v03/Drop_v03.blend \
    --stills 10,25,40,60,80,100,130,170,210 --still-dir Drop_v03/stills --samples 32
```
