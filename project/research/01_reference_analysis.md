# STAGE 1 — Reference Analysis
**Reference:** "Bengaluru Police Hair Case (3D)" — Professor Of How
**File:** `reference/reference.mp4`

## 1. Technical specs
| Property | Value |
|---|---|
| Duration | 65.08 s |
| Resolution | 720 × 1280 (9:16) |
| Frame rate | 30 fps |
| Video / audio | H.264 / AAC 44.1 kHz |
| Hard cuts detected (FFmpeg scene score) | 4.37, 7.40, 9.43, 17.63, 23.10, 29.17, 31.93, 36.93, 44.40, 47.53, 51.87, 52.03, 54.90, 59.17 s |
| Caption changes detected | 43 caption cards, avg 1.5 s each (range 0.8–2.6 s) |

Extracted material: `reference/frames/` (1 fps, 65 frames), `reference/sheet_0..5.jpg` (contact sheets), `reference/capcrop/` (10 fps caption crops), `reference/caps_all*.png` (caption timing sheets), `reference/audio16k.wav`.

## 2. Shot-by-shot breakdown
| # | Time | Type | What is on screen | Camera | Replace in 3dhub? |
|---|---|---|---|---|---|
| R1 | 0.0–1.2 | **Split screen** | Top: real news footage (credit "Source: thenewindianexpress"), red/white title "Girl vs. Bengaluru Police" 😱, small circular photo of woman. Bottom: **presenter** | Static | **YES — presenter + real footage** |
| R2 | 1.2–4.37 | Real footage | High-angle phone/CCTV clip: cop in khaki pulling woman by hair on road | Handheld source | **YES — real footage** → 3D reconstruction |
| R3 | 4.37–7.40 | **Presenter** | Talking head, black background, mic | Static | **YES** |
| R4 | 7.40–9.43 | 3D | Bank exterior, frontal, red "kotak / Kotak Mahindra Bank" sign, promo posters, glass door, zebra crossing, overhead wires. Yellow 3D arrow points at sign (~8.4 s) | Slow push-in, slight upward tilt | Keep concept, rebuild |
| R5 | 9.43–12.0 | 3D | Tighter push to sign → cut to ATM lobby: woman (dark blue sweater, blue shorts, red slippers, bun) at ATM looking at phone | Slow orbit/push | Rebuild |
| R6 | 12.0–15.1 | 3D | Over-the-shoulder: phone screen shows red "account frozen" stamp | Slow drift | Rebuild |
| R7 | 15.1–17.6 | 3D | ATM close-up: "Transaction Failed" with red warning icon, keypad, green card-slot light | Slow push-in | Rebuild |
| R8 | 17.6–20.2 | 3D | Bank employee (navy suit, white shirt, grey tie) gestures, explaining to Sonu (off-screen) | Static medium, slight push | Rebuild |
| R9 | 20.2–23.1 | 3D | Wide: Sonu and employee arguing, big arm gestures; LED notice board high on wall | Static wide | Rebuild |
| R10 | 23.1–27.0 | 3D | Employee ducks; digital board shown **smashed** (cracks + glitch colours). "12 Lakhs" blue bold text with white outline pops at ~26 s | Slow push to board | Rebuild |
| R11 | 27.0–29.17 | 3D | Employee on phone (calling 112), leaning on counter then standing, hand raised | Static, low angle | Rebuild |
| R12 | 29.17–31.93 | **Presenter** | "Tabhi yahan pahunchta hai yeh policewala Narayanappa" | Static | **YES** |
| R13 | 31.93–36.93 | 3D | Outside bank steps, high angle: stocky cop (khaki, brown belt/shoes) vs Sonu; she swears, bites his hand; he looks at his hand | High 3/4 angle, slow move | Rebuild |
| R14 | 36.93–44.40 | 3D | Wider street: white police SUV, second cop, speech-bubble icon of a lady police officer; cop grabs Sonu's hair and pulls her | High wide, slow push | Rebuild — **non-graphic staging** |
| R15 | 44.40–47.53 | 3D + real | Real TV news screenshot framed over the 3D scene ("BENGALURU POLICE PROBE COP'S CONDUCT"); red "SUSPENDED" stamp slams in | Static | **YES — real news screenshot** → fictional phone/news graphic |
| R16 | 47.53–51.87 | 3D | Home: grey sofa, Sonu with phone, two red "FIR" papers on marble coffee table; she holds her head in her hands | High angle, slow orbit | Rebuild |
| R17 | 52.03–54.90 | 3D diorama | Black void + circular beige platform; officer escorts Sonu; "5 DECEMBER" blue title | Static/slow | Rebuild |
| R18 | 54.90–59.17 | 3D diorama | Miniature courtroom on platform: judge's bench, dock with Sonu; red arrow; metal cage drops over dock; "14 DAYS" | Static, slight push | Rebuild — **custody, not conviction** |
| R19 | 59.17–65.08 | **Presenter** | Narayanappa back on duty after the initial inquiry | Static | **YES** |

**Presenter time to replace:** 0–1.2, 4.37–7.4, 29.17–31.93, 59.17–65.08 = **~13.0 s (20 % of the video).**
**Real third-party footage to replace:** 0–4.37 and 44.4–47.5 = **~7.5 s.**

## 3. Characters
| Character | Design | Animation quality in reference |
|---|---|---|
| Sonu Shetty | Woman about 30, slim, dark hair in a low bun (later loose and messy), navy cable-knit sweater, light-blue denim shorts, red/pink slides | Game-asset style (Daz/Character Creator look). Mocap-like idle + gesture loops. Some foot sliding and stiff hands |
| Narayanappa (ASI) | Heavy-set, about 50, khaki shirt + trousers, brown belt and boots, short hair, stubble | Gesture loops; hair-grab is an approximate hand-to-head pose |
| Second policeman | Slimmer, khaki, cap, moustache | Mostly idle |
| Bank employee | Man about 35, navy suit, white shirt, grey tie, neat hair | Talking gestures, phone call, duck/flinch |
| Escorting officer (5 Dec) | Khaki with peaked cap | Walk cycle |
| Judge | Black robe, seated (miniature) | Static |

Proportions: realistic adult proportions; rendered like an Unreal/iClone game engine (soft GI, mild bloom). No facial lip-sync; limited facial expression.

## 4. Environments
* **Bank exterior:** 2-storey facade, red signage band, large promotional posters, glass entrance, steps/plinth, footpath with grey pavers, asphalt road with white zebra crossing and dashed lane, overhead cables. Daytime, soft overcast.
* **ATM lobby / bank interior:** beige floor tiles with reflections, false ceiling with square LED panels, dark-wood counters with red accents, wall TV screens, LED notice board hanging from ceiling, framed notice panels, red floor-guide stripe.
* **Street (confrontation):** same bank front, stone-paver footpath, dark asphalt, white police SUV (Mahindra-type), dusk-ish lighting with warm key.
* **Home:** grey L-shaped fabric sofa, round marble coffee table, beige walls.
* **Dioramas:** black void, circular beige plinth (custody + court).

## 5. Motion graphics and typography
* **Captions:** white, bold geometric sans (Lexend/Poppins-style), sentence case, 2 lines max, centred at about 68–72 % of frame height, soft drop shadow, no keyword highlight. Changes about every 1.5 s.
* **Title cards:** "12 Lakhs", "5 DECEMBER", "14 DAYS" — heavy rounded display font, royal-blue fill (#1E3FE0-ish) + thick white outline + shadow, pop/scale-in.
* **Pointers:** yellow 3D arrow (bank sign), red 3D arrow (dock in court).
* **Stamps:** red "SUSPENDED" rubber stamp slam (rotated about −20°). Red "FIR" papers. Red stamp on phone screen.
* **Icon bubble:** white speech bubble with a lady-police avatar.
* **Opening title:** red box with white text "Girl vs. Bengaluru Police" + emoji.
* No maps, timelines or name labels are used — **3dhub can add these** (India → Karnataka → Bengaluru map, name tags, date timeline).

## 6. Lighting and look
* Interiors: bright, even overhead LED light; soft GI; glossy floor reflections; neutral-warm white balance.
* Exterior: soft daylight / late-afternoon warm key, long soft shadows, mild vignette.
* Dioramas: single spotlight on plinth, falloff to black.
* Overall grade: slightly warm, moderate contrast, filmic (not crushed blacks).

## 7. Camera language
* Almost every 3D shot has a **slow continuous move** (push-in, gentle orbit or drift). No fast moves, no handheld shake.
* Angles: frontal establishing, over-the-shoulder, insert close-ups (phone, ATM), high 3/4 for the street action, low angle for the employee phone call.
* Mostly hard cuts on sentence boundaries; one push-through on the sign.

## 8. Editing rhythm and audio
* 3D shot length: 2–15 s (street sequence holds one location for about 15 s using two angles).
* Cuts land on sentence boundaries; captions change mid-shot.
* Audio: fast, energetic Hinglish voiceover (about 3.3 words/s), light background music bed, a few impact/whoosh accents on the title pops and the "SUSPENDED" stamp. Almost no diegetic sound (no footsteps or ambience) — **3dhub can clearly improve on this.**

## 9. How visuals connect to the voiceover
Literal illustration: each sentence shows exactly the noun or action being spoken (bank → bank sign arrow; account freeze → phone stamp; "apna paisa nahi nikaal sakti" → Transaction Failed; "12 lakh" → number pop; "5 December" → date card; "14 din" → cage drop). The 3dhub version keeps this one-to-one mapping and replaces every presenter or real-footage segment with a 3D reconstruction or graphic.

## 10. Weaknesses to beat
1. 20 % of runtime is a presenter (forbidden for 3dhub).
2. Real third-party footage and news screenshots (copyright and likeness issues) → replace with 3D.
3. Foot sliding, stiff hands, no facial animation.
4. Hair-grab and bite are vague, pose-to-pose moments.
5. No ambience or Foley at all.
6. Dioramas sit in a black void → 3dhub can do full environments.
