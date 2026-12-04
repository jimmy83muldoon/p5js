# Matchbook drop: physics sim notes

`sim_matchbook_drop.py` builds 20 closed 30-strike matchbooks, simulates them falling onto the camera, and bakes the result into `Drop_v01/Drop_v01.blend`. The baked file plays in any Blender without re-simulating.

## The shot
- **Camera:** sits 15 cm below an invisible glass floor (the lens plane) and looks straight up. It's a 30 mm lens at f/5.6, focused on the glass.
- **Frame:** at the glass it's 9.6 x 12 cm, a 4:5 portrait. Set `--aspect` and `--res` for another size.
- **Drop:** books are released from 0.8 to 1.8 m up over 2.6 s.
- **Timing:**
  - 0 to 0.5 s: first specks appear.
  - About 1 s: the pile starts.
  - About 3 s: the frame is full.
  - 4 s: everything is still.
- The clip runs 6 s at 30 fps (180 frames).

## Why MuJoCo instead of Blender rigid bodies
- **Small objects:** Blender's Bullet solver is unreliable for objects a few centimetres across without scaling the scene.
- **No air model:** without aerodynamics, a 4.7 g card falls like a brick.
- **What MuJoCo adds:** its ellipsoid fluid model applies drag, lift and rotational damping, which is what makes cards wobble and drift as they fall. The contacts are stiff and stable at real scale, with a 0.4 ms timestep.

## Physical inputs
| Item | Value | Basis |
|---|---|---|
| Matchbook mass | 4.66 g | Computed from the model's own part volumes and material densities |
| Mass breakdown | cover 1.76 g, stems 1.99 g, heads 0.79 g, striker 0.05 g, staple 0.06 g | Same |
| Centre of mass | about 2 mm toward the front of centre, 24.8 mm up (heads and staple almost balance) | Same |
| Inertia | full tensor from the same meshes | Same |
| Collision shape | convex hull of the closed book | |
| Air | density 1.204 kg/m3, viscosity 1.81e-5 Pa s | 20 C |
| Friction | coated board on glass 0.35, board on board 0.45 | Estimate |
| Bounce | stiff, under-damped contact, so a flat landing rebounds under 1 mm and a corner strike can hop a few cm | |

Material densities (kg/m3): cover 667 (18 pt board at 300 g/m2), stems 650, heads 1600, striker 1800, staple 7850. These are estimates. Weigh a real book: the sim's 4.66 g should be within about 10%.

## Measured from the v01 bake
- **Peak speed:** 4.5 m/s. In a vacuum it would be 5.9 m/s; air drag and pile impacts slow it.
- **Rebound:** median under 1 mm. The largest is a 4.4 cm hop from a corner-first strike.
- **Settling:** the fastest book is at 10 mm/s at 3.5 s and under 1 mm/s from 4 s.
- **Coverage:** 98% of the frame is hidden by books at the end.

## Aiming
Each book is first dropped alone to measure its air drift, then its release point is offset so it lands on its target. Targets cover 90% of the frame.

After landing, collisions in the pile take over. These are chaotic, so the script tries `--search N` seeds and keeps the one that covers the most of the frame. Seed 7 covers 98% with 20 books. With 10 books and a 1.6 s drop window, the best of 6 seeds covers 81% at the default camera depth, and 87% with `--cam-depth 0.10`, where each book fills most of the frame width.

## Re-running
```
python sim_matchbook_drop.py --out Drop_v02/Drop_v02.blend --count 20 --seed 7
python sim_matchbook_drop.py --out Drop_v02/Drop_v02.blend --count 10 --drop-window 1.6 --search 12
```

## Options
| Option | What it sets |
|---|---|
| `--heights 0.8,1.8` | Release height range above the glass |
| `--drop-window 2.6` | Seconds over which books are released |
| `--spread 0.9` | Fraction of the frame the landing targets span |
| `--tip "Red PMS 032"` | Match tip colour |
| `--render-stills 30,90,180` | Frames to render as stills |

## Blender scene contents
- **`Matchbook30` collection:** the detailed book, excluded from the view layer. It's the instancing source.
- **`Drop` collection:**
  - 20 instances (`Matchbook_01` to `Matchbook_20`), each keyed at 60 Hz with linear interpolation and quaternion rotation. Each one is hidden until its release.
  - `FloorCam`, the under-glass lights, and a wireframe reference of the glass (not rendered).
- **Render:** Cycles, Standard view transform, motion blur with a 0.5 shutter. Swap in your own lighting and materials freely; the motion is baked.

## v02: 40 books, Framer portrait slot
- **Target:** the portrait video slot on the project page (Image Wrapper under image 7). It has a fixed 0.77 aspect ratio and is 690 px tall on desktop, so it shows at about 531 x 690. At 2x for retina that's about 1062 x 1380.
- **Render size:** 1080 x 1404. That's 0.769, about 2x desktop, and both sides are even so H.264 encodes cleanly. Phone shows the slot 508 px tall, so the same file covers it.
- **Run:** 40 books, seed 4, released over 3.4 s. The clip is 7 s (210 frames). 99.8% of the frame is covered at the end; the rest is shadowed faces of books, with no backdrop visible. The pile is still by about 5.5 s.
```
python sim_matchbook_drop.py --out Drop_v02/Drop_v02.blend --count 40 --seed 4 --aspect 0.77 --drop-window 3.4 --length 7
```
- **Encode for Framer:** H.264 MP4, `-pix_fmt yuv420p -movflags +faststart`, muted and looping. Keep the file light.

## v06: 45 books, no roof visible
- **Goal:** the settled pile covers the whole camera frame, with no ceiling showing through gaps.
- **How:** `add_books_drop.py` keeps v02's 40-book plan exactly, so the first 3.5 s of the fall are unchanged. It then releases 5 more books, each aimed at the biggest gap left in the settled v02 pile: holes through the whole pile first, then gaps in the layer of books lying on the glass.
- **Search:** several variants of the five late drops are simulated, and the one leaving the fewest holes is kept. `--polish` then re-aims only the last book at what is still open.
- **Coverage scoring:** `--cover-z` in `sim_matchbook_drop.py` scores coverage using only books resting within 12 mm of the glass. The plain score counted every book in the pile, which is why v02 read as 99.8% covered while showing slivers of roof.
- **Result:**

  | | Whole frame covered | Roof visible in the camera |
  |---|---|---|
  | v02 | 99.83% | 0.15% of pixels at frame 210 |
  | v06 | 100% | 0 px at frames 170, 190 and 210 |

  Measured with a transparent-background render: alpha is 0 wherever a camera ray escapes to the room.
```
python add_books_drop.py -- --out Drop_v06_sim.blend --variants 1 --variant-seed 1003 --polish 10
python relight_gloria_evening.py -- --src Drop_v06_sim.blend --out Drop_v06/Drop_v06.blend \
    --stills 10,25,40,60,80,100,130,170,210 --still-dir Drop_v06/stills --samples 32
```
