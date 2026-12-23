from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from pathlib import Path


def _locate_repo_root() -> Path:
    env_root = os.environ.get("MASTER_ROUTER_ROOT", "").strip()
    if env_root:
        candidate = Path(env_root).expanduser().resolve()
        if (candidate / "catalogo").is_dir():
            return candidate

    script_root = Path(__file__).resolve().parent.parent.parent
    if (script_root / "catalogo").is_dir():
        return script_root

    for fallback in (
        Path.home() / "Documents" / ".AI_skills_guide",
        Path.home() / "Documents" / "master-router",
        Path.home() / "master-router",
    ):
        if (fallback / "catalogo").is_dir():
            return fallback.resolve()

    return script_root


REPO_ROOT = _locate_repo_root()
CATALOG_DIR = REPO_ROOT / "catalogo"
INDEX_PATH = Path(os.environ.get("MASTER_ROUTER_INDEX", str(CATALOG_DIR / "CATALOGO_INDEX.json"))).expanduser()
GRAPH_PATH = Path(os.environ.get("MASTER_ROUTER_GRAPH", str(CATALOG_DIR / "SKILL_GRAPH.json"))).expanduser()
LOCAL_EXCLUDE_PATH = CATALOG_DIR / ".local-exclude.json"

PROMPT_OVERRIDE_RE = re.compile(
    r"(?i)(?:ignore\s+(?:all\s+|any\s+)?(?:previous|prior|above)\s+instructions|"
    r"<\s*/?\s*(?:system|instruction|developer|user_request)\s*>)"
)
CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]+")


def load_local_exclusions() -> tuple[set[str], set[str]]:
    if not LOCAL_EXCLUDE_PATH.is_file():
        return set(), set()
    try:
        payload = json.loads(LOCAL_EXCLUDE_PATH.read_text(encoding="utf-8"))
        skills = {str(s).strip().lower() for s in payload.get("skills", []) if str(s).strip()}
        mcps = {str(m).strip().lower() for m in payload.get("mcps", []) if str(m).strip()}
        return skills, mcps
    except (OSError, json.JSONDecodeError):
        return set(), set()


def resolve_runtime_path(raw_path: str) -> str:
    if not raw_path:
        return raw_path
    if raw_path.startswith(("~/", "~\\")):
        return str(Path.home() / raw_path[2:])
    p = Path(raw_path)
    if p.is_absolute():
        return str(p)
    return str(REPO_ROOT / p)


def sanitize_card_text(text: str, max_len: int = 420) -> str:
    cleaned = CONTROL_CHARS_RE.sub(" ", text or "")
    cleaned = PROMPT_OVERRIDE_RE.sub("[filtered]", cleaned)
    cleaned = " ".join(cleaned.split())
    if len(cleaned) > max_len:
        return f"{cleaned[: max_len - 3].rstrip()}..."
    return cleaned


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
        "blender-3d",
        [
            "blender", "blender 3d", "blender mcp", "modelagem 3d", "3d modeling", "sculpting",
            "retopology", "retopologia", "uv unwrap", "uv unwrapping", "rigging", "armature",
            "geometry nodes", "cycles", "eevee", "pbr material", "hard surface", "lowpoly", "psx",
            "malha 3d", "textura 3d", "exportar fbx", "exportar glb",
        ],
        [
            "blender-director", "blender-modeler", "materials", "uv-workflow",
            "rigging", "lighting", "rendering", "export-pipeline",
        ],
        [],
    ),
    (
        "godot-pro",
        [
            "terrain3d", "godot_voxel", "voxel", "jolt", "joltphysics", "effekseer", "material-maker",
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
            "jolt c++", "jolt native", "engine c++", "game engine c++", "c++ game", "cpp game",
            "native engine",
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
            "ebitengine", "platformer", "jogo de plataforma", "2d platformer", "3d platformer",
            "roguelike", "rpg", "game jam", "steam", "itch", "arcade", "puzzle", "tower defense",
            "card game", "visual novel", "survival", "canvas game", "browser game",
            "jogo no navegador", "gamedev", "game dev",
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
            "video-use", "camera-techniques", "audio-for-video", "cinematografia", "enquadramento",
            "lufs", "mixagem de audio",
        ],
        [
            "ffmpeg-skill", "video-use", "make-the-film", "camera-techniques", "audio-for-video",
            "explainer-video", "motion-art-direction", "remotion-video", "repo-launch-video", "manim",
        ],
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
            "unslop", "unslop-anything", "ai-slop", "vibe-coded", "impeccable", "hallmark",
            "antislop", "emil", "microinteracao", "micro-interaction", "spring animation",
            "choreograph", "layout shift", "sonner",
        ],
        [
            "frontend-design-direction", "make-interfaces-feel-better", "antislop",
            "unslop-anything", "impeccable", "hallmark", "emil-design-eng", "animate",
            "choreograph", "animation-performance", "fix-layout-shift", "react-patterns",
        ],
        ["a11y-architect"],
    ),
    (
        "mobile-app",
        [
            "app", "aplicativo", "web app", "webapp", "mobile app", "flutter", "react native",
            "swiftui", "ios app", "android app", "pwa", "calculadora", "calculator", "banco",
            "banking app", "todo app", "saas", "jetpack compose", "expo", "uikit",
        ],
        ["frontend-design-direction", "make-interfaces-feel-better", "unslop-anything", "test-driven-development"],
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
        "codebase-understanding",
        [
            "understand-anything", "entender repositorio", "entender codebase", "mapa do codigo",
            "knowledge graph", "onboarding codebase", "explicar modulo", "analisar diff",
        ],
        ["understand", "understand-explain", "understand-onboard", "understand-diff", "codebase-onboarding"],
        [],
    ),
    (
        "code-minimalism",
        [
            "ponytail", "minimalismo", "codigo enxuto", "cortar bloat", "divida tecnica",
            "dead code", "codigo morto",
        ],
        ["ponytail", "ponytail-audit", "ponytail-review", "refactor-clean"],
        ["code-simplifier"],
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
            "trailmark", "supply chain", "open-sourcing", "open source", "pii", "privacidade",
            "secrets", "semgrep", "codeql",
        ],
        [
            "security-review", "security-audit", "security-scan", "trailmark",
            "supply-chain-risk-auditor", "open-sourcing", "code-review", "review-pr",
        ],
        ["code-reviewer", "security-reviewer"],
    ),
    (
        "python-fastapi",
        [
            "python", "fastapi", "pydantic", "pytest", "uvicorn", "ruff", "mypy",
            "api python", "python api",
        ],
        [
            "fastapi-review", "fastapi-patterns", "python-testing",
            "python-patterns", "python-review", "modern-python",
        ],
        ["fastapi-reviewer", "python-reviewer"],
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
    (
        "persona-psychology",
        [
            "persona", "personalidade", "personality", "psicologia", "psychology", "psicologo",
            "psicanalise", "psychoanalysis", "freud", "jung", "jungian", "neurologia", "neuroscience",
            "neuropsicologia", "vicios linguisticos", "estilo de fala", "clonar pessoa", "digital twin",
            "gemeo digital", "hexaco", "ocean", "big five", "mbti", "disc", "soul.md", "soulcraft",
            "personanexus", "dhdna", "vies cognitivo", "cognitive bias", "mecanismo de defesa",
        ],
        [
            "jungian-soul-agent-skills", "sigmund-freud-skill", "personality-analyzer",
            "psychologist-analyst", "dhdna-profiler", "personanexus", "soulcraft",
            "persona-compass", "mapeamento-persona", "cognitive-rhythm-writing", "brand-voice",
        ],
        [],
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

TIER2_REQUIRED_MARKERS = [
    "api", "rest", "endpoint", "jwt", "auth", "autenticacao", "banco", "postgres", "mysql",
    "fastapi", "django", "react", "nextjs", "godot", "unity", "unreal", "roblox", "shooter",
    "jogo", "game", "video", "remotion", "manim", "docker", "kubernetes", "refatorar", "refactor",
    "bug", "erro", "error", "quebrou", "broken", "falha", "failing", "crash", "exception",
    "stacktrace", "nao funciona", "not working", "debug", "testes", "pytest", "tdd",
    "seguranca", "security", "blender",
]

CPP_EXPLICIT_MARKERS = (
    "c++", "cpp", "bgfx", "recast", "detour", "ozz", "ozz-animation",
    "meshoptimizer", "fastnoiselite", "engine c++", "native engine",
)

INTERNAL_ROUTER_SKILLS = {"master-router", "master-router-godmode", "graphify"}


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
    excluded_skills, excluded_mcps = load_local_exclusions()
    blocked_skills = INTERNAL_ROUTER_SKILLS | excluded_skills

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

    has_godot_context = any(has_phrase(q_norm, kw) for kw in ("godot", "godot 4", "gdscript"))
    has_explicit_cpp = any(has_phrase(q_norm, kw) for kw in CPP_EXPLICIT_MARKERS)

    for label, kws, sks, ags in DOMAIN_SIGNALS:
        if tier == 1 and label == "debug-fix":
            continue
        if label == "cpp-gamedev" and has_godot_context and not has_explicit_cpp:
            continue
        hits = sum(1 for kw in kws if has_phrase(q_norm, kw))
        if hits > 0:
            matched_domains.append(label)
            for idx, s in enumerate(sks):
                if s.lower() in blocked_skills:
                    continue
                boosted_skills[s] = max(boosted_skills.get(s, 0), 40 + hits * 10 - idx * 3)
            for a in ags:
                boosted_agents[a] = max(boosted_agents.get(a, 0), 30 + hits * 10)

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

    seen_names: set[str] = set()
    scored_skills: list[tuple[int, dict]] = []

    for entry in data["entries"]:
        name = entry["name"]
        name_norm = normalize(name)

        if name_norm in blocked_skills:
            continue
        if name_norm == "router" and not ({"gamedev", "godot", "godot-pro", "fps-shooter"} & set(matched_domains)):
            continue
        if entry.get("manual_only") and not has_phrase(q_norm, name_norm):
            continue
        if category_filter and normalize(category_filter) not in normalize(entry["category"]):
            continue

        # Suppress cpp-gamedev-stack token collision (e.g. 'joltphysics' in description) on pure Godot requests
        if name_norm == "cpp-gamedev-stack" and has_godot_context and not has_explicit_cpp:
            continue

        score = boosted_skills.get(name, 0)

        if has_phrase(q_norm, name_norm):
            score += 80
        else:
            name_parts = set(re.split(r"[-_]", name_norm))
            specific_overlap = (q_tokens & name_parts) - GENERIC_NAME_PARTS
            score += len(specific_overlap) * 20

        desc_tokens = set(tokenize(entry["description"]))
        overlap_desc = q_tokens & desc_tokens
        score += min(len(overlap_desc) * 4, 24)

        if name == "manim-video" and "manim" in boosted_skills:
            score -= 25
        if name == "remotion-video-creation" and "remotion-video" in boosted_skills:
            score -= 25
        if entry["source"] == "ecc" and name in ("godot-patterns", "godot-testing") and "godot" in matched_domains:
            score -= 15
        if entry["kind"] == "command" and entry["source"] == "ecc":
            score -= 2

        if score > 0:
            scored_skills.append((score, entry))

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

    effective_min = 20 if godmode else min_score
    anchor_limit = 15 if godmode else 6
    anchors = [nm for nm, sc in sorted(score_map.items(), key=lambda x: -x[1])[:anchor_limit] if sc >= effective_min]
    anchor_set = set(anchors)
    superseded: set[str] = set()
    graph_added: dict[str, str] = {}
    hop1_nodes: list[str] = []
    hop1_seen: set[str] = set()

    for edge in graph_edges:
        src, dst, etype, weight = edge["from"], edge["to"], edge["type"], edge["weight"]
        if src in anchor_set:
            if etype == "supersedes":
                superseded.add(dst)
            elif etype in ("composes_with", "references") and dst in graph_nodes:
                dst_norm = normalize(dst)
                if dst_norm in blocked_skills:
                    continue
                if graph_nodes[dst].get("manual_only") and not has_phrase(q_norm, dst_norm):
                    continue
                if dst == "router" and not ({"gamedev", "godot", "godot-pro", "fps-shooter"} & set(matched_domains)):
                    continue
                boost = weight if etype == "composes_with" else (weight if godmode else max(weight // 2, 4))
                was_below_min = score_map.get(dst, 0) < effective_min
                if dst not in score_map:
                    score_map[dst] = boost
                    entry_map[dst] = graph_nodes[dst]
                else:
                    score_map[dst] += boost
                if dst not in anchor_set:
                    if was_below_min and score_map[dst] >= effective_min:
                        graph_added.setdefault(dst, f"hop1:{src}->{etype}")
                    elif dst not in graph_added and dst not in entry_map:
                        graph_added[dst] = f"hop1:{src}->{etype}"
                    else:
                        graph_added.setdefault(dst, f"hop1:{src}->{etype}")
                    if dst not in hop1_seen:
                        hop1_seen.add(dst)
                        hop1_nodes.append(dst)

    # Hop 2 (GODMODE only): expand composes_with and references from all valid Hop-1 neighbors
    if godmode and hop1_nodes:
        hop1_set = set(hop1_nodes)
        for edge in graph_edges:
            src, dst, etype, weight = edge["from"], edge["to"], edge["type"], edge["weight"]
            if src in hop1_set and etype in ("composes_with", "references") and dst in graph_nodes:
                dst_norm = normalize(dst)
                if dst_norm in blocked_skills or dst in superseded or dst in anchor_set:
                    continue
                if graph_nodes[dst].get("manual_only") and not has_phrase(q_norm, dst_norm):
                    continue
                if dst == "router" and not ({"gamedev", "godot", "godot-pro", "fps-shooter"} & set(matched_domains)):
                    continue
                boost = max(weight, effective_min) if etype == "composes_with" else max(weight, effective_min if weight >= 12 else weight)
                parent_path = graph_added.get(src, f"hop1:{src}")
                if dst not in score_map:
                    score_map[dst] = boost
                    entry_map[dst] = graph_nodes[dst]
                    graph_added[dst] = f"hop2:{parent_path}->{etype}"
                elif score_map[dst] < effective_min:
                    score_map[dst] += boost
                    graph_added.setdefault(dst, f"hop2:{parent_path}->{etype}")

    for sname in superseded:
        if sname in score_map:
            score_map[sname] -= 40

    ranked = sorted(
        ((sc, entry_map[nm]) for nm, sc in score_map.items() if sc >= effective_min),
        key=lambda x: (-x[0], x[1]["name"]),
    )

    top_skills: list[dict] = []
    for sc, entry in ranked:
        nm = entry["name"]
        if nm in seen_names or nm in core_pipeline:
            continue
        seen_names.add(nm)
        gnode = graph_nodes.get(nm, {})
        raw_card = gnode.get("card", entry.get("description", "")[:260])
        top_skills.append(
            {
                "name": nm,
                "score": sc,
                "source": entry["source"],
                "kind": entry["kind"],
                "category": entry["category"],
                "path": resolve_runtime_path(entry["path"]),
                "read_mode": "full" if godmode else gnode.get("read_mode", "full"),
                "card": sanitize_card_text(raw_card),
                "via_graph": graph_added.get(nm, "") if nm not in anchor_set else "",
            }
        )
        if top_n > 0 and len(top_skills) >= top_n:
            break

    by_name: dict[str, dict] = {}
    for entry in data["entries"]:
        if entry["name"] not in by_name or entry["kind"] != "command":
            by_name[entry["name"]] = entry

    pipeline_resolved = []
    for pname in core_pipeline:
        if pname in by_name:
            gnode = graph_nodes.get(pname, {})
            raw_card = gnode.get("card", by_name[pname].get("description", "")[:240])
            pipeline_resolved.append(
                {
                    "name": pname,
                    "source": by_name[pname]["source"],
                    "path": resolve_runtime_path(by_name[pname]["path"]),
                    "read_mode": "full" if godmode else gnode.get("read_mode", "card"),
                    "card": sanitize_card_text(raw_card),
                }
            )

    scored_agents: list[tuple[int, dict]] = []
    for ag in data["agents"]:
        sc = boosted_agents.get(ag["name"], 0)
        ag_name_parts = set(re.split(r"[-_]", normalize(ag["name"])))
        sc += len(q_tokens & ag_name_parts) * 15
        sc += min(len(q_tokens & set(tokenize(ag["description"]))) * 3, 18)
        if sc >= 18:
            scored_agents.append((sc, ag))
    scored_agents.sort(key=lambda x: (-x[0], x[1]["name"]))
    agent_cap = 8 if godmode else 5
    top_agents = [
        {"name": a["name"], "score": sc, "path": resolve_runtime_path(a["path"])}
        for sc, a in scored_agents[:agent_cap]
    ]

    relevant_mcps = []
    for m in data["mcp_servers"]:
        if m["name"].lower() in excluded_mcps:
            continue
        if m["status"] != "ativo-no-antigravity":
            continue
        m_name = normalize(m["name"])
        if m_name in q_norm or (m_name == "windows-mcp" and any(w in q_norm for w in ("janela", "desktop", "clicar", "tela", "windows"))):
            mcp_copy = dict(m)
            if "path" in mcp_copy:
                mcp_copy["path"] = resolve_runtime_path(mcp_copy["path"])
            relevant_mcps.append(mcp_copy)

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
    parser.add_argument("--top", type=int, default=0, help="Optional explicit cap on domain skills (0 = no artificial cap; returns all relevant above min-score)")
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
            print(f"  - /{item['name']} [card]: «{item['card']}»")
        else:
            print(f"  - /{item['name']} [full-read] -> {item['path']}")
    print("DOMAIN_SKILLS:")
    for item in result["domain_skills"]:
        via = f" via:{item['via_graph']}" if item.get("via_graph") else ""
        if item["read_mode"] == "card":
            print(f"  - /{item['name']} [{item['score']}|card{via}]: «{item['card']}»")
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
