from __future__ import annotations

import datetime
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CATALOG_DIR = Path(__file__).resolve().parent
HOME_DIR = Path.home()

CONFIG_ROOT = (
    Path(os.environ["ANTIGRAVITY_CONFIG_DIR"]).expanduser()
    if os.environ.get("ANTIGRAVITY_CONFIG_DIR")
    else HOME_DIR / ".gemini" / "config"
)
BUILTIN_SKILLS_ROOT = (
    Path(os.environ["ANTIGRAVITY_BUILTIN_SKILLS_DIR"]).expanduser()
    if os.environ.get("ANTIGRAVITY_BUILTIN_SKILLS_DIR")
    else HOME_DIR / ".gemini" / "antigravity" / "builtin" / "skills"
)

LOCAL_EXCLUDE_FILE = CATALOG_DIR / ".local-exclude.json"
OUTPUT_MD = CATALOG_DIR / "CATALOGO_COMPLETO_SKILLS.md"
OUTPUT_JSON = CATALOG_DIR / "CATALOGO_INDEX.json"
OUTPUT_GRAPH = CATALOG_DIR / "SKILL_GRAPH.json"

USER_PATH_RE = re.compile(
    r"(?:[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+|/(?:Users|home)/[^/\s\"'`<>]+)"
)
CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]+")
PROMPT_OVERRIDE_RE = re.compile(
    r"(?i)(?:ignore\s+(?:all\s+|any\s+)?(?:previous|prior|above)\s+instructions|"
    r"<\s*/?\s*(?:system|instruction|developer|user_request)\s*>)"
)


def load_local_exclusions() -> tuple[set[str], set[str], set[str], list[re.Pattern[str]]]:
    if not LOCAL_EXCLUDE_FILE.is_file():
        return set(), set(), set(), []
    try:
        data = json.loads(LOCAL_EXCLUDE_FILE.read_text(encoding="utf-8"))
        skills = {str(s).strip().lower() for s in data.get("skills", []) if str(s).strip()}
        plugins = {str(p).strip().lower() for p in data.get("plugins", []) if str(p).strip()}
        mcps = {str(m).strip().lower() for m in data.get("mcps", []) if str(m).strip()}
        patterns = [
            re.compile(re.escape(str(pat).strip()), re.IGNORECASE)
            for pat in data.get("redact_patterns", [])
            if str(pat).strip()
        ]
        return skills, plugins, mcps, patterns
    except (OSError, json.JSONDecodeError) as exc:
        print(f"WARN: failed reading {LOCAL_EXCLUDE_FILE}: {exc}", file=sys.stderr)
        return set(), set(), set(), []


def to_portable_path(p: Path) -> str:
    raw_str = str(p).replace("\\", "/")
    home_str = str(HOME_DIR).replace("\\", "/").rstrip("/")
    repo_str = str(REPO_ROOT).replace("\\", "/").rstrip("/")

    if raw_str.lower().startswith(repo_str.lower() + "/"):
        return raw_str[len(repo_str) + 1 :]
    if raw_str.lower().startswith(home_str.lower() + "/"):
        return "~/" + raw_str[len(home_str) + 1 :]
    return USER_PATH_RE.sub("~", raw_str)


def sanitize_public_text(text: str, redact_patterns: list[re.Pattern[str]] | None = None) -> str:
    cleaned = CONTROL_CHARS_RE.sub(" ", text or "")
    cleaned = USER_PATH_RE.sub("~", cleaned)
    cleaned = PROMPT_OVERRIDE_RE.sub("[filtered]", cleaned)
    if redact_patterns:
        for pat in redact_patterns:
            cleaned = pat.sub("[redacted]", cleaned)
    cleaned = cleaned.replace('\\"', '"').replace("\\'", "'")
    return re.sub(r"\s+", " ", cleaned).strip()


CARD_MODE_SKILLS = {
    "karpathy-guidelines",
    "verification-before-completion",
    "agent-self-evaluation",
    "code-review",
    "brainstorming",
    "plan",
    "test-driven-development",
    "refactor-clean",
    "antislop",
    "antislop-ui",
    "antislop-code",
    "antislop-copywriting",
    "antislop-human",
    "antislop-layoutmobile",
    "ponytail",
    "slides",
    "audio-design",
    "frontend-design-direction",
    "make-interfaces-feel-better",
    "conventional-commit-review",
    "pr",
}

FULL_MODE_SKILLS = {
    "add-new-stuff",
    "master-router-godmode",
    "remotion-video",
    "manim",
    "fps-shooter",
    "modular-3d-assets",
    "godot-pro-stack",
    "cpp-gamedev-stack",
    "roblox-game",
    "router",
    "graphify",
    "api-design",
    "security-audit",
    "council",
    "gan-style-harness",
    "explainer-video",
    "ffmpeg-skill",
    "shorts",
    "ghost-editor",
    "pixelcore",
    "make-the-film",
    "inkworks",
    "repo-launch-video",
    "jungian-soul-agent-skills",
    "sigmund-freud-skill",
    "personality-analyzer",
    "personanexus",
    "dhdna-profiler",
    "psychologist-analyst",
    "soulcraft",
    "persona-compass",
    "mapeamento-persona",
    "unslop-anything",
    "blender-director",
    "blender-modeler",
    "video-use",
    "emil-design-eng",
    "animate",
    "choreograph",
    "review-animations",
    "camera-techniques",
    "audio-for-video",
}

CURATED_EDGES: list[tuple[str, str, str, int]] = [
    # FPS / GameDev
    ("fps-shooter", "game-feel", "composes_with", 25),
    ("fps-shooter", "audio-design", "composes_with", 22),
    ("fps-shooter", "game-ui-ux", "composes_with", 18),
    # Roblox full-potency cluster
    ("roblox-game", "roblox-luau", "composes_with", 26),
    ("roblox-game", "roblox-networking", "composes_with", 24),
    ("roblox-game", "roblox-datastores", "composes_with", 22),
    ("roblox-game", "roblox-ui", "composes_with", 20),
    ("roblox-game", "roblox-physics", "composes_with", 20),
    ("roblox-game", "roblox-characters", "composes_with", 18),
    ("roblox-game", "roblox-simulator-economy", "composes_with", 16),
    ("roblox-game", "roblox-studio-workflow", "composes_with", 16),
    ("roblox-game", "audio-design", "composes_with", 16),
    # Godot cluster
    ("godot-pro-stack", "godot-gdscript", "composes_with", 22),
    ("godot-pro-stack", "godot-3d-essentials", "composes_with", 20),
    ("godot-pro-stack", "godot-audio", "composes_with", 18),
    ("modular-3d-assets", "godot-pro-stack", "composes_with", 22),
    # Video / Motion
    ("remotion-video", "explainer-video", "composes_with", 25),
    ("remotion-video", "motion-art-direction", "composes_with", 22),
    ("remotion-video", "soundtrack", "composes_with", 18),
    ("explainer-video", "motion-art-direction", "composes_with", 20),
    ("ffmpeg-skill", "audio-design", "composes_with", 20),
    ("shorts", "ffmpeg-skill", "composes_with", 24),
    ("shorts", "remotion-video", "composes_with", 22),
    ("shorts", "short-form-video", "composes_with", 18),
    ("ghost-editor", "ffmpeg-skill", "composes_with", 24),
    ("ghost-editor", "talking-head", "composes_with", 20),
    ("ghost-editor", "short-form-video", "composes_with", 18),
    ("make-the-film", "ffmpeg-skill", "composes_with", 22),
    ("make-the-film", "soundtrack", "composes_with", 22),
    ("make-the-film", "motion-art-direction", "composes_with", 20),
    ("repo-launch-video", "remotion-video", "composes_with", 24),
    ("repo-launch-video", "explainer-video", "composes_with", 20),
    ("pixelcore", "create-game-assets", "composes_with", 22),
    ("pixelcore", "game-feel", "composes_with", 18),
    ("inkworks", "threejs-scene-setup", "composes_with", 22),
    ("inkworks", "explainer-video", "composes_with", 18),
    ("inkworks", "soundtrack", "composes_with", 16),
    # Frontend / Design / Slides
    ("frontend-design-direction", "make-interfaces-feel-better", "composes_with", 25),
    ("frontend-design-direction", "antislop", "composes_with", 22),
    ("frontend-design-direction", "antislop-ui", "composes_with", 18),
    ("unslop-anything", "antislop", "composes_with", 22),
    ("unslop-anything", "make-interfaces-feel-better", "composes_with", 22),
    ("unslop-anything", "frontend-design-direction", "composes_with", 20),
    ("unslop-anything", "impeccable", "composes_with", 18),
    ("unslop-anything", "hallmark", "composes_with", 16),
    ("slides", "antislop", "composes_with", 20),
    ("slides", "make-interfaces-feel-better", "composes_with", 18),
    # Backend / API / Security
    ("api-design", "security-review", "composes_with", 22),
    ("api-design", "code-review", "composes_with", 18),
    ("api-design", "backend-patterns", "composes_with", 20),
    ("security-audit", "security-review", "composes_with", 24),
    ("security-audit", "supply-chain-risk-auditor", "composes_with", 18),
    ("open-sourcing", "security-review", "composes_with", 20),
    ("open-sourcing", "supply-chain-risk-auditor", "composes_with", 20),
    # Audio
    ("audio-design", "soundtrack", "composes_with", 18),
    # Psychology, Psychoanalysis, Cognitive Profiling & Digital Twin Persona Cluster
    ("jungian-soul-agent-skills", "sigmund-freud-skill", "composes_with", 24),
    ("jungian-soul-agent-skills", "personality-analyzer", "composes_with", 24),
    ("jungian-soul-agent-skills", "psychologist-analyst", "composes_with", 22),
    ("jungian-soul-agent-skills", "dhdna-profiler", "composes_with", 22),
    ("jungian-soul-agent-skills", "soulcraft", "composes_with", 20),
    ("jungian-soul-agent-skills", "personanexus", "composes_with", 20),
    ("personality-analyzer", "dhdna-profiler", "composes_with", 24),
    ("personality-analyzer", "persona-compass", "composes_with", 22),
    ("personality-analyzer", "personanexus", "composes_with", 22),
    ("personality-analyzer", "brand-voice", "composes_with", 20),
    ("personality-analyzer", "cognitive-rhythm-writing", "composes_with", 20),
    ("psychologist-analyst", "sigmund-freud-skill", "composes_with", 22),
    ("psychologist-analyst", "sociologist-analyst", "composes_with", 18),
    ("psychologist-analyst", "anthropologist-analyst", "composes_with", 18),
    ("psychologist-analyst", "analyzing-deeply", "composes_with", 20),
    ("personanexus", "soulcraft", "composes_with", 24),
    ("personanexus", "mapeamento-persona", "composes_with", 20),
    ("dhdna-profiler", "neurokit2", "composes_with", 18),
    ("dhdna-profiler", "clinical-reports", "composes_with", 16),
    # Blender 3D / Game Art cluster
    ("blender-director", "blender-modeler", "composes_with", 26),
    ("blender-director", "hard-surface", "composes_with", 22),
    ("blender-director", "uv-workflow", "composes_with", 20),
    ("blender-director", "materials", "composes_with", 20),
    ("blender-director", "rigging", "composes_with", 20),
    ("blender-director", "export-pipeline", "composes_with", 22),
    ("blender-director", "blender-motion-state-inspection", "composes_with", 20),
    ("blender-director", "modular-3d-assets", "composes_with", 20),
    ("blender-director", "godot-pro-stack", "composes_with", 18),
    # Emil Kowalski UI & Motion Design Engineering cluster
    ("emil-design-eng", "animate", "composes_with", 24),
    ("emil-design-eng", "review-animations", "composes_with", 22),
    ("emil-design-eng", "animation-performance", "composes_with", 20),
    ("emil-design-eng", "choreograph", "composes_with", 20),
    ("emil-design-eng", "gestures", "composes_with", 18),
    ("emil-design-eng", "fix-layout-shift", "composes_with", 18),
    ("emil-design-eng", "make-interfaces-feel-better", "composes_with", 22),
    ("emil-design-eng", "frontend-design-direction", "composes_with", 20),
    ("emil-design-eng", "antislop", "composes_with", 18),
    # Video Editing & Production cluster
    ("video-use", "ffmpeg-skill", "composes_with", 26),
    ("video-use", "camera-techniques", "composes_with", 20),
    ("video-use", "audio-for-video", "composes_with", 22),
    ("video-use", "remotion-video", "composes_with", 20),
    ("video-use", "manim", "composes_with", 18),
    ("make-the-film", "camera-techniques", "composes_with", 22),
    ("make-the-film", "audio-for-video", "composes_with", 22),
    ("camera-techniques", "audio-for-video", "composes_with", 22),
    ("camera-techniques", "shot-composition", "composes_with", 20),
    ("audio-for-video", "audio-design", "composes_with", 20),
    # Supersedes (prune inferior duplicates)
    ("manim", "manim-video", "supersedes", 35),
    ("remotion-video", "remotion-video-creation", "supersedes", 35),
    ("godot-gdscript", "godot-patterns", "supersedes", 20),
    ("godot-gdscript-headless-testing", "godot-testing", "supersedes", 20),
]

CURATED_CARDS: dict[str, str] = {
    "karpathy-guidelines": "Disciplina cirurgica: explicite premissas; escreva o minimo de codigo sem abstracoes especulativas; mexa apenas no necessario; defina criterio verificavel e rode o teste.",
    "verification-before-completion": "Prova real obrigatoria antes de concluir: identifique o comando verificador, execute por completo, leia toda a saida/exit code e so declare sucesso com evidencia fresca.",
    "code-review": "Revisao em 2 eixos: aderencia aos padroes do projeto + fidelidade total aos requisitos/edge cases; reporte severidade e corrija bugs reais antes de entregar.",
    "agent-self-evaluation": "Autoavaliacao antes da entrega em 5 eixos (correcao, completude, simplicidade, verificacao, aderencia ao pedido); corrija qualquer eixo <= 3 antes de responder.",
    "frontend-design-direction": "Direcao visual autoral: hierarquia tipografica clara, paleta intencional sem gradientes genericos de IA, espacamento consistente, contraste acessivel e responsividade real.",
    "make-interfaces-feel-better": "Polimento de UI: estados hover/focus/active/disabled/empty, areas de clique generosas, transicoes rapidas (150-250ms), alinhamento optico e zero overflow.",
    "antislop": "Zero slop visual ou textual: sem copy corporativo generico, sem cards/icones decorativos inuteis, contraste legivel e layout limpo mobile-first.",
    "slides": "Deck HTML interativo: 1 ideia por slide, navegacao teclado/botoes, zero overflow vertical/horizontal, tipografia grande e diagramas/graficos claros.",
    "audio-design": "Audio tecnico: mixagem sem clipping (gain/limiter), envelopes ADSR limpos, variacao dinamica, controles play/stop confiaveis e zero dependencias externas quebradas.",
}


def unescape_yaml_string(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
        inner = val[1:-1]
        inner = (
            inner.replace('\\"', '"')
            .replace("\\n", " ")
            .replace("\\t", " ")
            .replace("\\\\", "\\")
        )
        return inner.strip()
    if len(val) >= 2 and val[0] == "'" and val[-1] == "'":
        return val[1:-1].replace("''", "'").strip()
    return val


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        return {}, text

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: dict[str, str] = {}

    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in (">", "|-", "|", ">-"):
            block: list[str] = []
            i += 1
            while i < len(fm_lines) and (
                fm_lines[i].startswith("  ")
                or fm_lines[i].startswith("\t")
                or fm_lines[i].strip() == ""
            ):
                if fm_lines[i].strip():
                    block.append(fm_lines[i].strip())
                i += 1
            data[key] = " ".join(block).strip()
            continue
        data[key] = unescape_yaml_string(val)
        i += 1

    return data, body


def fallback_description(body: str, redact_patterns: list[re.Pattern[str]] | None = None) -> str:
    para: list[str] = []
    in_code = False
    for raw in body.splitlines():
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if not s:
            if para:
                break
            continue
        if s.startswith("#") or s.startswith("---") or s.startswith(">"):
            continue
        para.append(s)
    text = sanitize_public_text(" ".join(para), redact_patterns)
    return text[:280] + ("..." if len(text) > 280 else "") if text else "Sem descricao no arquivo."


CATEGORIES_ORDER = [
    "Planejamento, Escopo, Conselho e Arquitetura",
    "Execucao, Times, Fluxos e Orquestracao",
    "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
    "Git, PRs, Code Review e Seguranca",
    "GameDev e Roblox",
    "Animacao, Motion Graphics, Video e Reels",
    "Frontend, Mobile, UI/UX, Design, Figma e Canva",
    "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
    "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
    "Estilo de Resposta, Produtividade, Conteudo e Negocios",
]

ANIMATION_SOURCES = {
    "animation-skills",
    "ad-video-skills",
    "b-roll-skills",
    "data-animation-skills",
    "ecommerce-video-skills",
    "explainer-video-skills",
    "freelance-motion-skills",
    "javascript-animation-skills",
    "kinetic-typography-skills",
    "lower-thirds-skills",
    "manim-skills",
    "map-animation-skills",
    "motion-design-skills",
    "talking-head-skills",
    "text-message-video-skills",
    "tiktok-video-skills",
    "web-animation-skills",
    "webgl-animation-skills",
    "youtube-video-skills",
}


def categorize(item: dict) -> str:
    name = item["name"].lower()
    source = item["source"].lower()

    if source in ANIMATION_SOURCES or name in (
        "generative-illustration",
        "remotion-video-creation",
        "manim-video",
        "video-editing",
        "video-use",
        "camera-techniques",
        "audio-for-video",
        "short-video-distribution",
        "tasteforge-video",
        "videodb",
        "ffmpeg-skill",
        "shorts",
        "ghost-editor",
        "make-the-film",
        "repo-launch-video",
        "inkworks",
    ):
        return "Animacao, Motion Graphics, Video e Reels"

    if source == "blender-skills":
        return "GameDev e Roblox"

    if source in ("emil", "antislop", "impeccable", "hallmark", "unslop-anything"):
        return "Frontend, Mobile, UI/UX, Design, Figma e Canva"

    if source == "ponytail":
        return "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao"

    if source == "understand-anything":
        return "Planejamento, Escopo, Conselho e Arquitetura"

    explicit = {
        "master-router": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "master-router-godmode": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "add-new-stuff": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "memory": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "document_deliverables": "Estilo de Resposta, Produtividade, Conteudo e Negocios",
        "godot-pro-stack": "GameDev e Roblox",
        "cpp-gamedev-stack": "GameDev e Roblox",
        "modular-3d-assets": "GameDev e Roblox",
        "pixelcore": "GameDev e Roblox",
        "i-have-adhd": "Estilo de Resposta, Produtividade, Conteudo e Negocios",
        "karpathy-guidelines": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "coding-standards": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "refactor-clean": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "inherit-legacy-style": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "delivery-gate": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "module-regression": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "performance-optimization": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "quality-nonconformance": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "using-superpowers": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "diagnosing-superpowers": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "council": "Planejamento, Escopo, Conselho e Arquitetura",
        "council-multi-model": "Planejamento, Escopo, Conselho e Arquitetura",
        "recursive-decision-ledger": "Planejamento, Escopo, Conselho e Arquitetura",
        "module-governance": "Planejamento, Escopo, Conselho e Arquitetura",
        "platform-factory": "Planejamento, Escopo, Conselho e Arquitetura",
        "ai-first-engineering": "Planejamento, Escopo, Conselho e Arquitetura",
        "brownfield-retrospective": "Planejamento, Escopo, Conselho e Arquitetura",
        "docs-governance": "Planejamento, Escopo, Conselho e Arquitetura",
        "living-docs-governance": "Planejamento, Escopo, Conselho e Arquitetura",
        "update-codemaps": "Planejamento, Escopo, Conselho e Arquitetura",
        "update-docs": "Planejamento, Escopo, Conselho e Arquitetura",
        "dart-flutter-patterns": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "motion-advanced": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "motion-foundations": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "motion-patterns": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "generative_ui": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "ui-plugin-navigation": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "theme": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "flox-environments": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "terminal-ops": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "terminal-opener": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "workspace-surface-audit": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "setup-pm": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "open-sourcing": "Git, PRs, Code Review e Seguranca",
        "opensource-pipeline": "Git, PRs, Code Review e Seguranca",
        "permissioned-github": "Git, PRs, Code Review e Seguranca",
        "ito-baskets": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "ito-compute": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "ito-inference": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "ito-training": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "regex-vs-llm-structured-text": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "swarm": "Execucao, Times, Fluxos e Orquestracao",
        "native_swarm_coordination": "Execucao, Times, Fluxos e Orquestracao",
        "native_swarm_sizing": "Execucao, Times, Fluxos e Orquestracao",
        "swarm_monitor": "Execucao, Times, Fluxos e Orquestracao",
        "swarm_narrator": "Execucao, Times, Fluxos e Orquestracao",
        "swarm_pane": "Execucao, Times, Fluxos e Orquestracao",
        "run-workflow": "Execucao, Times, Fluxos e Orquestracao",
        "automation": "Execucao, Times, Fluxos e Orquestracao",
        "automation-audit-ops": "Execucao, Times, Fluxos e Orquestracao",
        "agy-customizations": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "antigravity-guide": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "plugin": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "migrate-agent-settings": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "migrate-workflows": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "conversations": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "mcp-app-development": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "auto-update": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "aside": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "ck": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "leanrea": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "i18n-sync": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "bengali-nlp": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "healthcare-cdss-patterns": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "healthcare-emr-patterns": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
    }
    if name in explicit:
        return explicit[name]

    if source in ("figma", "canva") or any(
        k in name
        for k in (
            "frontend",
            "react",
            "vue",
            "nuxt",
            "angular",
            "ui-",
            "design-system",
            "make-interfaces",
            "liquid-glass",
            "swiftui",
            "compose-multiplatform",
            "accessibility",
            "css",
            "tailwind",
            "vite",
            "nextjs",
            "remotion",
            "manim",
            "ios-icon",
            "brand-",
            "flutter",
            "motion-",
            "antislop",
            "unslop",
        )
    ):
        return "Frontend, Mobile, UI/UX, Design, Figma e Canva"

    if any(
        k in name
        for k in (
            "godot",
            "unity",
            "unreal",
            "phaser",
            "pixijs",
            "threejs",
            "ebitengine",
            "bevy",
            "pygame",
            "love2d",
            "defold",
            "roblox",
            "game-",
            "create-game-assets",
            "dialogue-systems",
            "save-systems",
            "audio-design",
            "shader-programming",
            "physics-tuning",
            "level-design",
            "input-systems",
            "camera-systems",
            "ai-behavior-trees",
            "procedural-gen",
            "platformer",
            "roguelike",
            "rpg",
            "fps-shooter",
            "tower-defense",
            "card-game",
            "visual-novel",
            "survival-crafting",
            "puzzle",
            "prototype-fast",
            "itch-publish",
            "steam-publish",
            "blender-",
        )
    ) or name == "router":
        return "GameDev e Roblox"

    if any(
        k in name
        for k in (
            "brainstorming",
            "plan",
            "blueprint",
            "prd",
            "prp-",
            "epic-",
            "architecture",
            "hexagonal",
            "android-clean",
            "codebase-onboarding",
            "code-tour",
            "graphify",
            "change-impact",
            "contract-first",
            "api-design",
            "design",
            "product-",
            "intent-driven",
            "context-and-decisions",
            "council",
        )
    ):
        return "Planejamento, Escopo, Conselho e Arquitetura"

    if any(
        k in name
        for k in (
            "orch-",
            "executing-plans",
            "subagent-driven",
            "dispatching-parallel",
            "multi-",
            "feature-dev",
            "dev-team",
            "devfleet",
            "dmux-",
            "team-",
            "loop-",
            "autonomous-",
            "continuous-agent",
            "ralphinho",
            "santa-",
            "gan-",
            "dynamic-workflow",
            "parallel-execution",
            "operator-approval",
            "project-init",
            "pm2",
        )
    ):
        return "Execucao, Times, Fluxos e Orquestracao"

    if any(
        k in name
        for k in (
            "test",
            "tdd",
            "debug",
            "verification",
            "quality-gate",
            "e2e",
            "browser-qa",
            "canary-watch",
            "benchmark",
            "eval",
            "build-fix",
            "-build",
            "-test",
            "codehealth",
            "production-audit",
            "click-path-audit",
            "plankton-",
            "fuzz",
            "aflpp",
            "libafl",
            "atheris",
            "ruzzy",
            "sanitizer",
            "regression",
            "reproduce-bug",
            "validate-bug",
            "patching-bugs",
            "implement-patch",
            "prove-patch",
        )
    ):
        return "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao"

    if any(
        k in name
        for k in (
            "git",
            "pr",
            "review",
            "security",
            "hipaa",
            "healthcare-phi",
            "bounty",
            "owasp",
            "gateguard",
            "safety-guard",
            "defi-amm",
            "prediction-market-risk",
            "llm-trading-agent",
            "mcp-dependency",
            "finishing-a-development-branch",
            "conventional-commit",
            "issue-review",
            "repo-scan",
            "trailmark",
            "semgrep",
            "codeql",
            "yara-",
            "sarif-",
            "cvss-",
            "vulnerability",
            "supply-chain",
            "agentic-actions-auditor",
            "zeroize",
            "constant-time",
            "taint-trace",
            "variant-analysis",
            "sharp-edges",
            "burpsuite",
            "firebase-apk",
            "wycheproof",
        )
    ):
        return "Git, PRs, Code Review e Seguranca"

    if any(
        k in name
        for k in (
            "backend",
            "api-connector",
            "python",
            "django",
            "fastapi",
            "flask",
            "golang",
            "go-",
            "rust",
            "cpp",
            "dotnet",
            "csharp",
            "fsharp",
            "java",
            "jpa",
            "springboot",
            "quarkus",
            "kotlin",
            "ktor",
            "exposed",
            "laravel",
            "rails",
            "nestjs",
            "perl",
            "swift",
            "typescript",
            "bun-",
            "postgres",
            "mysql",
            "redis",
            "clickhouse",
            "prisma",
            "database",
            "docker",
            "kubernetes",
            "terraform",
            "uncloud",
            "deployment",
            "homelab",
            "network-",
            "cisco-",
            "netmiko",
            "mcp-server",
            "error-handling",
            "latency-critical",
            "data-throughput",
            "content-hash-cache",
            "recsys",
            "pytorch",
            "mle-",
            "ml-",
            "tinystruct",
            "mybatis",
            "nodejs-",
            "evm-",
            "dwarf-",
        )
    ):
        return "Backend, Linguagens, Dados, Cloud, Redes e Terminal"

    if any(
        k in name
        for k in (
            "agent",
            "ecc-",
            "skill",
            "hook",
            "rules-",
            "config-",
            "configure-",
            "context-",
            "memory",
            "learn",
            "evolve",
            "instinct",
            "session",
            "checkpoint",
            "strategic-compact",
            "cost-",
            "token-",
            "model-route",
            "prompt-",
            "research",
            "exa-",
            "documentation-lookup",
            "iterative-retrieval",
            "knowledge-ops",
            "search-first",
            "deep-research",
            "data-scraper",
            "osint",
            "scientific-",
            "foundation-models",
            "fal-ai",
            "hermes",
            "openclaw",
            "nanoclaw",
            "nasiko",
            "deepseek",
            "claude",
            "harness",
            "personanexus",
            "soulcraft",
            "persona-",
            "mapeamento-persona",
            "personality-",
            "sigmund-freud",
            "jungian-",
            "dhdna-",
            "neurokit",
            "-analyst",
        )
    ):
        return "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente"

    return "Estilo de Resposta, Produtividade, Conteudo e Negocios"


def collect_all() -> tuple[list[dict], list[dict], list[dict], list[dict], dict[str, Path]]:
    excl_skills, excl_plugins, excl_mcps, redact_pats = load_local_exclusions()

    items: list[dict] = []
    agents: list[dict] = []
    mcps: list[dict] = []
    rules: list[dict] = []
    real_paths: dict[str, Path] = {}

    # 1. Global skills
    global_skills_dir = CONFIG_ROOT / "skills"
    if global_skills_dir.exists():
        for skill_md in sorted(global_skills_dir.glob("*/SKILL.md")):
            raw = skill_md.read_text(encoding="utf-8", errors="replace")
            fm, body = parse_frontmatter(raw)
            name = fm.get("name") or skill_md.parent.name
            if name.lower() in excl_skills or skill_md.parent.name.lower() in excl_skills:
                continue
            desc = sanitize_public_text(fm.get("description") or fallback_description(body, redact_pats), redact_pats)
            portable = to_portable_path(skill_md)
            real_paths[portable] = skill_md
            items.append(
                {
                    "name": name,
                    "kind": "skill",
                    "source": "global",
                    "description": desc,
                    "manual_only": fm.get("disable-model-invocation", "").lower() == "true",
                    "arg_hint": sanitize_public_text(fm.get("argument-hint", ""), redact_pats),
                    "path": portable,
                }
            )

    # 2. Built-in Antigravity skills (disambiguating duplicate frontmatter names such as 'swarm')
    seen_builtin_names: set[str] = set()
    if BUILTIN_SKILLS_ROOT.exists():
        for skill_md in sorted(BUILTIN_SKILLS_ROOT.glob("*/SKILL.md")):
            raw = skill_md.read_text(encoding="utf-8", errors="replace")
            fm, body = parse_frontmatter(raw)
            name = fm.get("name") or skill_md.parent.name
            if name in seen_builtin_names:
                name = skill_md.parent.name
            if name.lower() in excl_skills or skill_md.parent.name.lower() in excl_skills:
                continue
            seen_builtin_names.add(name)
            desc = sanitize_public_text(fm.get("description") or fallback_description(body, redact_pats), redact_pats)
            portable = to_portable_path(skill_md)
            real_paths[portable] = skill_md
            items.append(
                {
                    "name": name,
                    "kind": "builtin-skill",
                    "source": "antigravity-builtin",
                    "description": desc,
                    "manual_only": fm.get("disable-model-invocation", "").lower() == "true",
                    "arg_hint": sanitize_public_text(fm.get("argument-hint", ""), redact_pats),
                    "path": portable,
                }
            )

    # 3. Plugin skills, commands, agents, rules, and MCPs
    plugins_dir = CONFIG_ROOT / "plugins"
    if plugins_dir.exists():
        for plugin in sorted(p for p in plugins_dir.iterdir() if p.is_dir()):
            if plugin.name.lower() in excl_plugins:
                continue
            plugin_resolved = plugin.resolve()
            skills_dir = plugin / "skills"
            if not skills_dir.exists():
                for manifest_rel in (".antigravity-plugin/plugin.json", ".claude-plugin/plugin.json", "plugin.json"):
                    manifest_path = plugin / manifest_rel
                    if manifest_path.is_file():
                        try:
                            manifest_data = json.loads(manifest_path.read_text(encoding="utf-8", errors="replace"))
                            custom_skills = manifest_data.get("skills")
                            if isinstance(custom_skills, str) and custom_skills.strip():
                                candidate = (plugin / custom_skills.strip()).resolve()
                                if candidate.is_relative_to(plugin_resolved) and candidate.is_dir():
                                    skills_dir = candidate
                                    break
                        except (OSError, json.JSONDecodeError) as exc:
                            print(f"WARN: skipping malformed plugin manifest {manifest_path}: {exc}", file=sys.stderr)

            if skills_dir.exists():
                for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
                    raw = skill_md.read_text(encoding="utf-8", errors="replace")
                    fm, body = parse_frontmatter(raw)
                    name = fm.get("name") or skill_md.parent.name
                    if name.lower() in excl_skills or skill_md.parent.name.lower() in excl_skills:
                        continue
                    desc = sanitize_public_text(fm.get("description") or fallback_description(body, redact_pats), redact_pats)
                    portable = to_portable_path(skill_md)
                    real_paths[portable] = skill_md
                    items.append(
                        {
                            "name": name,
                            "kind": "skill",
                            "source": plugin.name,
                            "description": desc,
                            "manual_only": fm.get("disable-model-invocation", "").lower() == "true",
                            "arg_hint": sanitize_public_text(fm.get("argument-hint", ""), redact_pats),
                            "path": portable,
                        }
                    )

            commands_dir = plugin / "commands"
            if commands_dir.exists():
                for cmd_md in sorted(commands_dir.glob("*.md")):
                    raw = cmd_md.read_text(encoding="utf-8", errors="replace")
                    fm, body = parse_frontmatter(raw)
                    name = fm.get("name") or cmd_md.stem
                    if name.lower() in excl_skills:
                        continue
                    desc = sanitize_public_text(fm.get("description") or fallback_description(body, redact_pats), redact_pats)
                    portable = to_portable_path(cmd_md)
                    real_paths[portable] = cmd_md
                    items.append(
                        {
                            "name": name,
                            "kind": "command",
                            "source": plugin.name,
                            "description": desc,
                            "manual_only": fm.get("disable-model-invocation", "").lower() == "true",
                            "arg_hint": sanitize_public_text(fm.get("argument-hint", ""), redact_pats),
                            "path": portable,
                        }
                    )

            agents_dir = plugin / "agents"
            if agents_dir.exists():
                for agent_md in sorted(agents_dir.glob("*.md")):
                    raw = agent_md.read_text(encoding="utf-8", errors="replace")
                    fm, body = parse_frontmatter(raw)
                    name = fm.get("name") or agent_md.stem
                    desc = sanitize_public_text(fm.get("description") or fallback_description(body, redact_pats), redact_pats)
                    portable = to_portable_path(agent_md)
                    real_paths[portable] = agent_md
                    agents.append(
                        {
                            "name": name,
                            "source": plugin.name,
                            "description": desc,
                            "path": portable,
                        }
                    )

            rules_dir = plugin / "rules"
            if rules_dir.exists():
                for rule_md in sorted(rules_dir.rglob("*.md")):
                    rel = rule_md.relative_to(rules_dir)
                    stack = rel.parts[0] if len(rel.parts) > 1 else "root"
                    rules.append(
                        {
                            "source": plugin.name,
                            "stack": stack,
                            "file": rule_md.name,
                            "path": to_portable_path(rule_md),
                        }
                    )

            for mcp_file, status in (
                (plugin / "mcp_config.json", "ativo-no-antigravity"),
                (plugin / ".mcp.json", "referencia-claude-code-nao-carregado-automaticamente"),
            ):
                if mcp_file.exists():
                    try:
                        cfg = json.loads(mcp_file.read_text(encoding="utf-8"))
                        for srv_name, srv_cfg in cfg.get("mcpServers", {}).items():
                            if srv_name.lower() in excl_mcps:
                                continue
                            transport = "streamable-http" if ("serverUrl" in srv_cfg or "url" in srv_cfg) else "stdio"
                            target = srv_cfg.get("serverUrl") or srv_cfg.get("url") or f"{srv_cfg.get('command', '')} {' '.join(srv_cfg.get('args', []))}".strip()
                            mcps.append(
                                {
                                    "name": srv_name,
                                    "source": plugin.name,
                                    "transport": transport,
                                    "target": sanitize_public_text(target, redact_pats),
                                    "status": status,
                                    "path": to_portable_path(mcp_file),
                                }
                            )
                    except (OSError, json.JSONDecodeError) as exc:
                        print(f"WARN: skipping malformed MCP config {mcp_file}: {exc}", file=sys.stderr)

    # 4. Global MCP config
    global_mcp = CONFIG_ROOT / "mcp_config.json"
    if global_mcp.exists():
        try:
            cfg = json.loads(global_mcp.read_text(encoding="utf-8"))
            for srv_name, srv_cfg in cfg.get("mcpServers", {}).items():
                if srv_name.lower() in excl_mcps:
                    continue
                transport = "streamable-http" if ("serverUrl" in srv_cfg or "url" in srv_cfg) else "stdio"
                target = srv_cfg.get("serverUrl") or srv_cfg.get("url") or f"{srv_cfg.get('command', '')} {' '.join(srv_cfg.get('args', []))}".strip()
                mcps.append(
                    {
                        "name": srv_name,
                        "source": "global",
                        "transport": transport,
                        "target": sanitize_public_text(target, redact_pats),
                        "status": "ativo-no-antigravity",
                        "path": to_portable_path(global_mcp),
                    }
                )
        except (OSError, json.JSONDecodeError) as exc:
            print(f"WARN: skipping malformed global MCP config {global_mcp}: {exc}", file=sys.stderr)

    for item in items:
        item["category"] = categorize(item)

    return items, agents, mcps, rules, real_paths


def slugify(title: str) -> str:
    s = title.lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"\s+", "-", s.strip())
    return s


ROUTING_POLICY = {
    "always_check_graphify": {
        "rule": "Em qualquer projeto ou repositorio, especialmente projetos medios ou grandes, verificar primeiro se graphify-out/graph.json existe. NUNCA acionar build do /graphify sozinho.",
        "if_exists": "Pode consultar /graphify (def, callers, callees, chain, query, outline) quando util, sem rebuild automatico.",
        "if_missing": "Apenas RECOMENDAR em 1 linha curta ao usuario rodar '/graphify .' antes de explorar o repositorio inteiro, para economizar tokens.",
    },
    "complexity_tiers": {
        "tier_1_simple": {
            "scope": "Tarefa pequena, clara e localizada (1 a 2 arquivos, baixo risco).",
            "agents": "1 agente direto (sem cerimonia excessiva).",
            "skills": ["/karpathy-guidelines", "/verification-before-completion"],
        },
        "tier_2_medium": {
            "scope": "Feature nova, bug nao trivial ou refactor de 3 a 8 arquivos.",
            "agents": "1 agente + revisao critica ao final (ou subagente revisor).",
            "skills": [
                "/graphify",
                "/brainstorming ou /plan",
                "/karpathy-guidelines",
                "/test-driven-development",
                "/code-review",
                "/verification-before-completion",
            ],
        },
        "tier_3_large_or_complex": {
            "scope": "Tarefa grande, complexa, ambigua, arquitetural, multi-modulo ou que exige varias especialidades.",
            "agents": "Conselho de Agentes + Time Multi-Agente + Critica Adversarial.",
            "skills": [
                "/graphify",
                "/council ou /council-multi-model",
                "/plan-prd -> /plan ou /blueprint",
                "/subagent-driven-development ou /dispatching-parallel-agents ou /dev-team ou /team-agent-orchestration",
                "/gan-style-harness (gerador + avaliador)",
                "/code-review + /refactor-clean + /agent-self-evaluation",
                "/verification-before-completion + /quality-gate",
            ],
        },
    },
    "composition_order": [
        "1. Contexto e economia de tokens (/graphify)",
        "2. Conselho e alinhamento de decisao (/council, /council-multi-model, /brainstorming)",
        "3. Escopo e plano (/plan-prd, /plan, /writing-plans, /blueprint)",
        "4. Execucao e dominio (/karpathy-guidelines + /test-driven-development + skill da engine/stack + time paralelo se Tier 3)",
        "5. Critica, anti-redundancia e simplificacao (/code-review, /requesting-code-review, /refactor-clean, /agent-self-evaluation, agentes code-reviewer/code-simplifier/agent-evaluator)",
        "6. Verificacao com evidencia real (/verification-before-completion, /verification-loop, /quality-gate)",
        "7. Entrega e Git (/finishing-a-development-branch, /pr, /conventional-commit-review)",
    ],
    "zero_rework_contract": [
        "Usar conselho e criticas ativamente para cortar redundancia, detectar falhas de design cedo e impedir trabalho mal feito.",
        "Conferir cada requisito do pedido original antes de declarar conclusao.",
        "Nunca entregar codigo pela metade, com TODO pendente, sem testar ou exigindo retrabalho basico do usuario.",
        "Separar geracao de avaliacao em tarefas medias/grandes (revisor independente ou /gan-style-harness + /agent-self-evaluation).",
    ],
    "tie_breakers": {
        "planning": "Ideia aberta -> /brainstorming; escopo formal -> /plan-prd; plano tecnico unico -> /plan (ou /writing-plans no fluxo Superpowers); multi-PR -> /blueprint.",
        "tdd": "Uso padrao -> /test-driven-development (Superpowers); pipeline com meta de cobertura e E2E -> /tdd-workflow (ECC).",
        "verification": "Portao obrigatorio minimo em toda tarefa -> /verification-before-completion; bateria completa pos-edicao -> /verification-loop + /quality-gate.",
        "godot": "Usar os 16 /godot-* do pacote global GameDev (via /router) como fonte primaria; /godot-patterns e /godot-testing do ECC apenas como complemento.",
        "roblox": "Usar /roblox-game (global) como fonte primaria completa; complementar com /roblox-* (GameDev) quando precisar de detalhe pontual.",
        "gamedev_pro_stack": "Para extensoes avancadas do Godot 4 (Terrain3D, godot_voxel, JoltPhysics, Effekseer, Material Maker) usar /godot-pro-stack; para stack C++ nativa de engine (bgfx, JoltPhysics, Recast/Detour, ozz-animation, meshoptimizer, FastNoiseLite) usar /cpp-gamedev-stack, sempre consultando os repos locais em ~/Documents/gamedev-libs/ via /graphify antes de ler arquivos crus.",
        "modular_3d_reuse": "Antes de modelar do zero qualquer cidade, rua, predio, casa, arvore, veiculo, prop, animacao de construcao ou NPC em Godot 4 ou Three.js, acionar /modular-3d-assets e consultar ./Ferramentas/Godot models base/catalog/RESUMO.md (se disponivel localmente) para reutilizar blocos modulares via instanciamento/tiling.",
        "animation_and_video": "Reels/shorts prontos por estilo visual (3D cartoon, stick figure, map route, breakdown, low-poly, minecraft, kurzgesagt, dan-koe, graph) -> plugin animation-skills; producao de motion graphics, anuncios, explainers, Manim, Remotion, WebGL e web motion (GSAP/SVG/Lottie) -> pacotes iart-ai; /manim (manim-skills) e /remotion-video (motion-design-skills) tem prioridade sobre /manim-video e /remotion-video-creation (ECC); /lower-thirds de lower-thirds-skills para alpha/OBS/Premiere vs tiktok-video-skills para formato vertical curto.",
        "shared_skill_names": "Nos nomes compartilhados entre pacotes ou entre ecc/skills e ecc/commands, nunca carregar ambos no mesmo turno: usar commands/ quando o fluxo for comando direto e skills/ quando for playbook de engenharia, dando prioridade a skills globais sobre plugins.",
        "manual_only_skills": "/i-have-adhd (e demais skills com disable-model-invocation: true) NUNCA devem ser ativadas sem pedido explicito do usuario.",
    },
}


def render_markdown(items: list[dict], agents: list[dict], mcps: list[dict], rules: list[dict], today: str) -> str:
    by_source = Counter(i["source"] for i in items)
    by_kind = Counter(i["kind"] for i in items)
    dup_names = {name for name, cnt in Counter(i["name"] for i in items).items() if cnt > 1}

    grouped: dict[str, list[dict]] = defaultdict(list)
    for item in items:
        grouped[item["category"]].append(item)
    for cat in grouped:
        grouped[cat].sort(key=lambda x: (x["name"].lower(), x["source"].lower()))

    lines: list[str] = []
    lines.append("# Catalogo Completo de Skills, Comandos, Agentes e MCPs (Antigravity)")
    lines.append("")
    lines.append("Base oficial, direta e expositiva para consulta humana e para orientar a skill `master-router`.")
    lines.append("Indice estruturado para leitura rapida pela IA: `catalogo/CATALOGO_INDEX.json`.")
    lines.append("")
    lines.append(f"Gerado em: {today}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Resumo Quantitativo")
    lines.append("")
    lines.append(
        f"- **Entradas invocaveis (`/comando`):** {len(items)} "
        f"({by_kind['skill']} skills de usuario/plugins + {by_kind['builtin-skill']} skills built-in do Antigravity + {by_kind['command']} comandos convertidos do ECC)"
    )
    lines.append(f"- **Agentes especializados (`plugins/*/agents/`):** {len(agents)}")
    lines.append(f"- **Servidores MCP encontrados:** {len(mcps)}")
    lines.append(f"- **Regras por linguagem/stack (`ecc/rules/`):** {len(rules)} arquivos")
    lines.append(
        f"- **Nomes compartilhados entre pacotes ({len(dup_names)}):** "
        + ", ".join(f"`{n}`" for n in sorted(dup_names))
    )
    lines.append("")
    lines.append("| Origem | Quantidade |")
    lines.append("|---|---:|")
    for src, cnt in sorted(by_source.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"| `{src}` | {cnt} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. Indice Navegavel")
    lines.append("")
    lines.append("- [3. Protocolo Operacional para a `master-router`](#3-protocolo-operacional-para-a-master-router)")
    lines.append("- [4. Matriz de Decisao Rapida](#4-matriz-de-decisao-rapida)")
    lines.append("- [5. Catalogo Completo por Dominio](#5-catalogo-completo-por-dominio)")
    for cat in CATEGORIES_ORDER:
        lines.append(f"  - [{cat}](#{slugify(cat)}) ({len(grouped[cat])})")
    lines.append(f"- [6. Agentes Especializados ({len(agents)})](#6-agentes-especializados-{len(agents)})")
    lines.append(f"- [7. Servidores MCP Configurados ({len(mcps)})](#7-servidores-mcp-configurados-{len(mcps)})")
    lines.append("- [Apendice A - Regras Ativas](#apendice-a---regras-ativas)")
    lines.append("- [Apendice B - Manutencao e Atualizacao](#apendice-b---manutencao-e-atualizacao)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. Protocolo Operacional para a `master-router`")
    lines.append("")
    lines.append("Estas regras sao obrigatorias sempre que o roteador analisar uma tarefa e montar a combinacao de skills, agentes e validacoes.")
    lines.append("")
    lines.append("### 3.1 Regra Obrigatoria do Graphify (Economia de Tokens)")
    lines.append("")
    lines.append("- **Sempre verificar primeiro em qualquer projeto:** antes de explorar arquivos crus ou rodar grep amplo em um repositorio, checar se existe `graphify-out/graph.json`.")
    lines.append("- **Se o grafo ja existe:** usar `/graphify` (`def`, `callers`, `callees`, `chain`, `query`, `outline`) como primeira fonte de contexto estrutural.")
    lines.append("- **Se o grafo NAO existe:** **sempre sugerir rodar `/graphify .`** ao usuario — principalmente quando o projeto parecer medio ou grande — explicando que o grafo evita releitura repetitiva de arquivos e economiza tokens.")
    lines.append("")
    lines.append("### 3.2 Escala de Complexidade: Quando Usar 1 Agente vs. Conselho e Time Completo")
    lines.append("")
    lines.append("A IA deve classificar o tamanho e o risco da tarefa antes de sair executando:")
    lines.append("")
    lines.append("| Nivel | Criterio de Deteccao | Estrutura de Agentes | Skills e Mecanismos Obrigatorios |")
    lines.append("|---|---|---|---|")
    lines.append("| **Nivel 1 - Simples** | 1 a 2 arquivos, escopo fechado, baixo risco, sem ambiguidade arquitetural | 1 agente direto | `/karpathy-guidelines` + `/verification-before-completion` |")
    lines.append("| **Nivel 2 - Medio** | 3 a 8 arquivos, feature completa, bug complexo ou refactor com impacto em testes | 1 agente implementador + revisao critica independente ao final | `/graphify` -> `/brainstorming` ou `/plan` -> `/test-driven-development` + `/karpathy-guidelines` -> `/code-review` + `/verification-before-completion` |")
    lines.append("| **Nivel 3 - Grande / Complexo** | Arquitetura nova, multi-modulo, requisitos ambiguos, alto risco ou varias frentes paralelas | **Conselho de Agentes + Time Multi-Agente + Avaliador Critico** | `/graphify` -> `/council` (ou `/council-multi-model`) -> `/plan-prd` + `/blueprint` -> `/subagent-driven-development` / `/dispatching-parallel-agents` / `/dev-team` / `/team-agent-orchestration` -> `/gan-style-harness` + `/code-review` + `/refactor-clean` + `/agent-self-evaluation` -> `/verification-before-completion` + `/quality-gate` |")
    lines.append("")
    lines.append("### 3.3 Conselho, Critica Rigorosa e Contrato de Entrega 100% Pronta (Zero Retrabalho)")
    lines.append("")
    lines.append("O objetivo central e pedir uma tarefa e recebe-la **100% concluida, testada, enxuta e fiel ao pedido na primeira entrega**, sem precisar ficar refazendo trabalho mal feito ou redundante:")
    lines.append("")
    lines.append("1. **Conselho antes de construir (em tarefas grandes/ambiguas):** usar `/council` (conselho de 4 vozes) ou `/council-multi-model` para expor falhas, tradeoffs e cortar complexidade antes de escrever codigo.")
    lines.append("2. **Anti-redundancia obrigatoria:** aplicar `/karpathy-guidelines` durante toda escrita de codigo e acionar `/refactor-clean` ou o agente `code-simplifier` quando houver risco de duplicacao, codigo morto ou abstracoes desnecessarias.")
    lines.append("3. **Critica independente pos-implementacao:** nunca confiar apenas na propria primeira resposta em entregas medias/grandes. Passar pelo filtro de critica usando `/code-review`, `/requesting-code-review`, `/gan-style-harness` (loop gerador-avaliador ate atingir a barra de qualidade), `/agent-self-evaluation` e os agentes especializados `code-reviewer` e `agent-evaluator`.")
    lines.append("4. **Prova real antes de declarar pronto:** aplicar `/verification-before-completion` e `/verification-loop` / `/quality-gate` rodando testes, build e validacoes reais no terminal. Conferir item por item do pedido original. Proibido entregar pela metade, com TODO aberto ou sem evidencias.")
    lines.append("")
    lines.append("### 3.4 Ordem Obrigatoria de Composicao (Pipeline)")
    lines.append("")
    lines.append("Quando varias skills se aplicam ao mesmo pedido, **skills de processo sempre vem antes de skills de dominio/implementacao**:")
    lines.append("")
    for step in ROUTING_POLICY["composition_order"]:
        lines.append(f"- {step}")
    lines.append("")
    lines.append("### 3.5 Politica de Desempate e Resolucao de Sobreposicoes")
    lines.append("")
    lines.append("| Conflito / Sobreposicao | Regra de Desempate |")
    lines.append("|---|---|")
    lines.append("| Planejamento (`superpowers` vs. `ecc`) | Ideia aberta -> `/brainstorming`; escopo formal -> `/plan-prd`; plano tecnico unico -> `/plan` (ou `/writing-plans` se executar via Superpowers); projeto multi-PR -> `/blueprint`. |")
    lines.append("| TDD (`/test-driven-development` vs. `/tdd-workflow`) | Padrao diario -> `/test-driven-development` (Superpowers); fluxo completo com meta de cobertura 80%+ e E2E -> `/tdd-workflow` (ECC). |")
    lines.append("| Verificacao (`/verification-before-completion` vs. `/verification-loop` / `/quality-gate`) | `/verification-before-completion` e obrigatorio em toda tarefa; somar `/verification-loop` ou `/quality-gate` em features medias/grandes. |")
    lines.append("| Godot (`global` vs. `ecc`) | Usar os 16 `/godot-*` do pacote GameDev (via `/router`) como primarios; `/godot-patterns` e `/godot-testing` (ECC) apenas como complemento. |")
    lines.append("| Roblox (`/roblox-game` vs. `/roblox-*`) | Usar `/roblox-game` (global) como skill primaria completa; usar `/roblox-*` do pacote GameDev apenas para consultas pontuais extras. |")
    lines.append("| Animacao e Video (`animation-skills` vs. `iart-ai` vs. `ecc`) | Reels estilizados prontos (`/zach-d-films`, `/stick-figure`, `/map-route`, `/breakdown`, `/low-poly`, `/minecraft`, `/kurzgesagt`, `/dan-koe`, `/graph`) -> `animation-skills`; motion graphics, explainers, anuncios, TikTok/YouTube, Manim, Remotion, GSAP/SVG/Lottie e WebGL -> pacotes `iart-ai`; `/manim` e `/remotion-video` (`iart-ai`) tem prioridade sobre `/manim-video` e `/remotion-video-creation` (`ecc`); em `/lower-thirds`, usar `lower-thirds-skills` para fundo transparente (WebM/ProRes) e `tiktok-video-skills` para shorts verticais. |")
    lines.append(f"| Nomes compartilhados entre pacotes ({len(dup_names)} nomes) | Nunca carregar duplicatas no mesmo turno: em `ecc` (`skills/` vs. `commands/`), usar `commands/` para fluxo direto e `skills/` para playbook detalhado; entre global e plugin, dar precedencia a `~/.gemini/config/skills/`. |")
    lines.append("| Skills somente manuais (`[manual]`) | `/i-have-adhd` (e outras com `disable-model-invocation: true`) NUNCA devem ser ativadas automaticamente; ligar apenas se o usuario pedir explicitamente. |")
    lines.append("")
    lines.append("### 3.6 Como a `master-router` Deve Consultar Este Catalogo Sem Queimar Tokens")
    lines.append("")
    lines.append("1. Consultar primeiro o arquivo compacto `CATALOGO_INDEX.json` via `route_lookup.py` em vez de carregar o Markdown inteiro em toda conversa.")
    lines.append("2. Ativar todo o subgrafo relevante para os dominios pedidos (usando `[card]` inline sem `read_file` e `[full-read]` seletivo).")
    lines.append("3. Abrir diretamente os arquivos `[full-read]` usando o campo `path` retornado por `route_lookup.py`, sem desperdiçar chamadas procurando arquivos no disco.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. Matriz de Decisao Rapida")
    lines.append("")
    lines.append("| Objetivo / Situacao | Comando / Skill Principal | Complementos / Alternativas |")
    lines.append("|---|---|---|")
    lines.append("| Escolher e ativar automaticamente as melhores skills/agentes para qualquer pedido | `/master-router` | `/master-router-godmode` (manual, 2 saltos, full-read total) |")
    lines.append("| Entender repositorio / economizar tokens | `/graphify` (sempre checar/sugerir) | `/understand`, `/codebase-onboarding`, `/code-tour` |")
    lines.append("| Decisao complexa, tradeoffs, go/no-go | `/council` | `/council-multi-model`, agente `architect` |")
    lines.append("| Tarefa grande precisando de time multi-agente | `/dev-team` ou `/team-agent-orchestration` | `/subagent-driven-development`, `/dispatching-parallel-agents`, `/run-workflow` |")
    lines.append("| Qualidade maxima com avaliador independente | `/gan-style-harness` | `/code-review`, `/agent-self-evaluation`, agentes `code-reviewer` + `agent-evaluator` |")
    lines.append("| Explorar ideia aberta antes de codar | `/brainstorming` | `/plan-prd` |")
    lines.append("| Fechar escopo formal e requisitos (PRD) | `/plan-prd` | `/brainstorming` |")
    lines.append("| Criar plano tecnico de implementacao | `/plan` | `/writing-plans`, `/multi-plan` |")
    lines.append("| Projeto grande em varios PRs ou sessoes | `/blueprint` | `/orch-pipeline` |")
    lines.append("| Revisar plano visualmente no navegador | `/plan-canvas` | `/plan` |")
    lines.append("| Implementar feature nova ponta a ponta | `/orch-add-feature` | `/feature-dev`, `/executing-plans` |")
    lines.append("| Alterar comportamento existente | `/orch-change-feature` | `/plan` |")
    lines.append("| Corrigir bug ou erro de compilacao/build | `/systematic-debugging` | `/orch-fix-defect`, `/build-fix`, agente `build-error-resolver` |")
    lines.append("| Evitar redundancia e manter diff cirurgico | `/karpathy-guidelines` | `/ponytail`, `/refactor-clean`, agente `code-simplifier` |")
    lines.append("| Desenvolver guiado por testes (TDD) | `/test-driven-development` | `/tdd-workflow`, `/test-coverage` |")
    lines.append("| Provar que tudo funciona antes de entregar | `/verification-before-completion` | `/verification-loop`, `/quality-gate` |")
    lines.append("| Revisar codigo, PR ou seguranca | `/code-review` | `/security-audit`, `/security-review`, `/security-scan`, `/trailmark` |")
    lines.append("| Finalizar branch, commit e PR | `/finishing-a-development-branch` | `/pr`, `/conventional-commit-review` |")
    lines.append("| Criar jogos (12 engines: Godot, Unity, Unreal, etc.) | `/router` | `/godot-*`, `/unity-*`, `/unreal-*`, `/threejs-*`, `/phaser-*` |")
    lines.append("| Modelagem, materiais, rigging e exportacao 3D no Blender | `/blender-director` | `/blender-modeler`, `/materials`, `/rigging`, `/export-pipeline` |")
    lines.append("| Godot 4 avancado (Terrain3D, Voxel, Jolt, Effekseer, Material Maker) | `/godot-pro-stack` | `/router`, `/godot-3d-essentials`, `/godot-shaders` |")
    lines.append("| Reutilizar modelos base 3D modulares (ruas, predios, NPCs, obras) | `/modular-3d-assets` | `/godot-pro-stack`, `/threejs-scene-setup`, `/router` |")
    lines.append("| Engine/sistemas C++ nativos (bgfx, Jolt, Recast, ozz, meshoptimizer, FastNoise) | `/cpp-gamedev-stack` | `/cpp-coding-standards`, `/cpp-testing` |")
    lines.append("| Criar jogos no Roblox (Luau / Studio) | `/roblox-game` | `/roblox-luau`, `/roblox-datastores` |")
    lines.append("| Criar reels/shorts animados por estilo pronto | `/zach-d-films`, `/stick-figure`, `/map-route`, `/breakdown`, `/graph` | `/low-poly`, `/minecraft`, `/kurzgesagt`, `/dan-koe`, `/minimalistic-graphics` |")
    lines.append("| Edicao de video local, audio e cinematografia | `/video-use`, `/ffmpeg-skill` | `/camera-techniques`, `/audio-for-video`, `/shorts`, `/ghost-editor` |")
    lines.append("| Producao de motion graphics, explainers, anuncios, TikTok/YouTube | `/explainer-video`, `/short-form-video`, `/ad-creative-video` | `/kinetic-typography`, `/chart-animation`, `/talking-head`, `/youtube-intro-outro` |")
    lines.append("| Animacao web, matematica (Manim) ou 3D WebGL | `/gsap-web`, `/svg-animation`, `/manim`, `/threejs-animation` | `/lottie-animation`, `/remotion-video`, `/shader-glsl`, `/generative-illustration` |")
    lines.append("| Design engineering, polimento anti-slop e UI (Figma / Canva / Web) | `/emil-design-eng`, `/impeccable`, `/antislop`, `/unslop-anything` | `/hallmark`, `/figma-use`, `/canva-cli`, `/generative_ui` |")
    lines.append("| Gerenciar plugins, skills e automacoes do Antigravity | `/plugin` / `/agy-customizations` | `/automation`, `/antigravity-guide`, `/writing-skills` |")
    lines.append("| Instalar nova skill, plugin, MCP, ferramenta ou biblioteca e subir no GitHub | `/add-new-stuff` | `agy plugin install`, `npx skills add` |")
    lines.append("| Modo TDAH (somente quando pedido) | `/i-have-adhd` | Desligar com `stop adhd mode` |")
    lines.append("| Salvar ou retomar contexto entre sessoes | `/save-session` / `/resume-session` | `/checkpoint`, `/unified-memory` |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 5. Catalogo Completo por Dominio")
    lines.append("")

    for cat in CATEGORIES_ORDER:
        cat_items = grouped[cat]
        lines.append(f"### {cat}")
        lines.append("")
        lines.append(f"Total nesta categoria: {len(cat_items)}")
        lines.append("")
        for item in cat_items:
            flags = []
            if item["kind"] == "command":
                flags.append("comando")
            elif item["kind"] == "builtin-skill":
                flags.append("built-in")
            if item["manual_only"]:
                flags.append("manual")
            if item["name"] in dup_names:
                flags.append("nome compartilhado")
            flag_str = f" [{', '.join(flags)}]" if flags else ""
            hint_str = f" `{item['arg_hint']}`" if item["arg_hint"] else ""
            lines.append(
                f"- `/{item['name']}`{hint_str}{flag_str} | **Origem:** `{item['source']}` | **O que faz:** {item['description']} | **Arquivo:** `{item['path']}`"
            )
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append(f"## 6. Agentes Especializados ({len(agents)})")
    lines.append("")
    lines.append("Agentes prontos instalados em plugins (uteis para delegacao em conselho, revisao critica, simplificacao e execucao paralela):")
    lines.append("")
    for ag in sorted(agents, key=lambda x: (x["name"].lower(), x["source"].lower())):
        lines.append(
            f"- `{ag['name']}` | **Origem:** `{ag['source']}` | **Papel:** {ag['description']} | **Arquivo:** `{ag['path']}`"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 7. Servidores MCP Configurados ({len(mcps)})")
    lines.append("")
    lines.append("| Servidor | Origem | Transporte | Alvo | Status | Arquivo |")
    lines.append("|---|---|---|---|---|---|")
    for m in sorted(mcps, key=lambda x: (x["source"], x["name"])):
        lines.append(
            f"| `{m['name']}` | `{m['source']}` | `{m['transport']}` | `{m['target']}` | `{m['status']}` | `{m['path']}` |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Apendice A - Regras Ativas")
    lines.append("")
    lines.append("Arquivos de regras instalados em `~/.gemini/config/plugins/ecc/rules/`:")
    lines.append("")
    rules_by_stack: dict[str, list[str]] = defaultdict(list)
    for r in rules:
        rules_by_stack[r["stack"]].append(r["file"])
    for stack in sorted(rules_by_stack):
        files_str = ", ".join(f"`{f}`" for f in sorted(rules_by_stack[stack]))
        lines.append(f"- **`{stack}` ({len(rules_by_stack[stack])}):** {files_str}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Apendice B - Manutencao e Atualizacao")
    lines.append("")
    lines.append("```powershell")
    lines.append("# Listar plugins instalados e status")
    lines.append("agy plugin list")
    lines.append("")
    lines.append("# Validar um plugin local")
    lines.append("agy plugin validate ~/.gemini/config/plugins/<nome>")
    lines.append("")
    lines.append("# Atualizar skills instaladas via npx skills")
    lines.append("npx skills ls -g -a antigravity")
    lines.append("npx skills update -g")
    lines.append("")
    lines.append("# Atualizar Graphify CLI")
    lines.append("uv tool upgrade graphifyy")
    lines.append("```")
    lines.append("")

    return "\n".join(lines)


def extract_micro_card(
    name: str,
    body: str,
    description: str,
    redact_patterns: list[re.Pattern[str]] | None = None,
) -> tuple[str, int]:
    lines = body.splitlines()
    line_count = len(lines)
    if name in CURATED_CARDS:
        return CURATED_CARDS[name], line_count

    bullets: list[str] = []
    in_code = False
    skip_section = False
    for raw in lines:
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s:
            continue
        if s.startswith("#"):
            hdr = s.lstrip("# ").lower()
            skip_section = any(k in hdr for k in ("when to use", "overview", "red flags", "anti-patterns", "example"))
            continue
        if skip_section:
            continue
        if s.startswith(("- ", "* ", "1. ", "2. ", "3. ", "4. ", "5. ")):
            cleaned = sanitize_public_text(s.lstrip("-*0123456789. "), redact_patterns)
            if 12 <= len(cleaned) <= 130 and not cleaned.startswith("http"):
                bullets.append(cleaned)
        if len(bullets) >= 4:
            break
    if bullets:
        card = f"{description[:140]} | Regras: " + "; ".join(bullets[:4])
    else:
        card = description[:260]
    return sanitize_public_text(card, redact_patterns)[:420], line_count


def build_skill_graph(
    items: list[dict],
    agents: list[dict],
    mcps: list[dict],
    real_paths: dict[str, Path],
    today: str,
) -> dict:
    _, _, _, redact_pats = load_local_exclusions()

    by_name: dict[str, dict] = {}
    for item in items:
        name = item["name"]
        if name not in by_name or (by_name[name]["kind"] == "command" and item["kind"] != "command"):
            by_name[name] = item

    known_names = set(by_name.keys())
    nodes: dict[str, dict] = {}
    edges_map: dict[tuple[str, str, str], int] = {}

    slash_ref_re = re.compile(r"(?<![A-Za-z0-9_/-])/([a-z][a-z0-9-]{2,36})\b")

    for name, item in sorted(by_name.items()):
        p = real_paths.get(item["path"])
        if p is None:
            raw_p = item["path"]
            p = (HOME_DIR / raw_p[2:]) if raw_p.startswith("~/") else (REPO_ROOT / raw_p)
        body = ""
        if p.exists():
            try:
                _, body = parse_frontmatter(p.read_text(encoding="utf-8", errors="replace"))
            except OSError as exc:
                print(f"WARN: failed reading {p}: {exc}", file=sys.stderr)
                body = ""
        card, line_count = extract_micro_card(name, body, item["description"], redact_pats)

        if name in CARD_MODE_SKILLS:
            read_mode = "card"
        elif name in FULL_MODE_SKILLS:
            read_mode = "full"
        else:
            read_mode = "card" if line_count <= 130 else "full"

        nodes[name] = {
            "name": name,
            "kind": item["kind"],
            "source": item["source"],
            "category": item["category"],
            "path": item["path"],
            "description": item["description"],
            "manual_only": bool(item.get("manual_only")),
            "read_mode": read_mode,
            "line_count": line_count,
            "card": card,
        }

        refs = set(slash_ref_re.findall(body))
        for ref in refs:
            if ref in known_names and ref != name and ref not in ("master-router", "graphify"):
                key = (name, ref, "references")
                edges_map[key] = max(edges_map.get(key, 0), 12)

    for src, dst, etype, weight in CURATED_EDGES:
        if src in nodes and dst in nodes:
            edges_map[(src, dst, etype)] = max(edges_map.get((src, dst, etype), 0), weight)

    edges = [
        {"from": src, "to": dst, "type": etype, "weight": weight}
        for (src, dst, etype), weight in sorted(edges_map.items())
    ]

    return {
        "generated_at": today,
        "counts": {
            "nodes": len(nodes),
            "edges": len(edges),
            "card_mode": sum(1 for n in nodes.values() if n["read_mode"] == "card"),
            "full_mode": sum(1 for n in nodes.values() if n["read_mode"] == "full"),
            "agents": len(agents),
            "mcp_servers": len(mcps),
        },
        "nodes": nodes,
        "edges": edges,
        "agents": agents,
        "mcp_servers": mcps,
    }


def main() -> None:
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()
    items, agents, mcps, rules, real_paths = collect_all()

    md = render_markdown(items, agents, mcps, rules, today)
    OUTPUT_MD.write_text(md, encoding="utf-8", newline="\n")

    rules_by_stack: dict[str, list[str]] = defaultdict(list)
    for r in rules:
        rules_by_stack[r["stack"]].append(r["file"])

    index_payload = {
        "generated_at": today,
        "catalog_markdown": to_portable_path(OUTPUT_MD),
        "counts": {
            "total_invocable": len(items),
            "by_kind": dict(Counter(i["kind"] for i in items)),
            "by_source": dict(Counter(i["source"] for i in items)),
            "by_category": dict(Counter(i["category"] for i in items)),
            "agents": len(agents),
            "mcp_servers": len(mcps),
            "rules": len(rules),
        },
        "routing_policy": ROUTING_POLICY,
        "entries": items,
        "agents": agents,
        "mcp_servers": mcps,
        "rules_by_stack": {k: sorted(v) for k, v in sorted(rules_by_stack.items())},
    }
    OUTPUT_JSON.write_text(json.dumps(index_payload, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")

    graph_payload = build_skill_graph(items, agents, mcps, real_paths, today)
    OUTPUT_GRAPH.write_text(json.dumps(graph_payload, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")

    print(
        json.dumps(
            {
                "counts": index_payload["counts"],
                "graph": graph_payload["counts"],
                "empty_item_descriptions": [
                    i["path"] for i in items if not i["description"] or i["description"] == "Sem descricao no arquivo."
                ],
                "empty_agent_descriptions": [
                    a["path"] for a in agents if not a["description"] or a["description"] == "Sem descricao no arquivo."
                ],
                "escaped_quote_glitches": [i["name"] for i in items if '\\"' in i["description"]],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
