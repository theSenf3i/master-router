---
name: jungian-soul-agent-skills
description: >
  Psychological Digital Twin framework based on Jungian analytical psychology (Consciousness
  Replication, Subconscious Excavation, Archetype Switching, Mirror Dialogue, Reflection Memory,
  and Self-Reflection Iteration). Use when analyzing conversation logs or personal texts to build
  a deep psychological profile, extract writing/speech style (text_style_extract), map complexes,
  triggers, shadow patterns, and compile an evolving digital twin.
---

# Jungian Soul Agent Skills (Referencia Local)

Framework open-source instalado localmente em `./Ferramentas/jungian-soul-agent-skills` (com grafo AST indexado em `graphify-out/graph.json`).

## Quando Ativar

- Ao analisar historicos de conversa ou textos pessoais para modelar personalidade, padroes inconscientes, gatilhos emocionais, sombra e persona.
- Ao construir um gemeo digital psicologico iterativo (4D: linha do tempo x cenarios x cadeia complexo-gatilho x narrativa de identidade).

## Arquivos Principais do Framework

- **Visao geral e metodologia:** `Ferramentas\jungian-soul-agent-skills\METHODOLOGY.md` e `skill.md`
- **Pipeline de 6 etapas (`skills/`):**
  1. `01-consciousness-replication.md` — Replicacao da consciencia superficial e retrato inicial
  2. `02-subconscious-excavation.md` — Escavacao de complexos, gatilhos e ciclos repetitivos
  3. `03-archetype-switching.md` — Alternancia entre Persona, Sombra, Anima/Animus e Self
  4. `04-mirror-dialogue.md` — Dialogo em espelho para validacao e confronto de pontos cegos
  5. `05-spirit-memory.md` — Memoria de reflexao revisavel e versionada
  6. `06-persona-iteration.md` — Iteracao continua e refinamento do perfil
- **Prompts especializados (`prompts/`):**
  - `text_style_extract.md` — Extracao de estilo linguistico a partir de amostras reais
  - `jungian_assessment.md`, `persona.md`, `shadow.md`, `anima-animus.md`, `self.md`, `subconscious_recall.md`
- **Templates e perfis:** `profiles/consciousness.md`, `profiles/subconscious.md`, `templates/en-US/`
- **Runtime local Python:** `core/runtime.py` e `scripts/reflection_runtime.py`

## Como Usar em Conjunto

Combine com `personality-analyzer` (HEXACO/MBTI), `sigmund-freud-skill` (mecanismos de defesa), `dhdna-profiler` (estilo cognitivo), `psychologist-analyst` (vieses e neuropsicologia), `brand-voice` (voz e dosagem) e `personanexus` / `soulcraft` (compilacao final em YAML/`SOUL.md`).
