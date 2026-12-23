<p align="right">
  <a href="./README.md"><strong>Portugues (Brasil)</strong></a> |
  <a href="./README.en.md">English</a>
</p>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg">
  <img alt="Master Router - Roteamento deterministico em grafo para agentes de IA" src="./assets/banner-light.svg" width="100%">
</picture>

<br/><br/>

**O cerebro de roteamento do seu ambiente de IA: 970 habilidades e comandos, 950 nos no grafo, 84 agentes especialistas e leitura em 2 niveis sem gastar chamada de modelo para decidir o que carregar.**

![Catalogo](https://img.shields.io/badge/Itens_no_Catalogo-970-0f172a?style=flat-square)
![Grafo](https://img.shields.io/badge/Grafo-950_nos_%7C_483_conexoes-0284c7?style=flat-square)
![Agentes](https://img.shields.io/badge/Agentes_Especialistas-84-16a34a?style=flat-square)
![Origens](https://img.shields.io/badge/Origens_Indexadas-37-475569?style=flat-square)
![Idiomas](https://img.shields.io/badge/Idiomas-PT--BR_%26_EN-d97706?style=flat-square)
![Godmode](https://img.shields.io/badge/Modo_Deus-master--router--godmode-dc2626?style=flat-square)
![Licenca](https://img.shields.io/badge/Licenca-MIT-2563eb?style=flat-square)

<br/>

[Para quem esta comecando](#para-quem-esta-comecando) · [Grafo 3D](#grafo-3d-interativo) · [Modo Deus (`/master-router-godmode`)](#modo-deus-master-router-godmode) · [Arquitetura tecnica](#para-quem-trabalha-com-codigo-arquitetura-tecnica) · [Numeros](#numeros-reais-do-acervo) · [Como usar](#como-usar-no-dia-a-dia) · [`/add-new-stuff`](#adicionar-novas-habilidades-e-ferramentas-add-new-stuff)

</div>

---

## Para quem esta comecando

Quando voce comeca a juntar guias, comandos e plugins de inteligencia artificial no computador, logo aparece um problema bem chato: ou a IA esquece que metade dessas ferramentas existe e responde no generico, ou tenta ler dezenas de manuais pesados antes de responder uma pergunta simples.

O **Master Router** resolve isso funcionando como um mapa rapido na entrada da oficina. Voce escreve o que quer fazer em Portugues ou Ingles normal, sem precisar decorar nomes de comandos. Em menos de um segundo, um script local consulta o mapa do seu computador e entrega para a IA apenas as instrucoes exatas daquele assunto.

### Na pratica: o que voce pede vs o que chega para a IA

| O que voce escreve | O que o roteador monta nos bastidores | Resultado para voce |
|---|---|---|
| *"Faz uma landing page limpa e responsiva pro meu app"* | Ativa regras de UI, anti-slop visual e layout mobile (`[card]`), filtrando qualquer manual de jogos ou backend | Pagina com cara de produto real, sem enfeite inutil nem codigo sobrando |
| *"Cria um jogo no Roblox com sistema de audio, dados salvos e UI"* | Puxa o pacote completo de Roblox (Luau, DataStore, networking, fisica, UI) + guia de audio + checagem final | Nada fica pela metade porque o sistema nao corta ferramentas quando a tarefa pede varias areas juntas |
| *"Corta esse video vertical e gera legenda em cima"* | Seleciona `ffmpeg-skill` + `shorts` + revisao de entrega, ignorando instrucoes de web ou banco de dados | Passo a passo certeiro com os comandos e formatos de video certos |

---

## Grafo 3D interativo

**[Veja e mexa no grafo completo em 3D aqui](https://thesenf3i.github.io/master-router/)** (abre direto no navegador via GitHub Pages deste repositorio, com orbita 3D, isolamento por dominio, inspecao de cada skill e simulador de roteamento ao vivo).

<a href="https://thesenf3i.github.io/master-router/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/master-router-3d-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./assets/master-router-3d-light.png">
    <img alt="Preview em 3D do grafo completo do Master Router (950 nos e 483 conexoes)" src="./assets/master-router-3d-light.png" width="100%">
  </picture>
</a>

> Localmente neste repo, o visualizador fica em [docs/index.html](./docs/index.html). Para abrir sem erro de `importmap`, suba `py -m http.server 41793 --bind 127.0.0.1 --directory docs` ou gere de novo com `py catalogo/build_graph_html.py`.

---

## Modo Deus (`/master-router-godmode`)

> [!WARNING]
> **Economia de tokens desligada por escolha propria.** O `/master-router-godmode` e de ativacao estritamente manual (`disable-model-invocation: true`) e existe para quando voce nao quer atalho nem resumo: quer **100% de potencia, profundidade maxima e revisao pesada**.

No modo padrao, o roteador equilibra qualidade e cota usando cartoes resumidos (`[card]`) e expansao de 1 salto. Quando o projeto e critico ou complexo demais para economizar contexto, o **Modo Deus** muda completamente o comportamento:

| Comportamento | Modo Padrao (`/master-router`) | Modo Deus (`/master-router-godmode`) |
|---|---|---|
| **Objetivo** | Equilibrio entre qualidade alta e economia de tokens | **100% potencia e qualidade maxima** acima de economia |
| **Profundidade no grafo** | 1 salto a partir das ancoras | **2 saltos completos** (`Hop 0 -> Hop 1 -> Hop 2`) com rastreamento de caminho |
| **Leitura das skills** | 2 niveis (`[card]` inline + `[full-read]` seletivo) | **Leitura integral (`[full-read]`)** em todas as skills selecionadas |
| **Pipeline e agentes** | Calibrado automaticamente (Tier 1, 2 ou 3) | **Sempre Tier 3** (Conselho, arquitetura, time paralelo, critica adversarial e prova real + ate 8 agentes) |
| **Confirmacao previa** | Executa direto em modo Opcao A | **Portao obrigatorio:** mostra aviso, plano e lista completa das skills e **so executa depois da sua aprovacao** |

### Como o `/master-router-godmode` executa passo a passo

1. **Analise profunda do pedido:** quebra o que voce pediu em objetivo principal, subdominios (codigo, UI, audio, video, fisica, seguranca, testes) e extrai keywords completas em PT-BR e EN.
2. **Travessia completa do grafo (`--godmode`):** roda `route_lookup.py --godmode`, puxa todas as conexoes em 2 saltos e ainda checa o `CATALOGO_INDEX.json` caso falte alguma skill especifica.
3. **Aviso e portao de confirmacao (para e espera):** lista tudo que vai ser carregado, os caminhos do grafo que levaram a cada skill e os agentes/MCPs envolvidos. Voce pode aprovar, adicionar ou remover qualquer item antes de gastar tokens lendo os manuais completos.
4. **Execucao em potencia maxima:** apos o seu ok, faz `read_file` integral em cada skill aprovada, roda Conselho/arquitetura, implementa sem atalhos, passa por revisao critica e entrega com prova real executada.

```powershell
# Testar o motor do Modo Deus direto no terminal
py master-router/scripts/route_lookup.py "criar jogo no roblox com sistema de audio, datastore, ui e fisica" --godmode
```

---

## Para quem trabalha com codigo (arquitetura tecnica)

Por baixo do capot, este repositorio junta um acervo versionado de skills, agentes e regras com um **motor deterministico em Python** (`master-router/scripts/route_lookup.py`) apoiado por dois indices gerados em disco: `catalogo/CATALOGO_INDEX.json` e `catalogo/SKILL_GRAPH.json`.

```mermaid
flowchart LR
    A["Pedido em PT-BR ou EN"] --> B["Extracao de palavras-chave"]
    B --> C["route_lookup.py (Python local, zero LLM)"]
    C --> D["SKILL_GRAPH.json (950 nos, 483 conexoes)"]
    D --> E["Expansao 1-salto (ou 2 saltos no Modo Deus) + filtro de ruido + supersedes"]
    E --> F["Tier 1, 2 ou 3 + leitura em 2 niveis"]
    F --> G["[card] inline (386 nos)"]
    F --> H["[full-read] sob demanda (564 nos)"]
    G --> I["Execucao + prova real obrigatoria"]
    H --> I
```

### Decisoes de engenharia do roteador

- **Zero chamada de LLM no lookup:** `route_lookup.py` pontua sinais bilingues (`DOMAIN_SIGNALS`), expande 1 salto por arestas `composes_with` e `references`, rebaixa skills antigas marcadas com `supersedes` e bloqueia falsos positivos por palavras genericas. Roda offline e entrega JSON estruturado via `--json`.
- **Sem teto artificial em tarefas multi-dominio:** o roteador nunca corta skills essenciais por limite arbitrario. Se o pedido envolve engine 3D, fisica, audio e UI ao mesmo tempo, o subgrafo inteiro sobe junto.
- **Calibragem automatica por Tier (1, 2 e 3):**

| Nivel | Quando ativa | O que entra no fluxo |
|---|---|---|
| **Tier 1** | Ajustes curtos, correcoes pontuais, tarefas simples | Pipeline enxuto (`/karpathy-guidelines` + `/verification-before-completion`), sem peso morto |
| **Tier 2** | Features medias, bugs com multiplos arquivos, criacao de UI/API | Soma `/code-review`, skills especificas do dominio e agentes revisores |
| **Tier 3** | Arquitetura do zero, refatoracoes grandes, multi-modulo | Sobe `/council`, orquestracao paralela, critica rigorosa e plano estruturado antes de editar |
| **Modo Deus (`/master-router-godmode`)** | Invocacao manual quando qualidade vence qualquer economia de tokens | Desliga a economia de cota, percorre **2 saltos completos** no grafo (`--godmode`), coloca todas as skills conectadas em `[full-read]` integral e **exige confirmacao explicita** antes de executar |

- **Leitura em 2 niveis (`[card]` vs `[full-read]`):**

| Nivel no Grafo | Quantidade | Papel pratico | Custo no prompt |
|---|---:|---|---|
| **Cartao resumido (`[card]`)** | 386 nos | Regras de disciplina, revisao, acessibilidade, estilo e checklists curtos | Zero leitura extra de disco; a regra ja vem resumida no resultado da busca |
| **Leitura completa (`[full-read]`)** | 564 nos | Manuais tecnicos densos de frameworks, engines, video, CLI e auditoria | Leitura sob demanda apenas das skills que realmente entraram no subgrafo ativo |

> [!IMPORTANT]
> **Travas de seguranca do fluxo:** o mapeamento de codigo com `/graphify` nunca roda sozinho em projetos comuns (aparece apenas como sugestao de uma linha quando o repositorio e medio ou grande). Skills marcadas como `manual_only` (como `/i-have-adhd`) tambem nunca disparam sem pedido explicito.

---

## Numeros reais do acervo

Estes numeros sao gerados direto do disco pelo script `catalogo/update_catalog.py`:

| Componente | Quantidade | Detalhes |
|---|---:|---|
| **Itens invocaveis no catalogo** | **970** | 850 habilidades, 21 nativas do Antigravity e 99 comandos ([CATALOGO_INDEX.json](./catalogo/CATALOGO_INDEX.json)) |
| **Nos no grafo de habilidades** | **950** | 386 em cartao resumido (`[card]`) e 564 em leitura completa (`[full-read]`) ([SKILL_GRAPH.json](./catalogo/SKILL_GRAPH.json)) |
| **Conexoes no grafo** | **483** | Arestas `composes_with`, `references` e `supersedes` |
| **Agentes especializados** | **84** | Revisores, arquitetos, analistas de dominio e especialistas de stack |
| **Origens indexadas** | **37** | 35 pacotes e extensoes + skills globais + built-ins ([installed-sources.json](./manifests/installed-sources.json)) |
| **Arquivos de regras ativas** | **123** | Padroes organizados por linguagem e pilha tecnologica |
| **Servidores MCP registrados** | **6** | Integracoes de design, tarefas e automacao mapeadas no indice |

## Onde voce pode rodar

- **Antigravity (IDE e CLI `agy`):** o `/master-router` funciona como skill de entrada para qualquer projeto aberto no workspace.
- **Direto no `gemini.google.com` com o [Patchbay Pro](https://github.com/theSenf3i/Patchbay-pro):** extensao local gratuita sem API key que le `route_lookup.py`, `CATALOGO_INDEX.json` e `SKILL_GRAPH.json` direto do seu PC dentro da aba do Gemini Web.

---

## Organizacao das pastas

```text
master-router/
├── assets/
│   ├── banner-dark.svg               # Identidade visual (tema escuro)
│   ├── banner-light.svg              # Identidade visual (tema claro)
│   ├── master-router-3d-dark.png     # Preview do grafo 3D (tema escuro)
│   └── master-router-3d-light.png    # Preview do grafo 3D (tema claro)
├── master-router/
│   ├── SKILL.md                      # Definicao e protocolo de 4 passos do roteador
│   ├── scripts/route_lookup.py       # Motor de busca deterministico em grafo (CLI + JSON)
│   └── references/                   # Regras de Tier, desempates por dominio e cenarios de teste
├── catalogo/
│   ├── update_catalog.py             # Gerador deterministico do catalogo, indice e grafo
│   ├── build_graph_html.py           # Gerador do visualizador 3D interativo em Three.js
│   ├── SKILL_GRAPH.json              # Grafo vivo com nos, arestas e micro-cards
│   ├── CATALOGO_INDEX.json           # Indice estruturado para consulta rapida
│   └── CATALOGO_COMPLETO_SKILLS.md   # Inventario completo em Markdown
├── docs/
│   └── index.html                    # Visualizador 3D interativo publicado via GitHub Pages (/docs)
├── skills/
│   ├── add-new-stuff/                # Fluxo guiado para instalar, catalogar, atualizar grafo e subir
│   ├── master-router-godmode/        # Modo Deus manual (2 saltos no grafo, full-read total e confirmacao previa)
│   ├── godot-pro-stack/              # Pilha avancada para Godot 4 (terreno, voxel, fisica, VFX)
│   ├── cpp-gamedev-stack/            # Bibliotecas nativas em C++ para engine e simulacao
│   ├── modular-3d-assets/            # Guia de reuso modular de modelos 3D e animacoes
│   ├── jungian-soul-agent-skills/    # Referencia do framework de gemeo digital psicologico junguiano
│   ├── camera-techniques/            # Direcao de camera, enquadramento e movimento para video
│   └── audio-for-video/              # Captacao, mixagem e masterizacao de audio para video
├── tests/
│   └── test_master_router.py         # Suite automatizada (roteamento, Modo Deus, paridade e protecao zero-PII)
├── manifests/
│   └── installed-sources.json        # Registro reproduzivel de plugins, skills e ferramentas
├── GUIA_SKILLS_COMANDOS.md           # Guia direto de consulta para comandos do dia a dia
├── LICENSE                           # Licenca MIT
├── SECURITY.md                       # Politica de seguranca e reporte privado de vulnerabilidades
├── README.md                         # Documentacao em Portugues (Brasil)
├── README.en.md                      # Documentacao em Ingles
└── Ferramentas/                      # Pasta local ignorada pelo Git para clones e binarios pesados
```

---

## Colecoes integradas por area

<details>
<summary><strong>Abrir lista completa das colecoes mapeadas no indice</strong></summary>

- **Engenharia, disciplina e verificacao:** `Superpowers`, `Everything Claude Code`, `Andrej Karpathy Skills`, `Ponytail` e `Matt Pocock Skills`.
- **Interfaces visuais, web e design:** `Impeccable`, `Hallmark`, `UI/UX Pro Max`, `Anti-Slop`, `Unslop Anything`, `Emil Kowalski Skills`, `Figma`, `Canva` e `Inkworks`.
- **Desenvolvimento de jogos e 3D:** `awesome-gamedev-agent-skills` (12 engines), `Blender Skills` (95 skills + `blender-mcp`), `roblox-game`, `pixelcore`, `godot-pro-stack`, `cpp-gamedev-stack` e `modular-3d-assets`.
- **Video, animacao, cortes e audio:** `video-use`, `ffmpeg-skill`, `camera-techniques`, `audio-for-video`, `shorts`, `ghost-editor`, `make-the-film`, `repo-launch-video`, `claude-animation-skills` e os pacotes `iart.ai` (Remotion, Manim, animacoes web e shorts verticais).
- **Psicologia, psicanalise e personas:** `jungian-soul-agent-skills`, `sigmund-freud-skill`, `personanexus`, `soulcraft`, `personality-analyzer`, `dhdna-profiler` e lentes analiticas humanas (`amplihack`).
- **Seguranca e auditoria de codigo:** `Cloudflare security-audit`, `Trail of Bits skills`, `Strix` e revisores dedicados.
- **Grafos de codigo, specs e utilitarios CLI:** `Graphify`, `Understand-Anything`, `Spec-Kit`, `Task Master`, `yt-dlp` e `Whisper`.
- **Produtividade sob demanda:** `i-have-adhd` (ativacao estritamente manual com `/i-have-adhd`).

</details>

---

## Como usar no dia a dia

### 1. Clonar o repositorio

```powershell
git clone https://github.com/theSenf3i/master-router.git
cd master-router
```

### 2. Consultar o grafo direto no terminal

Teste qualquer pedido em Portugues ou Ingles:

```powershell
# Exemplo em Portugues
py master-router/scripts/route_lookup.py "jogo no roblox com sistema de audio, datastore, ui e fisica"

# Exemplo em Ingles com saida JSON (usado por integracoes como o Patchbay Pro)
py master-router/scripts/route_lookup.py "build a python fastapi api with strict validation and pytest" --json
```

Parametros uteis do `route_lookup.py`: `--godmode`, `--cwd <pasta>`, `--category "<categoria>"`, `--min-score 28`, `--top 0` e `--json`.

### 3. Atualizar catalogo e grafo depois de mexer nas skills

```powershell
py catalogo/update_catalog.py
py catalogo/build_graph_html.py --render-previews --sync-readme
```

O primeiro script varre o ambiente local, regenera `CATALOGO_COMPLETO_SKILLS.md`, `CATALOGO_INDEX.json` e `SKILL_GRAPH.json`, e valida descricoes. O segundo reconstroi o grafo 3D em `docs/index.html`, renderiza os previews escuro/claro em `assets/` e sincroniza os numeros de `README.md` e `README.en.md`. Tudo local em Python, sem chamadas de modelo.

### Adicionar novas habilidades e ferramentas (`/add-new-stuff`)

Para instalar qualquer skill, plugin, servidor MCP, ferramenta CLI ou repositorio sem esquecer nenhum arquivo pelo caminho, use o comando `/add-new-stuff` passando o link ou nome do item:

1. **Inspecao sem alterar nada:** identifica se e plugin, skill, MCP, CLI ou biblioteca de codigo.
2. **Confirmacao:** mostra onde vai instalar, o comando exato e o que sera atualizado, esperando seu ok.
3. **Instalacao e grafo:** instala no diretorio certo (e roda `graphify` local quando e biblioteca de codigo em `Ferramentas/`).
4. **Reindexacao e visual 3D:** atualiza `manifests/installed-sources.json`, roda `update_catalog.py`, regenera `docs/index.html`, previews `assets/master-router-3d-*.png` e numeros dos READMEs com `build_graph_html.py --render-previews --sync-readme`, e sincroniza o `GUIA_SKILLS_COMANDOS.md`.
5. **Envio limpo:** confere o `git status`, roda a suite de testes (`py -m unittest discover -s tests -v`), faz commit sem emojis e sobe direto para `theSenf3i/master-router`.

---

## Licenca

Distribuido sob a licenca [MIT](./LICENSE). Consulte [SECURITY.md](./SECURITY.md) para diretrizes de seguranca e reporte privado de vulnerabilidades.
