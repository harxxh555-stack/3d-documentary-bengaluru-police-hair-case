# 3dhub — Bengaluru Police Hair Case — V2 QC Report

Output: `output/3dhub_Bengaluru_Police_Hair_Case_V2.mp4` (V1 untouched: `output/3dhub_Bengaluru_Police_Hair_Case.mp4`).
Backup of the V1 project before any change: `/home/user/backups/project_v1_20261209_1640.tar`.

## Render
- Blender 5.3, Cycles (CPU, 4 cores), AgX view transform, 8 spp + denoise.
- **Native 720×1280 render** of every 3D shot (not an upscale of the old 512×910). The compositor scales to 1080×1920 for delivery, with captions/graphics drawn natively at 1080×1920.
- Motion blur off (cost with deforming meshes on CPU); 30 fps; H.264 + AAC 48 kHz.
- Timeline identical to V1, so the user's Bunty VO, captions and SFX mix are reused unchanged.

## Quality gates
| Gate | Check | Result |
|---|---|---|
| 1 | Backup + V1 untouched | Pass — tar backup; V2 in `v2/`, `renders_v2/` |
| 2 | Rigged realistic characters + mocap | Pass — Microsoft Rocketbox (MIT) avatars, Bip01 rig, facial blendshapes, mocap clips (walk, idle, talk, phone, sit, gesture) |
| 3 | Furnished sets | Partial — bank, ATM lobby, street, home, court furnished; police station only lightly furnished |
| 4–6 | Scene blocking, cameras, continuity (probe renders per scene) | Pass after fixes (list below) |
| 7 | Full native render + contact-sheet QC + final assembly | See "Final check" |

## Issues found and fixed
- ATM camera inside the machine (black frame) → moved.
- Glass partition blocking bank shots and Sonu's path → removed (V2 only).
- Bystander/customer/SUV blocking street & bank cameras → moved.
- Judge facing away from court → turned.
- Sonu sitting on sofa back → re-seated.
- Station walk too long (sat at f279) → shortened.
- Additive-pose bone axes wrong (head turned instead of bowing, arms stretched) → axis remap; s07d arm additives removed.
- Home S09 "hands to head" pose deformed the neck in the final render → pose replaced with a bowed head, whole shot re-rendered. Broken frames kept aside in `renders_v2/s09_old_broken_pose/` (not used).
- Render queue interrupted twice by container restarts → resumed; no frames lost (partial last frame deleted and re-rendered).

## Known compromises (honest list)
- Police station set is plain compared with the others.
- Sonu's Rocketbox outfit includes denim shorts (from the licensed texture set).
- The constable in the arrest walk (S10) has no cap, so reads less clearly as police.
- Bank throw: arm motion is clean; the stone is small in the wide shot.
- Lawyer ground offset estimated.
- Real bank name "Kotak Mahindra" kept from V1 as the reported location; no logo copied.
- No Poly Haven HDRIs/PBR (site blocked from the render machine).

## Content / legal
- No presenter. Voiceover only.
- No invented evidence, dialogue, motives or verdicts; the bite is shown/labelled as a police claim; no conviction implied.
- Violence non-graphic (hair-grab framed partly behind Sonu; no injury shown).
- Reference creator's footage, presenter and branding not used.

## Audio
- Reused V1 mix: Bunty VO (user's ElevenLabs voice), natural SFX only. No typing, beeps, notification or electronic sounds.

## Licences
See `v2/CREDITS_LICENCES.md` (Rocketbox MIT credit + suggested description credit).

## Contact sheets
`v2/qc/*_preview.jpg` (street, bank, arrest, home, court, station) and `v2/qc/final_*`.

## Final check
- Assembled 10 Dec 02:29 UTC. All 23 shots present; per-shot frame counts match the V1 timeline exactly.
- ffprobe: H.264 1080×1920, 30 fps, 2994 frames, 99.8 s; AAC stereo 48 kHz.
- Full-video contact sheet (`v2/qc/final/final_contact_sheet.jpg`, 1 frame / 4 s): captions, keyword highlights, labels, 3dhub watermark and end logo in place; no black/broken frames; no presenter.
- Files: `output/3dhub_Bengaluru_Police_Hair_Case_V2.mp4` (master, 282 MB) and `..._V2_mobile.mp4` (121 MB, CRF 21).
- Render time: about 9 h CPU wall-clock including 3 container-restart resumes and the S09 re-render.
