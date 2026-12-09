<p align="right">
  <a href="./README.md"><strong>Portugues (BR)</strong></a> |
  <a href="./README.en.md">English</a>
</p>

<div align="center">

# As Skills do Pera

**Um cerebro organizado em grafo para o Antigravity: 817 skills e comandos, 84 agentes e zero desperdicio de tokens tentando adivinhar o que usar.**

![Skills](https://img.shields.io/badge/Invocaveis-817-0f172a?style=for-the-badge)
![Graph Nodes](https://img.shields.io/badge/Grafo-798_nos_%7C_380_arestas-0284c7?style=for-the-badge)
![Agents](https://img.shields.io/badge/Agentes-84-16a34a?style=for-the-badge)
![Plugins](https://img.shields.io/badge/Plugins-31-7c3aed?style=for-the-badge)
![Languages](https://img.shields.io/badge/Bilingue-PT--BR_%7C_EN-ea580c?style=for-the-badge)

</div>

---

## O que e isso aqui (explicado sem enrolacao)

Quando voce comeca a colecionar skills, plugins e agentes de IA, bate um problema real bem rapido: **voce instala centenas de ferramentas boas, mas a IA ou esquece que elas existem, ou queima metade da sua cota so lendo manuais enormes antes de escrever a primeira linha de codigo.**

Este repositorio resolve isso de forma pratica e deterministica:

- **Para quem e leigo:** pense nisso como uma **oficina gigante com um mapa inteligente na porta**. Voce chega e pede *"faz um jogo no Roblox com audio"* ou *"cria uma landing page limpa"*. Em vez de sair abrindo 800 gavetas no escuro, um script local consulta o mapa em menos de 1 segundo e entrega para a IA exatamente as ferramentas certas daquela area.
- **Para quem e tecnico:** e um acervo versionado para o **Antigravity** (App e CLI `agy`) acoplado a um **grafo deterministico de skills** (`SKILL_GRAPH.json`) gerado em Python sem gastar 1 token de LLM. O roteador (`/master-router`) extrai keywords em PT-BR/EN, expande o cluster completo por arestas (`composes_with`, `references`, `supersedes`) e aplica **leitura em 2 niveis** (`[card]` inline + `[full-read]` seletivo) para manter potencia maxima com custo reduzido.

---

## Como a arquitetura funciona por dentro

```mermaid
flowchart LR
    A["Pedido do Usuario (PT-BR ou EN)"] --> B["Extracao de Keywords Tecnicas"]
    B --> C["route_lookup.py (Busca Deterministica)"]
    C --> D["SKILL_GRAPH.json (798 nos / 380 arestas)"]
    D --> E["Expansao 1-Hop (composes_with / supersedes)"]
    E --> F["Skills [card]: regras inline (zero read_file)"]
    E --> G["Skills [full-read]: leitura completa sob demanda"]
    F --> H["Execucao + Prova Real (testes / build / ffprobe)"]
    G --> H
```

### Leitura em 2 Niveis (potencia sem derreter a cota)

Em vez de escolher entre "ler tudo e queimar tokens" ou "limitar skills e perder qualidade", o grafo separa cada no em dois niveis:

| Modo no Grafo | Quantidade Atual | Quando e usado | Custo de Leitura |
|---|---:|---|---|
| **`[card]`** | 289 nos | Skills de disciplina, revisao, UI/anti-slop e checklists curtos (`karpathy-guidelines`, `verification-before-completion`, `antislop`, `audio-design`, `slides`, etc.) | **Zero `read_file`** — o micro-card executavel ja vem embutido na resposta do roteador |
| **`[full-read]`** | 509 nos | Skills tecnicas densas com receitas de codigo, APIs ou fluxos rigidos (`roblox-*`, `fps-shooter`, `remotion-video`, `ffmpeg-skill`, `api-design`, `add-coisa-top`, etc.) | **`read_file` cirurgico** — lidas por completo apenas quando realmente entram no subgrafo da tarefa |

> [!IMPORTANT]
> **Potencia sem teto artificial:** se o pedido envolver varios subdominios ao mesmo tempo (por exemplo, um jogo no Roblox com audio, UI, fisica e datastore), o grafo ativa **todo o cluster necessario** sem cortar skills importantes — ao mesmo tempo em que filtra palavras genericas e falsos positivos (para uma landing page nunca puxar skill de GameDev por acidente).

---

## Numeros do Acervo Atual

| Componente | Quantidade | Onde vive |
|---|---:|---|
| **Itens invocaveis no catalogo** | **817** | `701` skills + `17` built-in + `99` comandos ([CATALOGO_INDEX.json](./catalogo/CATALOGO_INDEX.json)) |
| **Nos no Grafo de Skills** | **798** | `289` `[card]` + `509` `[full-read]` ([SKILL_GRAPH.json](./catalogo/SKILL_GRAPH.json)) |
| **Arestas no Grafo** | **380** | Relacoes `composes_with`, `references` e `supersedes` |
| **Agentes especializados** | **84** | Revisores, arquitetos e especialistas em plugins |
| **Plugins instalados** | **31** | Registrados em [installed-sources.json](./manifests/installed-sources.json) |
| **Regras ativas** | **123** | Regras por stack/linguagem indexadas no catalogo |
| **Bibliotecas e ferramentas locais** | **10+ repos + 1 pack 3D** | `gamedev-libs` + `Ferramentas/Godot models base` (88 modelos modulares) |

---

## Mapa do Repositorio

```text
my-skills/
├── master-router/
│   ├── SKILL.md                     # Skill roteadora bilingue (PT-BR / EN)
│   ├── scripts/route_lookup.py      # Motor de busca em grafo + expansao 1-hop + filtro de ruido
│   └── references/                  # Cenarios de pressao, tiers e regras de desempate
├── catalogo/
│   ├── update_catalog.py            # Gerador deterministico (catalogo + JSON + grafo em ~2s)
│   ├── SKILL_GRAPH.json             # Grafo vivo de skills, arestas e micro-cards
│   ├── CATALOGO_INDEX.json          # Indice estruturado completo
│   └── CATALOGO_COMPLETO_SKILLS.md  # Inventario legivel para humanos
├── skills/
│   ├── add-coisa-top/               # Skill de ingestao completa (instala, cataloga, atualiza grafo e faz push)
│   ├── godot-pro-stack/             # Extensoes avancadas de Godot 4 (Terrain3D, Voxel, Jolt, Effekseer)
│   ├── cpp-gamedev-stack/           # Stack nativa C++ (bgfx, JoltPhysics, Recast, ozz, meshoptimizer)
│   └── modular-3d-assets/           # Reuso modular de 88 assets 3D antes de modelar do zero
├── manifests/
│   └── installed-sources.json       # Manifesto reproduzivel de tudo que esta instalado
├── GUIA_SKILLS_COMANDOS.md          # Guia rapido e direto de comandos do dia a dia
└── Ferramentas/                     # Pasta local para clones/ferramentas (ignorada no Git)
```

---

## Principais Colecoes Integradas

<details>
<summary><strong>Ver todas as colecoes por area (clique para expandir)</strong></summary>

- **Engenharia, Disciplina e Verificacao:** `Superpowers`, `Everything Claude Code (ECC)`, `Andrej Karpathy Skills`, `Ponytail` e `Matt Pocock Skills`.
- **Frontend, UI e Anti-Slop:** `Impeccable`, `Hallmark`, `UI/UX Pro Max`, `Anti-Slop`, `Figma` e `Canva`.
- **GameDev e Roblox:** `awesome-gamedev-agent-skills` (80 skills / 12 engines), `roblox-game`, `godot-pro-stack`, `cpp-gamedev-stack` e `modular-3d-assets`.
- **Video, Motion Graphics e Animacao:** `claude-animation-skills` (11 estilos) e os 19 pacotes do `iart.ai/skills` (Remotion, Manim, GSAP, Lottie, WebGL, Reels e Shorts).
- **Seguranca e Auditoria:** `Cloudflare security-audit`, `Trail of Bits skills`, `Strix` e revisores de seguranca do ECC.
- **Grafos de Codigo e Planejamento:** `Graphify` (grafos AST locais sob demanda), `Understand-Anything`, `Spec-Kit` e `Task Master AI` (MCP).
- **Produtividade (ativacao manual):** `i-have-adhd` (so liga quando voce digita `/i-have-adhd`).

</details>

---

## Como Usar no Dia a Dia

### 1. Consultar o grafo diretamente pelo terminal

```powershell
# Exemplo em portugues (cluster completo de Roblox + audio)
py master-router/scripts/route_lookup.py "jogo no roblox com sistema de audio, datastore, ui e fisica"

# Exemplo em ingles (API Python + seguranca)
py master-router/scripts/route_lookup.py "build a python fastapi api with strict url validation security and pytest"
```

### 2. Regenerar o catalogo e o grafo apos instalar qualquer novidade

```powershell
py catalogo/update_catalog.py
```

O script varre os arquivos reais em disco, gera `CATALOGO_COMPLETO_SKILLS.md`, `CATALOGO_INDEX.json` e `SKILL_GRAPH.json`, e valida automaticamente se ha descricoes vazias ou glitches de formatacao.

### 3. Adicionar novas skills, plugins, MCPs ou ferramentas

Basta acionar `/add-coisa-top` passando o link ou nome da ferramenta. A skill inspeciona primeiro, pede sua confirmacao, instala no lugar certo, atualiza o manifesto, regenera o **catalogo + grafo (`SKILL_GRAPH.json`)**, atualiza o guia rapido e sincroniza o repositorio no GitHub.

> [!TIP]
> **Economia sem dor de cabeca:** o `/graphify` nunca roda sozinho durante tarefas comuns — ele so e sugerido em 1 linha quando um repositorio de codigo e grande o bastante para compensar o grafo AST local. Ja o grafo das proprias skills (`SKILL_GRAPH.json`) e 100% deterministico em Python e nao custa nada para reconstruir.
