# Autodesk Inventor 2026/2027: Python COM + Official MCP Server

Load when generating/editing `.ipt`/`.iam` with Inventor, exporting STEP from Inventor, or wiring the Inventor MCP server. Windows only, Inventor must be installed.

## 1. Python COM (`pywin32`) — headless-style parametric generation

```python
import win32com.client as wc
from win32com.client import CastTo   # gencache-aware cast
inv = wc.Dispatch("Inventor.Application")   # attaches to running, else launches
inv.Visible = True                          # False can hang some dialogs; keep True for QA captures
```

- **Units: Inventor API is ALWAYS centimeters (length) and radians (angle).** `cm = mm / 10`. Write one helper `mm(v) = v/10` and never pass raw mm. Mass = kg, volume = cm^3.
- **Cast documents**: `part = CastTo(doc, 'PartDocument')`, `asm = CastTo(doc, 'AssemblyDocument')`. Without the cast, `.ComponentDefinition` members can be missing from late-bound objects.
- **Origin geometry** (1-based indices): `WorkPlanes(1)=YZ`, `WorkPlanes(2)=XZ`, `WorkPlanes(3)=XY`; `WorkAxes(1)=X`, `WorkAxes(2)=Y`, `WorkAxes(3)=Z`. Inventor's default up-axis may be Y; check `inv.ActiveDocument` orientation before assuming Z-up.
- **Sketch -> solid**: `sk = compDef.Sketches.Add(plane)`; draw with `sk.SketchCircles.AddByCenterRadius(pt, r_cm)` / `SketchLines.AddByTwoPoints`; `prof = sk.Profiles.AddForSolid()`; `compDef.Features.ExtrudeFeatures.AddByDistanceExtent(...)` via `CreateExtrudeDefinition(prof, kJoinOperation|kCutOperation|kNewBodyOperation)`. `Profiles.AddForSolid()` fails if the sketch has open/overlapping loops — close loops, one profile per region.
- **Safe isolated copies** (never edit user originals): `shutil.copy` the `.ipt`/`.iam` into the output folder, open the copy, then for assemblies repoint every occurrence with `FileDescriptor.ReplaceReference(new_path)` so copies do not reference originals. Verify with `asm.File.ReferencedFileDescriptors`.
- **Assembly placement**: `occ = asm.ComponentDefinition.Occurrences.AddWithMatrix(path, matrix)`; build `matrix = inv.TransientGeometry.CreateMatrix()` and `matrix.SetTranslation(vec_cm)`. Ground first occurrence; use `occ.Grounded=True`.
- **Automated collision gate**: `AnalyzeInterference` on `asm.ComponentDefinition.AssemblyInterferenceAnalysis` (or `compDef.AnalyzeInterference(setA, setB)` using `inv.TransientObjects.CreateObjectCollection()`); pass if `results.Count == 0` (or each `.Volume` below a tolerance). Intentional press fits (bearing in bore, bolt in clamp) must be excluded or listed as allowed overlaps.
- **Footprint/extents caution**: `RangeBox` is an axis-aligned box in the part/assembly frame. For **rotated parts (gears, helical pinions, rotated brackets) it overestimates** the true solid extents. Verify true footprint from the exported STEP / B-Rep vertices (e.g. `build123d`/`OCP` bounding box of the real solid, or max radial distance of vertices) before declaring an envelope violation or pass.
- **STEP export (AP214)**:
  ```python
  tr = inv.ApplicationAddIns.ItemById("{90AF7F40-0C01-11D5-8E83-0010B541CD80}")  # STEP translator
  tr = CastTo(tr, "TranslatorAddIn")
  ctx = inv.TransientObjects.CreateTranslationContext()
  ctx.Type = 13059            # kFileBrowseIOMechanism
  opt = inv.TransientObjects.CreateNameValueMap()
  opt.Add("ApplicationProtocolType", 3)   # 3 = AP214 (2 = AP203, 4 = AP242)
  data = inv.TransientObjects.CreateDataMedium(); data.FileName = out_step
  if tr.HasSaveCopyAsOptions(doc, ctx, opt): pass
  tr.SaveCopyAs(doc, ctx, opt, data)
  ```
  Enum/option values above come from the Inventor API docs; re-verify against the installed version's object browser if a call raises, then update this entry.
- **Multi-angle viewport capture**: `cam = inv.ActiveView.Camera`; set `cam.ViewOrientationType` (`kIsoTopRightViewOrientation`, `kFrontViewOrientation`, `kTopViewOrientation`, `kRightViewOrientation`), `cam.Fit()`, `cam.Apply()`, then `inv.ActiveView.SaveAsBitmap(path, w, h)`. Capture iso + front + side + top + close-up of critical mesh/bridge, then inspect visually.
- **Always close cleanly**: `doc.Close(True)` for each doc, then `inv.Quit()` only if your script launched it. Never leave a hidden Inventor process: check `Get-Process Inventor`.

### Pitfalls
- `[WinError 740 / requested operation requires elevation]` -> Check `AppCompatFlags\Layers` (`HKLM`/`HKCU`) for `Inventor.exe = ~ RUNASADMIN`. Codex Desktop (MSIX `OpenAI.Codex`) self-de-elevates to Medium (`S-1-16-8192`) even under a `RunLevel Highest` Scheduled Task, so keeping `Inventor.exe` WITHOUT `~ RUNASADMIN` (standard Medium integrity) permanently allows both Medium Codex Desktop AND High Antigravity to automate Inventor COM cleanly.
- `[Dispatch('Inventor.Application') -> Invalid class string]` -> after installing/upgrading Inventor (e.g. 2027.2), `HKCR\Inventor.Application\CurVer` can point to an empty key while `Dispatch` by CLSID returns `Class not registered` -> **verified direct-launch path**: launch `"C:\Program Files\Autodesk\Inventor <year>\Bin\Inventor.exe" /Automation` without `-WindowStyle Hidden` and at the same integrity level as the client. Poll the ROT every 5 seconds for up to 90 seconds (~12–20s typical), then attach via `pythoncom.GetActiveObject(pywintypes.IID('{B6B5DC40-96E3-11D2-B774-0060B0F159EF}'))` wrapped in `win32com.client.Dispatch(unk.QueryInterface(pythoncom.IID_IDispatch))`. Set `inv.Visible = True` + `inv.SilentOperation = True`, re-test read-only (`inv.SoftwareVersion.DisplayVersion`), and close cleanly (`inv.Quit()`).
- `[Grey parts in .iam / missing child .ipt in multi-body STEP]` -> setting only `occ.Appearance` can render grey in Express/Design views, and `SaveAs` alone on a multi-part STEP (e.g. KiCad PCB) omits child `.ipt` files -> bake single-color RGB directly inside each `.ipt` (`pdoc.ActiveAppearance = asset` + `for b in pdoc.ComponentDefinition.SurfaceBodies: b.Appearance = asset` + `pdoc.SaveAs`/`Save()`), set `occ.AppearanceSourceType = 29443` (`kPartAppearance`) in `.iam`, and call `doc.SaveAs(...)` + `doc.Save2(True)` for `kAssemblyDocumentObject` sub-assemblies.
- `[Silent wrong sizes by 10x]` -> passed mm to cm API -> always go through the `mm()` helper.
- `[ReplaceReference leaves originals referenced]` -> copied assembly still opens originals -> replace every descriptor, re-open, check referenced paths.
- `[Late-bound AttributeError on ComponentDefinition]` -> missing `CastTo`.
- **Codex Desktop launch fallback, verified Dec 2026**: if the approved normal `/Automation` launch from the exec host returns `WinError 740`, but the user has explicitly authorized desktop interaction, launch the already installed Inventor app through Computer Use (`list_apps()` -> select the returned Inventor app -> `launch_app()` -> refresh/select its single returned window). Then attach from Python 3.12 with the CLSID `GetActiveObject` recipe above; this successfully allowed COM edits to save an `.ipt` and `.iam` without mouse-driven CAD edits. Do not click UAC/security prompts, force `RUNASINVOKER`, or change registry settings. If Computer Use cannot expose one targetable Inventor window, stop and report that blocker.
- **Codex MCP status distinction**: a one-session override `codex -c mcp_servers.inventor.enabled=true ...` reports the config as enabled, but a Codex CLI session still may expose no Inventor tools if the stdio server cannot connect. Keep the Autodesk forum's named-pipe `UnauthorizedAccessException` separate from COM launch/elevation errors; the forum thread did not confirm a fix. A same-session Python COM attach is a tested fallback when available.

## 2. Official Inventor MCP Server (`InvMcpStdio.exe`, Inventor 2027.2+)

- **Exact path** (note `AutodeskAssistant`, NOT `Assistant`): `C:\Program Files\Autodesk\Inventor 2027\Bin\AutodeskAssistant\InvMcpStdio.exe`
- **Required args**: `["/Inventor"]` (read-write) or `["/InvRO"]` (read-only). **No args -> exits with code 1.**
- **Not headless**: it never starts Inventor. If no running Inventor process, it **exits with code 2**. Start Inventor first (GUI or COM `Dispatch`), then the MCP server attaches.
- MCP config entry (stdio):
  ```json
  "inventor": { "command": "C:\\Program Files\\Autodesk\\Inventor 2027\\Bin\\AutodeskAssistant\\InvMcpStdio.exe", "args": ["/Inventor"] }
  ```
- **Best hybrid workflow**: Python COM = deterministic, scriptable multi-part / assembly generation (headless-style batch, STEP export, interference gate). Inventor MCP = live interactive edits and inspection of the open document by the agent. Use `/InvRO` when only inspecting a user's original files so nothing can be modified.
- Diagnose quickly: run the exe with the arg from PowerShell and check `$LASTEXITCODE` (1 = missing args, 2 = no Inventor running).

### Codex Desktop named-pipe startup failure (Autodesk forum report, Dec 2026)

- A Codex Desktop report for Inventor 2027.2 showed `UnauthorizedAccessException` at `NamedPipeClientStream.TryConnect`, followed by `connection closed: initialize response` / `Tools unavailable`. This indicates the server failed while opening the Windows named pipe inside Codex's restricted execution environment; it does **not** by itself prove an Autodesk Assistant, Inventor, or MCP protocol defect.
- Verify the exact config shape is `[mcp_servers.inventor]`, the official `InvMcpStdio.exe` path, `args = ["/Inventor"]`, and `enabled = true`; then restart Codex. The forum thread had not established a confirmed fix, so treat these as setup checks, not a resolution.
- Keep this separate from COM `WinError 740` / integrity-level mismatches: MCP named-pipe denial and Inventor elevation are different failure points. Also, the official MCP server does not launch Inventor; a compatible Inventor session must already be running. If Codex's restricted MCP host blocks the pipe, do not infer that changing COM ProgID, waiting longer, or elevating Inventor fixes that pipe error.
