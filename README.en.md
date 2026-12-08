<p align="right">
  <a href="./README.md">Portugues (BR)</a> |
  <a href="./README.en.md"><strong>English</strong></a>
</p>

# Pera's Skills 🍐

Personal collection of skills, catalogs, routing indexes, and setup references for **Antigravity** (App and `agy` CLI).

## What is inside

- [`master-router/`](./master-router/) — main router skill (`/master-router`) with deterministic lookup (`scripts/route_lookup.py`) over the JSON index.
- [`GUIA_SKILLS_COMANDOS.md`](./GUIA_SKILLS_COMANDOS.md) — quick, direct, expository command guide for everyday use.
- [`catalogo/CATALOGO_COMPLETO_SKILLS.md`](./catalogo/CATALOGO_COMPLETO_SKILLS.md) — full inventory (640+ skills/commands, 72 agents, MCP servers, rules, and routing protocol).
- [`catalogo/CATALOGO_INDEX.json`](./catalogo/CATALOGO_INDEX.json) — machine-readable index for fast, low-token routing (`master-router`).
- [`catalogo/update_catalog.py`](./catalogo/update_catalog.py) — deterministic generator and 100% coverage auditor reading directly from disk.
- [`skills/`](./skills/) — versioned custom skills (`godot-pro-stack`, `cpp-gamedev-stack`, `modular-3d-assets`, and `add-coisa-top`).
- [`manifests/installed-sources.json`](./manifests/installed-sources.json) — reproducible manifest of installed plugins, skill packs, and local reference libraries.
- `Ferramentas/` — local default directory for downloaded tools/libraries (gitignored to keep the repository lightweight).

## Core collections integrated

- **Engineering & discipline:** `Superpowers`, `Everything Claude Code (ECC)`, and `Andrej Karpathy Skills`.
- **Token economy & codebase graphs:** `Graphify` (local AST knowledge graphs).
- **GameDev & Roblox:** `awesome-gamedev-agent-skills` (80 skills across 12 engines), `roblox-game`, `godot-pro-stack`, and `cpp-gamedev-stack`.
- **Animation, Motion & Video:** `claude-animation-skills` (11 styles) and all 19 `iart.ai/skills` packs (56 skills).
- **Productivity:** `i-have-adhd` (manual activation via `/i-have-adhd`).

## How to regenerate the catalog

```powershell
py catalogo/update_catalog.py
```
