# In This Town — Blender production roadmap

## Current checkpoint: B02.5 — final appearance candidate delivered — 2026-12-13 (Toronto)

**Next action:** pull main and run `scripts/b02_05_huss_final_polish.py` in Blender. Review `renders/B02/B02.5/<timestamp>/`, particularly face_front.png, hat_side.png, preview.png and report.json. Owner appearance approval is required before B03.

- [x] B00.1 — Install Blender, initialize the new repository and connect local Git workflow.
- [x] B00.2 — Locked production assets committed (`ae0b331`); canonical timeline verified on main. Smoke script delivered and EEVEE compatibility patched (`f540561`).
- [x] B00.3 — Owner screenshot shows the generated blue cube, camera/light guides and approved Huss reference in Blender. Scene construction and reference loading confirmed.
- [x] B00.4 — Owner supplied report.json: Blender 5.3.1, BLENDER_EEVEE, 540x960, 30 fps, exactly one reference match; reference_loaded, preview_created and project_created all true. Owner screenshot shows both completed output folders. PNG and blend file creation confirmed; visual inspection and reopen still pending.
- [x] B00.5 — Owner confirmed blue cube preview and successful opening of workspace.blend; authorized next phase.

No character model or animation has yet been approved.

## Locked production contract

In This Town — Huss Multiverse of Margins. Preserve the 26 approved storyboard images, original story, soundtrack and exact editorial timeline, including repeated shots and nonsequential shot IDs. Visual implementation only. Target 78 seconds, 2340 frames at 30 fps, vertical 1080x1920 final and 540x960 draft. No added captions, CTA or outro. No custom renderer, image warping or replacement of locked references. No additional expenditure. Website experiments deferred until film mastery.

## Milestone index

| Gate | Status | Deliverable |
|---|---|---|
| B00 | Complete | Local scene, reference and output creation confirmed |
| B01 | Complete — prototype reviewed | Huss model prototype; owner confirmed significant improvement |
| B02 | B02.5 final candidate; approval pending | Owner-approved character appearance |
| B03 | Pending | Reusable articulated rig |
| B04 | Pending | Convincing pushups |
| B05 | Pending | Approved acting and motion library |
| B06 | Pending | Reference-matched cinematic shot |
| B07 | Pending | Town and supporting cast |
| B08 | Pending | Complete animated film |
| B09 | Pending | Final delivery and proven reusable components |

## Execution plan and acceptance gates

### B01 — Huss construction (appearance only)
Current prototype: `scripts/b01_huss_blockout.py` (commit `caff6a3`). A01 and S24 reviewed: rounded block head, vertical oval eyes and smile, golden yellow skin, cobalt hoodie with folded collar, pale cords, three gold chest squares, pouch, ribbed blue beanie with raised gold star, charcoal block pants and dark footwear. Side/rear details and dimensions remain provisional. Owner screenshot confirms generated Huss in Blender alongside A01; owner called it a significant step in the correct direction and authorized B02.1. Actual B01 PNGs and report have not been inspected here. Baseline retained unchanged. No rig.
- B01.1: Study A01_Huss and relevant locked frames; document silhouette, proportions, face, clothing, star beanie and material cues. Unseen views are provisional.
- B01.2: Build editable head, torso, hands and limbs using native Blender geometry, faithful block proportions and appropriate edge treatment. No rig yet.
- B01.3: Add face, hoodie details, pants, shoes, beanie and star. Prioritize reference fidelity over generic toy styling.
- B01.4: Render neutral front, side, three-quarter and close-up views with A01 comparison. Save a reproducible model revision.
- Gate: Owner reviews the prototype. No animation or elaborate environments.

### B02 — Visual refinement
- B02.1: Refine silhouette and proportions based on owner feedback. Implemented in `scripts/b02_01_huss_refinement.py` (`a698ac4`): shaped block torso, broader tapered sleeves, larger rounded hands, integrated hem and pouch, folded hood shell with lower front and rear drape, refined head/longer eyes/thinner smile, softer beanie ribs, darker matte fabrics and trousers. Front, side, rear, three-quarter and close-up renders scripted. Owner screenshot confirms updated character in Blender beside A01; owner said we are getting close and authorized the next pass. B02.1 is retained as the comparison baseline; actual PNGs/report not inspected here.
- B02.2: Implemented in `scripts/b02_02_huss_detail.py` (`1220089`): taller head and softened jaw, fuller folded hat brim, raised star, wider/angular sleeves with subtle profile folds, fuller hood, blue inner neckline covering exposed yellow connector, larger integrated pouch and wider block trousers. Neutral materials, camera positions and lights retained to isolate geometry changes. Additional orange/blue/violet cinematic lighting render uses the same three-quarter camera; neutral lighting restored before saving. Owner viewport screenshot confirms generated B02.2 character. Owner supplied actual Huss reel reference and requested a simpler, less sculpted aesthetic and skin-tone change. Actual PNGs/report not inspected here. B02.2 remains preserved.
- B02.3: Style correction in `scripts/b02_03_huss_reel_style.py` (`aac6851`): flat-front rounded rectangular head, simple broad torso and straight chunky block limbs, wider pillar-like trousers, reduced garment shaping, smooth stylized materials with no micro-fabric bump, flat eyes and smile, simplified hood and beanie, warm peach skin as explicitly requested. Preserve blue hoodie, three gold chest squares and gold-star beanie. Neutral and cinematic views retained; slightly wider camera framing accommodates the block silhouette. Original artwork remains unchanged. Owner viewport photo confirms B02.3 generated; block body and peach skin retained, but head corners visibly penetrate hat and facial marks are too simple. B02.3 preserved as baseline.
- B02.4: Implemented in `scripts/b02_04_huss_face_beanie.py` (`2f32a8a`): shared rounded-rectangle head/cuff/dome cross-sections, fitted continuous folded brim, gold star follows hat surface, dark oval eyes with catchlights, relaxed expressive eyebrows and surface-conforming smile. The supplied athlete and phone-character reel screenshots inform facial vocabulary, not wardrobe or literal expressions. B02.3 body, peach skin and blue hoodie retained. Analytic cuff/head radial clearance check passed (0.035 Blender units minimum at 101 samples); runtime repeats check. This is not a rendered mesh intersection test. Added front face and side hat closeups. Owner viewport photo shows corrected fitted beanie, peach skin and expressive eyes; owner said 'almost almost almost' and authorized one last micro-pass. B02.4 preserved; actual PNGs/report not inspected here.
- B02.5: Final candidate in `scripts/b02_05_huss_final_polish.py` (`8301398`): eyes widened by 18% and lengthened by 17%, brows lowered and checked against brim, slightly smaller smile, beanie subtly narrowed and rounded at crown, modest edge bevel increases, fuller pouch and thicker drawstrings. Body dimensions, head shape, skin tone, palette and neutral/cinematic lighting retained. Exact piecewise-linear head/cuff and head/dome profile clearance check passed (minimum 0.030 Blender units), with conservative brow-to-brim gap 0.0355; these are analytical checks, not rendered intersection tests. All eight review views retained. Blender execution and final approval pending.
- Gate: Explicit owner approval of appearance. Preserve approved revision before rigging.

### B03 — Rig
- B03.1: Native armature with organized root, torso, head and limbs; preserve block silhouette.
- B03.2: Bind geometry using rigid or weighted attachment as appropriate. Test shoulder, elbow, hip, knee and neck poses.
- B03.3: Add controls/constraints only as required for grounded movement and pushups.
- Gate: Pose tests, contact stability and clipping review; owner approves.

### B04 — Pushups
- B04.1: Reconstruct S03 pose and framing; establish hand and toe anchors.
- B04.2: Animate descent, bottom, ascent and reset with articulated elbows and aligned torso. No skating or warping.
- B04.3: Check repeat seam, contact and 30 fps playback; derive repetition timing from master soundtrack and locked cuts.
- Gate: Owner approves a rendered sequence before reuse.

### B05 — Acting and motion library
- B05.1: Idle, gaze, head turns and expressive timing.
- B05.2: Walking with foot contact and weight transfer.
- B05.3: Typing and prop interaction with correct hand placement.
- B05.4: S24 celebration/dance with reference-matched acting.
- Gate: Owner approves each motion preview; save reusable actions only after approval.

### B06 — Cinematography proof
- B06.1: Recreate one locked shot using Blender lighting, camera, composition and set dressing.
- B06.2: Refine exposure, color, material response, depth and pacing against reference.
- B06.3: Render with exact relevant master audio interval and verify frame count.
- Gate: Owner approves overall cinematic standard before expanding the world.

### B07 — Cast and environments
- B07.1: Build Nonna, mayor and supporting figures using approved references and distinct character identity.
- B07.2: Construct required workspace, party/street and other storyboard sets; avoid unnecessary worldbuilding.
- B07.3: Add props, staging, extras and crowd choreography; verify contacts and continuity.
- Gate: Approve cast and environments individually, then scene test renders.

### B08 — Film production
- B08.1: Build shot register directly from canonical CSV; verify frame boundaries, durations, repeats and source media.
- B08.2: Animate and approve shots in small batches, prioritizing recurring pushups, computer scenes and celebration.
- B08.3: Produce remaining town, party, mayor, Nonna and climax sequences; preserve locked editorial order.
- B08.4: Assemble previews against master WAV; inspect rhythm, sync, clipping, interpenetration and stability.
- B08.5: Owner reviews complete film. Corrections are visual only unless explicitly authorized.
- Gate: Full film approved, no missing frames or unintended edits.

### B09 — Final delivery and reuse
- B09.1: Render 1080x1920 at 30 fps; verify final runtime, frame count and audio sync.
- B09.2: Preserve scripts, approved model/rig revisions, manifests and reproducibility instructions. Generated binaries local by default.
- B09.3: Document proven reusable assets and workflow. Discuss website integration separately after mastering film production.

## Checkpoint discipline

Read AGENTS.md and this roadmap at the beginning of each development pass. Identify the active substep, implement a coherent small change, verify GitHub changes, have the owner pull and execute locally, inspect output, and update the checkpoint and log. A script commit is not a successful Blender run; a render is not creative approval. Record limitations and do not advance across an unapproved gate.

## Checkpoint log

| Date | Checkpoint | Evidence | Next |
|---|---|---|---|
| 2026-12-13 | B00.1–2 | Repository and assets committed; EEVEE compatibility fix on main | Local execution |
| 2026-12-13 | B00.3 | Owner photo shows blue test cube and approved reference | Verify saved outputs (B00.4) |
| 2026-12-13 | B00.4 | Owner report: Blender 5.3.1 / BLENDER_EEVEE; reference, PNG and project creation true; 540x960 / 30 fps; visual approval pending | Inspect PNG and reopen blend (B00.5) |
| 2026-12-13 | B00.5 / B01 | Owner confirmed preview and saved project open; B01 native mesh prototype committed (`caff6a3`) | Pull and render four views locally |
| 2026-12-13 | B01 review / B02.1 | Owner screenshot confirms recognizable native 3D Huss; approved further refinement. B02.1 script committed (`a698ac4`); no rigging or final appearance approval. | Pull and inspect B02.1 actual renders and report |
| 2026-12-13 | B02.1 review / B02.2 | Owner viewport photo confirms refinement and authorized next pass. B02.2 script committed (`1220089`); six output views planned, no final visual approval or rigging. | Pull, run and compare neutral/cinematic PNGs and report |
| 2026-12-13 | B02.2 review / B02.3 | Owner described model as good but too polished relative to actual Huss reel; requested simplification and skin-tone change. B02.3 committed (`aac6851`). | Pull and review new geometry, peach skin and render style; no rigging yet |
| 2026-12-13 | B02.3 review / B02.4 | Owner flagged simplistic face and beanie clipping; supplied two reel references. B02.4 committed (`2f32a8a`); analytic fit check passed, render review pending. | Pull and inspect face_front.png, hat_side.png and preview.png |
| 2026-12-13 | B02.4 review / B02.5 | Owner confirms near-final direction and authorizes last pass. B02.5 committed (`8301398`); analytical fit checks pass. | Pull, review final candidate, approve before B03 |
