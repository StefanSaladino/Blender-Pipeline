# Blender Pipeline

Blender-first production for **In This Town — Huss Multiverse of Margins**. The film comes first. The reusable studio grows only from approved production needs.

## Start here (Windows)

1. Clone this repository using GitHub Desktop.
2. Extract the original Huss_Production_Assets_Locked ZIP into the clone's `assets/` folder, preserving its internal `Huss_Multiverse_of_Margins/` directory. The approved assets may be tracked in this public repo; only upload media you have permission to redistribute.
3. In Blender, open a new General project, then the Scripting workspace. In the Text Editor click Open and select `scripts/b00_smoke.py`. Press Alt+P over that editor (Run Script).
4. The script creates a separate B00 test scene, imports the Huss reference if present, renders a 540x960 preview and saves a Blender project copy in `renders/B00/<timestamp>/`. Review the PNG and report the result before B01.
5. In GitHub Desktop, use Pull Origin for each subsequent development pass.

See [workflow](docs/WORKFLOW.md), [roadmap](docs/ROADMAP.md), and [production specification](productions/in-this-town/README.md).

Status: B00 complete on Blender 5.3.1 / BLENDER_EEVEE. B02.4 face and fitted beanie refinement ready for local review: pull main, open/run `scripts/b02_04_huss_face_beanie.py`, and inspect the eight PNG views and report in the newest `renders/B02/B02.4/` folder. Earlier iterations preserved; final appearance approval pending.
