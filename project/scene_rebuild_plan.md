# Scene Rebuild Plan (Gate 1)

**Classification:**
- **A:** keep and improve.
- **B:** rebuild with better assets.
- **C:** reanimate completely.
- **D:** replace with a new visual explanation.

Every 3D scene is re-rendered **natively at 1080 × 1920**. None of the old 486 × 864 frames are reused in the final video.

**Locked:**
- The voiceover (the user's ElevenLabs "Bunty" VO, 99.8 s) and its wording.
- The factual order of events.
- The allegation labels.

**Status key:**
- ⏳ waiting for Gate 2/3 approval.
- 🔒 locked (no change needed).

| Scene | Time (M) | VO line (summary) | Current problems (see quality_audit.md) | Class | Replacement plan | Status |
|---|---|---|---|---|---|---|
| S01 | 0.0–9.9 | Hook: cop pulled girl's hair, 3 days later the game flipped | Heads cut off at the top (M 0, 4); mannequin characters; slab shoes; hair-pull unreadable | **B + C** | **Shot 1:** medium-wide eye-level 2-shot outside the bank. Narayanappa grabs Sonu's bun, she recoils. Non-graphic: cut on the grab. **Shot 2:** crane up to a wide street shot with traffic as "3 DEC → 5 DEC" animates. Disclaimer stays for 3 s. | ⏳ |
| S02 | 9.9–17.4 | "Dekho, yeh hai Bengaluru ka Kotak Mahindra Bank… 3 December… Sonu Shetty" | The map is good but flat. The street is empty. Sonu is tiny on arrival. | **A (map) + B (street)** | **Map:** keep, but add a 3D extruded Karnataka map, a camera dive to Bengaluru, and a pin drop with a shadow. **Street:** tracking shot following Sonu's walk-in (mocap walk_start, walk, walk_stop) past two-wheelers. Name callout with a leader line to her head. | ⏳ |
| S03 | 17.4–24.8 | Cyber-crime alert → account frozen → can't withdraw | ATM screen good. No hand–keypad contact. Orange skin close-up. | **B + C** | **Shot 1:** over-the-shoulder at the ATM. IK finger presses 4 keys with keypad SFX. **Shot 2:** the screen changes to "Transaction Declined / Account under lien" (keep the existing screen design). **Shot 3:** close-up as she reads it. Facial blendshapes for frown and disbelief, then she looks toward the counter. | ⏳ |
| S04 | 24.8–32.4 | Bank says staff asked her to wait 10 min → she starts shouting | Empty white room. Puppet arms (M 28). Stacked labels. | **B + C** | **Shot 1:** rebuilt furnished interior, a wide establishing shot with customers queued. **Shot 2:** over-the-shoulder of Sonu as the employee walks to the counter (mocap). He talks (m_gestic_talk_neutral); she answers (f_gestic_talk_angry). **Shot 3:** reverse shot of her shouting. Only one label at a time ("10 MIN WAIT"). | ⏳ |
| S05 | 32.4–40.1 | Bank alleges she broke the digital board with a stone (₹12 lakh) | The board smash is good. The stone throw isn't shown clearly. | **B + C** | **Shot 1:** medium shot of Sonu throwing, cut before impact. **Shot 2:** impact on the board with a crack shader and screen glitch, glass tinkle, no injury. **Shot 3:** slow push to the board, with "₹12 LAKH / Bank ka estimate" as one title. "Bank ka aarop" label shown. | ⏳ |
| S06 | 40.1–47.6 | Staff call 112 → ASI Narayanappa arrives | Phone 5 cm off the ear. Empty-road shot with no person (M 46). | **B + C** | **Shot 1:** employee phone call (mocap m_cell_phone_talk, hand IK to the ear). **Shot 2:** low-angle reveal as the police jeep pulls in and Narayanappa steps out and walks to camera (walk_start, then walk). Name tag. | ⏳ |
| S07 | 47.6–64.3 | Police claim: abuse + bite → "lady police bulao" → before she arrives he pulls her hair | Unreadable wide hair-pull (M 60–64). Frozen hand-on-hip. No reaction to the bite. | **C** | **Shot 1:** over-the-shoulder argument with angry gesture mocap on both. **Shot 2:** the claimed bite staged off-frame. He jerks his hand back and checks it (labelled "Police ka daawa · court mein sabit nahi"). **Shot 3:** he turns to the 2nd constable and gestures toward the jeep ("Lady police bulao!"). **Shot 4:** medium full 2-shot as he grabs her bun and pulls her a step. Non-graphic: no hitting, quick cut. **Shot 5:** bystanders react and one films on a phone. That leads into S08. | ⏳ |
| S08 | 64.3–70.0 | Video goes viral; Narayanappa suspended that day | Fictional phone UI is good. It already shows rendered footage. | **A** | Keep the graphic. Swap in the new S07 footage. Animate the "SUSPENDED" stamp with a camera shake on the stamp only. "Representative graphic" label kept. | ⏳ |
| S09 | 70.0–78.8 | But the story doesn't end; 2 FIRs against her; her phone goes off | Bare orange room. Hair becomes a cap. Papers never move. | **B + C** | **Shot 1:** refurnished home, with window light, curtain and shelf. Sonu sits down (f_sit_down mocap). **Shot 2:** close-up of two FIR papers slid onto the table (labelled "2 FIR"). **Shot 3:** her phone screen goes dark ("Phone off"). She puts her head in her hands (seated mocap + IK). | ⏳ |
| S10 | 78.8–82.8 | 5 Dec police find and arrest her | Two identical constables. Fine otherwise. | **B** | Lady constable and male constable as distinct models escort her to the jeep. Tracking shot. "5 DECEMBER" title. | ⏳ |
| S11 | 82.8–87.1 | Court sends her to 14 days' judicial custody | Bare court. Judge arms locked. Oversized title. | **B + C** | **Shot 1:** furnished courtroom with emblem plaque, clerk and lawyers. Judge writes and signs the order (seated mocap + IK pen). **Shot 2:** Sonu in the dock looks down. Title reduced to "14 DIN · JUDICIAL CUSTODY" with a "Saza nahi" subline. | ⏳ |
| S12 | 87.1–96.8 | Narayanappa reportedly back on duty after the initial inquiry | Empty station. Rigid sit. | **B + C** | Furnished station. He walks in (walk_stop), sits (m_sit_down_chair) and opens a file. Labels: "REPORTS KE MUTABIK" → "BACK ON DUTY?" with the "Official confirmation nahi mili" subline. | ⏳ |
| S13 | 96.8–99.8 | End card | Fine | **A** | Keep the 3dhub logo animation. Polish the timing to match the music sting. | 🔒 |

## Characters (Gate 2)

All characters are built from Microsoft Rocketbox (MIT). They will be recoloured and adjusted, and each keeps its own base mesh.

| Role | Base model | Changes |
|---|---|---|
| Sonu Shetty | Female_Adult_12 (dark hair, top + denim shorts) | Navy cable-knit sweater texture, light-blue shorts, red slides, low bun, warm Indian skin tone |
| ASI Narayanappa | Police_Male_01 (moustache, shirt + trousers + cap) | Khaki shirt and trousers, brown belt and boots, name plate, heavier build |
| 2nd constable | Male_Adult_14 (shirt + chinos) | Khaki uniform, cap, slimmer |
| Lady constable | Female_Adult_09 (blazer + trousers) | Khaki uniform, hair bun |
| Bank employee | Business_Male_02 (navy suit) | ID lanyard |
| Judge | Male_Adult_03 (grey hair, blazer) | Black coat and white bands |
| Bystanders | Male_Adult_15, Male_Adult_17, Female_Adult_06, Male_Adult_09 | Casual Bengaluru clothing |

## Gate plan
1. **Gate 1 (this document):** audit and plan.
2. **Gate 2:** import, recolour, rig check and mocap test for Sonu and Narayanappa. Turntable renders: front, side, ¾ and face. Walk, idle, turn and interaction tests.
3. **Gate 3:** rebuilt bank exterior and interior, rendered from 4 angles.
4. **Gate 4:** S01 + S02 (first ~17 s) at final quality with SFX and captions.
5. **Gate 5:** compare against the reference, list fixes and fix them.
6. **Gate 6:** rebuild S03–S12.
7. **Gate 7:** final native renders, full QC, deliver.
