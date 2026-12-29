# 3dhub — Bengaluru Police Hair Case: Quality Audit (Gate 1)

Audited 9 Dec 2026. Evidence is in `audit/`:
- `contact_mine.jpg`: 50 frames, one every 2 s.
- `contact_ref.jpg`: 43 frames, one every 1.5 s.
- `pairs/grid_A.jpg` and `pairs/grid_B.jpg`: eight matched story moments, mine on the left and the reference on the right.
- `cuts_mine.txt` and `cuts_ref.txt`: detected cuts.

"**M t**" means a timestamp in my current video. "**R t**" means a timestamp in the reference.

## 0. Files and technical facts (measured)

| | My current video | Reference |
|---|---|---|
| File | `output/3dhub_Bengaluru_Police_Hair_Case.mp4` | `reference/reference.mp4` (byte-identical to the upload) |
| Container resolution | 1080 × 1920, 30 fps, H.264 + AAC 48 kHz | 720 × 1280, 30 fps, H.264 + AAC 44.1 kHz |
| Duration | 99.8 s (2,994 frames) | 65.08 s |
| **Real 3D render resolution** | **486 × 864** (Cycles at 45 %, 8 spp + OIDN), **upscaled** to 1080 × 1920 when composited | — |
| Cuts | 21 hard cuts, about one every 4.6 s | 15 cut points, about one every 4.3 s, plus 4 presenter blocks |
| Presenter | None | About 13 s (20 %). It must not be copied. |
| Loudness | −14.5 LUFS, −0.6 dBTP | — |

**Correcting the brief:** the brief says my render is "512 × 910". The delivered file is 1080 × 1920, but the 3D frames inside it were rendered at **486 × 864 and upscaled**. In practice the brief is right: the 3D is not a native 1080p render. This audit confirms that it must be re-rendered natively.

**Pipeline facts:**
- **Blender:** the project uses **Blender 5.3** (pip `bpy`), not 4.x. 5.3 is the only Blender installed in this container. It is newer and fully capable, but its `.blend` files may not open in 4.x. Section 8 covers this.
- **Hardware:** 4 CPU cores, 15 GB RAM, no GPU. EEVEE works only through software OpenGL, and an empty 270 × 480 test frame took 31 s, so **Cycles CPU** remains the renderer.
- **Old project files:** they are still in place. There are 8 scene scripts (`scripts/scene_*.py`), shared libraries (`scripts/lib/character.py`, `mhhead.py`, `common.py`), the compositor `compose.py` and the audio builder `audio_build.py`. There are **no saved `.blend` scene files**, because every scene is generated procedurally at render time. `assets/characters` and `assets/environments` are empty.
- **Backup:** `/home/user/backups/project_v1_20261209_1640.tar` (2.2 GB, 5,574 files) was taken before any change.

## 1. Character modelling

| M t | Observed problem | Why it looks unprofessional | Correction | Rebuild |
|---|---|---|---|---|
| 2.5, 48.5 | Narayanappa is a MakeHuman base mesh with clothing **painted onto the skin**. Shirt and trousers have no collar fold, pocket flap or belt-loop depth. In the reference (R 33.5) the khaki shirt has collar, epaulettes, buttons and a real leather belt. | It reads as a mannequin in body paint. | Replace with a production-modelled, rigged human whose clothing is real geometry. | Every character |
| 2.5, 48–54 | **Shoes are flat slabs.** Sonu's slippers are red planks and the police boots are black pucks (clearest at M 48.5). | Feet are the first thing viewers notice in full-body shots. | Use modelled footwear. Sonu wears slides (R 10.5, 33.5). | Every character |
| 24.0 | Sonu's close-up: the face has no skin texture detail, the eyes are small and flat, and the long hair reads as a solid helmet at the sides. | The close-up is the shot that sells realism, and it fails. | Use a character with scanned or painted face textures and normal maps, and card-based hair with alpha. | Sonu |
| 72–78 | Head bowed at home: the hair becomes an opaque dark cap. | Unnatural silhouette. | As above. | Sonu |
| 84–86 | Judge: bald grey scalp, stiff arms locked straight on the desk. | Robotic. | New judge model plus an authored seated pose. | Judge |

## 2. Character proportions
- **M 2–4 and 48–56:** the women's legs are heavy and the shins are short against a large torso. Heads are slightly small, which makes everyone look stocky at full body.
- **M 26–34:** the employee's suit trousers flare into a cone at the ankles. That is the inflation hack used to fake looser cloth.
- **M 80–82:** the two constables have the same build, height and walk, so they look like one character duplicated.
- **Fix:** use library characters with production proportions, apply measured per-character height and build changes (bone scale), and give every character a different base mesh.

## 3. Character appearance
- **Skin:** every character's skin is one flat procedural colour (M 24, 48, 72) with orange-red saturation under warm light. There is no colour variation and no specular breakup.
- **Uniforms:** khaki reads as olive-brown (M 48–64) because it is a skin-paint colour, not cloth with weave and shading.
- **Hair:** the women all have the same long dark hair. The reference gives Sonu a **low bun that later comes loose**.
- **Fix:** textured characters (colour, normal and specular maps) with uniforms recoloured to Karnataka-police khaki; Sonu with a bun.

## 4. Character animation
| M t | Problem |
|---|---|
| 26–30 | The employee's walk is procedural: stiff knees, no heel-toe roll, arms swinging from the shoulder only. |
| 28 | Sonu holds **both arms straight out sideways** for "kaha", a puppet pose. |
| 48–54 | Narayanappa keeps a hand on his hip, frozen, for 6 s while Sonu gestures in loops. |
| 50–54 | The bite moment (R 36) is staged as Sonu leaning in with no hand contact and no reaction. |
| 60–64 | The hair-pull is shot so wide that the action can't be read (character about 8 % of frame height). |
| 72–78 | The home scene uses one slow pose change only. The FIR papers never move. |
| 84–86 | The judge's arms are straight and locked: no writing, no paper placed. |
| 90–96 | Narayanappa walks in, then sits rigidly with both arms straight out onto the desk. |
| Throughout | There are **no motion-capture secondary motions**: no weight shifts, breathing or head turns. Every gesture is keyframed from scratch. |

**Fix:**
- Use the 471 **Microsoft Rocketbox motion-capture clips** (MIT): walk start, walk, walk stop, turns, angry or nervous or neutral talking, phone talk, sit down, seated idles.
- Retarget them onto the matching Rocketbox rigs, which share the same skeleton, and blend them in Blender's NLA editor.
- Use IK only for contact moments: hand on ATM keypad, hand to hair, papers.

## 5. Facial expressions
- **Problem:** there is jaw-open "talk" and blink only. No brow, cheek or eye-squint expression shows anger (M 30–34, 48–54) or distress (M 72–78).
- **Fix:** use the Rocketbox `_facial` versions (15 visemes and 48 FACS blendshapes) to key anger, shock, pain and distress, and to add blinks.

## 6. Body movement
- **Problem:** weight never shifts and the hips never rotate (M 26–34). When characters turn they pivot as one stiff block, for example the employee at M 30.
- **Fix:** use mocap turn clips (`turn_left/right_60/120/180_to_walk`) and idles with weight shifts.

## 7. Hand–object interaction
- **M 18–20:** Sonu's hand is near the ATM but never touches a key. The card isn't shown going in.
- **M 42–44:** the phone is held about 5 cm from the employee's ear.
- **M 70–78:** no FIR paper is ever picked up or placed.
- **M 84–86:** the judge never touches the paper.
- **Fix:** IK hand targets parented to props, and contact frames checked in a close-up QC render.

## 8. Environment modelling
| M t | Problem | Fix |
|---|---|---|
| 26–34 | **Bank interior is a mostly empty white box:** one counter, two monitors, a red floor stripe, a glass wall and a big bare floor. The reference (R 18–28) has a false ceiling with LED panels, an LED rate board, framed notices, counter cabins, chairs and many lit screens. | Rebuild: counters with cabins, a queue rail, waiting chairs, a token display, notice boards, false ceiling, ceiling lights, plants, a document stand and a CCTV dome. |
| 88–96 | **Police station is a near-empty room:** one desk, one monitor, a filing cabinet and a blank doorway. | Rebuild: duty desks, case-file stacks, notice board, wall clock, fan, cupboards, benches, a door. |
| 84–86 | **Court:** a bench and backdrop only, with flat wood material everywhere. | Add the witness box, lawyers' tables, a clerk's desk, the national emblem plaque, flags and better wood shading. |
| 70–78 | **Home:** walls are a single orange colour with three empty frames. | Add a curtain, window light, a shelf, a TV unit and a rug. |
| 6–16, 46 | **Street:** reasonably good (facade, posters, zebra crossing), but the road is empty and there are almost no pedestrians or vehicles. | Add parked two-wheelers, autos, a tea stall, signage clutter and cables, as in Bengaluru. |
| 6–16 | The bank sign shows "Kotak Mahindra Bank" lettering. | We use the **name only**, never the logo artwork, and the reference does the same. |

## 9. Architectural details
- The bank facade (M 8–16) has a correct storey count, posters and glazing. The windows are flat dark panels with no frames or reflections, and there is no ATM vestibule door. The rebuild adds framed glazing and an ATM vestibule.

## 10. Lighting
| M t | Problem |
|---|---|
| 26–44 | Flat overhead white. Walls are blown out, there are **no contact shadows** under feet, and the characters look pasted in. |
| 18–24 | The ATM is OK, but Sonu's skin goes orange under the warm key light (M 24). |
| 60–64 | The bank windows are pure black, which reads as missing geometry. |
| 88–96 | The station is low-contrast and grey, with no window light. |

**Fix:**
- **HDRI** sky for daylight. There is currently no HDRI asset, because Poly Haven is blocked by the network; see open decision 2.
- Area lights shaped as the real fixtures.
- A sun with soft shadows.
- AgX with a "Medium High Contrast" look.
- Light bounce and ambient occlusion so characters stay grounded.

## 11. Materials
- **Floors (M 26–34):** glossy tiles with no tile variation.
- **Wood (M 84–86):** a procedural streaky pattern that looks like plastic.
- **Clothing:** no fabric weave.
- **Skin:** no texture.
- **Fix:** PBR texture sets (wood, tile, fabric, paving, asphalt) at 2K, and character textures from the library.

## 12. Camera composition
| M t | Problem |
|---|---|
| 0–4 | The extreme low wide angle **cuts off heads at the top** (M 0, 4). Characters are pressed into the left third with the sign behind them. |
| 56–64 | The key story beat, the hair-pull, is filmed from a high distant angle with characters about 8 % of frame height. The reference (R 42) frames it as a full-body medium shot. |
| 46 | "Aur tabhi yahan pahunchte" shows an empty road with a jeep and no person. |
| 88–90 | Narayanappa is a tiny figure in a doorway of an empty room. |
| 26–34 | The camera sits at a fixed 1.2 m height with a 24 mm-style wide lens. People are small in an empty floor. |

**Fix:**
- Medium full shots at 35–50 mm, with faces in the upper third and safe margins for captions.
- Over-the-shoulder shots for the conversations.

## 13. Camera movement
- Most shots are a slow linear push or orbit. There is no tracking with a walking character and no reveal.
- The reference also uses slow pushes, but on well-composed subjects.
- **Fix:** tracking dolly on walks (M 6–16 arrival, M 80 arrest), an orbit reveal for the board damage, a low-angle reveal for the police arrival, and a top-down map. Moves start and end with easing.

## 14. Scene transitions
- All are hard cuts, which is fine. The black fade at M 96.8–97.5 into the logo is intended.
- **Missing:** match cuts. Examples are the phone screen to the street and the FIR paper to the court paper.

## 15. Motion graphics
| M t | Problem |
|---|---|
| 26–44 | Up to **three stacked labels** at once ("BANK KE MUTABIK" + "10 MIN WAIT · 09:58" + caption). |
| 84–86 | "14 DIN JUDICIAL CUSTODY" plus a subline **covers the top third of the frame** and the courtroom backdrop. |
| 92–96 | The "BACK ON DUTY?" stack overlaps the station sign. |

The reference uses a single bold number or title ("12 Lakhs", "5 DECEMBER", "14 DAYS") and pointer graphics (yellow arrow R 8.5, portrait callout R 12, red arrow R 57).

**Fix:**
- At most one title plus one caption on screen.
- Add pointer callouts tied to 3D positions (arrow to the bank, a name tag with a leader line to Sonu).

## 16. Typography
- One family (Inter / Inter Display) is used throughout, which is good.
- **Problem:** label sizes vary between 24 and 78 px with no consistent scale.
- **Fix:** a type scale of 96, 64, 44 and 28 px with fixed weights and one accent colour (yellow #FFD21E) plus alert red.

## 17. Captions
- White text with yellow keywords and a black stroke, as specified. They are synced to the VO word timings.
- **M 54, 60, 62:** some cards break mid-phrase ("Sonu Shetty Narayanappa / ko").
- **M 0–4:** the caption sits at y ≈ 1,370 px, close to the action.
- **Fix:** phrase-aware line breaks, and keep the caption band at 62–72 % of frame height with a fixed position.

## 18. Sound design
- **Current mix:**
  - The user's ElevenLabs VO.
  - An original synthesized score (D minor, 84 bpm).
  - Physically modelled SFX: footsteps, traffic bed, room tone, paper.
  - Two crowd and shout files: `walla_crowd.wav`, `shout_f.wav`, `shout_m.wav`.
  - No beeps, typing or notification sounds.
- **Problem:** the footsteps are generic. They aren't tied to each foot contact, and doors, ATM keypad presses and cloth rustle are missing.
- **Fix:** generate foot-contact events from the animation itself and place SFX on those frames. Add keypad, door, paper and cloth sounds, all original or synthesized.

## 19. Rendering quality
- **Resolution:** 486 × 864 at 8 spp, upscaled 2.2×. The result is soft, with denoiser smearing on fine textures (posters M 6–16, ATM keypad M 22).
- **Fix:** native render at 1080 × 1920. The planned settings are about 16–24 spp, OIDN with albedo and normal passes, and adaptive sampling.

## 20. Overall documentary presentation
- **Strengths to keep:** the factual framing is correct.
  - Allegations are labelled ("Police ka daawa", "Bank ka aarop").
  - Custody is explained as "saza nahi".
  - "Official confirmation nahi mili" appears on the back-on-duty claim.
  - The disclaimer is shown, there is no presenter and the 3dhub watermark is on screen.
- **Main gap against the reference:** the reference looks professional mainly because of its **character assets and staging**: big readable people doing clear actions in furnished sets. Ours shows small mannequin-like figures in sparse sets.

## Asset sources checked

| Source | Status | Licence |
|---|---|---|
| **Microsoft Rocketbox** (github.com/microsoft/Microsoft-Rocketbox) | **Reachable via git.** 115 rigged avatars, including 7 police, 7 business and 40 casual adults; `_facial` versions with blendshapes; **471 mocap animations** on the same skeleton. | **MIT**. Commercial use is allowed with attribution in the description. |
| MakeHuman / MPFB asset packs | Blocked (404 / no route) | CC0 |
| Poly Haven (HDRIs, PBR textures) | Blocked by network policy | CC0 |
| Quaternius, Sketchfab, Mixamo | Blocked (and Mixamo/Sketchfab need a login) | — |
| ForgeGUI | Roblox-oriented. Its character route outputs the R15 rig, which doesn't suit this project. | — |

## Open decisions for the user
1. **Approve Rocketbox** as the character base. They will be recoloured and modified for an Indian cast: khaki Karnataka-police uniforms, Sonu's navy sweater, blue shorts, slides and bun.
2. **Allow Poly Haven access** (`api.polyhaven.com`, `dl.polyhaven.org`) for CC0 HDRIs and PBR textures. This needs a one-time environment approval from you.
3. **Render-time budget.**
   - A native 1080 × 1920 Cycles render on 4 CPU cores is estimated at about **25–40 s per frame**.
   - About 3,000 frames is therefore roughly **24–33 hours** of rendering for the whole film.
   - The alternative is **810 × 1440** native render plus 1.33× upscale, at about 13–18 h.
