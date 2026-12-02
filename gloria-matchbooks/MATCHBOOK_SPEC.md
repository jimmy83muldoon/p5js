# Matchbook build spec for Blender (Gloria, Williamsburg)

This is a research brief for modelling and rendering restaurant matchbooks and matchboxes at true scale in Blender. It covers formats, dimensions, construction, materials and finishes, the style families in use around Brooklyn, and how to build each part.

**How to read the numbers**
- **Sourced:** the figure comes from a vendor listing or collector reference (see Sources).
- **Estimate:** the figure is my best working value for modelling. Check it against a real book with calipers. A box of 50 blank 20-strike books from a restaurant supplier costs a few dollars and settles every estimate here in ten minutes.

Work in millimetres (Scene > Units: Metric, Unit Scale 0.001, Length mm) so object scale stays at 1.0 and depth of field behaves physically.

---

## 1. Formats

| Format | Closed size (W x H x D) | Flat cover | Matches | Status |
|---|---|---|---|---|
| **20-strike book** (the standard) | 38.1 x 44.5 x ~5 mm (1.5" x 1.75" x ~0.2") | 38.1 x 111 to 114 mm (1.5" x 4.38" to 4.5") | 20 | Sourced |
| **30-strike book** | 50.8 x 44.5 mm (2" x 1.75") | ~54 mm wide (2 1/8") | 30 | Sourced (generic, not D.D. Bean) |
| **40-strike book** | ~76 x 44.5 mm (3" wide, similar length) | ~76 mm wide | 40 | Sourced (generic) |
| **Classic slide matchbox** | 55.4 x 36.6 x 9.7 mm (2.18" x 1.44" x 0.38") | n/a | 20 to 24 wooden | Sourced |
| **Euro / slim box** | 50.8 x 25.4 x 6.4 mm (2" x 1" x 0.25") | n/a | ~15 wooden | Sourced |
| **Cigarette-style box** | 59 x 36 x 16 mm | n/a | ~36 wooden | Sourced |
| **Lipstick box** (tall, square section) | 57 x 19 x 19 mm (2.25" x 0.75" x 0.75") | n/a | ~18 wooden | Sourced |
| **Cigar box** (long matches) | ~89 x 38 x 9.7 mm (3.5" x 1.5" x 0.38") | n/a | 15 to 30 at 3" | Sourced |

**Recommendation for Gloria:** make the 20-strike book the hero, since it's the format people collect and photograph. The classic slide box is the strongest second format. Many Brooklyn spots (Lilia, Win Son, Olmsted and Di Fara all show up in matchbox collage prints) use boxes, so render both.

---

## 2. Anatomy of a 20-strike book

From the outside, the cover is one strip folded in three places:

```
 [ FLAP 3/8" ] [ BACK 1 3/4" (printed upside down) ] [ SADDLE ] [ FRONT 1 3/4" ]
       ^ folds up over the front's bottom edge                 ^ tucks behind the flap
```

- **Front:** the main face. Its bottom ~9.5 mm tucks behind the flap when the book is closed, so keep artwork out of that zone.
- **Saddle** (also called the spine): the flat top fold between the two panels. Its width equals the book's closed thickness, about 4.5 to 5 mm (estimate; it follows from the ~0.2" closed depth, which is sourced).
- **Back:** carries the **striker**, the abrasive strip at the bottom. Reverse (back) strikers were mandated in 1973 and were universal by the end of 1978. Front strikers mark a book as pre-1978, which is a period cue you can use deliberately for a vintage look.
- **Manumark:** the tiny maker's text next to the striker, above it on back-striker covers.
- **Flap:** the bottom extension of the back, folded up over the front. It carries the "CLOSE COVER BEFORE STRIKING" line and the staple.
- **Comb:** the matches, die-cut from one card and joined at the base. The staple goes through the flap, the comb base and the back panel.
- **Stock:** sources give 14 to 18 pt paperboard for covers (0.36 to 0.46 mm), with 18 pt coated board as a common standard. Foil and embossing need the heavier caliper so the board doesn't crack.
- **Cut edge:** classic covers are a thin printed paper over a thicker grey board, so cut edges and the saddle crease show a lighter or greyer core. This detail does more for realism up close than anything else.

### Model dimensions for a 20-strike book (mm)

| Part | Value | Status |
|---|---|---|
| Cover width | 38.1 | Sourced |
| Front panel | 44.5 | Sourced (closed height) |
| Back panel | 44.5 | Sourced |
| Saddle | 4.8 | Estimate |
| Flap | 9.5 | Estimate (3/8", standard dieline) |
| Total flat length | ~103 to 114 | Sourced range: vendors quote 4.38" to 4.5" |
| Cover caliper (Solidify) | 0.40 | Sourced range 0.36 to 0.46 |
| Corner radius on die-cut corners | 0.3 to 0.5 | Estimate |
| Striker band | 34 x 6 mm, about 3 mm above the flap fold | Estimate |
| Striker grit relief | 0.05 to 0.1 mm | Estimate |
| Staple crown | ~10 mm wide, wire ~0.5 mm, legs ~4 mm | Estimate |

### Matches (book comb)

| Part | Value | Status |
|---|---|---|
| Layout | Sources disagree: one collector site describes the 20-strike comb as "four rows of five"; many modern books show two combs of 10 stacked front and back. **Check a real book before modelling.** | Conflicting |
| Stick length (base to tip) | ~38 to 40 mm, so tips sit 2 to 4 mm under the saddle | Estimate |
| Stick width | ~3 mm, with ~0.6 mm slit between sticks | Estimate |
| Stick thickness (card) | ~0.6 to 0.8 mm | Estimate |
| Comb base (joined strip under staple) | ~8 mm | Estimate |
| Head | ~5 mm tall bulb, ~3.6 mm wide, ~1.6 mm thick, rounded and slightly asymmetric | Estimate |
| Head colours | Vendors offer around 17 stock tip colours. Red, black, white and brown are the classics; colour-matched heads are a cheap premium touch. | Sourced |
| Printed sticks ("feature" books) | Premium books have 10 cardboard sticks in two rows of five, each printable. One image can run across all the sticks, or each stick can carry its own. | Sourced |

### Wooden matches (for boxes)

| Part | Value | Status |
|---|---|---|
| Stick | ~41.5 x 2 x 2 mm, square section | Sourced (standard box match) |
| Head | ~4.5 mm long, ~2.8 mm diameter | Estimate |
| Box tray + sleeve board | ~0.5 mm | Estimate |
| Box art area | 2" x 1.25" with 0.0625" safe area and 0.125" bleed | Sourced (one template) |

---

## 3. Materials and finishes (Principled BSDF starting points)

| Finish | Look | Blender setup (starting values) |
|---|---|---|
| **Uncoated board** | Chalky, flat, soaks up ink | Roughness 0.80 to 0.88, Specular IOR Level 0.3, Sheen 0.15. Faint paper-fibre noise into a Bump node at strength 0.05. |
| **Coated / gloss board** | Smooth, slight sheen | Roughness 0.35 to 0.5, Coat 0.2 at roughness 0.25 |
| **Kraft / recycled** | Brown with visible flecks | Base colour about #BC9168. Voronoi + Noise driving fleck colour; bump 0.08. |
| **Hot foil stamp** (gold, copper, silver) | Mirror-like, slightly pressed in | Metallic 1.0, roughness 0.18 to 0.3, masked by the art. Push it down 0.05 mm with Displacement and add a tiny bevel ring. |
| **Emboss / deboss** | Raised or pressed letters | Displacement from the art mask, 0.15 to 0.3 mm (Adaptive Subdivision in Cycles or a real Displace modifier), plus soft falloff via Blur. |
| **Letterpress** | Debossed ink with a darker edge | Deboss 0.1 to 0.15 mm, ink roughness 0.9, a slightly darker ink line at the edges |
| **Spot UV** | Glossy patches on a matte board | Mix two BSDFs by mask: base roughness 0.85, UV areas roughness 0.08 plus Coat 0.6 |
| **Fluorescent spot ink** | Neon pink or yellow | Saturated base colour plus a very low Emission (0.2 to 0.5). Don't bloom it; real fluorescent ink only looks bright. |
| **Striker strip** | Dark grey grit | Base #3B3530, roughness 0.95, high-frequency Musgrave/Noise into Displacement 0.08 mm, scattered lighter specks |
| **Match head** | Waxy, slightly glossy bulb | Roughness 0.45 to 0.6, faint Subsurface (weight 0.05, small radius), a little colour variation per head through Object Info Random |
| **Card stick** | Off-white card | Base #E8E3D8, roughness 0.85, darker edge on the slit faces |
| **Staple** | Brushed steel | Metallic 1.0, roughness 0.3, anisotropic 0.4 |
| **Cut edge core** | Grey board inside | A separate material on the Solidify rim faces: #CFCBC2, roughness 0.9 |

Texture resolution: the cover is about 38 x 111 mm flat, so 600 dpi gives roughly 900 x 2600 px. Use 1200 dpi (about 1800 x 5300) for macro shots where the frame is filled by the type.

---

## 4. Build method in Blender

1. **Cover strip.** Make a plane at the full flat size and UV it 1:1 to the print artwork. The p5.js sketch already in this folder exports print strips with the correct layout (back upside down, flap upright), so they can go straight on as image textures. Add loop cuts on the three fold lines with two or three extra loops each so the folds can round. Add Solidify at 0.40 mm with rim material index 1 for the grey core.
2. **Folding.** Rig it with three bones (one per fold) or with per-fold Simple Deform (Bend) modifiers limited by vertex groups. The book can then animate from flat to closed to open. For stills, apply the closed pose and keep a shape key for open.
3. **Crease softness.** Bevel the fold loops at about 0.3 mm. Paper never folds to a perfect corner, and the saddle should bulge slightly.
4. **Comb.** Use Geometry Nodes: a stick instanced along X with a gap, joined to a base strip, with the head as a separate instance on top. Add a Random Value of ±1 to 2 degrees of tilt and ±0.2 mm of height per stick so it doesn't look CG. Stack the second comb behind and about 2.5 mm lower if the reference book shows two combs.
5. **Staple.** Draw a small curve with a 0.25 mm bevel, then fold the legs behind the back panel.
6. **Striker.** Make a separate thin mesh, or use a displacement-masked area on the back. Add wear: a few curved scuff marks where matches were struck makes the book look used.
7. **Matchbox.** Build the sleeve as a box with Solidify at 0.5 mm, two strikers on the long sides, and the label UV'd around it. Inset the tray 0.4 mm and pull it out 30 to 40 percent for the hero shot.
8. **Imperfection pass.** Before calling a model finished, check for these signs of real use:
   - slight cover warp (Displace with a large Noise at 0.2 mm)
   - a soft dent at the thumb position
   - one match bent or torn out
   - faint ink misregistration on two-colour designs (offset one colour by 0.05 to 0.1 mm)

**Lighting and camera notes for this scale:**
- A matchbook is only 44 mm tall. Shoot macro: 100 to 135 mm lens, 0.3 to 0.5 m from the book.
- Use f/5.6 to f/8. At f/2.8 only a few millimetres stay sharp.
- One large soft key at 45 degrees, plus a low grazing light to bring out emboss, letterpress and striker grit. Foil needs something bright to reflect, so place a white card or area light where the foil will catch it.

---

## 5. Style families seen around Brooklyn and NYC

| Style | References | What defines it | Finish to sell it in render |
|---|---|---|---|
| **Supper-club classic** | Gage & Tollner revival (Order studio identity carried onto matchbooks), JG Melon (cited by a collector as the most thought-out design), mid-century NYC deli books in the NYPL collection | Cream or white board, script or engraved-serif name, thin rule border, 1 to 2 spot colours, "close cover" flap copy | Uncoated board, gold foil detail, slight letterpress |
| **Restrained modernist** | M&Co.'s 1985 matchbook for Florent (Cooper Hewitt), a single black line drawing on speckled brown stock, printed inside out | Kraft or speckled stock, one line drawing, lots of empty space, small lowercase name | Kraft material, 1-colour black, matte |
| **Neon / night** | Please Tell Me, Williamsburg (neon-pink martini glass; reportedly gone within 48 hours of restocking) | Dark board with fluorescent ink, made for photos | Fluorescent ink material, coated dark board |
| **Typographic / oversized** | Contemporary NYC bars such as Reception Bar (oversize format, brightly coloured sticks, three designs) | Huge cropped type, type wrapping over the saddle, bold colour blocking | Flat 2-colour ink, coloured heads |
| **Pattern-led** | Common in all-day cafes | Checks, stripes or tile, recognizable from across the room | Coated board, crisp edges |
| **Chinatown vintage** | Early 20th-century NYC Chinatown books | Golds, reds and yellows with Chinese-style English lettering | Gold foil on red |
| **Novelty formats** | The Standard's tiny cube boxes; printed-stick "feature" books | The format itself is the idea | Model the special format |

**Brooklyn context:**
- Lilia (567 Union Ave, a few doors from Gloria), Sisters, Habibi and Cafe Spaghetti are listed among Brooklyn spots that give out branded matches.
- One NYC collector has mapped about 450 places that do.
- The revival is driven by collectors, Instagram and framed matchbook shadowboxes, so render for close-up photography rather than as a background prop.

---

## 6. Production reality check (so the render matches what Gloria could print)

- **Cost.** One or two spot colours on stock board is cheapest. Full colour, foil and embossing add cost: buyer guides suggest $0.20 to $0.50 extra per book for foil or embossing, plus setup fees of about $25 to $75.
- **Minimums.** They vary a lot by vendor: from 25 units (Vistaprint, full colour, front, back and spine) to 1,000 to 2,500 for traditional runs.
- **Limited print areas.** Some vendors print only the front flap, and some only single-colour screen printing. Confirm print areas with the vendor before finalizing designs.
- **Imprint area.** Front and back are about 1.25" x 1.375" each. The saddle and flap are about 0.3" x 1.375".

**Gloria details to confirm before final art:** The Infatuation lists Gloria at 544 Union Ave, Williamsburg, as an all-day, Australian-leaning restaurant from the team behind Glory Days downstairs. Check name styling, address and any handle with the restaurant.

---

## Sources

- [WebstaurantStore, D.D. Bean 20-strike](https://www.webstaurantstore.com/bulk-matchbooks-case/564MATCHBOOK.html)
- [PrintGlobe, 20-strike size](https://www.printglobe.com/answers/4870410/What-size-is-a-20-strike-matchbook)
- [PrintGlobe, imprint areas](https://answers.printglobe.com/4887583/What-are-the-specifications-for-the-imprint-area-on-custom-matchbooks)
- [Canterbury Gifts, 20-strike](https://www.canterberrygifts.com/20-strike-matchbook/)
- [The Match Muse, 30-strike](https://thematchmuse.com/product/custom-matchbooks-30-strike/)
- [The Match Muse, paper stock](https://thematchmuse.com/matchbook-paper-stock-options-explained-for-custom-prints/)
- [Route 66 matchcovers](http://rt66.x10host.com/matchcovers/matchcovers.html)
- [Matchpro sizes](https://matchpro.org/Sizes.html)
- [Matchpro vocabulary](https://matchpro.org/Vocabulary.html)
- [Matchpro strikers](https://matchpro.org/Strikers.html)
- [Measurement Of, matchstick and matchbox dimensions](https://www.measurementof.com/standard-matchstick-and-matchbox-dimensions)
- [Promotional Matches, printed sticks](https://www.promotionalmatches.com/matchbooks/premium-feature-matchbooks/)
- [Ibex Packaging, finishes](https://ibexpackaging.com/custom-matches/)
- [Roll Your Own Papers, 2026 custom matchbook guide](https://www.rollyourownpapers.com/blogs/the-roll-your-own-papers-blog/order-custom-matchbooks-the-ultimate-2026-guide)
- [Vistaprint custom matches](https://www.vistaprint.com/stationery/stationery/party-supplies/custom-matches)
- [Amazon, classic matchbox 2.22 x 1.375 x 0.46](https://www.amazon.com/Custom-Imprint-Classic-Matchbox-inches/dp/B0F55LLW1S)
- [Amazon, lipstick matchbox](https://us.amazon.com/Custom-Lipstick-Matchbox-inches-Sticks/dp/B0F5J1LQMG)
- [Sudek, cigar matches](https://www.sudekusa.com/euro-matchbox-import-3-inch)
- [Templi, Euro matchbox](https://www.templi.com/p/matchbox-bx3-euro-domestic-2-25x1-5x0-4-atlas-match)
- [Cooper Hewitt, Florent](https://www.cooperhewitt.org/2017/08/18/inside-out-and-upside-down/)
- [NYPL deli and restaurant matchbook covers](https://digitalcollections.nypl.org/collections/deli-and-restaurant-matchbook-covers)
- [GDUSA, Gage & Tollner rebrand](https://gdusa.com/order-rebrands-brooklyn-dining-landmark/)
- [SecretNYC, where to get matchbooks](https://secretnyc.co/where-to-get-matchbooks-nyc/)
- [Byline, NYC match collector](https://www.bylinebyline.com/articles/nyc-match-collector)
- [NY Post via Yahoo](https://uk.style.yahoo.com/hottest-item-york-bars-restaurants-233205647.html)
- [Tasting Table](https://www.tastingtable.com/693525/restaurant-matchbooks-hotels/)
- [Salon](https://www.salon.com/2025/11/22/restaurant-matchbooks-strike-again)
- [Etsy, Brooklyn matchbox collage](https://www.etsy.com/listing/1689660051/brooklyn-new-york-matchboxes-matchbooks)
- [The Infatuation, Gloria](https://www.theinfatuation.com/new-york/reviews/gloria-williamsburg)
