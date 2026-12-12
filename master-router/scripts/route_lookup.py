from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

INDEX_PATH = Path(r"C:\Users\arthu\Documents\.AI_skills_guide\catalogo\CATALOGO_INDEX.json")
GRAPH_PATH = Path(r"C:\Users\arthu\Documents\.AI_skills_guide\catalogo\SKILL_GRAPH.json")

STOPWORDS = {
    "a", "o", "e", "de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas",
    "para", "pra", "por", "com", "sem", "um", "uma", "uns", "umas", "que", "se",
    "eu", "voce", "ele", "ela", "isso", "isto", "esse", "essa", "este", "esta",
    "quero", "preciso", "fazer", "faz", "cria", "criar", "me", "meu", "minha",
    "the", "and", "for", "with", "from", "that", "this", "into", "to", "in", "on", "of",
}

DOMAIN_SIGNALS: list[tuple[str, list[str], list[str], list[str]]] = [
    # (label, keywords_pt_and_en, boosted_skills, boosted_agents)
    (
        "add-item",
        [
            "add-new-stuff", "instalar skill", "baixar skill", "adicionar skill", "novo repo",
            "nova ferramenta", "instalar plugin", "colocar no catalogo", "adicionar ferramenta",
            "install skill", "add skill", "install plugin", "add tool", "add mcp", "register tool",
            "ingest repo", "add to catalog",
        ],
        ["add-new-stuff"],
        [],
    ),
    (
        "modular-3d",
        [
            "rua", "ruas", "predio", "predios", "cidade", "npc", "npcs", "modelo 3d", "modelos 3d",
            "cenario 3d", "obra", "construindo", "construcao", "veiculo", "veiculos", "arvore",
            "modular 3d", "godot models base", "3d city", "3d building", "3d buildings", "3d road",
            "modular assets", "3d props", "street props", "3d town", "lowpoly city",
        ],
        ["modular-3d-assets"],
        [],
    ),
    (
        "godot-pro",
        [
            "terrain3d", "godot_voxel", "voxel", "jolt", "effekseer", "material-maker",
            "material maker", "gdextension", "godot terrain", "godot voxel",
        ],
        ["godot-pro-stack", "router"],
        [],
    ),
    (
        "godot",
        [
            "godot", "godot 4", "gdscript", "tilemap", "characterbody", "characterbody3d",
            "characterbody2d", "shader godot", "tscn", "gdshader", "node3d", "control node",
        ],
        ["router", "godot-gdscript", "godot-nodes-scenes", "godot-3d-essentials", "godot-audio"],
        [],
    ),
    (
        "cpp-gamedev",
        [
            "bgfx", "recast", "detour", "ozz-animation", "ozz", "meshoptimizer", "fastnoiselite",
            "joltphysics", "engine c++", "game engine c++", "c++ game", "cpp game", "native engine",
        ],
        ["cpp-gamedev-stack", "cpp-coding-standards", "cpp-testing"],
        [],
    ),
    (
        "roblox",
        [
            "roblox", "luau", "datastore", "datastores", "remoteevent", "remotefunction",
            "roblox studio", "obby", "tycoon", "simulator", "starterplayer", "replicatedstorage",
            "serverscriptservice", "roblox game", "jogo roblox", "jogo no roblox", "script roblox",
            "roblox ui", "roblox physics", "roblox character",
        ],
        [
            "roblox-game", "roblox-luau", "roblox-networking", "roblox-datastores",
            "roblox-ui", "roblox-physics", "roblox-characters",
        ],
        [],
    ),
    (
        "fps-shooter",
        [
            "fps", "shooter", "primeira pessoa", "1a pessoa", "first person", "first-person",
            "doom", "quake", "wolfenstein", "raycast", "raycaster", "raycasting", "tiro",
            "jogo de tiro", "arma", "weapon", "hitscan", "crosshair", "mira",
        ],
        ["fps-shooter", "game-feel", "audio-design", "game-ui-ux"],
        [],
    ),
    (
        "gamedev",
        [
            "jogo", "joguinho", "game", "minigame", "mini-game", "mini game", "unity", "unreal",
            "phaser", "pixijs", "threejs", "three.js", "bevy", "pygame", "love2d", "defold",
            "ebitengine", "platformer", "plataforma", "roguelike", "rpg", "game jam", "steam",
            "itch", "arcade", "puzzle", "tower defense", "card game", "visual novel", "survival",
            "canvas game", "browser game", "jogo no navegador", "gamedev", "game dev",
        ],
        ["router", "game-feel", "game-ui-ux"],
        [],
    ),
    (
        "audio-sound",
        [
            "som", "sons", "audio", "trilha", "trilhas", "musica", "musicas", "efeito sonoro",
            "efeitos sonoros", "sfx", "soundtrack", "sound design", "web audio", "synthesizer",
            "sintetizador", "bgm", "ambient sound", "ambiente", "orquestra", "orchestra",
            "suspense", "frenetico", "natureza", "sound effect", "sound effects", "music",
            "mixer", "loudness", "wav", "mp3 audio", "procedural audio",
        ],
        ["audio-design", "soundtrack"],
        [],
    ),
    (
        "slides-presentation",
        [
            "apresentacao", "apresentacao interativa", "slides", "slide", "deck", "pitch deck",
            "powerpoint", "pptx", "keynote", "presentation", "slide deck", "talk slides",
        ],
        ["slides", "antislop", "make-interfaces-feel-better"],
        [],
    ),
    (
        "animation-reels",
        [
            "zach-d-films", "zach-3d-films", "stick-figure", "map-route", "breakdown",
            "kurzgesagt", "low-poly", "minecraft", "dan-koe", "reel", "reels", "shorts",
            "tiktok", "video explicativo", "short video", "short-form", "youtube shorts",
            "ghost-editor", "talking head", "cortes", "clips", "clipe", "legendas", "captions",
        ],
        ["shorts", "ghost-editor", "ffmpeg-skill", "short-form-video", "explainer-video"],
        [],
    ),
    (
        "motion-video",
        [
            "manim", "remotion", "gsap", "lottie", "lower-thirds", "kinetic typography",
            "audiogram", "talking-head", "motion graphics", "video", "animacao", "animation",
            "after effects", "infografico", "infographic", "chart-animation", "promo video",
            "product demo", "explainer", "video de apresentacao", "launch video", "mp4", "webm",
            "ffmpeg", "editar video", "edit video", "make-the-film", "curta", "short film",
            "showreel", "repo-launch-video", "transcricao", "whisper", "yt-dlp", "loudness",
        ],
        ["ffmpeg-skill", "make-the-film", "explainer-video", "motion-art-direction", "remotion-video", "repo-launch-video", "manim"],
        [],
    ),
    (
        "pixel-art-3d-explainer",
        [
            "pixel art", "pixelart", "pixelcore", "sprite", "spritesheet", "retro game",
            "inkworks", "how it works", "3d explainer", "cutaway", "drafting sheet", "mecanismo 3d",
            "folha de engenharia", "blueprint 3d",
        ],
        ["pixelcore", "inkworks", "create-game-assets", "threejs-scene-setup"],
        [],
    ),
    (
        "design-frontend-web",
        [
            "site", "website", "landing page", "landing", "pagina web", "webpage", "web page",
            "portfolio", "homepage", "home page", "dashboard", "painel", "figma", "canva",
            "design system", "ui", "ux", "interface", "frontend", "front-end", "react", "next",
            "nextjs", "vue", "nuxt", "tailwind", "css", "html", "responsive", "responsivo",
            "redesign", "polimento", "polish", "frutiger aero", "glassmorphism",
        ],
        ["frontend-design-direction", "make-interfaces-feel-better", "antislop", "react-patterns"],
        ["a11y-architect"],
    ),
    (
        "mobile-app",
        [
            "app", "aplicativo", "web app", "webapp", "mobile app", "flutter", "react native",
            "swiftui", "ios app", "android app", "pwa", "calculadora", "calculator", "banco",
            "banking app", "todo app", "saas",
        ],
        ["frontend-design-direction", "make-interfaces-feel-better", "test-driven-development"],
        [],
    ),
    (
        "planning-scope",
        [
            "plano", "planejar", "planejamento", "escopo", "prd", "arquitetura", "architecture",
            "roadmap", "blueprint", "ideia", "brainstorm", "brainstorming", "decisao", "decision",
            "tradeoff", "trade-off", "spec", "specification", "design doc", "plan",
        ],
        ["brainstorming", "plan-prd", "plan", "blueprint", "council"],
        ["architect", "code-architect"],
    ),
    (
        "debug-fix",
        [
            "bug", "erro", "error", "quebrou", "broken", "falha", "fail", "failing", "crash",
            "exception", "stacktrace", "debug", "diagnose", "diagnosticar", "consertar",
            "corrigir", "fix", "nao funciona", "not working", "build fail", "regression",
        ],
        ["systematic-debugging", "build-fix", "orch-fix-defect"],
        ["build-error-resolver"],
    ),
    (
        "security-review",
        [
            "seguranca", "security", "owasp", "auth", "autenticacao", "authentication", "jwt",
            "oauth", "vulnerabilidade", "vulnerability", "auditoria", "audit", "pentest",
            "code review", "revisar pr", "revisao", "hardening", "csrf", "xss", "sql injection",
        ],
        ["security-review", "security-audit", "code-review", "review-pr"],
        ["code-reviewer", "security-reviewer"],
    ),
    (
        "backend-data",
        [
            "api", "rest", "graphql", "endpoint", "backend", "back-end", "server", "servidor",
            "postgres", "postgresql", "mysql", "sqlite", "redis", "prisma", "django", "fastapi",
            "express", "nestjs", "springboot", "docker", "kubernetes", "terraform", "deploy",
            "ci/cd", "pytest", "microservice", "microservico", "webhook", "conversor", "converter",
            "youtube", "yt-dlp", "database", "banco de dados",
        ],
        ["backend-patterns", "api-design", "postgres-patterns", "docker-patterns"],
        ["architect"],
    ),
]

TIER3_MARKERS = [
    "arquitetura", "architecture", "do zero", "from scratch", "sistema completo", "full system",
    "multi-modulo", "multi-module", "microservico", "microservice", "migrar", "migration",
    "grande", "complexo", "complex", "conselho", "council", "time", "equipe", "paralelo",
    "parallel", "varios modulos", "varios arquivos", "mvp", "plataforma", "engine completa",
    "jogo completo", "refatoracao grande", "reescrever", "rewrite", "tradeoff", "ambiguo",
]

TIER1_MARKERS = [
    "typo", "pequeno ajuste", "ajuste rapido", "1 linha", "uma linha", "renomear",
    "rename", "simples", "rapido", "quick fix", "corrigir texto", "mudar cor",
]


def normalize(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def tokenize(text: str) -> list[str]:
    norm = normalize(text)
    toks = re.findall(r"[a-z0-9_+-]{2,}", norm)
    return [t for t in toks if t not in STOPWORDS]


def has_phrase(text: str, phrase: str) -> bool:
    p = normalize(phrase)
    return re.search(rf"(?<![a-z0-9]){re.escape(p)}(?![a-z0-9])", text) is not None


TIER2_REQUIRED_MARKERS = [
    "api", "rest", "endpoint", "jwt", "auth", "autenticacao", "banco", "postgres", "mysql",
    "fastapi", "django", "react", "nextjs", "godot", "unity", "unreal", "roblox", "shooter",
    "jogo", "game", "video", "remotion", "manim", "docker", "kubernetes", "refatorar", "refactor",
    "bug", "erro", "debug", "testes", "pytest", "tdd", "seguranca", "security",
]


def detect_tier(query: str) -> tuple[int, str]:
    q = normalize(query)
    t3_hits = [m for m in TIER3_MARKERS if has_phrase(q, m)]
    t1_hits = [m for m in TIER1_MARKERS if has_phrase(q, m)]
    t2_hits = [m for m in TIER2_REQUIRED_MARKERS if has_phrase(q, m)]
    word_count = len(q.split())

    if len(t3_hits) >= 1 or word_count >= 28:
        reason = f"sinais={','.join(t3_hits[:3])}" if t3_hits else f"pedido longo ({word_count} palavras)"
        return 3, reason
    if t1_hits and word_count <= 14:
        return 1, f"sinais={','.join(t1_hits[:2])}"
    if word_count <= 12 and not t2_hits:
        return 1, f"pedido curto ({word_count} palavras)"
    return 2, "escopo padrao/medio"


def detect_workspace_graphify(cwd: Path | None) -> str:
    if not cwd or not cwd.exists():
        return "SEM_WORKSPACE (se abrir projeto medio/grande, apenas RECOMENDAR '/graphify .' - NUNCA rodar sozinho)"
    graph_file = cwd / "graphify-out" / "graph.json"
    if graph_file.exists():
        return f"GRAFO_EXISTENTE ({graph_file}) -> pode consultar com graphify query/def/callers (sem rebuild automatico)"
    code_count = 0
    for ext in ("*.py", "*.ts", "*.tsx", "*.js", "*.gd", "*.cs", "*.cpp", "*.rs", "*.go"):
        code_count += len(list(cwd.glob(ext)))
        if code_count >= 8:
            break
    if code_count >= 5 or (cwd / ".git").exists():
        return "SEM_GRAFO -> RECOMENDAR em 1 linha ao usuario rodar '/graphify .' (NUNCA acionar sozinho)"
    return "OPCIONAL -> recomendar '/graphify .' apenas se o projeto crescer (NUNCA acionar sozinho)"


GENERIC_NAME_PARTS = {
    "build", "create", "make", "skill", "skills", "security", "patterns", "testing",
    "review", "design", "video", "game", "app", "web", "code", "agent", "ops",
    "workflow", "guide", "audit", "check", "fix", "helper", "tool", "tools",
}


def score_entries(
    query: str,
    data: dict,
    category_filter: str | None = None,
    top_n: int = 0,
    min_score: int = 28,
    godmode: bool = False,
) -> dict:
    # Strip references to master-router / godmode itself so 'router' never falsely triggers GameDev /router
    clean_query = re.sub(r"/?m?a?s?ter[-_\s]?router(?:[-_\s]?godmode)?", " ", query, flags=re.IGNORECASE)
    q_norm = normalize(clean_query)
    q_tokens = set(tokenize(clean_query))

    matched_domains: list[str] = []
    boosted_skills: dict[str, int] = {}
    boosted_agents: dict[str, int] = {}

    if godmode:
        tier, tier_reason = 3, "GODMODE (100% potencia, economia desligada)"
    else:
        tier, tier_reason = detect_tier(query)

    for label, kws, sks, ags in DOMAIN_SIGNALS:
        if tier == 1 and label == "debug-fix":
            continue
        hits = sum(1 for kw in kws if has_phrase(q_norm, kw))
        if hits > 0:
            matched_domains.append(label)
            for idx, s in enumerate(sks):
                boosted_skills[s] = max(boosted_skills.get(s, 0), 40 + hits * 10 - idx * 3)
            for a in ags:
                boosted_agents[a] = max(boosted_agents.get(a, 0), 30 + hits * 10)

    # Always-relevant core process skills by tier (lean by default)
    if tier == 1:
        core_pipeline = ["karpathy-guidelines", "verification-before-completion"]
    elif tier == 2:
        core_pipeline = [
            "karpathy-guidelines",
            "code-review",
            "verification-before-completion",
        ]
    else:
        core_pipeline = [
            "council",
            "plan-prd",
            "blueprint",
            "subagent-driven-development",
            "karpathy-guidelines",
            "gan-style-harness",
            "code-review",
            "refactor-clean",
            "agent-self-evaluation",
            "verification-before-completion",
        ]
        boosted_agents.setdefault("architect", 50)
        boosted_agents.setdefault("code-reviewer", 50)
        boosted_agents.setdefault("code-simplifier", 45)
        boosted_agents.setdefault("agent-evaluator", 45)

    # Deduplicate ECC skill vs command duplicates preferring skill unless user asked command explicitly
    seen_names: set[str] = set()
    scored_skills: list[tuple[int, dict]] = []

    for entry in data["entries"]:
        name = entry["name"]
        name_norm = normalize(name)

        # Never auto-recommend manual_only skills (like i-have-adhd), graphify, or master-router/godmode
        if name_norm in ("master-router", "master-router-godmode", "graphify"):
            continue
        if name_norm == "router" and not ({"gamedev", "godot", "godot-pro", "fps-shooter"} & set(matched_domains)):
            continue
        if entry.get("manual_only") and name_norm not in q_norm:
            continue

        if category_filter and normalize(category_filter) not in normalize(entry["category"]):
            continue

        score = boosted_skills.get(name, 0)

        # Direct name match (word-boundary safe: avoids 'pr' matching 'predios'/'projetar')
        if has_phrase(q_norm, name_norm):
            score += 80
        else:
            name_parts = set(re.split(r"[-_]", name_norm))
            specific_overlap = (q_tokens & name_parts) - GENERIC_NAME_PARTS
            score += len(specific_overlap) * 20

        desc_tokens = set(tokenize(entry["description"]))
        overlap_desc = q_tokens & desc_tokens
        score += min(len(overlap_desc) * 4, 24)

        # Tie-breaker preferences from routing_policy
        if name == "manim-video" and "manim" in boosted_skills:
            score -= 25
        if name == "remotion-video-creation" and "remotion-video" in boosted_skills:
            score -= 25
        if entry["source"] == "ecc" and name in ("godot-patterns", "godot-testing") and "godot" in matched_domains:
            score -= 15
        if entry["kind"] == "command" and entry["source"] == "ecc":
            score -= 2  # prefer skill playbook over duplicate command unless directly named

        if score > 0:
            scored_skills.append((score, entry))

    # Graph 1-hop expansion + supersedes pruning when SKILL_GRAPH.json is present
    graph_nodes: dict[str, dict] = {}
    graph_edges: list[dict] = []
    if GRAPH_PATH.exists():
        gdata = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
        graph_nodes = gdata.get("nodes", {})
        graph_edges = gdata.get("edges", [])

    score_map: dict[str, int] = {}
    entry_map: dict[str, dict] = {}
    for sc, entry in scored_skills:
        nm = entry["name"]
        if nm not in score_map or sc > score_map[nm]:
            score_map[nm] = sc
            entry_map[nm] = entry

    # Graph expansion: 1 hop in normal mode, 2 full hops with path tracing in --godmode
    effective_min = 18 if godmode else min_score
    anchor_limit = 15 if godmode else 5
    anchors = [nm for nm, sc in sorted(score_map.items(), key=lambda x: -x[1])[:anchor_limit] if sc >= effective_min]
    superseded: set[str] = set()
    graph_added: dict[str, str] = {}
    hop1_nodes: list[str] = []

    for edge in graph_edges:
        src, dst, etype, weight = edge["from"], edge["to"], edge["type"], edge["weight"]
        if src in anchors:
            if etype == "supersedes":
                superseded.add(dst)
            elif etype in ("composes_with", "references") and dst in graph_nodes:
                if dst in ("master-router", "master-router-godmode", "graphify"):
                    continue
                if graph_nodes[dst].get("manual_only") and normalize(dst) not in q_norm:
                    continue
                if dst == "router" and not ({"gamedev", "godot", "godot-pro", "fps-shooter"} & set(matched_domains)):
                    continue
                boost = weight if etype == "composes_with" else (weight if godmode else max(weight // 2, 4))
                if dst not in score_map:
                    score_map[dst] = boost
                    entry_map[dst] = graph_nodes[dst]
                    graph_added[dst] = f"hop1:{src}->{etype}"
                    hop1_nodes.append(dst)
                else:
                    score_map[dst] += boost

    # Hop 2 (GODMODE only): expand composes_with from hop-1 neighbors to pull every connected skill
    if godmode and hop1_nodes:
        for edge in graph_edges:
            src, dst, etype, weight = edge["from"], edge["to"], edge["type"], edge["weight"]
            if src in hop1_nodes and etype == "composes_with" and dst in graph_nodes:
                if dst in ("master-router", "master-router-godmode", "graphify") or dst in superseded:
                    continue
                if graph_nodes[dst].get("manual_only") and normalize(dst) not in q_norm:
                    continue
                if dst == "router" and not ({"gamedev", "godot", "godot-pro", "fps-shooter"} & set(matched_domains)):
                    continue
                boost = max(weight, effective_min)
                if dst not in score_map:
                    score_map[dst] = boost
                    entry_map[dst] = graph_nodes[dst]
                    parent_path = graph_added.get(src, src)
                    graph_added[dst] = f"hop2:{parent_path}->{dst}"

    for sname in superseded:
        if sname in score_map:
            score_map[sname] -= 40

    ranked = sorted(
        ((sc, entry_map[nm]) for nm, sc in score_map.items() if sc >= effective_min),
        key=lambda x: (-x[0], x[1]["name"]),
    )

    max_results = top_n if top_n > 0 else (30 if godmode else 18)
    top_skills: list[dict] = []
    for sc, entry in ranked:
        nm = entry["name"]
        if nm in seen_names or nm in core_pipeline:
            continue
        seen_names.add(nm)
        gnode = graph_nodes.get(nm, {})
        top_skills.append(
            {
                "name": nm,
                "score": sc,
                "source": entry["source"],
                "kind": entry["kind"],
                "category": entry["category"],
                "path": entry["path"],
                "read_mode": "full" if godmode else gnode.get("read_mode", "full"),
                "card": gnode.get("card", entry.get("description", "")[:260]),
                "via_graph": graph_added.get(nm, ""),
            }
        )
        if len(top_skills) >= max_results:
            break

    # Resolve core pipeline paths + cards
    by_name: dict[str, dict] = {}
    for entry in data["entries"]:
        if entry["name"] not in by_name or entry["kind"] != "command":
            by_name[entry["name"]] = entry

    pipeline_resolved = []
    for pname in core_pipeline:
        if pname in by_name:
            gnode = graph_nodes.get(pname, {})
            pipeline_resolved.append(
                {
                    "name": pname,
                    "source": by_name[pname]["source"],
                    "path": by_name[pname]["path"],
                    "read_mode": "full" if godmode else gnode.get("read_mode", "card"),
                    "card": gnode.get("card", by_name[pname].get("description", "")[:240]),
                }
            )

    # Score agents
    scored_agents: list[tuple[int, dict]] = []
    for ag in data["agents"]:
        sc = boosted_agents.get(ag["name"], 0)
        ag_name_parts = set(re.split(r"[-_]", normalize(ag["name"])))
        sc += len(q_tokens & ag_name_parts) * 15
        sc += min(len(q_tokens & set(tokenize(ag["description"]))) * 3, 18)
        if sc >= 18:
            scored_agents.append((sc, ag))
    scored_agents.sort(key=lambda x: (-x[0], x[1]["name"]))
    top_agents = [
        {"name": a["name"], "score": sc, "path": a["path"]}
        for sc, a in scored_agents[:5]
    ]

    # Relevant MCPs
    relevant_mcps = []
    for m in data["mcp_servers"]:
        if m["status"] != "ativo-no-antigravity":
            continue
        m_name = normalize(m["name"])
        if m_name in q_norm or (m_name == "windows-mcp" and any(w in q_norm for w in ("janela", "desktop", "clicar", "tela", "windows"))):
            relevant_mcps.append(m)

    return {
        "query": query,
        "tier": tier,
        "tier_reason": tier_reason,
        "council_and_team_required": tier == 3,
        "matched_domains": matched_domains,
        "core_pipeline": pipeline_resolved,
        "domain_skills": top_skills,
        "agents": top_agents,
        "mcps": relevant_mcps,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic lookup over CATALOGO_INDEX.json for master-router.")
    parser.add_argument("query", help="User task description")
    parser.add_argument("--cwd", default="", help="Optional active workspace path to check graphify-out/graph.json")
    parser.add_argument("--category", default=None, help="Optional category substring filter")
    parser.add_argument("--top", type=int, default=0, help="Max domain skills (0 = all relevant above min-score, up to 18 or 30 in godmode)")
    parser.add_argument("--min-score", type=int, default=28, help="Minimum score threshold to avoid false positives")
    parser.add_argument("--godmode", action="store_true", help="100%% potency mode: 2-hop graph traversal, all skills full-read, full Tier 3 council+team")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if not INDEX_PATH.exists():
        print(f"ERROR: catalog index not found at {INDEX_PATH}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    result = score_entries(
        args.query,
        data,
        category_filter=args.category,
        top_n=args.top,
        min_score=args.min_score,
        godmode=args.godmode,
    )
    result["graphify_status"] = detect_workspace_graphify(Path(args.cwd) if args.cwd else None)
    result["godmode"] = args.godmode

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    print(f"TIER: {result['tier']} ({result['tier_reason']}) | COUNCIL+TEAM: {'SIM' if result['council_and_team_required'] else 'NAO'}")
    print(f"DOMAINS: {', '.join(result['matched_domains']) if result['matched_domains'] else 'geral'}")
    print(f"GRAPHIFY: {result['graphify_status']}")
    print("CORE_PIPELINE:")
    for item in result["core_pipeline"]:
        if item["read_mode"] == "card":
            print(f"  - /{item['name']} [card]: {item['card']}")
        else:
            print(f"  - /{item['name']} [full-read] -> {item['path']}")
    print("DOMAIN_SKILLS:")
    for item in result["domain_skills"]:
        via = f" via:{item['via_graph']}" if item.get("via_graph") else ""
        if item["read_mode"] == "card":
            print(f"  - /{item['name']} [{item['score']}|card{via}]: {item['card']}")
        else:
            print(f"  - /{item['name']} [{item['score']}|full-read{via}] -> {item['path']}")
    if result["agents"] and result["tier"] >= 2:
        print("AGENTS:")
        limit = 8 if args.godmode else (2 if result["tier"] == 2 else 5)
        for ag in result["agents"][:limit]:
            print(f"  - {ag['name']} [{ag['score']}] -> {ag['path']}")
    if result["mcps"]:
        print("MCPS:")
        for m in result["mcps"]:
            print(f"  - {m['name']} ({m['transport']}): {m['target']}")


if __name__ == "__main__":
    main()
