# Blender Pipeline

A Blender-native, Python-driven animation production workspace. Start with one character and a verified local workflow; do not build a custom renderer.

## Quick start (Windows)

1. Clone this repository in GitHub Desktop.
2. Put your extracted, approved production assets under `assets/` (local only). Keep the original archive backed up separately.
3. Open Blender with a fresh General project. Select Scripting, then Open in the Text Editor, and choose `scripts/b00_smoke.py` from the clone.
4. Run Script (Alt+P while hovering over the Text Editor). This creates a separate test scene, renders a vertical preview and saves a copy of the project to a new timestamped folder under `renders/B00/`.
5. Review the PNG and share the result and Blender version. Do not begin character production until B00 is approved.

Alternatively, run the same script from PowerShell (replace the executable path with your installed version):

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --factory-startup --python-exit-code 1 --python ".\scripts\b00_smoke.py"
```

Run from the repository root. Blender 4.5 in the path is an example, not a required version. Target Blender 4.2+; local compatibility must be confirmed.

## Rules

- Approved assets, original soundtrack and timeline are authoritative and immutable.
- No private production media, personal paths, or generated project/render files in Git.
- Use Blender for geometry, rigs, lighting and rendering. No image warping or custom rendering backend.
- Require human visual approval at every milestone.
- No new paid tools, assets or cloud rendering without explicit approval.

See [roadmap](docs/ROADMAP.md) and [workflow](docs/WORKFLOW.md).

Status: B00 implementation pending local execution and visual approval. No completed character or film is claimed.
