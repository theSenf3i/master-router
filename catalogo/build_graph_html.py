from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
GRAPH_PATH = Path(__file__).resolve().parent / "SKILL_GRAPH.json"
INDEX_PATH = Path(__file__).resolve().parent / "CATALOGO_INDEX.json"
LOCAL_EXCLUDE_PATH = Path(__file__).resolve().parent / ".local-exclude.json"
OUTPUT_HTML = ROOT_DIR / "docs" / "index.html"
ASSETS_DIR = ROOT_DIR / "assets"

sys.path.insert(0, str(ROOT_DIR / "master-router" / "scripts"))
from route_lookup import DOMAIN_SIGNALS  # noqa: E402

CATEGORY_STYLES = [
    {
        "name": "IA, Agentes, Memoria, Pesquisa e Configuracao do Ambiente",
        "short": "IA & Agentes",
        "dark": "#7AA2F7",
        "light": "#2452B8",
    },
    {
        "name": "Planejamento, Escopo, Conselho e Arquitetura",
        "short": "Arquitetura",
        "dark": "#9A96DA",
        "light": "#4E4A8C",
    },
    {
        "name": "Execucao, Times, Fluxos e Orquestracao",
        "short": "Orquestracao",
        "dark": "#C78AB6",
        "light": "#824472",
    },
    {
        "name": "Backend, Linguagens, Dados, Cloud, Redes e Terminal",
        "short": "Backend & Cloud",
        "dark": "#56B8AE",
        "light": "#196B63",
    },
    {
        "name": "Frontend, Mobile, UI/UX, Design, Figma e Canva",
        "short": "Frontend & UI",
        "dark": "#E38391",
        "light": "#B54858",
    },
    {
        "name": "Disciplina de Codigo, Refatoracao, Testes, Debug e Verificacao",
        "short": "Qualidade & Testes",
        "dark": "#6BB786",
        "light": "#2B6D43",
    },
    {
        "name": "Git, PRs, Code Review e Seguranca",
        "short": "Git & Seguranca",
        "dark": "#E8766A",
        "light": "#B83B2E",
    },
    {
        "name": "GameDev e Roblox",
        "short": "GameDev & 3D",
        "dark": "#DFAA52",
        "light": "#A36818",
    },
    {
        "name": "Animacao, Motion Graphics, Video e Reels",
        "short": "Video & Motion",
        "dark": "#E89064",
        "light": "#BC592B",
    },
    {
        "name": "Estilo de Resposta, Produtividade, Conteudo e Negocios",
        "short": "Escrita & Ops",
        "dark": "#A39E95",
        "light": "#5C5852",
    },
]

EDGE_TYPE_MAP = {
    "references": 0,
    "composes_with": 1,
    "supersedes": 2,
}

USER_PATH_RE = re.compile(
    r"(?:[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+|/(?:Users|home)/[^/\s\"'`<>]+)"
)
EMAIL_RE = re.compile(r"(?<![A-Za-z0-9_/.-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
GH_TOKEN_RE = re.compile(r"gh[opusr]_[A-Za-z0-9_]+")
RUNTIME_USER = os.environ.get("USERNAME", "").strip()
RUNTIME_USER_RE = re.compile(rf"\b{re.escape(RUNTIME_USER)}\b", re.IGNORECASE) if len(RUNTIME_USER) >= 3 else None


def load_local_exclude_config() -> tuple[set[str], list[re.Pattern[str]]]:
    if not LOCAL_EXCLUDE_PATH.is_file():
        return set(), []
    try:
        cfg = json.loads(LOCAL_EXCLUDE_PATH.read_text(encoding="utf-8"))
        excl = {str(s).strip() for s in cfg.get("skills", []) if str(s).strip()}
        pats = [
            re.compile(re.escape(str(p).strip()), re.IGNORECASE)
            for p in cfg.get("redact_patterns", [])
            if str(p).strip()
        ]
        return excl, pats
    except (OSError, json.JSONDecodeError):
        return set(), []


def sanitize_text(value: str, max_len: int = 240, extra_patterns: list[re.Pattern[str]] | None = None) -> str:
    cleaned = USER_PATH_RE.sub("~", value or "")
    cleaned = EMAIL_RE.sub("[email]", cleaned)
    cleaned = GH_TOKEN_RE.sub("[token]", cleaned)
    if extra_patterns:
        for pat in extra_patterns:
            cleaned = pat.sub("[redacted]", cleaned)
    if RUNTIME_USER_RE is not None:
        cleaned = RUNTIME_USER_RE.sub("~", cleaned)
    cleaned = " ".join(cleaned.split())
    if len(cleaned) > max_len:
        return f"{cleaned[: max_len - 3].rstrip()}..."
    return cleaned


def build_payload(exclude_ids: set[str] | None = None) -> dict:
    raw = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    raw_nodes: dict = raw.get("nodes", {})
    raw_edges: list = raw.get("edges", [])

    local_excl, redact_pats = load_local_exclude_config()
    cat_index_by_name = {item["name"]: idx for idx, item in enumerate(CATEGORY_STYLES)}
    fallback_cat = len(CATEGORY_STYLES) - 1

    excluded = (exclude_ids or set()) | local_excl
    sorted_ids = [nid for nid in sorted(raw_nodes.keys()) if nid not in excluded]
    id_to_idx = {node_id: idx for idx, node_id in enumerate(sorted_ids)}

    nodes = []
    cat_counts = [0] * len(CATEGORY_STYLES)

    for node_id in sorted_ids:
        entry = raw_nodes[node_id]
        cat_idx = cat_index_by_name.get(entry.get("category", ""), fallback_cat)
        cat_counts[cat_idx] += 1
        mode = "c" if entry.get("read_mode") == "card" else "f"
        card_text = sanitize_text(entry.get("card", ""), 260, redact_pats) if mode == "c" else ""
        nodes.append(
            {
                "id": node_id,
                "c": cat_idx,
                "s": entry.get("source", "global"),
                "m": mode,
                "k": entry.get("kind", "skill"),
                "man": 1 if entry.get("manual_only") else 0,
                "lc": int(entry.get("line_count", 0) or 0),
                "d": sanitize_text(entry.get("description", ""), 460, redact_pats),
                "card": card_text,
            }
        )

    categories = [
        {
            "id": idx,
            "name": cat["name"],
            "short": cat["short"],
            "dark": cat["dark"],
            "light": cat["light"],
            "count": cat_counts[idx],
        }
        for idx, cat in enumerate(CATEGORY_STYLES)
    ]

    edges = []
    for edge in raw_edges:
        src = id_to_idx.get(edge.get("from"))
        dst = id_to_idx.get(edge.get("to"))
        if src is None or dst is None or src == dst:
            continue
        etype = EDGE_TYPE_MAP.get(edge.get("type", "references"), 0)
        weight = int(edge.get("weight", 10) or 10)
        edges.append([src, dst, etype, weight])

    signals = []
    for label, keywords, boosted_skills, _boosted_agents in DOMAIN_SIGNALS:
        skill_indices = [id_to_idx[name] for name in boosted_skills if name in id_to_idx]
        if not keywords:
            continue
        signals.append(
            {
                "l": label,
                "kw": list(keywords),
                "sk": skill_indices,
            }
        )

    return {
        "generated_at": raw.get("generated_at", ""),
        "counts": raw.get("counts", {}),
        "categories": categories,
        "nodes": nodes,
        "edges": edges,
        "signals": signals,
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com data:; img-src 'self' data: blob:; connect-src 'none'; base-uri 'none'; form-action 'none';" />
  <title>Master Router 3D - Grafo Interativo de Skills</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Instrument+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg-canvas: #F4F2EC;
      --bg-panel: #FAF9F5;
      --bg-subtle: #EFECE4;
      --bg-input: #FFFFFF;
      --border: #E3DFD6;
      --border-strong: #CCC6B8;
      --text-main: #161614;
      --text-muted: #5C5952;
      --text-dim: #8A867C;
      --accent: #1F4E9E;
      --accent-hover: #183D7C;
      --accent-soft: rgba(31, 78, 158, 0.09);
      --accent-ink: #FAF9F5;
      --card-badge: #1F4E9E;
      --full-badge: #2B6D43;
      --danger: #B83B2E;
      --toolbar-glass: rgba(250, 249, 245, 0.84);
      --label-bg: rgba(250, 249, 245, 0.94);
      --label-border: rgba(204, 198, 184, 0.92);
      --shadow-drawer: 0 12px 34px rgba(22, 22, 20, 0.11);
      --shadow-float: 0 4px 16px rgba(22, 22, 20, 0.08);
      --font-sans: "Instrument Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      --font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }

    html[data-theme="dark"] {
      --bg-canvas: #121211;
      --bg-panel: #181816;
      --bg-subtle: #20201D;
      --bg-input: #141412;
      --border: #292825;
      --border-strong: #3C3A35;
      --text-main: #ECEAE4;
      --text-muted: #9C988F;
      --text-dim: #6E6A63;
      --accent: #7BA4EB;
      --accent-hover: #96B9F2;
      --accent-soft: rgba(123, 164, 235, 0.14);
      --accent-ink: #121211;
      --card-badge: #7BA4EB;
      --full-badge: #6BB786;
      --danger: #E8766A;
      --toolbar-glass: rgba(24, 24, 22, 0.84);
      --label-bg: rgba(24, 24, 22, 0.92);
      --label-border: rgba(60, 58, 53, 0.92);
      --shadow-drawer: 0 14px 38px rgba(0, 0, 0, 0.42);
      --shadow-float: 0 4px 16px rgba(0, 0, 0, 0.28);
    }

    * {
      box-sizing: border-box;
    }

    html, body {
      margin: 0;
      padding: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: var(--bg-canvas);
      color: var(--text-main);
      font-family: var(--font-sans);
      font-size: 13px;
      line-height: 1.45;
      -webkit-font-smoothing: antialiased;
    }

    button, input, textarea {
      font-family: inherit;
      font-size: inherit;
      color: inherit;
    }

    .app {
      position: relative;
      width: 100%;
      height: 100%;
      display: flex;
      overflow: hidden;
    }

    .stage {
      position: relative;
      flex: 1 1 auto;
      min-width: 0;
      height: 100%;
      background: var(--bg-canvas);
      overflow: hidden;
    }

    canvas#graph-canvas {
      display: block;
      width: 100%;
      height: 100%;
      cursor: grab;
      touch-action: none;
    }

    canvas#graph-canvas.dragging {
      cursor: grabbing;
    }

    canvas#graph-canvas.hovering {
      cursor: pointer;
    }

    canvas#label-canvas {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 10;
    }

    /* Editorial Left Sidebar */
    .sidebar {
      width: 312px;
      flex: 0 0 312px;
      height: 100%;
      background: var(--bg-panel);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      z-index: 20;
      transition: transform 180ms ease, margin-left 180ms ease;
    }

    body.showcase .sidebar {
      margin-left: -312px;
      pointer-events: none;
    }

    .brand-head {
      padding: 16px 16px 14px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 10px;
    }

    .eyebrow {
      font-family: var(--font-mono);
      font-size: 10px;
      font-weight: 500;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 3px;
    }

    .brand-title {
      font-size: 17px;
      font-weight: 700;
      letter-spacing: -0.025em;
      margin: 0;
      line-height: 1.2;
    }

    .metrics-line {
      margin-top: 5px;
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--text-muted);
      font-variant-numeric: tabular-nums;
    }

    .sidebar-scroll {
      flex: 1 1 auto;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
    }

    .sidebar-scroll::-webkit-scrollbar,
    .inspector-body::-webkit-scrollbar,
    .route-chips::-webkit-scrollbar {
      width: 5px;
    }

    .sidebar-scroll::-webkit-scrollbar-thumb,
    .inspector-body::-webkit-scrollbar-thumb,
    .route-chips::-webkit-scrollbar-thumb {
      background: var(--border-strong);
      border-radius: 3px;
    }

    .section-block {
      padding: 14px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 9px;
    }

    .section-block:last-child {
      border-bottom: 0;
    }

    .section-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }

    .section-label {
      font-family: var(--font-mono);
      font-size: 10px;
      font-weight: 600;
      letter-spacing: 0.07em;
      text-transform: uppercase;
      color: var(--text-muted);
    }

    .text-input {
      width: 100%;
      background: var(--bg-input);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 7px 10px;
      font-size: 12.5px;
      color: var(--text-main);
      outline: none;
      transition: border-color 140ms ease;
    }

    .text-input:focus {
      border-color: var(--accent);
    }

    .text-input::placeholder {
      color: var(--text-dim);
    }

    .btn-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }

    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 5px;
      padding: 6px 10px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: var(--bg-panel);
      color: var(--text-main);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 140ms ease, border-color 140ms ease, color 140ms ease;
      white-space: nowrap;
    }

    .btn:hover {
      border-color: var(--border-strong);
      background: var(--bg-subtle);
    }

    .btn.is-active {
      border-color: var(--accent);
      color: var(--accent);
      background: var(--accent-soft);
    }

    .btn:focus-visible,
    .preset-btn:focus-visible,
    .seg-btn:focus-visible,
    .cat-row:focus-visible,
    .skill-chip:focus-visible,
    .neighbor-btn:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 1px;
    }

    .btn-primary {
      background: var(--accent);
      border-color: var(--accent);
      color: var(--accent-ink);
      font-weight: 600;
    }

    .btn-primary:hover {
      background: var(--accent-hover);
      border-color: var(--accent-hover);
      color: var(--accent-ink);
    }

    .btn-sm {
      padding: 4px 8px;
      font-size: 11px;
    }

    .preset-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 5px;
    }

    .preset-btn {
      text-align: left;
      padding: 5px 8px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: var(--bg-input);
      color: var(--text-muted);
      font-size: 11px;
      cursor: pointer;
      transition: border-color 140ms ease, color 140ms ease, background-color 140ms ease;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .preset-btn:hover {
      color: var(--text-main);
      border-color: var(--accent);
      background: var(--bg-subtle);
    }

    .segmented {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 2px;
      background: var(--bg-subtle);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 2px;
    }

    .seg-btn {
      border: 0;
      background: transparent;
      color: var(--text-muted);
      border-radius: 3px;
      padding: 5px 4px;
      font-size: 11px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 140ms ease, color 140ms ease;
      text-align: center;
    }

    .seg-btn.active {
      background: var(--bg-panel);
      color: var(--text-main);
      box-shadow: 0 1px 2px rgba(22, 22, 20, 0.08);
    }

    .edge-toggles {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .edge-toggle {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 5px 8px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: var(--bg-input);
      cursor: pointer;
      font-size: 11.5px;
      user-select: none;
    }

    .edge-toggle:hover {
      border-color: var(--border-strong);
    }

    .edge-toggle-left {
      display: flex;
      align-items: center;
      gap: 8px;
      font-family: var(--font-mono);
      font-size: 11px;
    }

    .edge-swatch {
      width: 18px;
      height: 2px;
      display: inline-block;
    }

    .edge-swatch.dashed {
      background: repeating-linear-gradient(
        90deg,
        var(--danger) 0 4px,
        transparent 4px 7px
      );
    }

    /* Route Simulation Output */
    .route-box {
      border-top: 1px solid var(--border);
      padding-top: 9px;
      display: flex;
      flex-direction: column;
      gap: 7px;
    }

    .route-box[hidden] {
      display: none;
    }

    .route-summary {
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--text-main);
      line-height: 1.4;
    }

    .route-chips {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      max-height: 120px;
      overflow-y: auto;
    }

    .skill-chip {
      border: 1px solid var(--border);
      background: var(--bg-input);
      color: var(--text-main);
      border-radius: 4px;
      padding: 3px 6px;
      font-family: var(--font-mono);
      font-size: 10.5px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: border-color 140ms ease, color 140ms ease;
    }

    .skill-chip:hover {
      border-color: var(--accent);
      color: var(--accent);
    }

    .mode-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      display: inline-block;
    }

    /* Domain Legend */
    .cat-list {
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .cat-row {
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 5px 7px;
      border-radius: 4px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-main);
      text-align: left;
      cursor: pointer;
      transition: background-color 140ms ease, border-color 140ms ease, opacity 140ms ease;
    }

    .cat-row:hover {
      background: var(--bg-subtle);
    }

    .cat-row.active {
      background: var(--bg-input);
      border-color: var(--accent);
    }

    .cat-row.dimmed {
      opacity: 0.42;
    }

    .cat-left {
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }

    .cat-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      flex: 0 0 8px;
    }

    .cat-name {
      font-size: 12px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .cat-count {
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--text-muted);
      font-variant-numeric: tabular-nums;
      flex: 0 0 auto;
    }

    /* Right Inspector Drawer (only elevated panel) */
    .inspector {
      position: absolute;
      top: 14px;
      right: 14px;
      bottom: 66px;
      width: 336px;
      max-width: calc(100% - 28px);
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 6px;
      box-shadow: var(--shadow-drawer);
      display: flex;
      flex-direction: column;
      z-index: 25;
      transform: translateX(0);
      transition: opacity 150ms ease, transform 150ms ease;
    }

    .inspector.hidden {
      opacity: 0;
      pointer-events: none;
      transform: translateX(14px);
    }

    .inspector-head {
      padding: 13px 14px 11px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 10px;
    }

    .inspector-title {
      font-family: var(--font-mono);
      font-size: 13.5px;
      font-weight: 600;
      margin: 0;
      word-break: break-word;
    }

    .inspector-sub {
      margin-top: 6px;
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
    }

    .badge {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 2px 6px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: var(--bg-subtle);
      font-family: var(--font-mono);
      font-size: 10px;
      color: var(--text-muted);
    }

    .badge.card-mode {
      border-color: var(--card-badge);
      color: var(--card-badge);
      background: var(--accent-soft);
    }

    .badge.full-mode {
      border-color: var(--full-badge);
      color: var(--full-badge);
    }

    .inspector-body {
      flex: 1 1 auto;
      overflow-y: auto;
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .kv-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 6px;
    }

    .kv-box {
      background: var(--bg-subtle);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 7px 9px;
    }

    .kv-label {
      font-family: var(--font-mono);
      font-size: 10px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-dim);
    }

    .kv-val {
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-weight: 600;
      margin-top: 2px;
      word-break: break-word;
    }

    .desc-box {
      font-size: 12.5px;
      color: var(--text-main);
      background: var(--bg-input);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 9px 10px;
    }

    .card-rules-box {
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--text-main);
      background: var(--accent-soft);
      border: 1px solid var(--accent);
      border-radius: 4px;
      padding: 9px 10px;
      line-height: 1.45;
    }

    .neighbor-list {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .neighbor-btn {
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 6px 9px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: var(--bg-input);
      color: var(--text-main);
      font-family: var(--font-mono);
      font-size: 11px;
      text-align: left;
      cursor: pointer;
      transition: border-color 140ms ease, background-color 140ms ease;
    }

    .neighbor-btn:hover {
      border-color: var(--accent);
      background: var(--bg-subtle);
    }

    .neighbor-rel {
      font-size: 10px;
      color: var(--text-muted);
      flex: 0 0 auto;
    }

    /* Single compact translucent control bar (only glass surface) */
    .floating-toolbar {
      position: absolute;
      right: 14px;
      bottom: 14px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px;
      background: var(--toolbar-glass);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border: 1px solid var(--border-strong);
      border-radius: 6px;
      padding: 4px;
      box-shadow: var(--shadow-float);
      z-index: 22;
    }

    .floating-badge {
      position: absolute;
      top: 14px;
      left: 14px;
      display: none;
      align-items: center;
      gap: 10px;
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 8px 12px;
      box-shadow: var(--shadow-float);
      z-index: 22;
    }

    body.showcase .floating-badge {
      display: flex;
    }

    .mobile-toggle {
      position: absolute;
      top: 14px;
      left: 14px;
      display: none;
      z-index: 24;
      box-shadow: var(--shadow-float);
    }

    .tooltip {
      position: absolute;
      pointer-events: none;
      z-index: 30;
      background: var(--bg-panel);
      border: 1px solid var(--border-strong);
      border-radius: 4px;
      padding: 6px 9px;
      box-shadow: var(--shadow-float);
      max-width: 264px;
      display: none;
    }

    .tooltip-title {
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-weight: 600;
    }

    .tooltip-meta {
      margin-top: 2px;
      font-size: 11px;
      color: var(--text-muted);
    }

    .legend-key {
      position: absolute;
      left: 14px;
      bottom: 14px;
      display: flex;
      align-items: center;
      gap: 12px;
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 6px 10px;
      font-family: var(--font-mono);
      font-size: 10.5px;
      color: var(--text-muted);
      z-index: 18;
    }

    .key-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }

    .dot-card {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--card-badge);
      box-shadow: 0 0 0 1.5px var(--bg-panel), 0 0 0 3px var(--card-badge);
    }

    .dot-full {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--full-badge);
    }

    .webgl-fallback {
      position: absolute;
      inset: 0;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 24px;
      background: var(--bg-canvas);
      z-index: 40;
    }

    .webgl-fallback.visible {
      display: flex;
    }

    .webgl-fallback-card {
      max-width: 440px;
      background: var(--bg-panel);
      border: 1px solid var(--border-strong);
      border-radius: 6px;
      padding: 18px 20px;
      box-shadow: var(--shadow-drawer);
    }

    .webgl-fallback-title {
      font-size: 15px;
      font-weight: 700;
      margin: 0 0 6px;
    }

    .webgl-fallback-msg {
      margin: 0;
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--text-muted);
    }

    @media (max-width: 860px) {
      .sidebar {
        position: absolute;
        top: 0;
        left: 0;
        bottom: 0;
        width: min(88vw, 312px);
        transform: translateX(-105%);
        box-shadow: var(--shadow-drawer);
      }

      body.mobile-open .sidebar {
        transform: translateX(0);
      }

      .mobile-toggle {
        display: inline-flex;
      }

      body.showcase .mobile-toggle {
        display: none;
      }

      .legend-key {
        display: none;
      }

      .legend-hint {
        display: none;
      }

      .floating-toolbar {
        left: 14px;
        right: 14px;
        justify-content: center;
      }
    }

    @media (max-width: 1420px) {
      body:not(.showcase) .legend-hint {
        display: none;
      }
    }
  </style>
  <script type="importmap">
    {
      "imports": {
        "three": "https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.js",
        "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/"
      }
    }
  </script>
</head>
<body>
  <div class="app">
    <aside class="sidebar" id="sidebar" aria-label="Controles e filtros do grafo">
      <div class="brand-head">
        <div>
          <div class="eyebrow">3D Skill Cartography</div>
          <h1 class="brand-title">Master Router</h1>
          <div class="metrics-line" id="metrics-line"></div>
        </div>
        <button type="button" class="btn btn-sm" id="btn-theme-side" title="Alternar tema (T)">Tema</button>
      </div>

      <div class="sidebar-scroll">
        <section class="section-block">
          <div class="section-head">
            <span class="section-label">Testar roteamento</span>
            <button type="button" class="btn btn-sm" id="btn-clear-route">Limpar</button>
          </div>
          <input
            id="route-input"
            class="text-input"
            type="text"
            placeholder="Descreva a tarefa (ex: roblox audio ui)"
          />
          <div class="preset-grid">
            <button type="button" class="preset-btn" data-prompt="jogo no roblox com audio, datastore, fisica e ui">Roblox + audio + UI</button>
            <button type="button" class="preset-btn" data-prompt="landing page limpa responsiva em react com design">Landing page limpa</button>
            <button type="button" class="preset-btn" data-prompt="criar api python fastapi com validacao e testes pytest">API Python + testes</button>
            <button type="button" class="preset-btn" data-prompt="instalar nova ferramenta do github no catalogo">Adicionar nova skill</button>
          </div>
          <div class="route-box" id="route-box" hidden>
            <div class="route-summary" id="route-summary"></div>
            <div class="route-chips" id="route-chips"></div>
          </div>
        </section>

        <section class="section-block">
          <div class="section-head">
            <span class="section-label">Busca e filtros</span>
            <span class="cat-count" id="visible-count"></span>
          </div>
          <input
            id="search-input"
            class="text-input"
            type="text"
            placeholder="Buscar skill ou dominio (/)"
          />
          <div class="segmented" role="group" aria-label="Modo de leitura">
            <button type="button" class="seg-btn active" data-mode="all">Todos</button>
            <button type="button" class="seg-btn" data-mode="c">[card]</button>
            <button type="button" class="seg-btn" data-mode="f">[full-read]</button>
            <button type="button" class="seg-btn" data-mode="conn">Conectados</button>
          </div>
          <div class="edge-toggles">
            <label class="edge-toggle">
              <span class="edge-toggle-left">
                <span class="edge-swatch" style="background: var(--accent);"></span>
                composes_with
              </span>
              <input type="checkbox" id="chk-comp" checked />
            </label>
            <label class="edge-toggle">
              <span class="edge-toggle-left">
                <span class="edge-swatch" style="background: var(--text-dim);"></span>
                references
              </span>
              <input type="checkbox" id="chk-ref" checked />
            </label>
            <label class="edge-toggle">
              <span class="edge-toggle-left">
                <span class="edge-swatch dashed"></span>
                supersedes
              </span>
              <input type="checkbox" id="chk-sup" checked />
            </label>
          </div>
        </section>

        <section class="section-block">
          <div class="section-head">
            <span class="section-label">Dominios (clique para isolar)</span>
            <button type="button" class="btn btn-sm" id="btn-reset-cats">Todos</button>
          </div>
          <div class="cat-list" id="cat-list"></div>
        </section>
      </div>
    </aside>

    <main class="stage">
      <button type="button" class="btn mobile-toggle" id="btn-mobile-menu">Filtros</button>

      <div class="floating-badge" id="showcase-badge">
        <div>
          <div class="eyebrow" style="margin-bottom:0;">Master Router 3D</div>
          <div class="metrics-line" id="showcase-metrics" style="margin-top:1px;"></div>
        </div>
        <button type="button" class="btn btn-sm" id="btn-exit-showcase">Painel (F)</button>
      </div>

      <canvas id="graph-canvas"></canvas>
      <canvas id="label-canvas"></canvas>

      <div class="legend-key" aria-label="Legenda visual dos nos">
        <span class="key-item"><span class="dot-card"></span>[card] anel</span>
        <span class="key-item"><span class="dot-full"></span>[full-read] esfera</span>
        <span class="key-item legend-hint" style="color:var(--text-dim);">Arraste: orbitar | Scroll: zoom | Direito: pan</span>
      </div>

      <div class="floating-toolbar" role="toolbar" aria-label="Controles de visualizacao 3D">
        <button type="button" class="btn btn-sm" id="btn-zoom-in" title="Aproximar camera">+</button>
        <button type="button" class="btn btn-sm" id="btn-zoom-out" title="Afastar camera">-</button>
        <button type="button" class="btn btn-sm" id="btn-fit" title="Enquadrar tudo (0)">Enquadrar</button>
        <button type="button" class="btn btn-sm" id="btn-labels" title="Alternar rotulos (L)">Rotulos: Smart</button>
        <button type="button" class="btn btn-sm" id="btn-orbit" title="Alternar auto-orbita (R)">Orbita</button>
        <button type="button" class="btn btn-sm" id="btn-theme" title="Alternar tema (T)">Tema</button>
        <button type="button" class="btn btn-sm" id="btn-showcase" title="Modo limpo para print (F)">Showcase</button>
        <button type="button" class="btn btn-sm btn-primary" id="btn-export" title="Baixar PNG em alta resolucao">Exportar PNG</button>
      </div>

      <div class="tooltip" id="tooltip">
        <div class="tooltip-title" id="tooltip-title"></div>
        <div class="tooltip-meta" id="tooltip-meta"></div>
      </div>

      <aside class="inspector hidden" id="inspector" aria-label="Detalhes da skill">
        <div class="inspector-head">
          <div>
            <h2 class="inspector-title" id="insp-title"></h2>
            <div class="inspector-sub" id="insp-badges"></div>
          </div>
          <button type="button" class="btn btn-sm" id="btn-close-insp" title="Fechar (Esc)">Fechar</button>
        </div>
        <div class="inspector-body" id="insp-body"></div>
      </aside>

      <div class="webgl-fallback" id="webgl-fallback" role="alert">
        <div class="webgl-fallback-card">
          <h2 class="webgl-fallback-title">Cena 3D indisponivel neste ambiente</h2>
          <p class="webgl-fallback-msg" id="webgl-fallback-msg"></p>
        </div>
      </div>
    </main>
  </div>

  <script id="graph-data" type="application/json">__GRAPH_DATA_JSON__</script>

  <script type="module">
    const GRAPH_DATA = JSON.parse(document.getElementById("graph-data").textContent || "{}");

    function showWebglFallback(err) {
      const box = document.getElementById("webgl-fallback");
      const msg = document.getElementById("webgl-fallback-msg");
      if (msg) {
        msg.textContent = err && err.message ? String(err.message) : "Falha ao carregar WebGL ou modulo Three.js.";
      }
      if (box) box.classList.add("visible");
    }

    function el(tag, attrs, children) {
      const node = document.createElement(tag);
      if (attrs) {
        for (const key of Object.keys(attrs)) {
          if (key === "className") {
            node.className = attrs[key];
          } else if (key === "text") {
            node.textContent = attrs[key];
          } else if (key === "style") {
            node.setAttribute("style", attrs[key]);
          } else {
            node.setAttribute(key, attrs[key]);
          }
        }
      }
      if (children) {
        for (const child of children) {
          if (typeof child === "string") {
            node.appendChild(document.createTextNode(child));
          } else if (child) {
            node.appendChild(child);
          }
        }
      }
      return node;
    }

    function clearChildren(parent) {
      while (parent.firstChild) {
        parent.removeChild(parent.firstChild);
      }
    }

    function normalizeStr(text) {
      return (text || "")
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "");
    }

    async function boot() {
      const THREE = await import("three");
      const { OrbitControls } = await import("three/addons/controls/OrbitControls.js");
      const { RoomEnvironment } = await import("three/addons/environments/RoomEnvironment.js");

      const nodes = GRAPH_DATA.nodes || [];
      const edges = GRAPH_DATA.edges || [];
      const categories = GRAPH_DATA.categories || [];
      const N = nodes.length;

      const outEdges = Array.from({ length: N }, () => []);
      const inEdges = Array.from({ length: N }, () => []);
      const deg = new Int32Array(N);
      const idToIndex = new Map();

      for (let i = 0; i < N; i++) {
        idToIndex.set(nodes[i].id, i);
        nodes[i]._idx = i;
        nodes[i]._norm = normalizeStr(nodes[i].id + " " + nodes[i].d + " " + nodes[i].s);
      }

      for (let i = 0; i < edges.length; i++) {
        const [from, to, type, weight] = edges[i];
        outEdges[from].push({ idx: to, type, weight });
        inEdges[to].push({ idx: from, type, weight });
        deg[from]++;
        deg[to]++;
      }

      // Deterministic 3D spherical constellation layout
      const catCount = categories.length;
      const goldenAngle = Math.PI * (3 - Math.sqrt(5));
      const clusterCenters = categories.map((_, idx) => {
        const yUnit = 1 - ((idx + 0.5) / catCount) * 2;
        const rXZ = Math.sqrt(Math.max(0, 1 - yUnit * yUnit));
        const theta = idx * goldenAngle;
        return {
          x: Math.cos(theta) * rXZ * 320,
          y: yUnit * 320 * 0.78,
          z: Math.sin(theta) * rXZ * 320,
        };
      });

      const byCat = Array.from({ length: catCount }, () => []);
      for (let i = 0; i < N; i++) {
        byCat[nodes[i].c].push(i);
      }

      const posX = new Float64Array(N);
      const posY = new Float64Array(N);
      const posZ = new Float64Array(N);
      const anchorX = new Float64Array(N);
      const anchorY = new Float64Array(N);
      const anchorZ = new Float64Array(N);
      const radiusArr = new Float64Array(N);

      const masterIdx = idToIndex.has("master-router") ? idToIndex.get("master-router") : -1;

      for (let c = 0; c < catCount; c++) {
        const list = byCat[c];
        list.sort((a, b) => deg[b] - deg[a] || nodes[a].id.localeCompare(nodes[b].id));
        const cc = clusterCenters[c];
        const centerLen = Math.hypot(cc.x, cc.y, cc.z) || 1;
        const inX = -cc.x / centerLen;
        const inY = -cc.y / centerLen;
        const inZ = -cc.z / centerLen;
        const localTotal = Math.max(1, list.length);

        for (let rank = 0; rank < list.length; rank++) {
          const i = list[rank];
          if (i === masterIdx) {
            posX[i] = 0;
            posY[i] = 0;
            posZ[i] = 0;
            anchorX[i] = 0;
            anchorY[i] = 0;
            anchorZ[i] = 0;
            radiusArr[i] = 10.5;
            continue;
          }
          const yU = 1 - ((rank + 0.5) / localTotal) * 2;
          const rPlane = Math.sqrt(Math.max(0, 1 - yU * yU));
          const phi = rank * goldenAngle;
          const spread = 20 + 14.5 * Math.pow(rank, 0.48);
          const hubBias = deg[i] > 0 ? Math.min(48, deg[i] * 7) : 0;

          const x = cc.x + Math.cos(phi) * rPlane * spread + inX * hubBias;
          const y = cc.y + yU * spread + inY * hubBias;
          const z = cc.z + Math.sin(phi) * rPlane * spread + inZ * hubBias;

          posX[i] = x;
          posY[i] = y;
          posZ[i] = z;
          anchorX[i] = x;
          anchorY[i] = y;
          anchorZ[i] = z;
          radiusArr[i] = 3.4 + Math.min(6.4, Math.sqrt(deg[i]) * 1.65);
        }
      }

      // Deterministic 3D spatial-hash + edge-spring relaxation
      const dispX = new Float64Array(N);
      const dispY = new Float64Array(N);
      const dispZ = new Float64Array(N);
      const cellSize = 36;

      for (let step = 0; step < 65; step++) {
        dispX.fill(0);
        dispY.fill(0);
        dispZ.fill(0);

        const grid = new Map();
        for (let i = 0; i < N; i++) {
          const gx = Math.floor(posX[i] / cellSize);
          const gy = Math.floor(posY[i] / cellSize);
          const gz = Math.floor(posZ[i] / cellSize);
          const key = `${gx},${gy},${gz}`;
          let bucket = grid.get(key);
          if (!bucket) {
            bucket = [];
            grid.set(key, bucket);
          }
          bucket.push(i);
        }

        for (let i = 0; i < N; i++) {
          const gx = Math.floor(posX[i] / cellSize);
          const gy = Math.floor(posY[i] / cellSize);
          const gz = Math.floor(posZ[i] / cellSize);
          for (let ox = -1; ox <= 1; ox++) {
            for (let oy = -1; oy <= 1; oy++) {
              for (let oz = -1; oz <= 1; oz++) {
                const bucket = grid.get(`${gx + ox},${gy + oy},${gz + oz}`);
                if (!bucket) continue;
                for (let b = 0; b < bucket.length; b++) {
                  const j = bucket[b];
                  if (j <= i) continue;
                  const dx = posX[i] - posX[j];
                  const dy = posY[i] - posY[j];
                  const dz = posZ[i] - posZ[j];
                  const distSq = dx * dx + dy * dy + dz * dz;
                  const minDist = radiusArr[i] + radiusArr[j] + 11;
                  if (distSq < minDist * minDist) {
                    const dist = Math.sqrt(distSq) || 0.01;
                    const push = ((minDist - dist) / dist) * 0.42;
                    const px = dx * push;
                    const py = dy * push;
                    const pz = dz * push;
                    dispX[i] += px;
                    dispY[i] += py;
                    dispZ[i] += pz;
                    dispX[j] -= px;
                    dispY[j] -= py;
                    dispZ[j] -= pz;
                  }
                }
              }
            }
          }
        }

        for (let e = 0; e < edges.length; e++) {
          const [u, v, type] = edges[e];
          const sameCat = nodes[u].c === nodes[v].c;
          const strength = type === 1 ? 0.036 : sameCat ? 0.018 : 0.003;
          const targetLen = sameCat ? 56 : 215;
          const dx = posX[v] - posX[u];
          const dy = posY[v] - posY[u];
          const dz = posZ[v] - posZ[u];
          const dist = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
          const delta = ((dist - targetLen) / dist) * strength;
          dispX[u] += dx * delta;
          dispY[u] += dy * delta;
          dispZ[u] += dz * delta;
          dispX[v] -= dx * delta;
          dispY[v] -= dy * delta;
          dispZ[v] -= dz * delta;
        }

        for (let i = 0; i < N; i++) {
          if (i === masterIdx) continue;
          dispX[i] += (anchorX[i] - posX[i]) * 0.14;
          dispY[i] += (anchorY[i] - posY[i]) * 0.14;
          dispZ[i] += (anchorZ[i] - posZ[i]) * 0.14;
          posX[i] += Math.max(-16, Math.min(16, dispX[i]));
          posY[i] += Math.max(-16, Math.min(16, dispY[i]));
          posZ[i] += Math.max(-16, Math.min(16, dispZ[i]));
        }
      }

      // Cluster centroids for 3D labels and camera framing
      const clusterMeta = [];
      for (let c = 0; c < catCount; c++) {
        const list = byCat[c];
        let sx = 0;
        let sy = 0;
        let sz = 0;
        let count = 0;
        for (const i of list) {
          if (i === masterIdx) continue;
          sx += posX[i];
          sy += posY[i];
          sz += posZ[i];
          count++;
        }
        const cx = count ? sx / count : clusterCenters[c].x;
        const cy = count ? sy / count : clusterCenters[c].y;
        const cz = count ? sz / count : clusterCenters[c].z;
        let maxR = 64;
        for (const i of list) {
          if (i === masterIdx) continue;
          const d = Math.hypot(posX[i] - cx, posY[i] - cy, posZ[i] - cz) + 18;
          if (d > maxR) maxR = d;
        }
        clusterMeta.push({ c, cx, cy, cz, r: maxR });
      }

      const landmarks = new Set([
        "master-router",
        "add-new-stuff",
        "karpathy-guidelines",
        "verification-before-completion",
        "code-review",
        "antislop",
        "roblox-game",
        "godot-pro-stack",
        "ffmpeg-skill",
        "graphify",
        "security-audit",
        "systematic-debugging",
      ]);

      const state = {
        theme: "light",
        modeFilter: "all",
        activeCat: -1,
        search: "",
        showEdge: { 0: true, 1: true, 2: true },
        labelsMode: "smart",
        autoRotate: false,
        hovered: -1,
        selected: -1,
        routeActive: null,
      };

      const prefersReducedMotion =
        window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      const glCanvas = document.getElementById("graph-canvas");
      const labelCanvas = document.getElementById("label-canvas");
      const labelCtx = labelCanvas.getContext("2d");

      let viewW = 800;
      let viewH = 600;
      let dpr = Math.min(window.devicePixelRatio || 1, 1.5);

      const renderer = new THREE.WebGLRenderer({
        canvas: glCanvas,
        antialias: true,
        alpha: false,
        powerPreference: "high-performance",
        preserveDrawingBuffer: true,
      });
      renderer.setPixelRatio(dpr);
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.02;

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(46, 1, 1, 4800);
      camera.position.set(0, 190, 880);

      const controls = new OrbitControls(camera, glCanvas);
      controls.enableDamping = true;
      controls.dampingFactor = 0.065;
      controls.rotateSpeed = 0.65;
      controls.zoomSpeed = 0.85;
      controls.panSpeed = 0.7;
      controls.minDistance = 75;
      controls.maxDistance = 1700;
      controls.autoRotate = false;
      controls.autoRotateSpeed = 0.45;

      const pmrem = new THREE.PMREMGenerator(renderer);
      const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
      scene.environment = envTex;
      scene.environmentIntensity = 0.72;
      pmrem.dispose();

      const hemiLight = new THREE.HemisphereLight(0xfefcf6, 0xd4cfc2, 1.05);
      const keyLight = new THREE.DirectionalLight(0xfffdf8, 2.1);
      keyLight.position.set(360, 480, 420);
      const rimLight = new THREE.DirectionalLight(0xdbe8ff, 0.78);
      rimLight.position.set(-380, -180, -340);
      scene.add(hemiLight, keyLight, rimLight);

      // Minimal equatorial reference ring
      const eqPts = [];
      for (let s = 0; s < 120; s++) {
        const a = (s / 120) * Math.PI * 2;
        eqPts.push(new THREE.Vector3(Math.cos(a) * 330, 0, Math.sin(a) * 330));
      }
      const eqGeo = new THREE.BufferGeometry().setFromPoints(eqPts);
      const eqMat = new THREE.LineBasicMaterial({ color: 0x161614, transparent: true, opacity: 0.08 });
      const eqRing = new THREE.LineLoop(eqGeo, eqMat);
      scene.add(eqRing);

      // Split nodes cleanly between [full-read] and [card]
      const fullSlotToNode = [];
      const cardSlotToNode = [];
      const nodeToSlot = new Int32Array(N);
      const nodeKind = new Uint8Array(N); // 0 = full, 1 = card

      for (let i = 0; i < N; i++) {
        if (nodes[i].m === "c") {
          nodeKind[i] = 1;
          nodeToSlot[i] = cardSlotToNode.length;
          cardSlotToNode.push(i);
        } else {
          nodeKind[i] = 0;
          nodeToSlot[i] = fullSlotToNode.length;
          fullSlotToNode.push(i);
        }
      }

      const fullGeo = new THREE.SphereGeometry(1, 24, 16);
      const fullMat = new THREE.MeshStandardMaterial({
        color: 0xffffff,
        roughness: 0.44,
        metalness: 0.05,
      });
      const fullMesh = new THREE.InstancedMesh(fullGeo, fullMat, Math.max(1, fullSlotToNode.length));
      fullMesh.count = fullSlotToNode.length;
      fullMesh.frustumCulled = false;

      const cardGeo = new THREE.SphereGeometry(1, 22, 14);
      const cardMat = new THREE.MeshStandardMaterial({
        color: 0xffffff,
        roughness: 0.36,
        metalness: 0.08,
      });
      const cardMesh = new THREE.InstancedMesh(cardGeo, cardMat, Math.max(1, cardSlotToNode.length));
      cardMesh.count = cardSlotToNode.length;
      cardMesh.frustumCulled = false;

      const cardRingGeo = new THREE.TorusGeometry(1.42, 0.11, 10, 28);
      const cardRingMat = new THREE.MeshStandardMaterial({
        color: 0xffffff,
        roughness: 0.30,
        metalness: 0.22,
      });
      const cardRingMesh = new THREE.InstancedMesh(cardRingGeo, cardRingMat, Math.max(1, cardSlotToNode.length));
      cardRingMesh.count = cardSlotToNode.length;
      cardRingMesh.frustumCulled = false;

      scene.add(fullMesh, cardMesh, cardRingMesh);

      // Permanent architectural collar for center master-router node
      let masterCollar = null;
      if (masterIdx !== -1) {
        const mcGeo = new THREE.TorusGeometry(radiusArr[masterIdx] * 1.48, 0.42, 10, 48);
        const mcMat = new THREE.MeshBasicMaterial({ color: 0x1F4E9E, transparent: true, opacity: 0.75 });
        masterCollar = new THREE.Mesh(mcGeo, mcMat);
        masterCollar.position.set(posX[masterIdx], posY[masterIdx], posZ[masterIdx]);
        scene.add(masterCollar);
      }

      // Billboard focus gimbal ring for hovered/selected node
      const gimbalGeo = new THREE.TorusGeometry(1, 0.055, 12, 48);
      const gimbalMat = new THREE.MeshBasicMaterial({ color: 0x1F4E9E, transparent: true, opacity: 0.92 });
      const gimbalMesh = new THREE.Mesh(gimbalGeo, gimbalMat);
      gimbalMesh.visible = false;
      scene.add(gimbalMesh);

      // Precompute 10-segment 3D quadratic Bezier polyline data for each edge
      const EDGE_SEGS = 10;
      const edgeCurves = edges.map(([u, v, type]) => {
        const p0x = posX[u], p0y = posY[u], p0z = posZ[u];
        const p2x = posX[v], p2y = posY[v], p2z = posZ[v];
        const dx = p2x - p0x;
        const dy = p2y - p0y;
        const dz = p2z - p0z;
        const dist = Math.hypot(dx, dy, dz) || 1;
        const mx = (p0x + p2x) * 0.5;
        const my = (p0y + p2y) * 0.5;
        const mz = (p0z + p2z) * 0.5;
        const mLen = Math.hypot(mx, my, mz);
        const outX = mLen > 1 ? mx / mLen : 0;
        const outY = mLen > 1 ? my / mLen : 1;
        const outZ = mLen > 1 ? mz / mLen : 0;
        const bow = dist * 0.14;
        const cx = mx + outX * bow;
        const cy = my + outY * bow + dist * 0.05;
        const cz = mz + outZ * bow;

        const pts = new Float32Array((EDGE_SEGS + 1) * 3);
        for (let s = 0; s <= EDGE_SEGS; s++) {
          const t = s / EDGE_SEGS;
          const omt = 1 - t;
          pts[s * 3] = omt * omt * p0x + 2 * omt * t * cx + t * t * p2x;
          pts[s * 3 + 1] = omt * omt * p0y + 2 * omt * t * cy + t * t * p2y;
          pts[s * 3 + 2] = omt * omt * p0z + 2 * omt * t * cz + t * t * p2z;
        }
        return { u, v, type, pts, p0x, p0y, p0z, cx, cy, cz, p2x, p2y, p2z };
      });

      const maxEdgeVertices = Math.max(2, edges.length * EDGE_SEGS * 2);

      function createEdgeLayer(opacity) {
        const pos = new Float32Array(maxEdgeVertices * 3);
        const col = new Float32Array(maxEdgeVertices * 3);
        const geo = new THREE.BufferGeometry();
        geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
        geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
        geo.setDrawRange(0, 0);
        const mat = new THREE.LineBasicMaterial({
          vertexColors: true,
          transparent: true,
          opacity,
          depthWrite: false,
        });
        const line = new THREE.LineSegments(geo, mat);
        line.frustumCulled = false;
        scene.add(line);
        return { line, geo, mat, pos, col };
      }

      const baseEdges = createEdgeLayer(0.24);
      const hiEdges = createEdgeLayer(0.92);

      // Animated light pulses along active routed edges
      const MAX_PULSES = 96;
      const pulseGeo = new THREE.SphereGeometry(1.4, 10, 8);
      const pulseMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
      const pulseMesh = new THREE.InstancedMesh(pulseGeo, pulseMat, MAX_PULSES);
      pulseMesh.count = 0;
      pulseMesh.frustumCulled = false;
      scene.add(pulseMesh);

      const dummy = new THREE.Object3D();
      const tmpColor = new THREE.Color();
      const bgColor = new THREE.Color();
      const refColor = new THREE.Color();
      const compColor = new THREE.Color();
      const supColor = new THREE.Color();
      const routedEdgeIndices = [];

      function catColorHex(catIdx) {
        const cat = categories[catIdx];
        return state.theme === "dark" ? cat.dark : cat.light;
      }

      function themePalette() {
        const dark = state.theme === "dark";
        return {
          bgHex: dark ? 0x121211 : 0xF4F2EC,
          accentHex: dark ? 0x7BA4EB : 0x1F4E9E,
          textMain: dark ? "#ECEAE4" : "#161614",
          textMuted: dark ? "#9C988F" : "#5C5952",
          labelBg: dark ? "rgba(24, 24, 22, 0.92)" : "rgba(250, 249, 245, 0.94)",
          labelBorder: dark ? "rgba(60, 58, 53, 0.94)" : "rgba(204, 198, 184, 0.94)",
          refEdge: dark ? 0x7E7A72 : 0x78736A,
          compEdge: dark ? 0x7BA4EB : 0x1F4E9E,
          supEdge: dark ? 0xE8766A : 0xB83B2E,
          eqHex: dark ? 0xECEAE4 : 0x161614,
          hemiSky: dark ? 0xd8dce4 : 0xfefcf6,
          hemiGround: dark ? 0x262420 : 0xd4cfc2,
        };
      }

      function updateMetricsHeader() {
        const line = `${N} nos · ${edges.length} conexoes · ${GRAPH_DATA.counts.agents || 84} agentes`;
        document.getElementById("metrics-line").textContent = line;
        document.getElementById("showcase-metrics").textContent = line;
      }

      function isNodeVisible(i) {
        const n = nodes[i];
        if (state.activeCat !== -1 && n.c !== state.activeCat) return false;
        if (state.modeFilter === "c" && n.m !== "c") return false;
        if (state.modeFilter === "f" && n.m !== "f") return false;
        if (state.modeFilter === "conn" && deg[i] === 0) return false;
        if (state.search) {
          const q = normalizeStr(state.search.trim());
          if (q && !n._norm.includes(q)) return false;
        }
        return true;
      }

      let visMask = new Uint8Array(N);
      function buildVisibilityMask() {
        const vis = new Uint8Array(N);
        let count = 0;
        for (let i = 0; i < N; i++) {
          if (isNodeVisible(i)) {
            vis[i] = 1;
            count++;
          }
        }
        document.getElementById("visible-count").textContent = `${count}/${N}`;
        return vis;
      }

      const focusNeighbors = new Set();

      function syncSceneVisuals() {
        const pal = themePalette();
        bgColor.setHex(pal.bgHex);
        scene.background = bgColor.clone();
        scene.fog = new THREE.FogExp2(pal.bgHex, 0.00028);
        eqMat.color.setHex(pal.eqHex);
        hemiLight.color.setHex(pal.hemiSky);
        hemiLight.groundColor.setHex(pal.hemiGround);
        if (masterCollar) {
          masterCollar.material.color.setHex(pal.accentHex);
          masterCollar.visible = visMask[masterIdx] === 1;
        }

        const focusIdx = state.hovered !== -1 ? state.hovered : state.selected;
        focusNeighbors.clear();
        if (focusIdx !== -1) {
          focusNeighbors.add(focusIdx);
          for (const e of outEdges[focusIdx]) focusNeighbors.add(e.idx);
          for (const e of inEdges[focusIdx]) focusNeighbors.add(e.idx);
        }

        // Update node instanced transforms and colors
        for (let i = 0; i < N; i++) {
          const slot = nodeToSlot[i];
          const isCard = nodeKind[i] === 1;
          const visible = visMask[i] === 1;

          let dimmed = false;
          if (focusIdx !== -1) {
            dimmed = !focusNeighbors.has(i);
          } else if (state.routeActive) {
            dimmed = !state.routeActive.has(i);
          }

          let scale = visible ? radiusArr[i] : 0;
          if (visible) {
            if (dimmed) scale *= 0.58;
            else if (i === state.selected || i === state.hovered) scale *= 1.32;
            else if (state.routeActive && state.routeActive.has(i)) scale *= 1.18;
          }

          dummy.position.set(posX[i], posY[i], posZ[i]);
          dummy.rotation.set(0, 0, 0);
          dummy.scale.setScalar(scale);
          dummy.updateMatrix();

          tmpColor.set(catColorHex(nodes[i].c));
          if (dimmed) {
            tmpColor.lerp(bgColor, 0.8);
          }

          if (isCard) {
            cardMesh.setMatrixAt(slot, dummy.matrix);
            cardMesh.setColorAt(slot, tmpColor);

            dummy.rotation.set((i * 0.73) % Math.PI, 0, (i * 1.19) % Math.PI);
            dummy.scale.setScalar(scale);
            dummy.updateMatrix();
            cardRingMesh.setMatrixAt(slot, dummy.matrix);
            cardRingMesh.setColorAt(slot, tmpColor);
          } else {
            fullMesh.setMatrixAt(slot, dummy.matrix);
            fullMesh.setColorAt(slot, tmpColor);
          }
        }

        fullMesh.instanceMatrix.needsUpdate = true;
        cardMesh.instanceMatrix.needsUpdate = true;
        cardRingMesh.instanceMatrix.needsUpdate = true;
        if (fullMesh.instanceColor) fullMesh.instanceColor.needsUpdate = true;
        if (cardMesh.instanceColor) cardMesh.instanceColor.needsUpdate = true;
        if (cardRingMesh.instanceColor) cardRingMesh.instanceColor.needsUpdate = true;

        // Gimbal marker on focused node
        const ringTarget = state.hovered !== -1 ? state.hovered : state.selected;
        if (ringTarget !== -1 && visMask[ringTarget]) {
          const boost = state.hovered !== -1 && state.selected !== state.hovered ? 1.75 : 1.95;
          gimbalMesh.visible = true;
          gimbalMesh.position.set(posX[ringTarget], posY[ringTarget], posZ[ringTarget]);
          gimbalMesh.scale.setScalar(radiusArr[ringTarget] * boost);
          gimbalMat.color.set(catColorHex(nodes[ringTarget].c));
        } else {
          gimbalMesh.visible = false;
        }

        // Rebuild base + highlight edge vertex buffers without allocating
        refColor.setHex(pal.refEdge);
        compColor.setHex(pal.compEdge);
        supColor.setHex(pal.supEdge);

        let baseVert = 0;
        let hiVert = 0;
        routedEdgeIndices.length = 0;

        for (let e = 0; e < edgeCurves.length; e++) {
          const ec = edgeCurves[e];
          if (!state.showEdge[ec.type]) continue;
          if (!visMask[ec.u] || !visMask[ec.v]) continue;

          const isFocus = focusIdx !== -1 && (ec.u === focusIdx || ec.v === focusIdx);
          const isRoute =
            Boolean(state.routeActive && state.routeActive.has(ec.u) && state.routeActive.has(ec.v) && ec.type !== 2);
          const highlighted = isFocus || isRoute;

          if (isRoute && routedEdgeIndices.length < MAX_PULSES) {
            routedEdgeIndices.push(e);
          }

          const layer = highlighted ? hiEdges : baseEdges;
          const colorObj = ec.type === 1 ? compColor : ec.type === 2 ? supColor : refColor;
          let vCount = highlighted ? hiVert : baseVert;

          const pts = ec.pts;
          for (let s = 0; s < EDGE_SEGS; s++) {
            if (ec.type === 2 && (s & 1) === 1) continue;
            const i0 = s * 3;
            const i1 = (s + 1) * 3;
            const o0 = vCount * 3;
            const o1 = (vCount + 1) * 3;

            layer.pos[o0] = pts[i0];
            layer.pos[o0 + 1] = pts[i0 + 1];
            layer.pos[o0 + 2] = pts[i0 + 2];
            layer.pos[o1] = pts[i1];
            layer.pos[o1 + 1] = pts[i1 + 1];
            layer.pos[o1 + 2] = pts[i1 + 2];

            layer.col[o0] = colorObj.r;
            layer.col[o0 + 1] = colorObj.g;
            layer.col[o0 + 2] = colorObj.b;
            layer.col[o1] = colorObj.r;
            layer.col[o1 + 1] = colorObj.g;
            layer.col[o1 + 2] = colorObj.b;

            vCount += 2;
          }

          if (highlighted) hiVert = vCount;
          else baseVert = vCount;
        }

        baseEdges.mat.opacity = focusIdx !== -1 || state.routeActive ? 0.06 : (state.theme === "dark" ? 0.30 : 0.25);
        baseEdges.geo.attributes.position.needsUpdate = true;
        baseEdges.geo.attributes.color.needsUpdate = true;
        baseEdges.geo.setDrawRange(0, baseVert);

        hiEdges.geo.attributes.position.needsUpdate = true;
        hiEdges.geo.attributes.color.needsUpdate = true;
        hiEdges.geo.setDrawRange(0, hiVert);

        if (prefersReducedMotion || routedEdgeIndices.length === 0) {
          pulseMesh.count = 0;
        } else {
          pulseMesh.count = routedEdgeIndices.length;
          for (let p = 0; p < routedEdgeIndices.length; p++) {
            const ec = edgeCurves[routedEdgeIndices[p]];
            tmpColor.setHex(ec.type === 1 ? pal.compEdge : pal.accentHex);
            pulseMesh.setColorAt(p, tmpColor);
          }
          if (pulseMesh.instanceColor) pulseMesh.instanceColor.needsUpdate = true;
        }
      }

      // Smooth exponential camera fly-to
      let flyActive = false;
      const goalCamPos = new THREE.Vector3();
      const goalTarget = new THREE.Vector3();
      const flyDir = new THREE.Vector3();

      controls.addEventListener("start", () => {
        flyActive = false;
      });

      function computeBounds3D(indices) {
        let minX = Infinity, maxX = -Infinity;
        let minY = Infinity, maxY = -Infinity;
        let minZ = Infinity, maxZ = -Infinity;
        for (const i of indices) {
          if (posX[i] < minX) minX = posX[i];
          if (posX[i] > maxX) maxX = posX[i];
          if (posY[i] < minY) minY = posY[i];
          if (posY[i] > maxY) maxY = posY[i];
          if (posZ[i] < minZ) minZ = posZ[i];
          if (posZ[i] > maxZ) maxZ = posZ[i];
        }
        if (!Number.isFinite(minX)) {
          return { cx: 0, cy: 0, cz: 0, radius: 420 };
        }
        const cx = (minX + maxX) * 0.5;
        const cy = (minY + maxY) * 0.5;
        const cz = (minZ + maxZ) * 0.5;
        let maxDist = 45;
        for (const i of indices) {
          const d = Math.hypot(posX[i] - cx, posY[i] - cy, posZ[i] - cz) + radiusArr[i];
          if (d > maxDist) maxDist = d;
        }
        return { cx, cy, cz, radius: maxDist };
      }

      function fitBounds(indices, immediate) {
        const b = computeBounds3D(indices);
        const fovRad = THREE.MathUtils.degToRad(camera.fov);
        const aspect = Math.max(0.6, viewW / Math.max(1, viewH));
        const halfMinFov = Math.min(fovRad * 0.5, Math.atan(Math.tan(fovRad * 0.5) * aspect));
        const dist = Math.max(115, Math.min(1380, (b.radius / Math.sin(halfMinFov)) * 1.06));

        flyDir.subVectors(camera.position, controls.target);
        if (flyDir.lengthSq() < 1) flyDir.set(0.22, 0.28, 1);
        flyDir.normalize();

        goalTarget.set(b.cx, b.cy, b.cz);
        goalCamPos.copy(goalTarget).addScaledVector(flyDir, dist);

        if (immediate || prefersReducedMotion) {
          controls.target.copy(goalTarget);
          camera.position.copy(goalCamPos);
          controls.update();
          flyActive = false;
        } else {
          flyActive = true;
        }
      }

      function flyToNode(idx) {
        const nx = posX[idx];
        const ny = posY[idx];
        const nz = posZ[idx];
        goalTarget.set(nx, ny, nz);

        flyDir.subVectors(camera.position, controls.target);
        if (flyDir.lengthSq() < 1) flyDir.set(0.25, 0.3, 1);
        flyDir.normalize();
        const dist = Math.max(95, Math.min(220, camera.position.distanceTo(controls.target) * 0.45));
        goalCamPos.copy(goalTarget).addScaledVector(flyDir, dist);

        if (prefersReducedMotion) {
          controls.target.copy(goalTarget);
          camera.position.copy(goalCamPos);
          controls.update();
          flyActive = false;
        } else {
          flyActive = true;
        }
      }

      // 2D Projected Label Overlay (sharp screen-space labels with overlap rejection)
      const projVec = new THREE.Vector3();

      function drawLabels(targetCtx, w, h, skipDrawerReserve) {
        targetCtx.clearRect(0, 0, w, h);
        const pal = themePalette();
        const camDist = camera.position.distanceTo(controls.target);
        const inspectorOpen = !skipDrawerReserve && !inspector.classList.contains("hidden");
        const rightBound = w - (inspectorOpen ? 364 : 20);
        const bottomBound = h - 66;

        const boxes = [];

        function overlapsBoxes(bx, by, bw, bh, padX, padY) {
          if (bx < 12 || bx + bw > rightBound || by < 12 || by + bh > bottomBound) {
            return true;
          }
          for (let b = 0; b < boxes.length; b++) {
            const o = boxes[b];
            if (bx < o.x + o.w + padX && bx + bw + padX > o.x && by < o.y + o.h + padY && by + bh + padY > o.y) {
              return true;
            }
          }
          return false;
        }

        // Subtle radial domain headers when camera is pulled back
        if (camDist > 260 && state.labelsMode !== "off") {
          targetCtx.font = '600 10.5px "IBM Plex Mono", ui-monospace, Menlo, Consolas, monospace';
          targetCtx.textAlign = "left";
          targetCtx.textBaseline = "middle";
          const headerAlpha = state.routeActive || state.hovered !== -1 || state.selected !== -1 ? 0.38 : 0.88;

          const headerItems = [];
          for (let a = 0; a < clusterMeta.length; a++) {
            const cm = clusterMeta[a];
            if (state.activeCat !== -1 && cm.c !== state.activeCat) continue;
            const cDist = Math.hypot(cm.cx, cm.cy, cm.cz) || 1;
            const outScale = 1 + (cm.r * 0.62) / cDist;
            projVec.set(cm.cx * outScale, cm.cy * outScale + 18, cm.cz * outScale).project(camera);
            if (projVec.z < -1 || projVec.z > 1) continue;
            const sx = (projVec.x * 0.5 + 0.5) * w;
            const sy = (-projVec.y * 0.5 + 0.5) * h;
            headerItems.push({ c: cm.c, z: projVec.z, sx, sy });
          }
          headerItems.sort((a, b) => a.z - b.z);

          for (const hItem of headerItems) {
            const cat = categories[hItem.c];
            const tag = `${cat.short.toUpperCase()} (${cat.count})`;
            const tw = targetCtx.measureText(tag).width;
            const bw = tw + 10;
            const bh = 18;
            const bx = hItem.sx - bw * 0.5;
            const by = hItem.sy - bh * 0.5;
            if (overlapsBoxes(bx, by, bw, bh, 10, 6)) continue;
            boxes.push({ x: bx, y: by, w: bw, h: bh });

            targetCtx.save();
            targetCtx.globalAlpha = 0.94;
            targetCtx.fillStyle = pal.labelBg;
            targetCtx.beginPath();
            targetCtx.roundRect(bx, by, bw, bh, 3);
            targetCtx.fill();
            targetCtx.globalAlpha = headerAlpha;
            targetCtx.fillStyle = catColorHex(hItem.c);
            targetCtx.fillText(tag, bx + 5, hItem.sy + 0.5);
            targetCtx.restore();
          }
        }

        if (state.labelsMode === "off") return;

        const candidates = [];
        for (let i = 0; i < N; i++) {
          if (!visMask[i]) continue;
          const n = nodes[i];
          let prio = 0;
          if (i === state.selected) prio = 1000;
          else if (i === state.hovered) prio = 950;
          else if (focusNeighbors.has(i)) prio = 700 + deg[i];
          else if (state.routeActive && state.routeActive.has(i)) prio = 650 + deg[i];
          else if (i === masterIdx) prio = 600;
          else if (landmarks.has(n.id)) prio = 400 + deg[i];
          else if (state.labelsMode === "all") prio = 100 + deg[i];
          else if (deg[i] >= 5 || (camDist < 540 && deg[i] >= 2) || camDist < 310) {
            prio = 50 + deg[i];
          }
          if (prio <= 0) continue;

          projVec.set(posX[i], posY[i], posZ[i]).project(camera);
          if (projVec.z < -1 || projVec.z > 1) continue;
          const sx = (projVec.x * 0.5 + 0.5) * w;
          const sy = (-projVec.y * 0.5 + 0.5) * h;
          if (sx < 14 || sx > rightBound - 24 || sy < 16 || sy > bottomBound) continue;

          candidates.push({ i, prio, z: projVec.z, sx, sy });
        }

        candidates.sort((a, b) => b.prio - a.prio || a.z - b.z);

        targetCtx.font = '500 11px "IBM Plex Mono", ui-monospace, Menlo, Consolas, monospace';
        targetCtx.textBaseline = "middle";
        targetCtx.textAlign = "left";

        const maxLabels = state.labelsMode === "all" ? 95 : 28;
        let drawn = 0;

        for (let k = 0; k < candidates.length && drawn < maxLabels; k++) {
          const item = candidates[k];
          const i = item.i;
          const n = nodes[i];
          const text = n.id;
          const tw = targetCtx.measureText(text).width;
          const bw = tw + 10;
          const bh = 18;
          let bx = item.sx + 9;
          if (bx + bw > rightBound - 6) {
            bx = item.sx - 9 - bw;
          }
          const by = item.sy - 9;

          if (overlapsBoxes(bx, by, bw, bh, 8, 5)) continue;
          boxes.push({ x: bx, y: by, w: bw, h: bh });
          drawn++;

          const depthAlpha = i === state.selected || i === state.hovered ? 1 : Math.max(0.62, Math.min(1, 1.15 - item.z * 0.35));

          targetCtx.save();
          targetCtx.globalAlpha = depthAlpha;
          targetCtx.fillStyle = pal.labelBg;
          targetCtx.strokeStyle =
            i === state.selected || i === state.hovered ? catColorHex(n.c) : pal.labelBorder;
          targetCtx.lineWidth = 1;
          targetCtx.beginPath();
          targetCtx.roundRect(bx, by, bw, bh, 3);
          targetCtx.fill();
          targetCtx.stroke();

          targetCtx.fillStyle = pal.textMain;
          targetCtx.fillText(text, bx + 5, item.sy + 0.5);
          targetCtx.restore();
        }
      }

      // Raycasting for 3D node picking
      const raycaster = new THREE.Raycaster();
      const pointerNdc = new THREE.Vector2();

      function pickNodeAt(sx, sy) {
        pointerNdc.set((sx / Math.max(1, viewW)) * 2 - 1, -(sy / Math.max(1, viewH)) * 2 + 1);
        raycaster.setFromCamera(pointerNdc, camera);
        const hits = raycaster.intersectObjects([fullMesh, cardMesh], false);
        for (const hit of hits) {
          if (hit.instanceId === undefined) continue;
          const nodeIdx = hit.object === cardMesh ? cardSlotToNode[hit.instanceId] : fullSlotToNode[hit.instanceId];
          if (nodeIdx !== undefined && visMask[nodeIdx] === 1) {
            return nodeIdx;
          }
        }
        return -1;
      }

      // Resize handling
      function resizeCanvas() {
        const rect = glCanvas.parentElement.getBoundingClientRect();
        viewW = Math.max(320, Math.floor(rect.width));
        viewH = Math.max(280, Math.floor(rect.height));
        dpr = Math.min(window.devicePixelRatio || 1, 1.5);
        camera.aspect = viewW / viewH;
        camera.updateProjectionMatrix();
        renderer.setPixelRatio(dpr);
        renderer.setSize(viewW, viewH, false);

        const labelDpr = Math.min(window.devicePixelRatio || 1, 2);
        labelCanvas.width = Math.floor(viewW * labelDpr);
        labelCanvas.height = Math.floor(viewH * labelDpr);
        labelCtx.setTransform(labelDpr, 0, 0, labelDpr, 0, 0);
      }

      // Pointer hover & click (distinguishing click from orbit drag)
      const tooltip = document.getElementById("tooltip");
      const tooltipTitle = document.getElementById("tooltip-title");
      const tooltipMeta = document.getElementById("tooltip-meta");

      function showTooltip(idx, sx, sy) {
        if (idx === -1) {
          tooltip.style.display = "none";
          return;
        }
        const n = nodes[idx];
        const cat = categories[n.c];
        tooltipTitle.textContent = "/" + n.id;
        tooltipMeta.textContent = `${n.m === "c" ? "[card]" : "[full-read]"} · ${cat.short} · ${deg[idx]} conexoes`;
        tooltip.style.display = "block";
        const tx = Math.min(viewW - 270, Math.max(12, sx + 14));
        const ty = Math.min(viewH - 64, Math.max(12, sy + 14));
        tooltip.style.left = `${tx}px`;
        tooltip.style.top = `${ty}px`;
      }

      let ptrDown = false;
      let ptrMoved = false;
      let downX = 0;
      let downY = 0;

      glCanvas.addEventListener("pointerdown", (e) => {
        if (e.button !== 0) return;
        ptrDown = true;
        ptrMoved = false;
        downX = e.clientX;
        downY = e.clientY;
        glCanvas.classList.add("dragging");
      });

      glCanvas.addEventListener("pointermove", (e) => {
        const rect = glCanvas.getBoundingClientRect();
        const sx = e.clientX - rect.left;
        const sy = e.clientY - rect.top;

        if (ptrDown) {
          if (Math.hypot(e.clientX - downX, e.clientY - downY) >= 5) {
            ptrMoved = true;
            showTooltip(-1, 0, 0);
          }
          return;
        }

        const hit = pickNodeAt(sx, sy);
        if (hit !== state.hovered) {
          state.hovered = hit;
          glCanvas.classList.toggle("hovering", hit !== -1);
          syncSceneVisuals();
        }
        showTooltip(hit, sx, sy);
      });

      glCanvas.addEventListener("pointerup", (e) => {
        if (!ptrDown) return;
        ptrDown = false;
        glCanvas.classList.remove("dragging");
        if (!ptrMoved && e.button === 0) {
          const rect = glCanvas.getBoundingClientRect();
          const hit = pickNodeAt(e.clientX - rect.left, e.clientY - rect.top);
          selectNode(hit, hit !== -1);
        }
      });

      glCanvas.addEventListener("pointerleave", () => {
        ptrDown = false;
        glCanvas.classList.remove("dragging");
        if (state.hovered !== -1) {
          state.hovered = -1;
          glCanvas.classList.remove("hovering");
          showTooltip(-1, 0, 0);
          syncSceneVisuals();
        }
      });

      // Node Inspector Drawer
      const inspector = document.getElementById("inspector");
      const inspTitle = document.getElementById("insp-title");
      const inspBadges = document.getElementById("insp-badges");
      const inspBody = document.getElementById("insp-body");

      function selectNode(idx, shouldFly) {
        state.selected = idx;
        if (idx === -1) {
          inspector.classList.add("hidden");
          syncSceneVisuals();
          return;
        }
        const n = nodes[idx];
        const cat = categories[n.c];

        inspTitle.textContent = "/" + n.id;
        clearChildren(inspBadges);

        const modeBadge = el("span", {
          className: n.m === "c" ? "badge card-mode" : "badge full-mode",
          text: n.m === "c" ? "[card] inline" : "[full-read] manual",
        });
        const catBadge = el("span", { className: "badge" }, [
          el("span", { className: "cat-dot", style: `background:${catColorHex(n.c)};width:7px;height:7px;flex:0 0 7px;` }),
          cat.short,
        ]);
        inspBadges.appendChild(modeBadge);
        inspBadges.appendChild(catBadge);
        if (n.man) {
          inspBadges.appendChild(el("span", { className: "badge", text: "manual_only" }));
        }

        clearChildren(inspBody);

        const copyBtn = el("button", { className: "btn btn-sm btn-primary", type: "button", text: "Copiar /" + n.id });
        copyBtn.addEventListener("click", () => {
          if (navigator.clipboard) {
            navigator.clipboard.writeText("/" + n.id).catch(() => {});
          }
          copyBtn.textContent = "Copiado";
          setTimeout(() => {
            copyBtn.textContent = "Copiar /" + n.id;
          }, 1200);
        });
        const focusBtn = el("button", { className: "btn btn-sm", type: "button", text: "Centralizar" });
        focusBtn.addEventListener("click", () => flyToNode(idx));
        inspBody.appendChild(el("div", { className: "btn-row" }, [copyBtn, focusBtn]));

        inspBody.appendChild(
          el("div", { className: "kv-grid" }, [
            el("div", { className: "kv-box" }, [
              el("div", { className: "kv-label", text: "Origem" }),
              el("div", { className: "kv-val", text: n.s }),
            ]),
            el("div", { className: "kv-box" }, [
              el("div", { className: "kv-label", text: "Tamanho / Tipo" }),
              el("div", { className: "kv-val", text: `${n.lc} linhas (${n.k})` }),
            ]),
          ])
        );

        inspBody.appendChild(el("div", { className: "desc-box", text: n.d || "Sem descricao." }));

        if (n.card) {
          inspBody.appendChild(el("div", { className: "section-label", text: "Micro-card inline" }));
          inspBody.appendChild(el("div", { className: "card-rules-box", text: n.card }));
        }

        const relLabel = { 0: "references", 1: "composes_with", 2: "supersedes" };
        const outs = outEdges[idx];
        const ins = inEdges[idx];

        if (outs.length > 0) {
          inspBody.appendChild(el("div", { className: "section-label", text: `Conecta com (${outs.length})` }));
          const listEl = el("div", { className: "neighbor-list" });
          for (const edge of outs) {
            const target = nodes[edge.idx];
            const btn = el("button", { className: "neighbor-btn", type: "button" }, [
              el("span", { text: "/" + target.id }),
              el("span", { className: "neighbor-rel", text: relLabel[edge.type] }),
            ]);
            btn.addEventListener("click", () => selectNode(edge.idx, true));
            listEl.appendChild(btn);
          }
          inspBody.appendChild(listEl);
        }

        if (ins.length > 0) {
          inspBody.appendChild(el("div", { className: "section-label", text: `Citado por (${ins.length})` }));
          const listEl = el("div", { className: "neighbor-list" });
          for (const edge of ins) {
            const srcNode = nodes[edge.idx];
            const btn = el("button", { className: "neighbor-btn", type: "button" }, [
              el("span", { text: "/" + srcNode.id }),
              el("span", { className: "neighbor-rel", text: relLabel[edge.type] }),
            ]);
            btn.addEventListener("click", () => selectNode(edge.idx, true));
            listEl.appendChild(btn);
          }
          inspBody.appendChild(listEl);
        }

        inspector.classList.remove("hidden");
        if (shouldFly) flyToNode(idx);
        syncSceneVisuals();
      }

      document.getElementById("btn-close-insp").addEventListener("click", () => selectNode(-1, false));

      // Category list
      const catListEl = document.getElementById("cat-list");
      function renderCategories() {
        clearChildren(catListEl);
        for (let c = 0; c < catCount; c++) {
          const cat = categories[c];
          const isActive = state.activeCat === c;
          const isDim = state.activeCat !== -1 && !isActive;
          const row = el(
            "button",
            {
              className: `cat-row${isActive ? " active" : ""}${isDim ? " dimmed" : ""}`,
              type: "button",
              title: cat.name,
            },
            [
              el("span", { className: "cat-left" }, [
                el("span", { className: "cat-dot", style: `background:${catColorHex(c)}` }),
                el("span", { className: "cat-name", text: cat.short }),
              ]),
              el("span", { className: "cat-count", text: String(cat.count) }),
            ]
          );
          row.addEventListener("click", () => {
            state.activeCat = state.activeCat === c ? -1 : c;
            visMask = buildVisibilityMask();
            renderCategories();
            syncSceneVisuals();
            if (state.activeCat !== -1) {
              fitBounds(byCat[state.activeCat], false);
            } else {
              fitBounds(Array.from({ length: N }, (_, i) => i), false);
            }
          });
          catListEl.appendChild(row);
        }
      }

      document.getElementById("btn-reset-cats").addEventListener("click", () => {
        state.activeCat = -1;
        visMask = buildVisibilityMask();
        renderCategories();
        syncSceneVisuals();
        fitBounds(Array.from({ length: N }, (_, i) => i), false);
      });

      // Live Route Simulator (mirrors route_lookup.py logic)
      const routeInput = document.getElementById("route-input");
      const routeBox = document.getElementById("route-box");
      const routeSummary = document.getElementById("route-summary");
      const routeChips = document.getElementById("route-chips");

      function runRouteSimulation(rawPrompt) {
        const query = normalizeStr(rawPrompt.trim());
        if (!query) {
          clearRouteSimulation();
          return;
        }

        const matchedDomains = [];
        const skillScores = new Map();

        for (const sig of GRAPH_DATA.signals) {
          let hits = 0;
          for (const kw of sig.kw) {
            const nkw = normalizeStr(kw);
            if (!nkw) continue;
            const regex = new RegExp(`(?:^|[^a-z0-9])${nkw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?:$|[^a-z0-9])`);
            if (regex.test(query)) {
              hits += nkw.includes(" ") ? 24 : 16;
            }
          }
          if (hits > 0) {
            matchedDomains.push(sig.l);
            for (const sIdx of sig.sk) {
              skillScores.set(sIdx, (skillScores.get(sIdx) || 0) + hits + 20);
            }
          }
        }

        const words = query.split(/[^a-z0-9-]+/).filter((w) => w.length >= 3);
        for (let i = 0; i < N; i++) {
          if (nodes[i].man || nodes[i].id === "master-router" || nodes[i].id === "master-router-godmode" || nodes[i].id === "graphify") continue;
          let bonus = 0;
          for (const w of words) {
            if (nodes[i].id.includes(w)) bonus += 18;
            else if (nodes[i]._norm.includes(w)) bonus += 6;
          }
          if (bonus >= 18) {
            skillScores.set(i, (skillScores.get(i) || 0) + bonus);
          }
        }

        const active = new Set();
        for (const coreId of ["karpathy-guidelines", "verification-before-completion"]) {
          const ci = idToIndex.get(coreId);
          if (ci !== undefined) active.add(ci);
        }
        if (words.length >= 6 || matchedDomains.length >= 1) {
          const cr = idToIndex.get("code-review");
          if (cr !== undefined) active.add(cr);
        }

        const primarySorted = Array.from(skillScores.entries())
          .sort((a, b) => b[1] - a[1])
          .slice(0, 10)
          .map(([idx]) => idx);

        for (const idx of primarySorted) active.add(idx);

        const superseded = new Set();
        for (const idx of Array.from(active)) {
          for (const e of outEdges[idx]) {
            if (e.type === 2) superseded.add(e.idx);
            else if ((e.type === 1 || e.weight >= 14) && !nodes[e.idx].man) active.add(e.idx);
          }
        }
        for (const s of superseded) active.delete(s);

        state.routeActive = active;
        state.activeCat = -1;
        visMask = buildVisibilityMask();
        renderCategories();
        syncSceneVisuals();

        let cardN = 0;
        let fullN = 0;
        const sortedActive = Array.from(active).sort((a, b) => (skillScores.get(b) || 0) - (skillScores.get(a) || 0));
        for (const idx of sortedActive) {
          if (nodes[idx].m === "c") cardN++;
          else fullN++;
        }

        routeSummary.textContent = `${active.size} skills (${cardN} [card], ${fullN} [full-read]) | Dominios: ${matchedDomains.join(", ") || "geral"}`;
        clearChildren(routeChips);
        for (const idx of sortedActive) {
          const n = nodes[idx];
          const chip = el("button", { className: "skill-chip", type: "button" }, [
            el("span", { className: "mode-dot", style: `background:${catColorHex(n.c)}` }),
            "/" + n.id,
          ]);
          chip.addEventListener("click", () => selectNode(idx, true));
          routeChips.appendChild(chip);
        }
        routeBox.hidden = false;
        fitBounds(Array.from(active), false);
      }

      function clearRouteSimulation() {
        routeInput.value = "";
        state.routeActive = null;
        routeBox.hidden = true;
        clearChildren(routeChips);
        syncSceneVisuals();
        fitBounds(Array.from({ length: N }, (_, i) => i), false);
      }

      let routeDebounce = 0;
      routeInput.addEventListener("input", () => {
        clearTimeout(routeDebounce);
        routeDebounce = setTimeout(() => runRouteSimulation(routeInput.value), 160);
      });

      document.querySelectorAll(".preset-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const prompt = btn.getAttribute("data-prompt") || "";
          routeInput.value = prompt;
          runRouteSimulation(prompt);
        });
      });

      document.getElementById("btn-clear-route").addEventListener("click", clearRouteSimulation);

      // Search & filters
      const searchInput = document.getElementById("search-input");
      searchInput.addEventListener("input", () => {
        state.search = searchInput.value;
        visMask = buildVisibilityMask();
        syncSceneVisuals();
      });

      searchInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
          for (let i = 0; i < N; i++) {
            if (visMask[i]) {
              selectNode(i, true);
              break;
            }
          }
        }
      });

      document.querySelectorAll(".seg-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          document.querySelectorAll(".seg-btn").forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          state.modeFilter = btn.getAttribute("data-mode") || "all";
          visMask = buildVisibilityMask();
          syncSceneVisuals();
        });
      });

      document.getElementById("chk-comp").addEventListener("change", (e) => {
        state.showEdge[1] = e.target.checked;
        syncSceneVisuals();
      });
      document.getElementById("chk-ref").addEventListener("change", (e) => {
        state.showEdge[0] = e.target.checked;
        syncSceneVisuals();
      });
      document.getElementById("chk-sup").addEventListener("change", (e) => {
        state.showEdge[2] = e.target.checked;
        syncSceneVisuals();
      });

      // Camera & toolbar actions
      function zoomCamera(scaleFactor) {
        flyActive = false;
        const offset = new THREE.Vector3().subVectors(camera.position, controls.target);
        const curLen = offset.length();
        const nextLen = Math.max(controls.minDistance, Math.min(controls.maxDistance, curLen * scaleFactor));
        offset.setLength(nextLen);
        camera.position.copy(controls.target).add(offset);
        controls.update();
      }

      function toggleTheme() {
        state.theme = state.theme === "light" ? "dark" : "light";
        if (state.theme === "dark") {
          document.documentElement.setAttribute("data-theme", "dark");
        } else {
          document.documentElement.removeAttribute("data-theme");
        }
        renderCategories();
        syncSceneVisuals();
        if (state.selected !== -1) selectNode(state.selected, false);
      }

      const btnLabels = document.getElementById("btn-labels");
      function cycleLabels() {
        if (state.labelsMode === "smart") {
          state.labelsMode = "all";
          btnLabels.textContent = "Rotulos: Todos";
        } else if (state.labelsMode === "all") {
          state.labelsMode = "off";
          btnLabels.textContent = "Rotulos: Ocultos";
        } else {
          state.labelsMode = "smart";
          btnLabels.textContent = "Rotulos: Smart";
        }
      }

      const btnOrbit = document.getElementById("btn-orbit");
      function toggleAutoOrbit() {
        state.autoRotate = !state.autoRotate;
        controls.autoRotate = state.autoRotate && !prefersReducedMotion;
        btnOrbit.classList.toggle("is-active", state.autoRotate);
      }

      const btnShowcase = document.getElementById("btn-showcase");
      function toggleShowcase() {
        const active = document.body.classList.toggle("showcase");
        btnShowcase.classList.toggle("is-active", active);
        document.body.classList.remove("mobile-open");
        setTimeout(resizeCanvas, 190);
      }

      function exportPng() {
        renderer.render(scene, camera);
        const exportScale = 2;
        const off = document.createElement("canvas");
        off.width = viewW * exportScale;
        off.height = viewH * exportScale;
        const octx = off.getContext("2d");
        octx.drawImage(glCanvas, 0, 0, off.width, off.height);
        octx.setTransform(exportScale, 0, 0, exportScale, 0, 0);
        drawLabels(octx, viewW, viewH, true);

        const pal = themePalette();
        octx.save();
        octx.fillStyle = pal.labelBg;
        octx.strokeStyle = pal.labelBorder;
        octx.lineWidth = 1;
        octx.beginPath();
        octx.roundRect(18, 18, 336, 44, 5);
        octx.fill();
        octx.stroke();

        octx.font = '700 13px "Instrument Sans", -apple-system, BlinkMacSystemFont, sans-serif';
        octx.fillStyle = pal.textMain;
        octx.textAlign = "left";
        octx.textBaseline = "middle";
        octx.fillText("Master Router 3D", 30, 34);

        octx.font = '500 11px "IBM Plex Mono", ui-monospace, Menlo, Consolas, monospace';
        octx.fillStyle = pal.textMuted;
        octx.fillText(`${N} nos  |  ${edges.length} conexoes  |  PT-BR & EN`, 30, 50);
        octx.restore();

        const link = document.createElement("a");
        link.download = `master-router-3d-${state.theme}.png`;
        link.href = off.toDataURL("image/png");
        link.click();
      }

      document.getElementById("btn-zoom-in").addEventListener("click", () => zoomCamera(0.78));
      document.getElementById("btn-zoom-out").addEventListener("click", () => zoomCamera(1.28));
      document.getElementById("btn-fit").addEventListener("click", () => {
        const indices = state.routeActive
          ? Array.from(state.routeActive)
          : state.activeCat !== -1
            ? byCat[state.activeCat]
            : Array.from({ length: N }, (_, i) => i);
        fitBounds(indices, false);
      });
      btnLabels.addEventListener("click", cycleLabels);
      btnOrbit.addEventListener("click", toggleAutoOrbit);
      document.getElementById("btn-theme").addEventListener("click", toggleTheme);
      document.getElementById("btn-theme-side").addEventListener("click", toggleTheme);
      document.getElementById("btn-showcase").addEventListener("click", toggleShowcase);
      document.getElementById("btn-exit-showcase").addEventListener("click", toggleShowcase);
      document.getElementById("btn-export").addEventListener("click", exportPng);
      document.getElementById("btn-mobile-menu").addEventListener("click", () => {
        document.body.classList.toggle("mobile-open");
      });

      window.addEventListener("keydown", (e) => {
        const activeTag = (document.activeElement && document.activeElement.tagName) || "";
        const typing = activeTag === "INPUT" || activeTag === "TEXTAREA";
        if (e.key === "Escape") {
          if (document.body.classList.contains("showcase")) {
            toggleShowcase();
          } else if (state.selected !== -1) {
            selectNode(-1, false);
          } else if (document.body.classList.contains("mobile-open")) {
            document.body.classList.remove("mobile-open");
          }
          return;
        }
        if (typing) return;
        if (e.key === "/") {
          e.preventDefault();
          searchInput.focus();
        } else if (e.key === "t" || e.key === "T") {
          toggleTheme();
        } else if (e.key === "f" || e.key === "F") {
          toggleShowcase();
        } else if (e.key === "l" || e.key === "L") {
          cycleLabels();
        } else if (e.key === "r" || e.key === "R") {
          toggleAutoOrbit();
        } else if (e.key === "0") {
          fitBounds(Array.from({ length: N }, (_, i) => i), false);
        }
      });

      // Render loop via THREE.Timer
      const timer = new THREE.Timer();
      timer.connect(document);

      glCanvas.addEventListener("webglcontextlost", (e) => {
        e.preventDefault();
        renderer.setAnimationLoop(null);
      });

      glCanvas.addEventListener("webglcontextrestored", () => {
        syncSceneVisuals();
        startLoop();
      });

      function startLoop() {
        renderer.setAnimationLoop(() => {
          timer.update();
          const dt = Math.min(Math.max(timer.getDelta(), 0), 0.1);
          const elapsed = timer.getElapsed();

          if (flyActive) {
            const factor = 1 - Math.exp(-5.5 * dt);
            camera.position.lerp(goalCamPos, factor);
            controls.target.lerp(goalTarget, factor);
            if (
              camera.position.distanceTo(goalCamPos) < 0.4 &&
              controls.target.distanceTo(goalTarget) < 0.4
            ) {
              camera.position.copy(goalCamPos);
              controls.target.copy(goalTarget);
              flyActive = false;
            }
          }

          controls.update();

          if (masterCollar && !prefersReducedMotion) {
            masterCollar.rotation.y += dt * 0.25;
            masterCollar.rotation.x = Math.sin(elapsed * 0.35) * 0.28;
          }

          if (gimbalMesh.visible) {
            gimbalMesh.quaternion.copy(camera.quaternion);
          }

          if (pulseMesh.count > 0) {
            for (let p = 0; p < pulseMesh.count; p++) {
              const ec = edgeCurves[routedEdgeIndices[p]];
              const t = (elapsed * 0.42 + (p % 7) * 0.14) % 1;
              const omt = 1 - t;
              dummy.position.set(
                omt * omt * ec.p0x + 2 * omt * t * ec.cx + t * t * ec.p2x,
                omt * omt * ec.p0y + 2 * omt * t * ec.cy + t * t * ec.p2y,
                omt * omt * ec.p0z + 2 * omt * t * ec.cz + t * t * ec.p2z,
              );
              dummy.rotation.set(0, 0, 0);
              dummy.scale.setScalar(1);
              dummy.updateMatrix();
              pulseMesh.setMatrixAt(p, dummy.matrix);
            }
            pulseMesh.instanceMatrix.needsUpdate = true;
          }

          renderer.render(scene, camera);
          drawLabels(labelCtx, viewW, viewH, false);
        });
      }

      // Expose state cleanly for diagnostics
      Object.assign(window, {
        __GRAPH_3D__: { renderer, scene, camera, controls, state },
      });

      // Init (supports ?theme=dark|light and ?showcase=1 for automated previews)
      const initParams = new URLSearchParams(window.location.search);
      if (initParams.get("theme") === "dark") {
        state.theme = "dark";
        document.documentElement.setAttribute("data-theme", "dark");
      }
      if (initParams.get("showcase") === "1") {
        document.body.classList.add("showcase");
        btnShowcase.classList.add("is-active");
      }
      updateMetricsHeader();
      visMask = buildVisibilityMask();
      renderCategories();
      resizeCanvas();
      syncSceneVisuals();
      fitBounds(Array.from({ length: N }, (_, i) => i), true);
      window.addEventListener("resize", resizeCanvas);
      startLoop();
    }

    boot().catch((err) => {
      showWebglFallback(err);
    });
  </script>
</body>
</html>
"""


def find_headless_browser() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for path in candidates:
        if Path(path).is_file():
            return path
    for name in ("chrome", "chromium", "chromium-browser", "google-chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("No Chrome/Chromium/Edge browser found for headless preview capture.")


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


def render_previews(html_path: Path, assets_dir: Path, width: int = 1280, height: int = 800) -> list[str]:
    browser = find_headless_browser()
    serve_dir = str(html_path.parent)
    handler = functools.partial(_QuietHandler, directory=serve_dir)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    assets_dir.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    try:
        for theme in ("light", "dark"):
            out_png = assets_dir / f"master-router-3d-{theme}.png"
            url = f"http://127.0.0.1:{port}/{html_path.name}?theme={theme}&showcase=1"
            cmd = [
                browser,
                "--headless=new",
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--hide-scrollbars",
                "--force-device-scale-factor=1",
                f"--window-size={width},{height}",
                "--virtual-time-budget=8000",
                f"--screenshot={out_png}",
            ]
            if os.name != "nt" and os.environ.get("CI") == "true":
                cmd.extend(["--no-sandbox", "--disable-gpu-sandbox"])
            cmd.append(url)
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if proc.returncode != 0 or not out_png.is_file() or out_png.stat().st_size < 10_000:
                raise RuntimeError(
                    f"Failed rendering {out_png.name} (rc={proc.returncode}): {proc.stderr.strip()[:300]}"
                )
            written.append(str(out_png))
            time.sleep(0.2)
    finally:
        server.shutdown()
        server.server_close()
    return written


def sync_readme_stats() -> list[str]:
    if not INDEX_PATH.exists() or not GRAPH_PATH.exists():
        return []
    idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    graph = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))

    counts = idx.get("counts", {})
    total = int(counts.get("total_invocable", 0))
    by_kind = counts.get("by_kind", {})
    n_skills = int(by_kind.get("skill", 0))
    n_builtin = int(by_kind.get("builtin-skill", 0))
    n_commands = int(by_kind.get("command", 0))
    n_agents = int(counts.get("agents", 0))
    n_rules = int(counts.get("rules", 0))
    n_mcps = int(counts.get("mcp_servers", 0))
    by_source = counts.get("by_source", {})
    n_sources = len(by_source)
    n_plugins = max(0, n_sources - 2)

    nodes_dict = graph.get("nodes", {})
    n_nodes = len(nodes_dict)
    n_edges = len(graph.get("edges", []))
    n_card = sum(1 for n in nodes_dict.values() if n.get("read_mode") == "card")
    n_full = n_nodes - n_card

    updated: list[str] = []

    pt_path = ROOT_DIR / "README.md"
    if pt_path.exists():
        text = pt_path.read_text(encoding="utf-8")
        subs = [
            (r"\*\*O cerebro de roteamento do seu ambiente de IA: \d+ habilidades e comandos, \d+ nos no grafo, \d+ agentes especialistas",
             f"**O cerebro de roteamento do seu ambiente de IA: {total} habilidades e comandos, {n_nodes} nos no grafo, {n_agents} agentes especialistas"),
            (r"Itens_no_Catalogo-\d+-", f"Itens_no_Catalogo-{total}-"),
            (r"Grafo-\d+_nos_%7C_\d+_conexoes-", f"Grafo-{n_nodes}_nos_%7C_{n_edges}_conexoes-"),
            (r"Agentes_Especialistas-\d+-", f"Agentes_Especialistas-{n_agents}-"),
            (r"Origens_Indexadas-\d+-", f"Origens_Indexadas-{n_sources}-"),
            (r"Preview em 3D do grafo completo do Master Router \(\d+ nos e \d+ conexoes\)",
             f"Preview em 3D do grafo completo do Master Router ({n_nodes} nos e {n_edges} conexoes)"),
            (r'SKILL_GRAPH\.json \(\d+ nos, \d+ conexoes\)',
             f"SKILL_GRAPH.json ({n_nodes} nos, {n_edges} conexoes)"),
            (r'\[card\] inline \(\d+ nos\)', f"[card] inline ({n_card} nos)"),
            (r'\[full-read\] sob demanda \(\d+ nos\)', f"[full-read] sob demanda ({n_full} nos)"),
            (r"\| \*\*Cartao resumido \(`\[card\]`\)\*\* \| \d+ nos \|",
             f"| **Cartao resumido (`[card]`)** | {n_card} nos |"),
            (r"\| \*\*Leitura completa \(`\[full-read\]`\)\*\* \| \d+ nos \|",
             f"| **Leitura completa (`[full-read]`)** | {n_full} nos |"),
            (r"\| \*\*Itens invocaveis no catalogo\*\* \| \*\*\d+\*\* \| \d+ habilidades, \d+ nativas do Antigravity e \d+ comandos",
             f"| **Itens invocaveis no catalogo** | **{total}** | {n_skills} habilidades, {n_builtin} nativas do Antigravity e {n_commands} comandos"),
            (r"\| \*\*Nos no grafo de habilidades\*\* \| \*\*\d+\*\* \| \d+ em cartao resumido \(`\[card\]`\) e \d+ em leitura completa \(`\[full-read\]`\)",
             f"| **Nos no grafo de habilidades** | **{n_nodes}** | {n_card} em cartao resumido (`[card]`) e {n_full} em leitura completa (`[full-read]`)"),
            (r"\| \*\*Conexoes no grafo\*\* \| \*\*\d+\*\* \|",
             f"| **Conexoes no grafo** | **{n_edges}** |"),
            (r"\| \*\*Agentes especializados\*\* \| \*\*\d+\*\* \|",
             f"| **Agentes especializados** | **{n_agents}** |"),
            (r"\| \*\*Origens indexadas\*\* \| \*\*\d+\*\* \| \d+ pacotes e extensoes \+ skills globais \+ built-ins",
             f"| **Origens indexadas** | **{n_sources}** | {n_plugins} pacotes e extensoes + skills globais + built-ins"),
            (r"\| \*\*Arquivos de regras ativas\*\* \| \*\*\d+\*\* \|",
             f"| **Arquivos de regras ativas** | **{n_rules}** |"),
            (r"\| \*\*Servidores MCP registrados\*\* \| \*\*\d+\*\* \|",
             f"| **Servidores MCP registrados** | **{n_mcps}** |"),
        ]
        for pat, rep in subs:
            text, count = re.subn(pat, rep, text)
            if count == 0:
                raise RuntimeError(f"sync_readme_stats failed matching pattern in README.md: {pat}")
        pt_path.write_text(text, encoding="utf-8", newline="\n")
        updated.append(str(pt_path))

    en_path = ROOT_DIR / "README.en.md"
    if en_path.exists():
        text = en_path.read_text(encoding="utf-8")
        subs = [
            (r"\*\*A deterministic graph router for AI agents: \d+ skills and commands, \d+ graph nodes, \d+ specialized agents",
             f"**A deterministic graph router for AI agents: {total} skills and commands, {n_nodes} graph nodes, {n_agents} specialized agents"),
            (r"Catalog_Entries-\d+-", f"Catalog_Entries-{total}-"),
            (r"Graph-\d+_nodes_%7C_\d+_edges-", f"Graph-{n_nodes}_nodes_%7C_{n_edges}_edges-"),
            (r"Specialized_Agents-\d+-", f"Specialized_Agents-{n_agents}-"),
            (r"Indexed_Sources-\d+-", f"Indexed_Sources-{n_sources}-"),
            (r"Interactive 3D skill graph preview for Master Router \(\d+ nodes and \d+ edges\)",
             f"Interactive 3D skill graph preview for Master Router ({n_nodes} nodes and {n_edges} edges)"),
            (r'SKILL_GRAPH\.json \(\d+ nodes, \d+ edges\)',
             f"SKILL_GRAPH.json ({n_nodes} nodes, {n_edges} edges)"),
            (r'\[card\] inline \(\d+ nodes\)', f"[card] inline ({n_card} nodes)"),
            (r'\[full-read\] on demand \(\d+ nodes\)', f"[full-read] on demand ({n_full} nodes)"),
            (r"\| \*\*Summary card \(`\[card\]`\)\*\* \| \d+ nodes \|",
             f"| **Summary card (`[card]`)** | {n_card} nodes |"),
            (r"\| \*\*Full manual \(`\[full-read\]`\)\*\* \| \d+ nodes \|",
             f"| **Full manual (`[full-read]`)** | {n_full} nodes |"),
            (r"\| \*\*Invocable catalog entries\*\* \| \*\*\d+\*\* \| \d+ skills, \d+ built-in Antigravity skills, and \d+ commands",
             f"| **Invocable catalog entries** | **{total}** | {n_skills} skills, {n_builtin} built-in Antigravity skills, and {n_commands} commands"),
            (r"\| \*\*Skill graph nodes\*\* \| \*\*\d+\*\* \| \d+ summary cards \(`\[card\]`\) and \d+ full-read guides \(`\[full-read\]`\)",
             f"| **Skill graph nodes** | **{n_nodes}** | {n_card} summary cards (`[card]`) and {n_full} full-read guides (`[full-read]`)"),
            (r"\| \*\*Graph edges\*\* \| \*\*\d+\*\* \|",
             f"| **Graph edges** | **{n_edges}** |"),
            (r"\| \*\*Specialized agents\*\* \| \*\*\d+\*\* \|",
             f"| **Specialized agents** | **{n_agents}** |"),
            (r"\| \*\*Indexed sources\*\* \| \*\*\d+\*\* \| \d+ plugin/extension packs \+ global skills \+ built-ins",
             f"| **Indexed sources** | **{n_sources}** | {n_plugins} plugin/extension packs + global skills + built-ins"),
            (r"\| \*\*Active rule files\*\* \| \*\*\d+\*\* \|",
             f"| **Active rule files** | **{n_rules}** |"),
            (r"\| \*\*Registered MCP servers\*\* \| \*\*\d+\*\* \|",
             f"| **Registered MCP servers** | **{n_mcps}** |"),
        ]
        for pat, rep in subs:
            text, count = re.subn(pat, rep, text)
            if count == 0:
                raise RuntimeError(f"sync_readme_stats failed matching pattern in README.en.md: {pat}")
        en_path.write_text(text, encoding="utf-8", newline="\n")
        updated.append(str(en_path))

    for svg_name in ("banner-dark.svg", "banner-light.svg"):
        svg_path = ASSETS_DIR / svg_name
        if svg_path.exists():
            svg_txt = svg_path.read_text(encoding="utf-8")
            svg_subs = [
                (
                    r"\d+ itens   \|   \d+ nos   \|   \d+ conexoes   \|   \d+ agentes",
                    f"{total} itens   |   {n_nodes} nos   |   {n_edges} conexoes   |   {n_agents} agentes",
                ),
                (r">\d+ inline<", f">{n_card} inline<"),
                (r">\d+ sob demanda<", f">{n_full} sob demanda<"),
            ]
            for pat, rep in svg_subs:
                svg_txt, count = re.subn(pat, rep, svg_txt)
                if count == 0:
                    raise RuntimeError(f"sync_readme_stats failed matching pattern in {svg_name}: {pat}")
            svg_path.write_text(svg_txt, encoding="utf-8", newline="\n")
            updated.append(str(svg_path))

    return updated


def main() -> None:
    parser = argparse.ArgumentParser(description="Build interactive 3D Skill Graph HTML.")
    parser.add_argument("--output", default=str(OUTPUT_HTML), help="Target HTML file path.")
    parser.add_argument("--exclude", default="", help="Comma-separated node IDs to exclude.")
    parser.add_argument("--render-previews", action="store_true", help="Render dark/light PNG previews into assets/.")
    parser.add_argument("--sync-readme", action="store_true", help="Sync live catalog and graph counts into README.md and README.en.md.")
    args = parser.parse_args()

    if not GRAPH_PATH.exists():
        raise FileNotFoundError(f"Missing graph file: {GRAPH_PATH}")

    exclude_ids = {item.strip() for item in args.exclude.split(",") if item.strip()}
    output_path = Path(args.output).resolve()

    payload = build_payload(exclude_ids=exclude_ids)
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", r"<\/")
    html = HTML_TEMPLATE.replace("__GRAPH_DATA_JSON__", serialized)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8", newline="\n")
    size_kb = output_path.stat().st_size / 1024

    previews: list[str] = []
    if args.render_previews:
        previews = render_previews(output_path, ASSETS_DIR)

    synced_readmes: list[str] = []
    if args.sync_readme:
        synced_readmes = sync_readme_stats()

    print(
        json.dumps(
            {
                "output": str(output_path),
                "size_kb": round(size_kb, 1),
                "nodes": len(payload["nodes"]),
                "edges": len(payload["edges"]),
                "signals": len(payload["signals"]),
                "previews": previews,
                "synced_readmes": synced_readmes,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
