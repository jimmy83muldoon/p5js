# 30-Strike Specialty Matchbook: construction spec for the Blender model

The reference product is the Promotional Matches **30-Strike Specialty Matchbook** (4-colour print, Red PMS 032 tips). This file records what the product is made of and how it's put together. It also says where each number in `build_matchbook_30.py` comes from.

- **Sourced:** taken from a vendor listing, a data sheet or a patent.
- **Estimate:** my modelling value. Check it with calipers on a real book before final renders.

The vendor pages block automated fetches from this environment, so the sourced facts below come from search-result extracts of those pages and from the earlier research in `../MATCHBOX_SPEC.md`.

## 1. Overall size

| Item | Value | Status |
|---|---|---|
| Closed width | 2-1/8 in (53.98 mm) | Sourced (specialty listing) |
| Closed height | 1-7/8 in (47.63 mm) | Sourced |
| Closed depth | about 3/8 in (9.5 mm) across the flap and staple, thinner at the top | Sourced for a similar 30-strike (Golden Grove lists 0.375 in); model is about 4.8 mm at the saddle and 6 to 7 mm at the flap |
| Matches | 30 cardboard stems, two rows of 15 | Sourced |
| Stock-colour 30-strike (for comparison) | 2 x 1-7/8 in | Sourced; the specialty book is 1/8 in wider |

## 2. Cover

**How it's built.** The cover is one strip of board, folded twice and tucked.

From the outside, reading up the flat strip:
1. **Flap**, 3/8 in. It folds up over the front cover's bottom edge, and the staple goes through it.
2. **Back panel.** It's printed upside down on the flat sheet so it reads upright once folded.
3. **Saddle (spine)**, about 4 mm. This is the top edge you see when the book is closed.
4. **Front panel.** Its bottom edge tucks under the flap.

**Flat size from the model:** 53.98 x 108.53 mm (2.125 x 4.273 in), plus a 1/8 in bleed all round. See `Matchbook30_v01/dieline_flat_cover.png`. Panel lengths:

| Panel | Length |
|---|---|
| Flap | 10.37 mm |
| Back | 48.09 mm |
| Saddle | 4.00 mm |
| Front | 46.07 mm |

These lengths are measured along the board's mid-surface, the same measure the model's UVs use. Artwork placed on this dieline therefore lands exactly where the model expects it.

**Stock.**
- 14 to 18 pt coated paperboard (0.36 to 0.46 mm). 18 pt is the common choice. Sourced as a range; the model uses 0.45 mm.
- Coated (clay) white face outside. The inside is the uncoated back of the same sheet, slightly warmer and duller.
- The cut edge shows the board's fibrous core. It's a touch darker and greyer than the face.

**Printing.**
- The base price covers 1 colour on the full outer cover, with a UV gloss coat. Sourced.
- Up to 4-colour (CMYK, full colour) is available. Sourced.
- PMS matching is offered only for 1 to 3 spot colours. Full-colour digital doesn't guarantee a PMS match. Sourced.
- Inside-cover printing costs 30% more. Sourced.
- The striker strip is not printed. Sourced ("excluding striker").
- Lead time is 8 to 13 weeks. A full-colour quick-ship 30-strike exists: full bleed inside and out, under 12 business days, minimum 200 books. Sourced.

**Render look.**
- Outside: semi-gloss UV coat. Model: coat weight 0.55, low roughness.
- Inside: matte, no coat.
- The UV gloss is what catches a hot specular streak along the saddle fold in photos.

## 3. Matches (the combs)

**Construction.** Each row of 15 is die-cut from a single sheet of board as a **comb**: the stems are joined at a solid base. The two combs sit back to back, and the staple through the flap holds both combs and the cover together.
- The comb base hides under the flap.
- The front comb sits lower, so its heads clear the rear row's heads.

**Stem material.**
- Recycled paperboard, not wood. Sourced.
- Treated with monoammonium phosphate as a flame retardant, so it doesn't glow after it's blown out. Sourced.
- Stem colour on the specialty 30 is assumed white. Promotional Matches' 40-strike specialty uses black stems, so confirm on a sample.

| Item | Value | Status |
|---|---|---|
| Stem width | 3.0 mm | Estimate |
| Stem board | 0.8 mm | Estimate |
| Stem pitch | (53.98 - 2 x 1.0 inset) / 15 = 3.47 mm, so the slits are about 0.47 mm | Estimate |
| Comb base height | 8.6 mm | Estimate |

**Heads.** The heads are dipped, so each one is a flattened teardrop, wider than the stem and thicker front to back.
- Model size: 5.0 tall x 3.15 wide x 2.1 thick (mm), estimate. Neighbouring heads keep a gap of about 0.3 mm.
- Chemistry: potassium chlorate oxidiser (roughly 40 to 60 percent of dry weight), with sulfur or another fuel, glue binder, filler and pigment. Sourced from patent literature and an SDS.
- Surface: a satin, slightly lumpy dip. No two heads are identical, so the model uses six lumpy shape variants plus per-head size, tilt and tint jitter.

**Tip colours.** Promotional Matches lists 17 tip colours. The 15 names I could confirm are in `TIP_COLOURS` in the script, and the selected one is **Red PMS 032**: sRGB about #EF2B2D. The other RGB values are approximations; match them to swatches before client renders.

## 4. Striker (strike pad)

- **Material:** red phosphorus, powdered glass grit and binder, printed or coated as a strip. Sourced.
- **Look:** a dark red-brown, matte, gritty band with a slight raised feel. Model colour #3A2620 with voronoi grit bump.
- **Placement:** on the outside of the back cover, near the bottom, above the staple clinch. That's the US standard since the safety rules of the 1970s; it's inferred from the vendor's "excluding striker" wording, not stated.
- **Size:** about 1/4 in tall, nearly full width with about 2.5 mm side margins. Estimate.

## 5. Staple (the "nail")

- **What it is:** a single flat wire staple, driven from the front through the flap, both combs and the back panel, and clinched flat on the back.
- **Finish:** bright zinc (galvanised) plated steel. It reads as a slightly bluish cool grey with a soft brushed anisotropic highlight, never chrome-mirror.
- **Model values:** metallic 1.0, roughness 0.26, anisotropy 0.5, colour #C9CDD1.
- **Crown:** about 1/2 in wide, centred, at half the flap height. Estimate.
- **Wire:** about 0.75 x 0.45 mm. Estimate.
- **Clinch:** the legs fold inward on the back, about 3.6 mm each. Estimate.
- The crown indents the flap slightly. Add a tiny dent or AO there in final shading.

## 6. Things to check on a physical sample

1. Stem colour (white or black) on the specialty 30.
2. Whether the head rows are staggered or in line, and the exact front-row drop.
3. True closed depth at the saddle and at the flap.
4. Striker height and its distance from the bottom fold.
5. Staple crown width and where it sits from the bottom.
6. The two tip colour names I couldn't confirm.
7. Board caliper (14, 16 or 18 pt) and whether the inside is grey-backed.

## 7. Audit log (v01)

Rendered views, all in `Matchbook30_v01/renders/`:
- **Closed:** front and back 3/4, front, back, side and top orthographic, underside 3/4, staple macro, striker macro.
- **Half-open (95 degrees):** front 3/4, side orthographic.
- **Open (150 degrees):** front 3/4, front and side orthographic, head macro, inside cover.
- **UV check (`uv_audit/`):** the panel-tinted grid on the closed and open book.

What the audit found and fixed:
1. **Blown-out exposure.** Fixed: the lights are scaled to 0.3, so the off-white cover renders at about sRGB 190 to 215.
2. **UV grid tints shifted about 2.5 mm toward the front.** The test texture's panel labels used an approximate fold maths. It now shares `fold_positions()` with the dieline. Front, saddle and back now read pure green, yellow and blue.
3. **Heads touching and too smooth.** Fixed: they're narrower now, with six lumpy variants and rougher shading.
4. **Underside camera black, because it was below the floor.** Fixed: that camera now hides the floor and lifts the world light.

## 8. Model files

- `build_matchbook_30.py`: builds the whole book from the constants above.
  ```
  python build_matchbook_30.py --out X.blend --state closed|half|open [--tip "Red PMS 032"] [--audit-texture]
  ```
  - `--audit-texture` maps a panel-tinted 5 mm grid onto the cover, to check the UVs and folds.
  - `--light-scale` scales the studio lights. 0.3 is calibrated for the Standard view transform.
- `make_dieline.py`: draws the flat cover dieline from the model's own fold geometry.
- `Matchbook30_v01/`: closed, half-open and open `.blend` files, audit renders and the dieline.
- Colour management is **Standard**, not AgX, so PMS reds stay red. AgX pushes Red 032 toward pink.

## Sources
- [Promotional Matches, 30-Strike Specialty Matchbook](https://www.promotionalmatches.com/matchbooks/30-strike-specialty-matchbook/)
- [Promotional Matches, premium feature matchbooks (tips, sticks)](https://www.promotionalmatches.com/matchbooks/premium-feature-matchbooks/)
- [Golden Grove, 30-strike dimensions](https://shopgoldengrove.com/)
- [The Match Muse, 30-strike](https://thematchmuse.com/product/custom-matchbooks-30-strike/)
- [The Match Muse, paper stock](https://thematchmuse.com/matchbook-paper-stock-options-explained-for-custom-prints/)
- [Purdue, Diamond Safety Matches SDS](https://www.physics.purdue.edu/primelab/safety/MSDS/SDS/Diamond%20Safety%20Matches.pdf)
- [US5476557A, match head formulations](https://patents.google.com/patent/US5476557)
- [Britannica, match](https://www.britannica.com/science/match-tinder)
