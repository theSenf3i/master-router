<p align="right">
  <a href="./README.md">Portugues (Brasil)</a> |
  <a href="./README.en.md"><strong>English</strong></a>
</p>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg">
  <img alt="Master Router - Deterministic Skill Graph Routing for AI Agents" src="./assets/banner-light.svg" width="100%">
</picture>

<br/><br/>

**A deterministic graph router for AI agents: 970 skills and commands, 950 graph nodes, 84 specialized agents, and two-level loading with zero model calls during lookup.**

![Catalog](https://img.shields.io/badge/Catalog_Entries-970-0f172a?style=flat-square)
![Graph](https://img.shields.io/badge/Graph-950_nodes_%7C_483_edges-0284c7?style=flat-square)
![Agents](https://img.shields.io/badge/Specialized_Agents-84-16a34a?style=flat-square)
![Sources](https://img.shields.io/badge/Indexed_Sources-37-475569?style=flat-square)
![Languages](https://img.shields.io/badge/Languages-PT--BR_%26_EN-d97706?style=flat-square)
![Godmode](https://img.shields.io/badge/Godmode-master--router--godmode-dc2626?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2563eb?style=flat-square)

<br/>

[For newcomers](#for-newcomers) · [Interactive 3D graph](#interactive-3d-graph) · [Godmode (`/master-router-godmode`)](#godmode-master-router-godmode) · [Technical architecture](#for-engineers-technical-architecture) · [Inventory](#live-inventory-numbers) · [Daily usage](#daily-usage) · [`/add-new-stuff`](#adding-new-skills-and-tools-add-new-stuff)

</div>

---

## For newcomers

When you collect dozens or hundreds of AI guides, commands, and plugins on your computer, two predictable issues show up right away: either the assistant forgets half of them exist and gives generic answers, or it wastes time reading huge manuals before handling a simple edit.

**Master Router** works like a clean workshop map right at the entrance. You describe what you want in plain English or Portuguese without memorizing internal command names. In under a second, a local script checks the map on your machine and hands the AI only the exact guides needed for that task.

### In practice: what you ask vs what reaches the AI

| What you type | What the router assembles behind the scenes | Outcome for you |
|---|---|---|
| *"Build a clean responsive landing page for my app"* | Loads UI polish, anti-slop rules, and mobile layout (`[card]`) while blocking unrelated game or backend manuals | Product-grade page without visual clutter or bloated code |
| *"Create a Roblox game with sound, saved player data, and UI"* | Pulls the full Roblox cluster (Luau, DataStore, networking, physics, UI) + audio guide + final verification | Multi-domain tasks get everything they need instead of half-baked output |
| *"Trim this vertical clip and add top captions"* | Picks `ffmpeg-skill` + `shorts` + delivery check, leaving web and database rules out | Concrete commands and video formats right on the first pass |

---

## Interactive 3D graph

**[Explore and interact with the full 3D graph here](https://thesenf3i.github.io/master-router/)** (served live via GitHub Pages directly from this repository, with 3D orbit, domain isolation, skill inspection, and the live route simulator).

<a href="https://thesenf3i.github.io/master-router/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/master-router-3d-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./assets/master-router-3d-light.png">
    <img alt="Interactive 3D skill graph preview for Master Router (950 nodes and 483 edges)" src="./assets/master-router-3d-light.png" width="100%">
  </picture>
</a>

> Locally, the static HTML preview sits at [docs/index.html](./docs/index.html). Run `py -m http.server 41793 --bind 127.0.0.1 --directory docs` to open it in any browser, or regenerate it after catalog edits with `py catalogo/build_graph_html.py`.

---

## Godmode (`/master-router-godmode`)

> [!WARNING]
> **Token economy intentionally disabled.** `/master-router-godmode` is strictly manual (`disable-model-invocation: true`) and built for moments where you do not want summaries or shortcuts — you want **100% potency, full manual depth, and heavy verification**.

In standard mode, the router balances quality and quota using inline `[card]` summaries and 1-hop graph expansion. When a project is too critical or complex to cut corners, **Godmode** switches gears:

| Behavior | Standard Mode (`/master-router`) | Godmode (`/master-router-godmode`) |
|---|---|---|
| **Priority** | High quality balanced with token economy | **100% potency and maximum quality** over token savings |
| **Graph traversal** | 1 hop from anchor nodes | **2 full hops** (`Hop 0 -> Hop 1 -> Hop 2`) with path tracing |
| **Skill loading** | Two-level (`[card]` inline + selective `[full-read]`) | **Full `[full-read]`** on every selected skill |
| **Pipeline & agents** | Auto-scaled (Tier 1, 2, or 3) | **Always Tier 3** (Council, architecture, parallel execution, adversarial review, verification + up to 8 agents) |
| **Approval gate** | Runs immediately (Option A) | **Mandatory gate:** displays warning, full skill list, and graph paths, waiting for your **explicit approval** before executing |

### How `/master-router-godmode` works step by step

1. **Deep request breakdown:** splits your goal into every involved subdomain (code, UI, audio, video, physics, security, tests) and extracts complete EN/PT-BR keywords.
2. **Full 2-hop graph traversal (`--godmode`):** executes `route_lookup.py --godmode`, pulls every connected skill across 2 hops, and checks `CATALOGO_INDEX.json` for any remaining gap.
3. **Warning + mandatory confirmation gate:** stops before heavy reads or edits, showing the full skill list, graph paths, and agents so you can approve, add, or drop anything first.
4. **Max-potency execution:** after approval, loads every skill in full via `read_file`, runs Council/planning, builds cleanly without shortcuts, self-evaluates, and verifies with real commands.

```powershell
# Test the Godmode lookup engine directly in your terminal
py master-router/scripts/route_lookup.py "build a roblox game with audio, datastores, ui, and physics" --godmode
```

---

## For engineers (technical architecture)

Under the hood, this repository pairs a versioned collection of skills, agents, and rules with a **deterministic Python lookup engine** (`master-router/scripts/route_lookup.py`) backed by two generated artifacts: `catalogo/CATALOGO_INDEX.json` and `catalogo/SKILL_GRAPH.json`.

```mermaid
flowchart LR
    A["Prompt in EN or PT-BR"] --> B["Keyword Extraction"]
    B --> C["route_lookup.py (Local Python, zero LLM)"]
    C --> D["SKILL_GRAPH.json (950 nodes, 483 edges)"]
    D --> E["1-Hop Expansion (or 2-Hop in Godmode) + Noise Filter + Supersedes Pruning"]
    E --> F["Tier 1, 2, or 3 + Two-Level Read Mode"]
    F --> G["[card] inline (386 nodes)"]
    F --> H["[full-read] on demand (564 nodes)"]
    G --> I["Execution + Mandatory Real Verification"]
    H --> I
```

### Engineering design choices

- **Zero LLM calls for routing:** `route_lookup.py` scores bilingual domain signals (`DOMAIN_SIGNALS`), expands 1 hop across `composes_with` and `references` edges, demotes outdated entries marked with `supersedes`, and filters generic-word false positives. Runs locally and outputs clean JSON via `--json`.
- **No artificial cap on cross-domain requests:** the router never drops required skills to hit an arbitrary count. If a task spans 3D physics, audio, networking, and UI, the whole relevant subgraph activates together.
- **Complexity scaling (Tier 1, 2, and 3):**

| Tier | Trigger profile | Pipeline behavior |
|---|---|---|
| **Tier 1** | Small tweaks, single-file edits, straightforward asks | Minimal pipeline (`/karpathy-guidelines` + `/verification-before-completion`), zero dead weight |
| **Tier 2** | Standard features, multi-file fixes, API or UI builds | Adds `/code-review`, domain skills, and specialized reviewers |
| **Tier 3** | Ground-up architecture, large cross-module changes | Enforces structured planning, `/council`, parallel execution, and strict verification gates |
| **Godmode (`/master-router-godmode`)** | Strictly manual invocation when max quality overrides token economy | Disables token economy, traverses **2 full hops** across the graph (`--godmode`), forces `[full-read]` on every matched skill, and **requires explicit user confirmation** before execution |

- **Two-level loading (`[card]` vs `[full-read]`):**

| Graph Mode | Node Count | Role | Prompt Overhead |
|---|---:|---|---|
| **Summary card (`[card]`)** | 386 nodes | Engineering discipline, review rules, accessibility, style, and short checklists | Zero extra disk reads; concise rules ship inline inside the lookup output |
| **Full manual (`[full-read]`)** | 564 nodes | Deep playbooks covering frameworks, game engines, video tooling, CLIs, and security audits | Loaded on demand only for skills that enter the active subgraph |

> [!IMPORTANT]
> **Pipeline guardrails:** code graph indexing via `/graphify` never triggers on its own in regular workspaces (it appears solely as a one-line recommendation on medium/large repos). `manual_only` skills (such as `/i-have-adhd`) also stay off unless explicitly invoked.

---

## Live inventory numbers

Counts below are generated straight from disk by `catalogo/update_catalog.py`:

| Component | Count | Details |
|---|---:|---|
| **Invocable catalog entries** | **970** | 850 skills, 21 built-in Antigravity skills, and 99 commands ([CATALOGO_INDEX.json](./catalogo/CATALOGO_INDEX.json)) |
| **Skill graph nodes** | **950** | 386 summary cards (`[card]`) and 564 full-read guides (`[full-read]`) ([SKILL_GRAPH.json](./catalogo/SKILL_GRAPH.json)) |
| **Graph edges** | **483** | `composes_with`, `references`, and `supersedes` relationships |
| **Specialized agents** | **84** | Reviewers, architects, domain analysts, and stack specialists |
| **Indexed sources** | **37** | 35 plugin/extension packs + global skills + built-ins ([installed-sources.json](./manifests/installed-sources.json)) |
| **Active rule files** | **123** | Coding standards organized by language and stack |
| **Registered MCP servers** | **6** | Design, task management, and desktop integrations tracked in the index |

## Supported environments

- **Antigravity (IDE and `agy` CLI):** works as the primary entry skill for any local project.
- **Inside `gemini.google.com` via [Patchbay Pro](https://github.com/theSenf3i/Patchbay-pro):** free zero-API-key browser extension + local MCP daemon that runs `route_lookup.py` and reads `CATALOGO_INDEX.json` / `SKILL_GRAPH.json` directly from your machine.

---

## Repository layout

```text
master-router/
├── assets/
│   ├── banner-dark.svg               # Visual identity (dark theme)
│   ├── banner-light.svg              # Visual identity (light theme)
│   ├── master-router-3d-dark.png     # Interactive 3D graph preview (dark theme)
│   └── master-router-3d-light.png    # Interactive 3D graph preview (light theme)
├── master-router/
│   ├── SKILL.md                      # Router definition and 4-step execution protocol
│   ├── scripts/route_lookup.py       # Deterministic graph lookup engine (CLI + JSON)
│   └── references/                   # Tier rules, domain tie-breakers, and pressure scenarios
├── catalogo/
│   ├── update_catalog.py             # Deterministic catalog, index, and graph generator
│   ├── build_graph_html.py           # Three.js interactive 3D graph HTML generator
│   ├── SKILL_GRAPH.json              # Live skill graph with edges and summary cards
│   ├── CATALOGO_INDEX.json           # Machine-readable environment inventory
│   └── CATALOGO_COMPLETO_SKILLS.md   # Full human-readable inventory
├── docs/
│   └── index.html                    # Interactive 3D skill graph viewer served via GitHub Pages (/docs)
├── skills/
│   ├── add-new-stuff/                # Guided workflow to install, index, rebuild graph, and push
│   ├── master-router-godmode/        # Manual Godmode (2-hop graph traversal, full reads, mandatory approval gate)
│   ├── godot-pro-stack/              # Advanced Godot 4 stack (terrain, voxel, physics, VFX)
│   ├── cpp-gamedev-stack/            # Native C++ libraries for engines and simulation
│   ├── modular-3d-assets/            # Modular 3D scene and animation reuse guide
│   ├── jungian-soul-agent-skills/    # Jungian psychological digital-twin framework reference
│   ├── camera-techniques/            # Camera framing, movement, and cinematography guide
│   └── audio-for-video/              # On-set audio capture, mixing, and mastering for video
├── tests/
│   └── test_master_router.py         # Automated test suite (routing, Godmode, parity, and zero-PII guardrails)
├── manifests/
│   └── installed-sources.json        # Reproducible manifest of plugins, skills, and CLI tools
├── GUIA_SKILLS_COMANDOS.md           # Everyday command reference (PT-BR)
├── LICENSE                           # MIT License
├── SECURITY.md                       # Security model and private vulnerability disclosure policy
├── README.md                         # Documentation in Portuguese (Brazil)
├── README.en.md                      # Documentation in English
└── Ferramentas/                      # Git-ignored local folder for heavy clones and binaries
```

---

## Integrated collections by area

<details>
<summary><strong>Expand full list of indexed collections</strong></summary>

- **Engineering, discipline, and verification:** `Superpowers`, `Everything Claude Code`, `Andrej Karpathy Skills`, `Ponytail`, and `Matt Pocock Skills`.
- **Visual interfaces, web, and design:** `Impeccable`, `Hallmark`, `UI/UX Pro Max`, `Anti-Slop`, `Unslop Anything`, `Emil Kowalski Skills`, `Figma`, `Canva`, and `Inkworks`.
- **Game development and 3D:** `awesome-gamedev-agent-skills` (12 engines), `Blender Skills` (95 skills + `blender-mcp`), `roblox-game`, `pixelcore`, `godot-pro-stack`, `cpp-gamedev-stack`, and `modular-3d-assets`.
- **Video, motion graphics, editing, and audio:** `video-use`, `ffmpeg-skill`, `camera-techniques`, `audio-for-video`, `shorts`, `ghost-editor`, `make-the-film`, `repo-launch-video`, `claude-animation-skills`, and the `iart.ai` motion packs (Remotion, Manim, web motion, and vertical shorts).
- **Psychology, psychoanalysis, and personas:** `jungian-soul-agent-skills`, `sigmund-freud-skill`, `personanexus`, `soulcraft`, `personality-analyzer`, `dhdna-profiler`, and human analyst lenses (`amplihack`).
- **Security and code auditing:** `Cloudflare security-audit`, `Trail of Bits skills`, `Strix`, and dedicated security reviewers.
- **Code graphs, specs, and CLI utilities:** `Graphify`, `Understand-Anything`, `Spec-Kit`, `Task Master`, `yt-dlp`, and `Whisper`.
- **On-demand focus mode:** `i-have-adhd` (strictly manual activation via `/i-have-adhd`).

</details>

---

## Daily usage

### 1. Clone the repository

```powershell
git clone https://github.com/theSenf3i/master-router.git
cd master-router
```

### 2. Query the graph directly from your terminal

```powershell
# Portuguese example
py master-router/scripts/route_lookup.py "jogo no roblox com sistema de audio, datastore, ui e fisica"

# English JSON example (used by integrations such as Patchbay Pro)
py master-router/scripts/route_lookup.py "build a python fastapi api with strict validation and pytest" --json
```

Useful `route_lookup.py` flags: `--godmode`, `--cwd <path>`, `--category "<name>"`, `--min-score 28`, `--top 0`, and `--json`.

### 3. Rebuild the catalog and graph after local changes

```powershell
py catalogo/update_catalog.py
py catalogo/build_graph_html.py --render-previews --sync-readme
```

The first script scans installed files on disk, rebuilds `CATALOGO_COMPLETO_SKILLS.md`, `CATALOGO_INDEX.json`, and `SKILL_GRAPH.json`, and validates descriptions. The second rebuilds the 3D graph viewer in `docs/index.html`, captures fresh dark/light PNG previews in `assets/`, and syncs all live counts in `README.md` and `README.en.md`. Everything runs locally in Python with zero model calls.

### Adding new skills and tools (`/add-new-stuff`)

To add a new skill, plugin, MCP server, CLI tool, or repository without missing a single sync step, run `/add-new-stuff` with the repository URL or tool name:

1. **Read-only inspection:** detects whether the target is a plugin, skill, MCP, CLI tool, or code library.
2. **Confirmation gate:** displays the exact target path, install command, and doc updates before writing anything.
3. **Install and optional code graph:** installs to the right place (and runs local `graphify` indexing for code libraries under `Ferramentas/`).
4. **Re-indexing and 3D graph sync:** updates `manifests/installed-sources.json`, runs `update_catalog.py`, rebuilds `docs/index.html`, `assets/master-router-3d-*.png`, and README live counts via `build_graph_html.py --render-previews --sync-readme`, and syncs `GUIA_SKILLS_COMANDOS.md`.
5. **Clean push:** checks `git status`, runs the automated test suite (`py -m unittest discover -s tests -v`), commits without emojis, and pushes straight to `theSenf3i/master-router`.

---

## License

Released under the [MIT License](./LICENSE). See [SECURITY.md](./SECURITY.md) for security controls and private vulnerability disclosure instructions.
