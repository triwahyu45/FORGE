# Windows FreeCAD 1.1 and MCP setup

- **FreeCAD 1.1 Executables**:
  - GUI: `C:\Program Files\FreeCAD 1.1\bin\FreeCAD.exe`
  - Headless CLI: `C:\Program Files\FreeCAD 1.1\bin\FreeCADCmd.exe`
- **FreeCAD Addon Mod Directories**:
  - FreeCAD 1.1: `%APPDATA%\FreeCAD\v1-1\Mod\FreeCADMCP\`
  - FreeCAD unversioned / fallback: `%APPDATA%\FreeCAD\Mod\FreeCADMCP\`
  - **Required Structure**: Directory must contain `InitGui.py` directly (e.g. `%APPDATA%\FreeCAD\v1-1\Mod\FreeCADMCP\InitGui.py`).
- **Antigravity Global MCP Entry** (`Antigravity global mcp_config.json`):
  ```json
  "freecad": {
    "command": "%USERPROFILE%\\.local\\bin\\uvx.exe",
    "args": [
      "freecad-mcp",
      "--freecadcmd",
      "C:\\Program Files\\FreeCAD 1.1\\bin\\FreeCADCmd.exe"
    ]
  }
  ```

## Windows troubleshooting

- `[Windows PowerShell execution policy blocks .ps1 shims]` -> Calling `uvx.ps1` fails with execution policy error. -> Call `%USERPROFILE%\.local\bin\uvx.exe` directly.
- `[FreeCAD not in PATH]` -> Headless execution fails when `FreeCADCmd` cannot be located. -> Explicitly supply `--freecadcmd "C:\Program Files\FreeCAD 1.1\bin\FreeCADCmd.exe"` in MCP args.
