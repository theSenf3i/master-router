<p align="right">
  <a href="./README.md">Portugues (BR)</a> |
  <a href="./README.en.md"><strong>English</strong></a>
</p>

<div align="center">

# Pera's Skills

**A graph-powered brain for Antigravity: 817 skills & commands, 84 agents, and zero token waste trying to guess what to load.**

![Skills](https://img.shields.io/badge/Invocable-817-0f172a?style=for-the-badge)
![Graph Nodes](https://img.shields.io/badge/Graph-798_nodes_%7C_380_edges-0284c7?style=for-the-badge)
![Agents](https://img.shields.io/badge/Agents-84-16a34a?style=for-the-badge)
![Plugins](https://img.shields.io/badge/Plugins-31-7c3aed?style=for-the-badge)
![Languages](https://img.shields.io/badge/Bilingual-PT--BR_%7C_EN-ea580c?style=for-the-badge)

</div>

---

## What this is (plain and simple)

Once you install hundreds of AI skills and plugins, you hit an obvious wall: **either the agent forgets they exist, or it burns half your quota reading giant manuals before writing a single line of code.**

This repository solves that deterministically:

- **In plain terms:** think of it as a **giant workshop with a smart map on the door**. You ask for *"a Roblox game with sound"* or *"a clean landing page"*. Instead of opening 800 drawers blindly, a fast local script checks the map in under a second and hands the AI the exact tools for that job.
- **Under the hood:** it is a versioned **Antigravity** (App & `agy` CLI) ecosystem backed by a **deterministic Skills Graph** (`SKILL_GRAPH.json`) built in Python with zero LLM token cost. The router (`/master-router`) extracts PT-BR/EN technical keywords, expands 1-hop domain clusters (`composes_with`, `references`, `supersedes`), and uses **2-level reading** (`[card]` inline + selective `[full-read]`) to keep full potency while cutting discovery overhead.

---

## Architecture at a glance

```mermaid
flowchart LR
    A["User Prompt (PT-BR or EN)"] --> B["Technical Keyword Extraction"]
    B --> C["route_lookup.py (Deterministic Lookup)"]
    C --> D["SKILL_GRAPH.json (798 nodes / 380 edges)"]
    D --> E["1-Hop Expansion (composes_with / supersedes)"]
    E --> F["[card] Skills: inline micro-rules (zero read_file)"]
    E --> G["[full-read] Skills: deep technical docs on demand"]
    F --> H["Execution + Verification Evidence"]
    G --> H
```

### 2-Level Reading (full potency without burning quota)

| Graph Mode | Current Count | Used For | Read Cost |
|---|---:|---|---|
| **`[card]`** | 289 nodes | Discipline, review, UI polish, and short checklists (`karpathy-guidelines`, `verification-before-completion`, `antislop`, `audio-design`, `slides`, etc.) | **Zero `read_file`** — executable micro-card is embedded straight into the lookup output |
| **`[full-read]`** | 509 nodes | Dense technical playbooks, APIs, and strict workflows (`roblox-*`, `fps-shooter`, `remotion-video`, `ffmpeg-skill`, `api-design`, `add-coisa-top`, etc.) | **Surgical `read_file`** — loaded in full only when matched in the active subgraph |

> [!IMPORTANT]
> **No artificial skill cap:** multi-domain tasks (like a Roblox game with audio, UI, physics, and datastores) activate the **entire relevant cluster** while generic-word filtering prevents false positives (e.g., a landing page will never accidentally trigger GameDev skills).

---

## Current Inventory Numbers

| Component | Count | Source |
|---|---:|---|
| **Invocable catalog items** | **817** | `701` skills + `17` built-in + `99` commands ([CATALOGO_INDEX.json](./catalogo/CATALOGO_INDEX.json)) |
| **Skills Graph nodes** | **798** | `289` `[card]` + `509` `[full-read]` ([SKILL_GRAPH.json](./catalogo/SKILL_GRAPH.json)) |
| **Skills Graph edges** | **380** | `composes_with`, `references`, and `supersedes` relationships |
| **Specialized agents** | **84** | Reviewers, architects, and domain specialists |
| **Installed plugins** | **31** | Tracked in [installed-sources.json](./manifests/installed-sources.json) |
| **Active rules** | **123** | Stack-specific engineering rules |
| **Local reference libraries** | **10+ repos + 1 3D pack** | `gamedev-libs` + `Ferramentas/Godot models base` (88 modular 3D assets) |

---

## Repository Layout

```text
my-skills/
├── master-router/
│   ├── SKILL.md                     # Bilingual router skill (PT-BR / EN)
│   ├── scripts/route_lookup.py      # Graph traversal + 1-hop cluster expansion + noise filter
│   └── references/                  # Pressure scenarios, tier rules, and tie-breakers
├── catalogo/
│   ├── update_catalog.py            # Deterministic builder (catalog + JSON + graph in ~2s)
│   ├── SKILL_GRAPH.json             # Live skills graph with edges and micro-cards
│   ├── CATALOGO_INDEX.json          # Full machine-readable catalog index
│   └── CATALOGO_COMPLETO_SKILLS.md  # Human-readable full inventory
├── skills/
│   ├── add-coisa-top/               # End-to-end ingestion skill (installs, indexes, updates graph, pushes)
│   ├── godot-pro-stack/             # Advanced Godot 4 extensions (Terrain3D, Voxel, Jolt, Effekseer)
│   ├── cpp-gamedev-stack/           # Native C++ stack (bgfx, JoltPhysics, Recast, ozz, meshoptimizer)
│   └── modular-3d-assets/           # 88 modular 3D assets reuse workflow
├── manifests/
│   └── installed-sources.json       # Reproducible manifest of installed sources
├── GUIA_SKILLS_COMANDOS.md          # Quick everyday command guide
└── Ferramentas/                     # Local default directory for tools/clones (gitignored)
```

---

## Core Collections Included

<details>
<summary><strong>Browse collections by domain (click to expand)</strong></summary>

- **Engineering, Discipline & Verification:** `Superpowers`, `Everything Claude Code (ECC)`, `Andrej Karpathy Skills`, `Ponytail`, and `Matt Pocock Skills`.
- **Frontend, UI & Anti-Slop:** `Impeccable`, `Hallmark`, `UI/UX Pro Max`, `Anti-Slop`, `Figma`, and `Canva`.
- **GameDev & Roblox:** `awesome-gamedev-agent-skills` (80 skills across 12 engines), `roblox-game`, `godot-pro-stack`, `cpp-gamedev-stack`, and `modular-3d-assets`.
- **Video, Motion & Animation:** `claude-animation-skills` (11 styles) and all 19 `iart.ai/skills` packs (Remotion, Manim, GSAP, Lottie, WebGL, Reels & Shorts).
- **Security & Auditing:** `Cloudflare security-audit`, `Trail of Bits skills`, `Strix`, and ECC security reviewers.
- **Codebase Graphs & Planning:** `Graphify` (on-demand local AST graphs), `Understand-Anything`, `Spec-Kit`, and `Task Master AI` (MCP).
- **Productivity (manual only):** `i-have-adhd` (only activates when explicitly invoked via `/i-have-adhd`).

</details>

---

## Everyday Commands

```powershell
# Query the graph directly (PT-BR or EN)
py master-router/scripts/route_lookup.py "build a python fastapi api with strict url validation security and pytest"

# Rebuild catalog + SKILL_GRAPH.json from disk (zero LLM tokens)
py catalogo/update_catalog.py
```

To add any new skill, plugin, MCP server, or CLI tool, invoke `/add-coisa-top` — it inspects first, waits for confirmation, installs, regenerates both the catalog and `SKILL_GRAPH.json`, and pushes to GitHub.
