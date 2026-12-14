# Local workflow

## GitHub Desktop
Clone Blender-Pipeline. Copy the original extracted asset directory into assets/. Pull Origin before each iteration. Commit and push the approved source assets if they have not already been uploaded; do not commit generated renders or .blend files by default.

## Blender
Use Blender 4.2 or newer. Start a fresh General project. Open Scripting > Text Editor > Open > scripts/b00_smoke.py. Run with Alt+P while hovering over the editor. Rendering may temporarily occupy Blender; the script prints the output folder when finished. Use Window > Toggle System Console on Windows to inspect errors.

Find the new timestamped directory under renders/B00. Open preview.png, workspace.blend and report.json. If the reference was missing, check the asset directory and rerun. Keep the source files unchanged.

## Optional terminal
From the cloned repo, run:
```powershell
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --factory-startup --python-exit-code 1 --python ".\scripts\b00_smoke.py"
```
Replace the example executable path with your actual installation.

## Gate review
Share the preview, a viewport screenshot with reference visible, and the version/status from report.json. Never confuse a successful script run with artistic approval. Once B00 passes, proceed to B01 character construction. No unrelated website integration.
