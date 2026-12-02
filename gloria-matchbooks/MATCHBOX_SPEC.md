# Matchbox render spec: options, materials, and the falling-pile shot

This is a research spec only, with no branding or graphic design. It gives you what you need to model real matchboxes in Blender and render a portrait shot for Framer in which boxes fall into frame and pile up until the frame is full.

**How to read the numbers**
- **Sourced:** taken from a vendor listing, a safety data sheet or a patent (see Sources).
- **Estimate:** my modelling value. Check it against a real box with calipers before final renders.

Work in millimetres (Unit Scale 0.001, Length mm) so object scale stays 1.0 and the physics run at real size.

---

## 1. Four options

| # | Option | Outer size, W x H x D | Contents | Status |
|---|---|---|---|---|
| A | **Classic slide matchbox** (the restaurant-table standard) | **55.4 x 36.6 x 9.7 mm** (2.18" x 1.44" x 0.38") | 20 to 24 wooden matches | Sourced |
| B | **Slim Euro box** | **50.8 x 25.4 x 6.4 mm** (2" x 1" x 0.25") | ~15 wooden matches | Sourced |
| C | **Cigarette-size slide box** (deeper, holds more) | **59 x 36 x 16 mm** | ~36 wooden matches | Sourced |
| D | **20-strike paper matchbook** (folded card, not a box) | **38.1 x 44.5 x ~5 mm** closed (1.5" x 1.75"); flat cover 38.1 x 111 to 114 mm | 20 card matches | Sourced (depth from a ~0.2" figure) |

Also exist, not recommended here: the lipstick box (57 x 19 x 19 mm, ~18 matches) and the cigar box (~89 x 38 x 9.7 mm, 3" matches).

**Recommendation:** use A as the main box (60 to 70 percent of the pile), with B and C for size variety and a few D books for a change of silhouette. A pile of one identical box looks like a texture tile, and a mix of sizes looks real.

---

## 2. What each part is made of

### Box sleeve and tray (A, B, C)
- **Board:**
  - Thin folding paperboard. Light cartons in general run 0.2 to 0.6 mm (sourced as a general range; I found no matchbox-specific caliper).
  - Use **0.45 mm** for the sleeve and **0.40 mm** for the tray (estimate).
  - It's usually **duplex**: a smooth white clay-coated printed face over a grey recycled back (sourced for duplex board in general).
  - So the outside is printed and smooth, while the inside of the sleeve and the whole tray interior show **grey or kraft-brown unprinted board**.
- **Cut edges:** you'll see the grey core in a thin line on every cut edge. This sells the realism.
- **Construction:** the sleeve is a folded tube with a glued overlap seam on one face (about 6 to 8 mm wide, estimate). The tray is a die-cut open box with folded, glued corners and slightly rounded fold edges.
- **Fit:** the tray sits about 0.3 to 0.5 mm inside the sleeve all round (estimate).

### Striker (the brown strips on the sleeve's long sides)
- **What it's made of:** **red phosphorus** mixed with **powdered glass** (the grit) and a **binder** (sourced). Friction turns a trace of red phosphorus into white phosphorus, which ignites and lights the head.
- **Look:**
  - dark red-brown to near black, matte and gritty
  - slightly raised, about 0.05 to 0.1 mm (estimate)
  - on used boxes, light scratch arcs where matches were struck

### Wooden matches (A, B, C)
- **Stick (splint):**
  - **Aspen** wood, about 80 percent of the match by weight on one commercial safety data sheet (sourced).
  - Treated with **monoammonium phosphate**, a flame retardant that stops the stick glowing after it's blown out (sourced).
  - Paraffin wax is commonly soaked into the top of the stick so the flame catches the wood. My searches didn't confirm this, so treat it as unverified.
- **Size:** standard box match about **41.5 mm long x 2 x 2 mm square section** (sourced).
- **Look:**
  - pale cream to straw aspen with very fine, straight, low-contrast grain
  - slightly fuzzy, split-looking faces rather than milled-smooth ones
  - a faint darker, slightly glossy band just below the head where the wax soaked in

### Card matches (D)
- **Stick:** die-cut from recycled paperboard into a comb joined at the base and stapled into the cover. Estimate about 3 mm wide, 0.6 to 0.8 mm thick, 38 to 40 mm long.
- **Cover:** 14 to 18 pt paperboard (0.36 to 0.46 mm), with 18 pt coated board common (sourced).

### Heads (all types)
- **What they're made of (safety match):**
  - **Potassium chlorate**, the oxidizer, at roughly **40 to 60 percent** of dry weight (sourced, patent literature)
  - **sulfur** or another fuel (antimony sulfide in some formulas)
  - **powdered glass** and other fillers for friction and body
  - a **binder** to hold it together (animal glue or gelatin is traditional; starch in some)
  - **dye** for colour (sourced in general terms)
- **Shape:**
  - Wooden match: a teardrop bulb about 4.5 mm long and 2.8 to 3.2 mm across, wider than the stick, slightly irregular and a little flattened on two sides (estimate).
  - Card match: a rounded blob over the top of the stick, about 5 mm tall and 3.6 mm wide (estimate).
- **Look:**
  - satin to matte with a slightly porous, sandy micro-surface
  - colours are dyed: red, brown, black, white, plus many custom colours (vendors list about 17 stock tip colours)

---

## 3. Blender material starting points (Principled BSDF)

| Material | Base colour | Roughness | Other |
|---|---|---|---|
| Printed sleeve face (coated) | your art or a plain swatch | 0.35 to 0.5 | Coat 0.15. Paper-fibre noise into Bump at strength 0.03. |
| Uncoated or kraft sleeve | #BC9168 (kraft) or flat colour | 0.8 to 0.88 | Sheen 0.15, fleck noise into colour, bump 0.06 |
| Board interior and cut edges | #CFCBC2 grey, or #A88C6A kraft | 0.9 | Assign to the Solidify rim faces |
| Striker | #3B2B25 to #2A211D | 0.95 | High-frequency noise into Displacement at 0.08 mm. Lighter specks (glass grit) via Voronoi. |
| Aspen stick | #E9D9B5 to #DCC69C | 0.75 | Wave or Noise stretched along the stick for grain at very low contrast; per-object Random hue ±3 percent |
| Wax band below head | stick colour, 8 percent darker | 0.45 | Blend over the top ~6 mm of the stick |
| Head | dyed colour, e.g. #8E1F1A | 0.55 to 0.7 | Fine noise bump at 0.1; Subsurface weight 0.03; per-object Random value ±8 percent |
| Card stick (book) | #E8E3D8 | 0.85 | Darker slit faces |
| Staple (book) | steel grey | 0.3 | Metallic 1.0, Anisotropic 0.4 |

**Texture resolution:** the sleeve face is only 55 mm wide. 2K textures are plenty for the pile. Use 4K only if a macro shot is planned.

---

## 4. Modelling notes

- **Sleeve:** a box mesh at the outer size, inset the inner volume, then Solidify at 0.45 mm with the rim on material index 1 (grey core). Bevel 0.2 mm with 2 segments on the folds. Add a 0.1 mm step for the glued overlap seam.
- **Tray:** an open box at sleeve size minus clearance, Solidify 0.40 mm, bevel 0.15 mm.
- **Matches in the tray:** don't simulate them. Use Geometry Nodes to place 20 to 36 match instances in loose rows with ±1 degree tilt and ±0.3 mm jitter, then realize the instances once.
- **Proxy for physics:** each box simulates as a single **Box** collision shape at its outer size, with the detailed model parented to or driven by it. This keeps the sim fast and stable.
- **Variety:** make two or three versions of each box:
  - closed
  - tray pushed out 30 to 40 percent (a few, for silhouette)
  - slightly dented or warped (Displace with a large Noise at 0.2 mm)

---

## 5. The shot: boxes fall into frame and pile up

### 5.1 Output size for Framer (portrait)

The portrait cards on the Partner Studio home page measure about **0.86:1** (e.g. 250 x 290 and 180 x 225 frames). Confirm which frame this goes in. The two safe options are:

| Ratio | Render size (2x for retina) | Notes |
|---|---|---|
| **4:5** | **1080 x 1350** (or 2160 x 2700 master) | Standard portrait; safe if the frame is 0.8 to 0.86 and set to Fill |
| **0.86:1** | **1720 x 2000** | Exact match to the existing project cards |

- Render a master at 2x the largest display size, then export a web version.
- For video in Framer:
  - H.264 MP4 at 24 or 30 fps
  - 6 to 8 seconds (180 to 240 frames at 30 fps)
  - aim for **under about 5 MB**
  - add a WebM if file size matters
- The end frame is a full pile, so either hold it or have Framer show a still poster of the final frame after playback.

### 5.2 Camera
- **Top-down view looking straight at the floor**, boxes falling from above the camera into view. That reads as falling "onto the viewport".
- **Lens:** 85 mm at about 1.1 to 1.3 m above the floor, framing roughly **240 x 300 mm** of floor (4:5). A long lens keeps boxes from distorting as the pile rises toward the camera.
  - An orthographic camera is an option for a flat graphic look.
- **Focus:** f/8 to f/11 at this distance, focused on the final pile top (about 40 to 60 mm above the floor). Pile height changes as it builds, so either keep a deep f-stop or keyframe the focus distance to follow the pile top.
- **Clip start:** set it so boxes passing very close to the lens don't get cut. Spawn them just above the camera, out of view.

### 5.3 How many boxes
- Frame area: 240 x 300 = 72,000 mm².
- One classic box footprint: 55.4 x 36.6 ≈ 2,030 mm², so about **36 boxes would tile one perfect layer**.
- Random piles need about **3 to 4 times** tiled coverage before no floor shows: **110 to 150 boxes inside frame**.
- Boxes slide and tumble out, so drop over an area about 30 percent larger each way (about 1.7 times the area).
- **Total: about 250 to 350 boxes.** Start with 250, check the last frame, and add more if any floor shows.
- Mix: about 60 percent A, 15 percent B, 15 percent C, 10 percent D.

### 5.4 Rigid body settings (Blender rigid body world, real scale)

| Setting | Value | Why |
|---|---|---|
| Collision shape | Box | Fast and accurate for boxes |
| Collision margin | 0.0002 to 0.0004 m (0.2 to 0.4 mm) | The default 4 cm margin is far bigger than a matchbox |
| Mass | A: ~6 g, B: ~3 g, C: ~10 g, D: ~3 g (estimates) | Weigh real ones if you can |
| Friction | 0.5 to 0.6 | Paper on paper |
| Bounciness | 0.05 to 0.1 | Card barely bounces |
| Damping | translation 0.1, rotation 0.2 | Calms the jitter at rest |
| Scene: substeps per frame | 20 to 30 | Small objects tunnel through each other at low substeps |
| Scene: solver iterations | 20 to 30 | Stable stacking |
| Floor | Passive, Box or Mesh shape, friction 0.6 | |

Don't scale the scene up 10x to stabilize the sim. It makes the boxes fall as if they were ten times bigger, which reads as slow motion. Keep real scale and raise the substeps instead.

### 5.5 Timing the build
Bullet gives no easy "spawn over time", so script the release:
1. Place all boxes in a spawn volume above the camera with random rotation, hidden from render.
2. Give each box a release frame spread over frames 1 to about 150 (ease-out so the release rate drops near the end). Keyframe **Animated = on** and **hide_render = True** until that frame, then Animated off and hide_render False on the release frame.
3. Bake the rigid body cache, then convert it to keyframes (Object > Rigid Body > Bake To Keyframes) so render jobs don't recompute physics.
4. Let the last 30 to 60 frames settle with no new releases, so the end state is still.

Falling from 1.2 m takes about 0.5 s (√(2h/g)), so boxes released at frame 150 land by about frame 165 at 30 fps.

### 5.6 Checks before final render
- **Coverage:** on the last frame, temporarily make the floor emit pure magenta and render a 25 percent still. Count magenta pixels. Anything above zero means more boxes, or a denser drop over the gaps.
- **Stills first:** render frames 1, 30, 60, 90, 120, 150, 180 and the last at 50 percent and 32 samples, and tile them into a contact sheet.
- **Interpenetration:** scan for overlapping boxes every 3 frames (BVH overlap) and fix any with more substeps.
- **Hidden until released:** confirm no box is visible before its release frame.
- **Colour check:** sample a head and a sleeve colour in the final frame against the swatches so the lighting isn't washing them out.

### 5.7 Lighting
- One large soft overhead key, slightly off axis (about 15 degrees) so box sides get some shading.
- A weak fill from the opposite side.
- A gentle grazing light to bring out striker grit and board texture.
- Keep the background floor a neutral mid tone, since it disappears by the end anyway.

---

## Sources
- [Amazon, classic matchbox 2.22 x 1.375 x 0.46 in](https://www.amazon.com/Custom-Imprint-Classic-Matchbox-inches/dp/B0F55LLW1S)
- [Templi, Euro matchbox](https://www.templi.com/p/matchbox-bx3-euro-domestic-2-25x1-5x0-4-atlas-match)
- [Sudek, Euro and cigar matchboxes](https://www.sudekusa.com/euro-matchbox-import-3-inch)
- [Sudek, domestic matchboxes](https://www.sudekusa.com/custom-printed-matches---style-1020)
- [Swagstore, cigarette box matches](https://swagstore.net/product/cigarette-box-matches/)
- [Amazon, lipstick matchbox](https://us.amazon.com/Custom-Lipstick-Matchbox-inches-Sticks/dp/B0F5J1LQMG)
- [WebstaurantStore, D.D. Bean 20-strike](https://www.webstaurantstore.com/bulk-matchbooks-case/564MATCHBOOK.html)
- [PrintGlobe, 20-strike size](https://www.printglobe.com/answers/4870410/What-size-is-a-20-strike-matchbook)
- [Measurement Of, matchstick and matchbox dimensions](https://www.measurementof.com/standard-matchstick-and-matchbox-dimensions)
- [Purdue, Diamond Safety Matches SDS](https://www.physics.purdue.edu/primelab/safety/MSDS/SDS/Diamond%20Safety%20Matches.pdf)
- [US5476557A, match head formulations](https://patents.google.com/patent/US5476557)
- [US5259899A, ferrophosphorus match heads](https://patents.google.com/patent/US5259899)
- [Britannica, match](https://www.britannica.com/science/match-tinder)
- [Promotional Matches, tip colours and printed sticks](https://www.promotionalmatches.com/matchbooks/premium-feature-matchbooks/)
- [Ibex Packaging, finishes](https://ibexpackaging.com/custom-matches/)
- [The Match Muse, paper stock](https://thematchmuse.com/matchbook-paper-stock-options-explained-for-custom-prints/)
- [Half Price Packaging, duplex board](https://www.halfpricepackaging.com/duplex-chipboard-boxes)
- [Unibo, grey board](https://adu.unibo.it/pack/en/materials/cartoncino-grigio-pressato)
