<p align="right">
  <a href="./README.md"><strong>Portugues (BR)</strong></a> |
  <a href="./README.en.md">English</a>
</p>

# As Skills do Pera 🍐

Acervo pessoal de skills, catalogos, indices de roteamento e configuracoes para o **Antigravity** (App e CLI `agy`).

## O que tem aqui

- [`master-router/`](./master-router/) — skill roteadora principal (`/master-router`) com buscador deterministico (`scripts/route_lookup.py`) sobre o indice JSON.
- [`GUIA_SKILLS_COMANDOS.md`](./GUIA_SKILLS_COMANDOS.md) — guia rapido, direto e expositivo com os principais comandos instalados.
- [`catalogo/CATALOGO_COMPLETO_SKILLS.md`](./catalogo/CATALOGO_COMPLETO_SKILLS.md) — inventario completo (640+ skills/comandos, 72 agentes, MCPs, regras e protocolo de roteamento).
- [`catalogo/CATALOGO_INDEX.json`](./catalogo/CATALOGO_INDEX.json) — indice estruturado para consulta rapida pela IA (`master-router`) com baixo custo de tokens.
- [`catalogo/update_catalog.py`](./catalogo/update_catalog.py) — script deterministico que regenera e valida 100% do catalogo a partir dos arquivos reais em disco.
- [`skills/`](./skills/) — skills autorais versionadas (`godot-pro-stack`, `cpp-gamedev-stack`, `modular-3d-assets` e `add-coisa-top`).
- [`manifests/installed-sources.json`](./manifests/installed-sources.json) — lista reproduzivel de plugins, pacotes de skills e bibliotecas de referencia.
- `Ferramentas/` — pasta padrao local para ferramentas/bibliotecas baixadas (ignorada no Git para manter o repositorio leve).

## Principais colecoes integradas

- **Engenharia e disciplina:** `Superpowers`, `Everything Claude Code (ECC)` e `Andrej Karpathy Skills`.
- **Economia de tokens e contexto:** `Graphify` (grafos AST locais).
- **GameDev e Roblox:** `awesome-gamedev-agent-skills` (80 skills / 12 engines), `roblox-game`, `godot-pro-stack` e `cpp-gamedev-stack`.
- **Animacao, Motion e Video:** `claude-animation-skills` (11 estilos) e os 19 pacotes do `iart.ai/skills` (56 skills).
- **Produtividade:** `i-have-adhd` (ativacao manual com `/i-have-adhd`).

## Como atualizar o catalogo

```powershell
py catalogo/update_catalog.py
```
