from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

INDEX_PATH = Path(r"C:\Users\arthu\Documents\.AI_skills_guide\catalogo\CATALOGO_INDEX.json")

STOPWORDS = {
    "a", "o", "e", "de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas",
    "para", "pra", "por", "com", "sem", "um", "uma", "uns", "umas", "que", "se",
    "eu", "voce", "ele", "ela", "isso", "isto", "esse", "essa", "este", "esta",
    "quero", "preciso", "fazer", "faz", "cria", "criar", "me", "meu", "minha",
    "the", "and", "for", "with", "from", "that", "this", "into", "to", "in", "on", "of",
}

DOMAIN_SIGNALS: list[tuple[str, list[str], list[str], list[str]]] = [
    # (label, keywords, boosted_skills, boosted_agents)
    (
        "add-item",
        ["add-coisa-top", "instalar skill", "baixar skill", "adicionar skill", "novo repo", "nova ferramenta", "instalar plugin", "colocar no catalogo"],
        ["add-coisa-top"],
        [],
    ),
    (
        "modular-3d",
        ["rua", "ruas", "predio", "predios", "cidade", "npc", "npcs", "modelo 3d", "modelos 3d", "cenario 3d", "obra", "construindo", "construcao", "veiculo", "arvore", "modular 3d", "godot models base"],
        ["modular-3d-assets"],
        [],
    ),
    (
        "godot-pro",
        ["terrain3d", "godot_voxel", "voxel", "jolt", "effekseer", "material-maker", "material maker", "gdextension"],
        ["godot-pro-stack", "router"],
        [],
    ),
    (
        "godot",
        ["godot", "gdscript", "tilemap", "characterbody", "shader godot", "tscn", "gdshader"],
        ["router", "godot-gdscript", "godot-nodes-scenes", "godot-3d-essentials"],
        [],
    ),
    (
        "cpp-gamedev",
        ["bgfx", "recast", "detour", "ozz-animation", "ozz", "meshoptimizer", "fastnoiselite", "joltphysics", "engine c++", "game engine c++"],
        ["cpp-gamedev-stack", "cpp-coding-standards", "cpp-testing"],
        [],
    ),
    (
        "roblox",
        ["roblox", "luau", "datastore", "remoteevent", "roblox studio", "obby", "tycoon", "simulator"],
        ["roblox-game"],
        [],
    ),
    (
        "gamedev",
        ["jogo", "game", "unity", "unreal", "phaser", "pixijs", "threejs", "three.js", "bevy", "pygame", "love2d", "defold", "ebitengine", "platformer", "roguelike", "rpg", "fps", "game jam", "steam", "itch"],
        ["router"],
        [],
    ),
    (
        "animation-reels",
        ["zach-d-films", "zach-3d-films", "stick-figure", "map-route", "breakdown", "kurzgesagt", "low-poly", "minecraft", "dan-koe", "reel", "reels", "shorts", "tiktok", "video explicativo"],
        ["zach-d-films", "stick-figure", "short-form-video", "explainer-video"],
        [],
    ),
    (
        "motion-video",
        ["manim", "remotion", "gsap", "lottie", "lower-thirds", "kinetic typography", "audiogram", "talking-head", "motion graphics", "video", "animacao", "animação", "after effects", "infografico", "chart-animation"],
        ["explainer-video", "motion-art-direction", "gsap-web", "manim", "remotion-video"],
        [],
    ),
    (
        "design-figma-canva",
        ["figma", "canva", "design system", "ui", "ux", "interface", "landing page", "frontend", "react", "next", "nextjs", "vue", "nuxt", "tailwind", "css", "flutter"],
        ["frontend-design-direction", "make-interfaces-feel-better", "react-patterns", "figma-use", "canva-cli"],
        ["a11y-architect"],
    ),
    (
        "planning-scope",
        ["plano", "planejar", "escopo", "prd", "arquitetura", "roadmap", "blueprint", "ideia", "brainstorm", "decisao", "tradeoff"],
        ["brainstorming", "plan-prd", "plan", "blueprint", "council"],
        ["architect", "code-architect"],
    ),
    (
        "debug-fix",
        ["bug", "erro", "quebrou", "falha", "crash", "exception", "stacktrace", "debug", "consertar", "corrigir", "nao funciona", "build fail"],
        ["systematic-debugging", "build-fix", "orch-fix-defect"],
        ["build-error-resolver"],
    ),
    (
        "security-review",
        ["seguranca", "security", "owasp", "auth", "autenticacao", "jwt", "vulnerabilidade", "auditoria", "code review", "revisar pr", "revisao"],
        ["security-review", "security-scan", "code-review", "review-pr"],
        ["code-reviewer", "security-reviewer"],
    ),
    (
        "backend-data",
        ["api", "rest", "backend", "postgres", "postgresql", "mysql", "redis", "prisma", "django", "fastapi", "nestjs", "springboot", "docker", "kubernetes", "terraform", "deploy", "ci/cd"],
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


def detect_tier(query: str) -> tuple[int, str]:
    q = normalize(query)
    t3_hits = [m for m in TIER3_MARKERS if has_phrase(q, m)]
    t1_hits = [m for m in TIER1_MARKERS if has_phrase(q, m)]
    word_count = len(q.split())

    if len(t3_hits) >= 1 or word_count >= 28:
        reason = f"sinais={','.join(t3_hits[:3])}" if t3_hits else f"pedido longo ({word_count} palavras)"
        return 3, reason
    if t1_hits and word_count <= 14:
        return 1, f"sinais={','.join(t1_hits[:2])}"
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


def score_entries(
    query: str,
    data: dict,
    category_filter: str | None = None,
    top_n: int = 10,
) -> dict:
    q_norm = normalize(query)
    q_tokens = set(tokenize(query))

    matched_domains: list[str] = []
    boosted_skills: dict[str, int] = {}
    boosted_agents: dict[str, int] = {}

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

    # Always-relevant core process skills by tier
    if tier == 1:
        core_pipeline = ["karpathy-guidelines", "verification-before-completion"]
    elif tier == 2:
        core_pipeline = [
            "karpathy-guidelines",
            "plan",
            "test-driven-development",
            "code-review",
            "agent-self-evaluation",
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

        # Never auto-recommend manual_only skills (like i-have-adhd) or graphify (never auto-triggered) or master-router itself
        if name_norm == "master-router":
            continue
        if name_norm == "graphify":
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
            overlap_name = q_tokens & name_parts
            score += len(overlap_name) * 18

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
        if name.startswith("roblox-") and name != "roblox-game" and "roblox" in matched_domains:
            score -= 10
        if entry["kind"] == "command" and entry["source"] == "ecc":
            score -= 2  # prefer skill playbook over duplicate command unless directly named

        if score > 0:
            scored_skills.append((score, entry))

    scored_skills.sort(key=lambda x: (-x[0], x[1]["name"]))
    top_skills: list[dict] = []
    for sc, entry in scored_skills:
        if entry["name"] in seen_names:
            continue
        seen_names.add(entry["name"])
        top_skills.append(
            {
                "name": entry["name"],
                "score": sc,
                "source": entry["source"],
                "kind": entry["kind"],
                "category": entry["category"],
                "path": entry["path"],
            }
        )
        if len(top_skills) >= top_n:
            break

    # Resolve core pipeline paths
    by_name: dict[str, dict] = {}
    for entry in data["entries"]:
        if entry["name"] not in by_name or entry["kind"] != "command":
            by_name[entry["name"]] = entry

    pipeline_resolved = []
    for pname in core_pipeline:
        if pname in by_name:
            pipeline_resolved.append(
                {"name": pname, "source": by_name[pname]["source"], "path": by_name[pname]["path"]}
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
    parser.add_argument("--top", type=int, default=8, help="Max domain skills to return")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if not INDEX_PATH.exists():
        print(f"ERROR: catalog index not found at {INDEX_PATH}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    result = score_entries(args.query, data, category_filter=args.category, top_n=args.top)
    result["graphify_status"] = detect_workspace_graphify(Path(args.cwd) if args.cwd else None)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    print(f"TIER: {result['tier']} ({result['tier_reason']}) | COUNCIL+TEAM: {'SIM' if result['council_and_team_required'] else 'NAO'}")
    print(f"DOMAINS: {', '.join(result['matched_domains']) if result['matched_domains'] else 'geral'}")
    print(f"GRAPHIFY: {result['graphify_status']}")
    print("CORE_PIPELINE:")
    for item in result["core_pipeline"]:
        print(f"  - /{item['name']} ({item['source']}) -> {item['path']}")
    print("DOMAIN_SKILLS:")
    for item in result["domain_skills"]:
        print(f"  - /{item['name']} [{item['score']}] ({item['source']}) -> {item['path']}")
    if result["agents"]:
        print("AGENTS:")
        for ag in result["agents"]:
            print(f"  - {ag['name']} [{ag['score']}] -> {ag['path']}")
    if result["mcps"]:
        print("MCPS:")
        for m in result["mcps"]:
            print(f"  - {m['name']} ({m['transport']}): {m['target']}")


if __name__ == "__main__":
    main()
