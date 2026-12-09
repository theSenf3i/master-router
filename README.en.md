<p align="right">
  <a href="./README.md">Português (Brasil)</a> |
  <a href="./README.en.md"><strong>English</strong></a>
</p>

<div align="center">

# Pera's Skills

**A graph-organized brain for Antigravity: 817 skills and commands, 84 specialized agents, and real token savings without sacrificing output quality.**

![Skills](https://img.shields.io/badge/Skills_and_Commands-817-0f172a?style=for-the-badge)
![Graph](https://img.shields.io/badge/Graph-798_nodes_and_380_edges-0284c7?style=for-the-badge)
![Agents](https://img.shields.io/badge/Agents-84-16a34a?style=for-the-badge)
![Extensions](https://img.shields.io/badge/Extensions-31-7c3aed?style=for-the-badge)
![Languages](https://img.shields.io/badge/Languages-Portuguese_and_English-ea580c?style=for-the-badge)

</div>

---

## What lives in this repository

Once you collect dozens or hundreds of artificial intelligence skills and extensions, a predictable problem shows up quickly: either the assistant forgets half of what is installed, or it burns through a huge chunk of your quota just reading giant manuals before writing a single line of code.

This repository solves that in a direct, predictable, and easy-to-maintain way.

- **In plain language:** think of this as a large workshop with a clear map right at the door. When you ask for a Roblox game with sound, a clean webpage, or a short video edit, nobody has to open eight hundred drawers in the dark. A fast local script checks the map in under a second and hands the assistant only the exact instructions needed for that job.
- **From a technical perspective:** this is a versioned collection for **Antigravity** (both the desktop application and the `agy` command-line tool), backed by a **deterministic skill graph** (`SKILL_GRAPH.json`) generated locally in Python at zero language-model cost. The router (`/master-router`) extracts keywords in Portuguese and English, traverses relationships between complementary tools, and separates lightweight guidelines from dense technical manuals.

---

## How the architecture works

```mermaid
flowchart LR
    A["Request in Portuguese or English"] --> B["Keyword Extraction"]
    B --> C["Deterministic Lookup (route_lookup.py)"]
    C --> D["Skill Graph (798 nodes and 380 edges)"]
    D --> E["Neighborhood Expansion and Duplicate Pruning"]
    E --> F["Summary Cards (rules inline with zero extra reads)"]
    E --> G["Full Reads (dense technical manuals on demand)"]
    F --> H["Execution and Real Verification"]
    G --> H
```

### Two-level reading (high capability without wasting quota)

Instead of choosing between reading everything at high cost or capping tools and losing quality, the graph classifies every skill into two clear tiers:

| Graph Mode | Current Count | Purpose | Read Cost |
|---|---:|---|---|
| **Summary card (`[card]`)** | 289 nodes | Coding discipline, review checklists, visual polish, audio hygiene, and concise rules | **Zero extra file reads**, because the actionable checklist is embedded straight into the lookup result |
| **Full manual (`[full-read]`)** | 509 nodes | Dense technical playbooks covering code recipes, video pipelines, game engines, security audits, or strict workflows | **Targeted file reads**, loading the full document only when that skill enters the active subgraph |

> [!IMPORTANT]
> **No artificial tool limit:** when a task spans multiple domains at once (for example, a Roblox game combining audio, data storage, physics, and interface layout), the graph activates the complete cluster without dropping essential pieces. Generic-word filtering also blocks false positives so a simple landing page never pulls in unrelated game-development manuals.

---

## Current inventory numbers

| Component | Count | Details |
|---|---:|---|
| **Invocable catalog entries** | **817** | 701 skills, 17 built-in Antigravity skills, and 99 commands ([CATALOGO_INDEX.json](./catalogo/CATALOGO_INDEX.json)) |
| **Skill graph nodes** | **798** | 289 summary cards and 509 full-read technical skills ([SKILL_GRAPH.json](./catalogo/SKILL_GRAPH.json)) |
| **Graph connections** | **380** | Composition links, cross-references, and priority rules |
| **Specialized agents** | **84** | Reviewers, architects, and domain specialists across extensions |
| **Installed extensions** | **31** | Tracked reproducibly in [installed-sources.json](./manifests/installed-sources.json) |
| **Active rule files** | **123** | Engineering standards organized by language and stack |
| **Local libraries and assets** | **10 repositories + 88 models** | Game libraries, modular three-dimensional assets, and local reference projects |

---

## Repository structure

```text
my-skills/
├── master-router/
│   ├── SKILL.md                     # Bilingual router skill (Portuguese and English)
│   ├── scripts/route_lookup.py      # Graph search engine with noise filtering
│   └── references/                  # Pressure scenarios, tier rules, and tie-breakers
├── catalogo/
│   ├── update_catalog.py            # Deterministic generator for catalog, index, and graph
│   ├── SKILL_GRAPH.json             # Live skill graph with edges and summary cards
│   ├── CATALOGO_INDEX.json          # Structured machine-readable inventory
│   └── CATALOGO_COMPLETO_SKILLS.md  # Full human-readable inventory
├── skills/
│   ├── add-coisa-top/               # Guided ingestion workflow (install, index, update graph, push)
│   ├── godot-pro-stack/             # Advanced Godot 4 extensions (terrain, physics, effects)
│   ├── cpp-gamedev-stack/           # Native C++ game libraries (physics, navigation, meshes, animation)
│   └── modular-3d-assets/           # Organized reuse workflow for 88 modular three-dimensional assets
├── manifests/
│   └── installed-sources.json       # Complete manifest of sources and install commands
├── GUIA_SKILLS_COMANDOS.md          # Practical everyday command reference
└── Ferramentas/                     # Local folder for heavy clones and tools (ignored by Git)
```

---

## Integrated collections by area

<details>
<summary><strong>Expand full list of integrated collections</strong></summary>

- **Engineering, discipline, and verification:** `Superpowers`, `Everything Claude Code`, `Andrej Karpathy Skills`, `Ponytail`, and `Matt Pocock Skills`.
- **Visual interfaces, web pages, and polish:** `Impeccable`, `Hallmark`, `UI/UX Pro Max`, `Anti-Slop`, `Figma`, `Canva`, and `Inkworks`.
- **Game development and Roblox:** `awesome-gamedev-agent-skills` (eighty skills across twelve game engines), `roblox-game`, `pixelcore`, `godot-pro-stack`, `cpp-gamedev-stack`, and `modular-3d-assets`.
- **Video, animation, editing, and audio:** `ffmpeg-skill`, `shorts`, `ghost-editor`, `make-the-film`, `repo-launch-video`, `claude-animation-skills`, and the `iart.ai` motion packs (Remotion, Manim, web animations, and vertical clips).
- **Security and auditing:** `Cloudflare security-audit`, `Trail of Bits skills`, `Strix`, and dedicated security reviewers.
- **Code graphs, planning, and command-line media tools:** `Graphify`, `Understand-Anything`, `Spec-Kit`, `Task Master`, `yt-dlp`, and `Whisper`.
- **On-demand productivity:** `i-have-adhd` (strictly manual activation via `/i-have-adhd`).

</details>

---

## Everyday commands

```powershell
# Query the skill graph directly in Portuguese or English
py master-router/scripts/route_lookup.py "build a python fastapi api with strict url validation security and pytest"

# Rebuild the full catalog and skill graph from disk (zero model token cost)
py catalogo/update_catalog.py
```

To add any new skill, extension, or tool without missing a step, invoke `/add-coisa-top`. It inspects the repository first, asks for confirmation before downloading anything, installs to the proper location, updates the manifest, rebuilds both the catalog and the skill graph, updates the command guide, and pushes clean commits to GitHub.
