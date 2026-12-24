# FORGE — FreeCAD 3D Parametric CAD & FEM Automation

![FORGE preview](social-preview.jpg)

AI Agent Skill for **Antigravity**, **Claude Code**, and **OpenAI Codex**. Controls FreeCAD 1.1 parametric 3D CAD modeling, headless Python scripting, FEM analysis, and STEP/STL exports via `freecad-mcp` and XML-RPC.

---

## Quick Install (Claude Code / Codex / Antigravity)

Clone this skill into your agent's global or project skills directory:

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/FORGE` |
| **Claude Code** | `~/.claude/skills/FORGE` | `.claude/skills/FORGE` |
| **OpenAI Codex** | `~/.codex/skills/FORGE` | `.agents/skills/FORGE` |

```bash
# Example (Antigravity / Claude Code / Codex — pick your path):
git clone https://github.com/triwahyu45/FORGE.git ~/.claude/skills/FORGE
```

---

## Requirements & Dependencies (For Agents)

- **Runtime / Tools**: **FreeCAD 1.1** (`FreeCAD.exe` / `FreeCADCmd.exe`), **`uv` / `uvx`**, and the **FreeCADMCP** addon installed in `%APPDATA%\FreeCAD\v1-1\Mod\FreeCADMCP\`
- **MCP Servers**: Required: `freecad` (`freecad-mcp` via `uvx`, XML-RPC on `127.0.0.1:9875`)
- **Related Skills**: Pairs with [`titan`](https://github.com/triwahyu45/TITAN) for CAD-to-MuJoCo robotics simulation
- **API Keys / Secrets**: None

```json
{
  "mcpServers": {
    "freecad": {
      "command": "uvx",
      "args": ["freecad-mcp", "--freecadcmd", "C:\\Program Files\\FreeCAD 1.1\\bin\\FreeCADCmd.exe"]
    }
  }
}
```

---

## Included Files

- `SKILL.md` — Verified FreeCAD paths, MCP setup, headless/GUI workflows, & `get_view` verification gate

## When to Trigger / Search Keywords

`forge`, `freecad`, `cad`, `3d parametric`, `step export`, `stl export`, `fem analysis`, `partdesign`, `sketcher`

## Optional Support (Global & Indonesia)

All ARSENAL skills are **100% free & open source (MIT License)**. If this skill saved you time or helped your project, any optional tip genuinely helps keep it maintained and free for everyone!

| Platform | Best For | Payment Methods |
| :--- | :--- | :--- |
| **Direct QRIS** | **Indonesia · 0% Fee (Scan below)** | All m-Banking & E-Wallets (GoPay · DANA · OVO · ShopeePay) |
| [**SociaBuzz TRIBE**](https://sociabuzz.com/triwahyu45/tribe) | **Global / International** | PayPal · Visa · Mastercard · Amex · UnionPay · Apple Pay · Google Pay |
| [**Trakteer**](https://trakteer.id/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · Bank Transfer |
| [**Saweria**](https://saweria.co/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · ShopeePay · Virtual Account |

<p align="center">
  <img src="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png" width="220" alt="Direct QRIS DETRONICS ID - ELECTRONICS NMID ID1026581652942" /><br />
  <sub><b>DETRONICS ID - ELECTRONICS</b> · NMID: <code>ID1026581652942</code> · <a href="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png">Download QRIS</a></sub>
</p>

More skills, live demos & audio: [**ARSENAL Launcher**](https://triwahyu45.github.io/ARSENAL/#support-hub) · [**GitHub Hub**](https://github.com/triwahyu45/ARSENAL)
