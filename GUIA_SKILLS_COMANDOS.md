# Guia de Skills e Comandos (Antigravity)

Referencia direta e objetiva das skills e comandos instalados neste ambiente.

Ultima atualizacao: 2026-12-23

---

## Como acionar skills no Antigravity

- **Acionamento automatico:** descreva a tarefa normalmente. O agente verifica os metadados das skills instaladas e carrega a que corresponde ao pedido.
- **Acionamento manual:** digite `/nome-da-skill` seguido do seu pedido no chat para forcar a execucao imediata daquela skill.

---

## 0. Master Router (`/master-router`) — Ponto de Entrada Principal

- **Instalacao:** `~/.gemini/config/skills/master-router/` (versionada em `./master-router/`)
- **Motor de busca:** `scripts/route_lookup.py` sobre `CATALOGO_INDEX.json` (nao carrega o catalogo inteiro no contexto)

- **`/master-router <seu pedido>`**
  - **O que faz:** classifica a complexidade da tarefa (Tier 1, 2 ou 3), busca deterministicamente as melhores skills, agentes e MCPs instalados, imprime um aviso ultra-curto (1-2 linhas) listando o que ativou, **carrega via `read_file` e executa imediatamente** (Opcao A).
  - **Escala automatica:** em tarefas grandes ou complexas (Tier 3), aciona `/council`, time paralelo (`/subagent-driven-development`, `/dispatching-parallel-agents`, `/dev-team`) e critica rigorosa (`/gan-style-harness`, `/code-review`, `/agent-self-evaluation`, `/verification-before-completion`) para entregar 100% pronto na primeira.
  - **Regras de protecao:** nunca aciona `/graphify` sozinho (apenas recomenda em 1 linha quando faz sentido em projetos medios/grandes) e nunca liga `/i-have-adhd` sem pedido explicito.
  - **Exemplo:** `/master-router cria uma cidade 3D no Godot 4 com ruas modulares, predios e sistema de inventario`

---

## 1. Superpowers (`v7.0.2`)

- **Origem:** `https://github.com/obra/superpowers`
- **Instalacao:** `~/.gemini/config/plugins/superpowers`
- **Objetivo:** impor disciplina de engenharia antes e durante a escrita de codigo (alinhamento, planejamento, testes primeiro, revisao e verificacao).

### Fluxo padrao de uso

```text
/brainstorming -> /writing-plans -> /executing-plans (ou /subagent-driven-development)
  -> /test-driven-development -> /verification-before-completion -> /finishing-a-development-branch
```

### Planejamento e execucao

- **`/brainstorming`**
  - **O que faz:** conduz uma conversa curta de perguntas e opcoes para definir requisitos, escopo e arquitetura antes de gerar codigo.
  - **Exemplo:** `/brainstorming quero criar um sistema de inventario com slots e peso para meu jogo`

- **`/writing-plans`**
  - **O que faz:** converte os requisitos em um plano de implementacao detalhado, definindo arquivos, etapas e testes antes de editar o projeto.
  - **Exemplo:** `/writing-plans monta o plano de implementacao para a tela de login com JWT`

- **`/executing-plans`**
  - **O que faz:** executa um plano de implementacao ja definido diretamente na sessao atual, seguindo as etapas em sequencia.
  - **Exemplo:** `/executing-plans executa o plano de implementacao que definimos`

- **`/subagent-driven-development`**
  - **O que faz:** distribui tarefas independentes de um plano para subagentes e executa revisao em duas etapas (aderencia a especificacao e qualidade de codigo).
  - **Exemplo:** `/subagent-driven-development executa as tarefas independentes do plano usando subagentes`

- **`/dispatching-parallel-agents`**
  - **O que faz:** dispara duas ou mais tarefas independentes ao mesmo tempo quando nao ha dependencia sequencial nem estado compartilhado entre elas.
  - **Exemplo:** `/dispatching-parallel-agents investiga esses 3 erros em modulos separados ao mesmo tempo`

### Qualidade, testes e debug

- **`/test-driven-development`**
  - **O que faz:** aplica o ciclo RED-GREEN-REFACTOR: escreve primeiro um teste que falha, implementa o minimo para passar e depois refatora.
  - **Exemplo:** `/test-driven-development implementa o calculo de frete usando TDD`

- **`/systematic-debugging`**
  - **O que faz:** investiga bugs em 4 fases para encontrar a causa raiz antes de propor ou aplicar qualquer correcao.
  - **Exemplo:** `/systematic-debugging o servidor cai com erro 500 quando o payload vem sem campo email`

- **`/verification-before-completion`**
  - **O que faz:** exige a execucao real de testes, builds ou comandos de validacao e a leitura da saida antes de declarar qualquer tarefa como concluida.
  - **Exemplo:** `/verification-before-completion confere se todos os testes e o build estao passando de verdade`

### Git, branches e revisao

- **`/using-git-worktrees`**
  - **O que faz:** cria uma worktree ou workspace Git isolado para desenvolver uma feature sem alterar a branch principal em uso.
  - **Exemplo:** `/using-git-worktrees cria uma worktree isolada para trabalhar na feature de pagamentos`

- **`/requesting-code-review`**
  - **O que faz:** executa uma revisao tecnica das alteracoes feitas contra os requisitos antes de integrar ou abrir PR.
  - **Exemplo:** `/requesting-code-review revisa minhas mudancas atuais antes de fechar a branch`

- **`/receiving-code-review`**
  - **O que faz:** avalia comentarios de revisao de codigo com criterio tecnico e verificacao antes de aplicar mudancas sugeridas.
  - **Exemplo:** `/receiving-code-review analisa esses comentarios do PR e aplica apenas o que fizer sentido`

- **`/finishing-a-development-branch`**
  - **O que faz:** apos os testes passarem, apresenta e executa a decisao final da branch (merge local, criar PR, manter ou descartar) e limpa a worktree.
  - **Exemplo:** `/finishing-a-development-branch tudo testado, prepara para integrar na main`

### Meta e diagnostico

- **`/using-superpowers`**
  - **O que faz:** instrui o agente a verificar e carregar as skills aplicaveis logo no inicio da conversa antes de responder ou agir.
  - **Exemplo:** `/using-superpowers siga as skills aplicaveis para esta tarefa`

- **`/writing-skills`**
  - **O que faz:** orienta a criacao, edicao e validacao de novos arquivos `SKILL.md` para padronizar fluxos recorrentes.
  - **Exemplo:** `/writing-skills cria uma skill nova para padronizar meus deploys`

- **`/diagnosing-superpowers`**
  - **O que faz:** inspeciona o historico da sessao para identificar por que uma skill falhou, nao disparou ou desviou do plano.
  - **Exemplo:** `/diagnosing-superpowers analisa o que deu errado nesta sessao`

---

## 2. Andrej Karpathy Skills (`v1.0.0`)

- **Origem:** `https://github.com/multica-ai/andrej-karpathy-skills`
- **Instalacao:** `~/.gemini/config/plugins/andrej-karpathy-skills`
- **Objetivo:** reduzir erros comuns de LLMs ao programar (excesso de abstracoes, mudancas fora do escopo e suposicoes silenciosas).

- **`/karpathy-guidelines`**
  - **O que faz:** aplica quatro diretrizes ao escrever, revisar ou refatorar codigo:
    1. **Think Before Coding:** explicitar suposicoes, ambiguidades e tradeoffs antes de codar.
    2. **Simplicity First:** escrever o minimo de codigo necessario, sem abstracoes ou configuracoes especulativas.
    3. **Surgical Changes:** alterar apenas o necessario para o pedido, sem refatorar codigo ou comentarios vizinhos nao relacionados (removendo apenas imports/variaveis que a propria mudanca tornou orfaos).
    4. **Goal-Driven Execution:** transformar tarefas em criterios verificaveis (testes/checagens) e iterar ate atender.
  - **Exemplo:** `/karpathy-guidelines refatora a funcao de autenticacao sem alterar arquivos vizinhos`

---

## 3. I Have ADHD (`v0.5.0`)

- **Instalacao:** `~/.gemini/config/plugins/i-have-adhd`
- **Ativacao:** manual (`disable-model-invocation: true` — nao dispara sozinho; precisa ser chamado com `/i-have-adhd`).

- **`/i-have-adhd`**
  - **O que faz:** ativa um modo de resposta persistente para toda a sessao que formata a saida para facilitar foco e execucao imediata:
    - Comeca direto com a proxima acao concreta (sem introducao, recap ou despedida).
    - Numera etapas com uma acao objetiva por passo.
    - Reafirma o estado atual entre turnos (ex.: passo atual de total).
    - Fornece estimativas de tempo concretas e destaca claramente o que ja foi concluido.
    - Suprime tangentes e limita listas visiveis a no maximo 5 itens por grupo.
  - **Como desligar:** envie `stop adhd mode` ou `normal mode` no chat.
  - **Exemplo:** `/i-have-adhd me ajuda a configurar o deploy desse projeto passo a passo`

---

## 4. Graphify (`v0.9.127`)

- **Origem:** `https://github.com/Graphify-Labs/graphify`
- **Skill:** `~/.gemini/config/skills/graphify/SKILL.md`
- **CLI:** `~/.local/bin/graphify`
- **Objetivo:** transformar codigo, docs, PDFs, imagens e videos em um grafo de conhecimento persistente (`graphify-out/`) para consultar arquitetura e dependencias consumindo menos tokens.

### Comandos no chat (via skill)

- **`/graphify .`** (ou `/graphify <pasta>`)
  - **O que faz:** analisa o diretorio alvo (AST local para codigo e extracao semantica para docs/midia) e gera `graphify-out/graph.json`, `GRAPH_REPORT.md` e `graph.html`.
- **`/graphify <pasta> --update`**
  - **O que faz:** reprocessa apenas os arquivos novos ou alterados desde a ultima geracao e atualiza o grafo existente.
- **`/graphify <pasta> --mode deep`**
  - **O que faz:** executa uma extracao mais profunda, gerando mais conexoes inferidas (`INFERRED`) entre conceitos e arquivos.
- **`/graphify query "<pergunta>"`**
  - **O que faz:** busca no grafo um subgrafo relevante para responder a uma pergunta sobre como algo funciona ou se conecta no projeto.
- **`/graphify path "<origem>" "<destino>"`**
  - **O que faz:** encontra e exibe o caminho mais curto entre dois conceitos, simbolos ou modulos no grafo.
- **`/graphify explain "<conceito>"`**
  - **O que faz:** explica um no ou componente especifico usando suas conexoes e localizacoes registradas no grafo.

### Comandos no terminal (PowerShell / CMD)

- **`graphify update .`**
  - **O que faz:** atualiza o grafo localmente usando apenas AST (rapido e sem custo de API) apos alteracoes no codigo.
- **`graphify def <nome>`**
  - **O que faz:** mostra exatamente onde um simbolo (funcao, classe, variavel) esta definido com arquivo e linha.
- **`graphify callers <nome>`**
  - **O que faz:** lista quem chama uma funcao ou simbolo especifico, permitindo medir impacto antes de editar.
- **`graphify callees <nome>`**
  - **O que faz:** lista todas as funcoes ou simbolos chamados por um determinado simbolo.
- **`graphify chain <origem> <destino>`**
  - **O que faz:** mostra a cadeia de chamadas passo a passo de um ponto de origem ate um destino, com arquivo e linha por salto.
- **`graphify outline <arquivo>`**
  - **O que faz:** exibe o resumo dos simbolos de um arquivo com seus numeros de linha, evitando abrir o arquivo inteiro.
- **`graphify antigravity install`**
  - **O que faz:** instala dentro do projeto atual as regras e workflows do Graphify (`.agents/rules/graphify.md` e `.agents/workflows/graphify.md`) para o Antigravity consultar o grafo automaticamente.

---

## 5. Awesome GameDev Agent Skills (`80 skills`)

- **Origem:** `https://github.com/gamedev-skills/awesome-gamedev-agent-skills`
- **Instalacao:** `~/.gemini/config/skills/` (instalado via `npx skills add gamedev-skills/awesome-gamedev-agent-skills -g -a antigravity -s '*' --copy -y`)
- **Objetivo:** fornecer playbooks especializados para desenvolvimento de jogos em 12 engines, alem de disciplinas tecnicas, generos e workflows de publicacao.

### Ponto de entrada principal

- **`/router`**
  - **O que faz:** detecta automaticamente a engine do projeto (por arquivos como `project.godot`, `Packages/manifest.json`, `.uproject`, etc.), classifica a tarefa e seleciona apenas as 2 ou 3 skills necessarias antes de gerar codigo.
  - **Quando usar:** no inicio de qualquer tarefa de gamedev quando voce nao quiser escolher manualmente os nomes das skills especificas.
  - **Exemplo:** `/router adiciona pulo duplo e coyote time no meu personagem 2D no Godot`

### Skills por engine (chamada direta via `/nome-da-skill`)

- **Godot 4.7 (`16 skills`):**
  - **O que faz:** cobre GDScript (`/godot-gdscript`), estrutura de nos e cenas (`/godot-nodes-scenes`), sinais e grupos (`/godot-signals-groups`), movimentacao 2D (`/godot-2d-movement`), TileMap (`/godot-tilemap`), fisica (`/godot-physics`), UI Control (`/godot-ui-control`), animacao (`/godot-animation`), shaders (`/godot-shaders`), 3D (`/godot-3d-essentials`), Resources (`/godot-resources`), audio (`/godot-audio`), multiplayer (`/godot-multiplayer`), exportacao (`/godot-export`), C# no Godot (`/godot-csharp`) e testes headless (`/godot-gdscript-headless-testing`).

- **Unity 6.3 LTS (`9 skills`):**
  - **O que faz:** cobre C# (`/unity-csharp-scripting`), Input System (`/unity-input-system`), fisica 2D/3D (`/unity-physics`), animacao (`/unity-animation`), ScriptableObjects (`/unity-scriptableobjects`), Tilemap 2D (`/unity-tilemap-2d`), NavMesh (`/unity-navmesh`), pipeline de build (`/unity-build-pipeline`) e otimizacao de tamanho de build (`/unity-build-size`).

- **Unreal Engine 5.8 (`6 skills`):**
  - **O que faz:** cobre Blueprints (`/unreal-blueprints`), C++ gameplay (`/unreal-cpp-gameplay`), Enhanced Input (`/unreal-enhanced-input`), Behavior Trees/EQS/StateTree (`/unreal-behavior-trees`), Niagara (`/unreal-niagara`) e empacotamento (`/unreal-packaging`).

- **Web Engines (`6 skills`):**
  - **O que faz:** cobre Phaser 4 (`/phaser-core`, `/phaser-arcade-physics`), PixiJS v8 (`/pixijs-rendering`) e three.js r187 (`/threejs-scene-setup`, `/threejs-gltf-loading`, `/threejs-materials-lighting`).

- **Outras Engines (`12 skills`):**
  - **O que faz:** cobre Ebitengine (`/ebitengine-game`), Bevy (`/bevy-ecs`), pygame-ce (`/pygame-core`), LOVE 2D (`/love2d-core`), Defold (`/defold-core`) e Roblox (`/roblox-luau`, `/roblox-datastores`, `/roblox-ui`, `/roblox-networking`, `/roblox-characters`, `/roblox-physics`, `/roblox-studio-workflow`, `/roblox-simulator-economy`).

### Disciplinas transversais (`15 skills`)

- **`/create-game-assets`:** planeja, gera ou valida assets visuais (style guides, sprites, pixel art, tilesets, icones, texturas) com checagem de qualidade e licenca.
- **`/game-ai` e `/ai-behavior-trees-utility-ai`:** projeta IA de inimigos/NPCs (FSM, steering, A*, Behavior Trees e Utility AI).
- **`/game-feel`:** aplica juice mecanico (screen shake, hit-stop, tweens, squash and stretch, knockback).
- **`/camera-systems`:** implementa e ajusta cameras (deadzone, look-ahead, orbita 3D, split-screen, correcao de jitter).
- **`/input-systems`:** estrutura acoes de controle, deadzones de analogico, input buffer e remapeamento de teclas.
- **`/physics-tuning`:** ajusta timestep fixo, colisoes e prevencao de tunneling.
- **`/game-ui-ux`:** define layout responsivo de HUD e menus, ancoras, navegacao por controle e acessibilidade.
- **`/dialogue-systems`:** constroi dialogos ramificados com Ink, Yarn Spinner ou grafo JSON.
- **`/save-systems`:** implementa persistencia, serializacao, slots de save e versionamento.
- **`/audio-design`:** organiza buses de audio, volume em decibeis, ducking e variacao de SFX.
- **`/shader-programming`:** escreve e depura shaders visuais e efeitos de pos-processamento.
- **`/procedural-gen`:** cria geracao procedural (ruido, dungeons, WFC, spawns com seed).
- **`/level-design`:** estrutura pacing de fases, blockout, fluxo e legibilidade.
- **`/performance-optimization`:** diagnostica gargalos de CPU/GPU, draw calls, GC e memoria.

### Generos (`9 skills`)

- **`/platformer`**, **`/roguelike`**, **`/rpg`**, **`/fps-shooter`**, **`/tower-defense`**, **`/card-game`**, **`/visual-novel`**, **`/survival-crafting`**, **`/puzzle`**
  - **O que fazem:** aplicam padroes de arquitetura e mecanicas especificas de cada genero (ex.: coyote time no `/platformer`, combate e inventario no `/rpg`, geracao de runs no `/roguelike`).

### Workflows de producao e publicacao (`5 skills`)

- **`/prototype-fast`:** cria um prototipo rapido e descartavel para validar se uma mecanica e divertida.
- **`/game-jam`:** organiza escopo, cortes de feature e checklist de entrega para game jams com prazo curto.
- **`/game-docs`:** gera e mantem um GDD enxuto sincronizado com o codigo.
- **`/itch-publish`:** empacota e publica builds no itch.io via `butler`.
- **`/steam-publish`:** configura scripts `app_build`, depots e envio na Steam via `steamcmd`.

### Gerenciamento pelo terminal (`npx skills`)

- **`npx skills ls -g -a antigravity`:** lista as skills globais instaladas no Antigravity via `skills`.
- **`npx skills update -g`:** atualiza todas as skills globais instaladas por esse gerenciador.

---

## 6. Everything Claude Code — ECC (`v2.2.3`)

- **Origem:** `https://github.com/affaan-m/ECC`
- **Instalacao:** `~/.gemini/config/plugins/ecc`
- **Conteudo instalado:** 328 skills + 99 comandos (convertidos para skills) + 23 regras por linguagem/stack (`common`, `typescript`, `python`, `golang`, `rust`, `cpp`, `csharp`, `java`, `kotlin`, `swift`, `dart`, `php`, `perl`, `ruby`, `react`, `react-native`, `vue`, `nuxt`, `angular`, `web`, `arkts`, `fsharp`).
- **Referencia completa local:** `~/.gemini/config/plugins/ecc/COMMANDS-QUICK-REF.md`

### Planejamento e orquestracao

- **`/ecc-guide`:** responde duvidas sobre o proprio ECC lendo os arquivos instalados (qual skill ou comando usar para cada tarefa).
- **`/plan`:** cria um plano tecnico de implementacao antes de editar codigo.
- **`/plan-prd` / `/plan-canvas`:** gera PRD estruturado (`/plan-prd`) ou abre o plano em canvas visual interativo no navegador para revisao (`/plan-canvas`).
- **`/orch-add-feature`:** orquestra a criacao de uma feature nova do zero (pesquisa, plano, TDD, revisao e commit).
- **`/orch-change-feature`:** altera uma feature existente para um novo comportamento desejado, atualizando testes e implementacao.
- **`/orch-fix-defect`:** reproduz um bug com teste que falha, corrige ate passar, revisa e prepara o commit.
- **`/orch-refine-code`:** refatora estrutura preservando o comportamento atual com testes verdes antes e depois.
- **`/orch-build-mvp` / `/orch-pipeline`:** conduz a construcao ponta a ponta de um MVP (`/orch-build-mvp`) ou encadeia fases completas de entrega (`/orch-pipeline`).
- **`/multi-plan` / `/multi-execute` / `/multi-workflow`:** divide planejamento e execucao entre frentes paralelas (frontend, backend e workflows).

### Revisao, qualidade e seguranca

- **`/code-review`:** revisa alteracoes locais procurando bugs, regressao e violacoes de padrao antes do commit.
- **`/review-pr`:** analisa um Pull Request completo (diff, riscos, cobertura e impacto).
- **`/build-fix`:** diagnostica e corrige erros de compilacao/build iterativamente ate zerar falhas.
- **`/refactor-clean`:** identifica e remove codigo morto, imports nao usados e duplicacoes seguras.
- **`/quality-gate`:** executa verificacao de qualidade (lint, tipos, testes e regras) antes de concluir a entrega.
- **`/verification-loop`:** roda um loop completo de verificacao pos-edicao para provar que tudo compila e passa.
- **`/security-scan` / `/security-review`:** varre o projeto buscando credenciais expostas, dependencias vulneraveis e falhas de seguranca (autenticacao, input, APIs).
- **`/test-coverage`:** analisa a cobertura de testes e aponta caminhos criticos sem cobertura.
- **`/tdd-workflow`:** guia desenvolvimento orientado a testes (teste falhando -> codigo minimo -> refatoracao -> meta de cobertura).

### Git, PRs e documentacao

- **`/pr`:** prepara e abre Pull Request com resumo claro baseado no diff real.
- **`/conventional-commit-review`:** revisa mudancas staged e gera mensagem no padrao Conventional Commits.
- **`/update-docs` / `/update-codemaps`:** atualiza documentacao (`/update-docs`) e mapas de arquitetura do repositorio (`/update-codemaps`) conforme o codigo atual.

### Sessao, memoria, aprendizado e custos

- **`/save-session` / `/resume-session`:** salva o estado atual da sessao de trabalho e retoma o contexto depois sem perder decisoes.
- **`/checkpoint`:** cria um ponto de verificacao seguro durante tarefas longas.
- **`/strategic-compact`:** sugere o momento ideal para compactar o contexto entre fases da tarefa.
- **`/learn` / `/learn-eval` / `/evolve`:** extrai padroes aprendidos da sessao (`/learn`), avalia qualidade (`/learn-eval`) e evolui habilidades/instintos (`/evolve`).
- **`/instinct-status` / `/instinct-export` / `/instinct-import`:** consulta, exporta e importa instintos/padroes aprendidos entre ambientes.
- **`/cost-report` / `/token-card`:** gera relatorio de consumo de tokens/custo (`/cost-report`) ou cartao de estatisticas de uso (`/token-card`).
- **`/configure-ecc` / `/agent-sort`:** configura e organiza o ECC para o projeto atual, separando apenas o que o repositorio realmente precisa (`/agent-sort`).

### Comandos especificos por linguagem/stack

- **Python / FastAPI / Django:** `/python-review`, `/fastapi-review`, `/python-patterns`, `/python-testing`, `/django-patterns`, `/django-tdd`
- **React / Vue / Frontend:** `/react-build`, `/react-review`, `/react-test`, `/vue-review`, `/frontend-patterns`, `/e2e-testing`
- **Go / Rust / C++ / Kotlin / Flutter:** `/go-build`, `/go-review`, `/go-test`, `/rust-build`, `/rust-review`, `/rust-test`, `/cpp-build`, `/cpp-review`, `/cpp-test`, `/kotlin-build`, `/kotlin-review`, `/kotlin-test`, `/flutter-build`, `/flutter-review`, `/flutter-test`

---

## 7. Roblox Game (`roblox-game`)

- **Origem:** `https://github.com/brockmartin/roblox-game-skill`
- **Instalacao:** `~/.gemini/config/skills/roblox-game` (instalado via `npx skills add brockmartin/roblox-game-skill -g -a antigravity --copy -y`)
- **Objetivo:** skill completa para desenvolvimento de jogos no Roblox em Luau, com 16 arquivos de referencia, 7 templates de genero e 7 workflows guiados. Detecta automaticamente se ha servidor MCP do Roblox Studio conectado (modos Full, Standard ou Offline).

- **`/roblox-game`**
  - **O que faz:** atua como roteador central para tarefas no Roblox, carregando sob demanda a referencia, template ou workflow correspondente ao pedido:
    - **Criar jogo por genero (`templates/` + `workflows/new-game.md`):** Simulator, Tycoon, Obby, RPG, Horror e Battle Royale, alem da estrutura base universal (`game-scaffold.md`).
    - **Depurar e revisar codigo (`workflows/debug-loop.md`, `workflows/code-review.md`):** executa ciclo iterativo de correcao e revisao com nota de qualidade (A-F).
    - **Auditoria de seguranca (`workflows/security-audit.md` + `references/security-hardening.md`):** valida RemoteEvents, controle de autoridade no servidor, rate limiting e protecao de economia/moeda.
    - **Auditoria de performance (`workflows/performance-audit.md`):** analisa contagem de Parts, scripts, vazamentos de memoria (conexoes nao desconectadas) e trafego de rede.
    - **Auditoria de monetizacao e publicacao (`workflows/monetization-audit.md`, `workflows/publish-checklist.md`):** revisa GamePasses, DevProducts (`ProcessReceipt`) e checklist de pre-lancamento.
    - **Sistemas especificos (`references/`):** DataStore/ProfileService, combate, inventario, GUI, animacao/VFX, multiplayer, Rojo/ferramentas externas e testes.
  - **Exemplos:**
    - `/roblox-game cria a estrutura de um pet simulator com 3 zonas e DataStore seguro`
    - `/roblox-game faz uma auditoria de seguranca nos meus RemoteEvents`
    - `/roblox-game otimiza esse jogo para rodar bem no mobile`

---

## 8. Claude Animation Skills (`animation-skills`, 11 skills)

- **Origem:** `https://github.com/artemnovitckii/claude-animation-skills`
- **Instalacao:** `~/.gemini/config/plugins/animation-skills`
- **Objetivo:** gerar videos animados prontos para Reels/Shorts (1080x1920, 30 fps) via codigo (GSAP, three.js, HyperFrames, Playwright), com checagem de safe area. No Windows, `/zach-d-films` possui setup PowerShell (`kit\setup.ps1`) e requer `ffmpeg`, `Node.js` e `Python`.

### Motores completos de explainer (com voz e legendas sincronizadas)

- **`/zach-d-films`** e **`/zach-3d-films`:** cria shorts explicativos 3D em estilo cartoon "what if" usando three.js, com camera lenta, efeitos de impacto e legendas sincronizadas com narracao.
- **`/stick-figure`:** cria explainer reels em estilo stick-figure 2D colorido com transicoes rapidas, legendas curtas e trilha/SFX gerados por codigo.

### Skills rapidas por especificacao JSON

- **`/map-route`:** gera mapa 3D minimalista com rota se desenhando, camera seguindo o trajeto, pin, contagem de ETA e cartao de destino.
- **`/breakdown`:** cria vista explodida 3D desmontando camadas de um objeto com linhas indicadoras e rotulos.
- **`/graph`:** anima grafico de linha minimalista com numero principal crescendo em sincronia com a curva.
- **`/minimalistic-graphics`:** cria arte linear minimalista preto e branco com degraus animados e frase curta.
- **`/dan-koe`:** gera arvore linear preto e branco ramificando escolhas passo a passo.
- **`/kurzgesagt`:** cria cena vetorial flat espacial com planetas luminosos, estrelas e rotulos em escala.
- **`/low-poly`:** renderiza cena 3D low-poly estilo PS1 com dithering, vertices tremidos e legendas curtas.
- **`/minecraft`:** monta cena voxel bloco por bloco com texturas desenhadas em codigo.

---

## 9. iart.ai Motion & Video Skills (`19 pacotes / 56 skills`)

- **Origem:** `https://www.iart.ai/skills` (`https://github.com/iart-ai/*`)
- **Instalacao:** 18 plugins em `~/.gemini/config/plugins/` + 1 skill global (`generative-illustration`) em `~/.gemini/config/skills/generative-illustration`.
- **Objetivo:** biblioteca modular de motion graphics, animacao web, video programatico, WebGL, Manim e gestao de projetos de motion design.

### Video comercial, social e conteudo

- **Anuncios (`ad-video-skills`):** `/ad-creative-video` (criativos A/B de anuncio), `/launch-video` (video de lancamento), `/testimonial-video` (depoimentos animados).
- **Ecommerce (`ecommerce-video-skills`):** `/product-demo-video` (demo de produto), `/promo-video` (promocoes/precos), `/photo-slideshow` (slideshow animado a partir de fotos).
- **Explainers (`explainer-video-skills`):** `/explainer-video`, `/diagram-animation`, `/isometric-animation`, `/whiteboard-animation`, `/wrapped-video` (retrospectiva anual).
- **Dados e mapas (`data-animation-skills`, `map-animation-skills`):** `/chart-animation` (graficos precisos a partir de CSV), `/animated-infographic`, `/presentation-video`, `/map-animation`.
- **TikTok, Reels e YouTube (`tiktok-video-skills`, `youtube-video-skills`, `b-roll-skills`, `talking-head-skills`, `text-message-video-skills`, `lower-thirds-skills`):** `/short-form-video`, `/caption-animation`, `/countdown-video`, `/lower-thirds` (WebM alpha/ProRes ou vertical), `/audiogram`, `/youtube-intro-outro`, `/talking-head`, `/talking-head-b-roll`, `/text-message-animation` (simulacao de chat WhatsApp/iMessage).

### Motion design, Web, 3D, Manim e Freelance

- **Fundamentos e motores (`motion-design-skills`, `javascript-animation-skills`, `kinetic-typography-skills`, `manim-skills`):** `/animation-principles`, `/motion-art-direction`, `/color-motion`, `/shot-composition`, `/beat-sync-editing`, `/logo-animation`, `/motion-background`, `/after-effects`, `/remotion-video`, `/javascript-animation`, `/soundtrack`, `/kinetic-typography`, `/manim` (equacoes e graficos estilo 3Blue1Brown).
- **Web e WebGL (`web-animation-skills`, `webgl-animation-skills`, global):** `/gsap-web`, `/svg-animation`, `/lottie-animation`, `/micro-interaction`, `/page-transition-animation`, `/60fps-animation`, `/accessible-animation`, `/ascii-animation`, `/glassmorphism`, `/threejs-animation`, `/shader-glsl`, `/particle-system`, `/generative-illustration`.
- **Gestao freelance (`freelance-motion-skills`):** `/creative-brief`, `/motion-pricing`, `/client-revisions`, `/brand-motion-guidelines`, `/video-delivery-specs`.

---

## 10. Stack Avancada de GameDev (`godot-pro-stack` e `cpp-gamedev-stack`)

- **Bibliotecas clonadas localmente (`--depth 1`):** `~/Documents/gamedev-libs/` (`JoltPhysics`, `Terrain3D`, `Effekseer`, `godot_voxel`, `recastnavigation`, `material-maker`, `ozz-animation`, `meshoptimizer`, `FastNoiseLite`, `bgfx`).
- **Skills globais criadas:** `~/.gemini/config/skills/godot-pro-stack/` e `~/.gemini/config/skills/cpp-gamedev-stack/`.

- **`/godot-pro-stack`**
  - **O que faz:** orienta integracao 3D avancada no Godot 4 com `Terrain3D` (terreno clipmap GDExtension), `godot_voxel` (mundos voxel/Transvoxel), `JoltPhysics` (fisica 3D), `Effekseer` (VFX `.efkefc`) e `Material Maker` (materiais PBR procedurais e shaders), consultando os repos locais com Graphify.
- **`/cpp-gamedev-stack`**
  - **O que faz:** orienta desenvolvimento nativo de engine/sistemas em C++ usando `JoltPhysics`, `recastnavigation` (Recast/Detour/Crowd), `ozz-animation` (SIMD/IK/`gltf2ozz`), `meshoptimizer` (cache/LOD/meshlets), `FastNoiseLite` e `bgfx` (DX/Vulkan/Metal/OpenGL + `shaderc`).
- **`/modular-3d-assets`**
  - **O que faz:** impoe reutilizacao modular em Godot 4 e Three.js usando a biblioteca base opcional em `./Ferramentas/Godot models base/` (11 NPCs no mesmo esqueleto, 20 animacoes e 57 blocos de cenario como ruas de 20 m encaixaveis, predios, veiculos e obras com `setProgress(0..1)`), evitando modelar do zero e economizando tokens.

---

## 11. Ingestao Automatica (`/add-new-stuff`)

- **Instalacao:** `~/.gemini/config/skills/add-new-stuff/SKILL.md` (versionada em `./skills/add-new-stuff/SKILL.md`)
- **Pasta padrao de ferramentas/bibliotecas:** `./Ferramentas` (a menos que voce informe outro caminho)
- **Repositorio sincronizado:** `https://github.com/theSenf3i/master-router`

- **`/add-new-stuff <link ou nome> [caminho opcional]`**
  - **O que faz:** inspeciona o link/ferramenta informado, identifica o tipo (plugin, skill, MCP, programa/CLI ou biblioteca de codigo), apresenta um resumo para sua confirmacao e, apos o ok, baixa/instala no destino certo, gera grafo AST com `graphify` quando for repo de codigo, regenera o catalogo e indice JSON (`update_catalog.py`), atualiza este guia e faz commit + push para `theSenf3i/master-router`.
  - **Exemplo:** `/add-new-stuff https://github.com/usuario/repo-novo`

---

## 12. Matt Pocock Skills (`40 skills`)

- **Origem:** `https://github.com/mattpocock/skills`
- **Instalacao:** `~/.gemini/config/skills/` (instalado via `npx -y skills add mattpocock/skills -g -a antigravity -s '*' --copy -y`)
- **Objetivo:** conjunto pratico de skills de engenharia de software, arquitetura modular, especificacao, TDD, diagnostico de bugs e produtividade.

### Planejamento, especificacao e entrevista tecnica

- **`/setup-matt-pocock-skills`:** configura a integracao do ecossistema Matt Pocock no projeto (issue tracker, labels de triagem e configuracao inicial).
- **`/grill-me` / `/grilling` / `/grill-with-docs`:** entrevista tecnica rigorosa para pressionar e validar decisoes de design/plano antes de implementar (com suporte a consultar documentacao no `/grill-with-docs`).
- **`/to-spec` / `/to-tickets`:** transforma ideias/requisitos em especificacao tecnica (`/to-spec`) ou quebra em tickets executaveis (`/to-tickets`).
- **`/triage` / `/wayfinder` / `/wizard` / `/research` / `/prototype`:** triagem de tarefas (`/triage`), orientacao de proximo passo (`/wayfinder`), guiamento passo a passo (`/wizard`), pesquisa em fontes primarias (`/research`) e prototipagem descartavel para validar uma hipotese (`/prototype`).

### Engenharia, arquitetura, testes e Git

- **`/tdd`:** conduz desenvolvimento test-first no ciclo red-green-refactor com foco em testes de integracao.
- **`/implement` / `/implement-spec`:** implementa uma tarefa ou uma especificacao fechada de ponta a ponta.
- **`/codebase-design` / `/improve-codebase-architecture` / `/setup-ts-deep-modules`:** analisa fronteiras de modulos e refatora para modulos profundos, testaveis e faceis de navegar por IA.
- **`/domain-modeling`:** define vocabulario de dominio, glossario (`GLOSSARY.md`) e registros de decisao arquitetural (ADRs).
- **`/diagnosing-bugs`:** loop sistematico de diagnostico para bugs dificeis e regressoes de performance.
- **`/code-review` / `/pr`:** revisao tecnica de codigo (`/code-review`) e geracao de descricao clara de Pull Request (`/pr`).
- **`/setup-pre-commit` / `/git-guardrails-claude-code` / `/migrate-to-shoehorn`:** configura Husky + lint-staged + typecheck/testes no commit (`/setup-pre-commit`), hooks para bloquear comandos Git destrutivos (`/git-guardrails-claude-code`) e migracao de `as` em testes TypeScript para `@total-typescript/shoehorn` (`/migrate-to-shoehorn`).

### Produtividade, documentacao e escrita

- **`/perfect-docs` / `/writing-for-agents`:** melhora documentacao tecnica (`/perfect-docs`) e arquivos voltados a agentes como `SKILL.md`, `AGENTS.md` e `CLAUDE.md` (`/writing-for-agents`).
- **`/ask-matt` / `/chief-of-staff` / `/claude-handoff` / `/loop-me` / `/retro` / `/software-factory`:** apoio de decisao, handoff de contexto entre sessoes, retrospectivas e iteracao guiada.
- **`/writing-beats` / `/writing-fragments` / `/writing-shape` / `/scaffold-exercises`:** estruturacao de escrita tecnica/editorial e geracao de estrutura de exercicios.

---

## 13. Design Frontend e Filtro Anti-Slop: Impeccable (`v4.13.1`), Hallmark (`v2.0.0`), Antislop (`v4.1.0`) e Unslop Anything (`v4.0.0`)

### Impeccable (`v4.13.1`)
- **Origem:** `https://github.com/pbakaus/impeccable`
- **Instalacao:** `~/.gemini/config/plugins/impeccable`
- **Objetivo:** elevar qualidade visual e tecnica de interfaces existentes ou novas (web, dashboards, componentes, iOS/Android) e eliminar padroes genericos de IA com detector deterministico.
- **`/impeccable <subcomando> [alvo]`**
  - **Setup e sistema:** `init` (cria `PRODUCT.md`), `document` (gera `DESIGN.md` do projeto), `shape` (planeja UX/UI antes do codigo), `extract` (extrai tokens/componentes reutilizaveis).
  - **Avaliacao:** `critique` (revisao de UX com pontuacao heuristica), `audit` (checagem tecnica de acessibilidade, performance, temas e responsividade).
  - **Refinamento visual:** `polish` (acabamento final pre-entrega), `bolder` (deixa design mais marcante), `quieter` (reduz ruido visual), `distill` (simplifica ao essencial), `harden` (erros, i18n e casos extremos), `onboard` (fluxos de primeiro uso e empty states), `animate`, `colorize`, `delight`, `layout`, `typeset`, `adapt`, `clarify`, `optimize`.
  - **Exemplo:** `/impeccable critique a tela de pricing` ou `/impeccable polish src/components/Header.tsx`

### Hallmark (`v2.0.0`)
- **Origem:** `https://github.com/nutlope/hallmark`
- **Instalacao:** `~/.gemini/config/plugins/hallmark`
- **Objetivo:** criar paginas e sites novos que parecam desenhados por humanos (50 temas, regras rigidas de layout/tipografia/acessibilidade e verificacao automatica com `sloplint`).
- **`/hallmark <descricao>`:** projeta e constroi uma pagina ou site novo aplicando o piso de qualidade anti-slop.
- **`/hallmark redesign <caminho>`:** redesenha completamente uma pagina existente preservando conteudo, rotas e logica.
- **`/hallmark audit <caminho>`:** gera apenas o relatorio de auditoria visual e tecnica sem alterar o codigo.

### Antislop (`v4.1.0`, 7 skills)
- **Origem:** `https://github.com/miqdadbadjuber/anti-slop`
- **Instalacao:** `~/.gemini/config/plugins/antislop`
- **Objetivo:** filtro de qualidade anti-slop para cortar padroes genericos de IA em UI, copywriting, acessibilidade, layout mobile e comentarios de codigo, com checagem de contraste (MCP `antislop-contrast`) e reproducao pixel-accurate (`antislop-pixel`).
- **`/antislop`:** filtro central com 40 regras em tres niveis e relatorio PASS/FAIL para UI, paginas web, copy e comentarios.
- **`/antislop-ui`:** regras visuais para cor, layout, componentes, decoracao, fluxo estrutural, motion e performance.
- **`/antislop-copywriting`:** elimina texto generico de IA em headlines, CTAs, tom de voz e proposicoes de valor.
- **`/antislop-human`:** acessibilidade pratica (contraste WCAG, teclado, foco, estados, alvos de toque e script/MCP de contraste).
- **`/antislop-layoutmobile`:** responsividade real de celular a desktop (reflow, grids, overflow horizontal e navegacao).
- **`/antislop-code`:** higiene de comentarios de codigo (remove banners e comentarios obvios sem alterar a logica).
- **`/antislop-pixel`:** reproduz UI web 1:1 (`index.html` + `styles.css`) ou extrai `design.md` a partir de screenshots, links ou gravacoes de tela.

### Unslop Anything (`v4.0.0`)
- **Origem:** `https://github.com/erkamyaman/unslop-anything`
- **Instalacao:** `~/.gemini/config/plugins/unslop-anything`
- **Objetivo:** detectar e corrigir UI/UX com cara de IA, template generico ou "site dentro de celular" em apps mobile (SwiftUI, UIKit, Jetpack Compose, React Native, Expo, Flutter, Ionic/Capacitor) e web (React, Next.js, Vue, Nuxt, Svelte, Astro, Angular, HTML/CSS/Tailwind), priorizando friccao real de usuario com scripts deterministicos (`detect.js`, `dom-probe.js`, `record.js`).
- **`/unslop-anything review [telas]`:** diagnostico completo com notas e relatorio sem editar arquivos.
- **`/unslop-anything treat [telas]`:** diagnostica, alinha a direcao visual, corrige na fonte preservando rotas/handlers (`record.js`) e verifica antes/depois.
- **`/unslop-anything style <estilo> [telas]`:** aplica `treat` com um sistema visual pronto (`material-you`, `ios-native`, `monochrome` ou `editorial`).
- **`/unslop-anything scan [caminho]`:** roda apenas o detector estatico de codigo (`detect.js`) e faz triagem rapida dos achados.
- **`/unslop-anything chart` / `follow-up [telas]`:** gera/atualiza o contexto persistente do projeto (`.unslop-anything/chart.md`) ou compara a pontuacao entre revisoes.

---

## 14. Ponytail (`v5.3.3`)

- **Origem:** `https://github.com/dietrichgebert/ponytail`
- **Instalacao:** `~/.gemini/config/plugins/ponytail`
- **Objetivo:** modo "lazy senior dev" para cortar excesso de codigo, over-engineering e consumo de tokens, mantendo testes na logica de risco.

- **`/ponytail [lite|full|ultra|off]`**
  - **O que faz:** ativa o modo enxuto para toda a sessao (escreve a menor mudanca completa que resolve o problema, sem wrappers ou configuracoes nao pedidas, mantendo testes em logica critica). Niveis: `lite` (implementa o pedido e aponta opcao menor), `full` (padrao), `ultra` (questiona escopo antes de construir). Para desligar: digite `stop ponytail` ou `normal mode`.
- **`/ponytail-audit`:** audita codigo existente apontando excesso de abstracao, bloat e codigo morto removivel.
- **`/ponytail-review`:** revisa um diff/PR sob a otica de minimalismo e risco real.
- **`/ponytail-debt`:** lista todos os comentarios `shortcut:` (e `ponytail:`) do repositorio como um livro-razao de divida tecnica, sem alterar arquivos.
- **`/ponytail-gain`:** exibe os ganhos medidos de benchmark do Ponytail (reducao de codigo, tokens e tempo).
- **`/ponytail-help`:** referencia rapida dos niveis e comandos do Ponytail.

---

## 15. Security Audit — Cloudflare (`security-audit`)

- **Origem:** `https://github.com/cloudflare/security-audit-skill`
- **Instalacao:** `~/.gemini/config/skills/security-audit` (instalado via `npx -y skills add cloudflare/security-audit-skill -g -a antigravity -s '*' --copy -y`)
- **Regra de uso:** **ALTAMENTE RECOMENDADA em tudo que envolver mais de um usuario ou qualquer risco/exposicao na internet** (autenticacao, autorizacao, APIs publicas, backend, multiplayer, dados de terceiros, pagamentos, webhooks, deploys em nuvem).

- **`/security-audit`**
  - **O que faz:** transforma o agente em um auditor de seguranca estruturado em 6 fases com verificacao independente:
    1. **Reconhecimento:** mapeia arquitetura, fronteiras de confianca, superficies de entrada e cria `architecture.md` e `coverage-ledger.json`.
    2. **Hunting guiado por cobertura:** investiga classes de ataque (web/auth, client-side, supply-chain, cloud, RPC/mensageria, isolamento de dados, LLM/AI, memoria/binarios, DoS/quotas).
    3. **Validacao de candidatos:** testa e tenta refutar cada achado com um verificador isolado.
    4. **Saida estruturada:** registra vereditos (`confirmed`, `needs_validation`, `rejected`) em `findings.json` validados contra schema.
    5. **Verificacao independente:** reconfere evidencias diretamente no codigo-fonte antes do relatorio final.
    6. **Relatorios:** gera `REPORT.md`, `FINDINGS-DETAIL.md` e `NEEDS-VALIDATION.md`.
  - **Exemplos:**
    - `/security-audit faz uma auditoria completa de seguranca neste backend e na autenticacao`
    - `/security-audit revisa permissoes, isolamento entre usuarios e endpoints expostos antes do deploy`

---

## 16. UI/UX Pro Max (`v2.15.0`, 7 skills)

- **Origem:** `https://github.com/nextlevelbuilder/ui-ux-pro-max-skill`
- **Instalacao:** `~/.gemini/config/plugins/ui-ux-pro-max`
- **Objetivo:** base local pesquisavel de inteligencia UI/UX (80 estilos, 194 paletas, 74 combinacoes tipograficas, 25 graficos e 23 stacks como React, Next.js, Vue, Tailwind, shadcn/ui, Flutter, SwiftUI, Three.js, Qt).

- **`/ui-ux-pro-max`:** consulta a base local de design para escolher estilo, paleta, tipografia, layout e checklist de acessibilidade/UX para a tela ou componente pedido.
- **`/design` / `/design-system` / `/ui-styling`:** guia a criacao de interfaces (`/design`), montagem de design system com tokens/componentes (`/design-system`) e estilizacao de UI (`/ui-styling`).
- **`/brand` / `/banner-design` / `/slides`:** define identidade visual (`/brand`), cria banners (`/banner-design`) e apresentacoes/decks (`/slides`).

---

## 17. Understand Anything (`v2.9.8`, 9 skills + 12 agentes)

- **Origem:** `https://github.com/Egonex-AI/Understand-Anything`
- **Instalacao:** `~/.gemini/config/plugins/understand-anything`
- **Objetivo:** analisar qualquer codebase, documentacao ou design e gerar um grafo de conhecimento interativo com dashboard visual, explicacoes guiadas e onboarding.

- **`/understand`:** analisa o projeto atual e gera o grafo de conhecimento estruturado usando os agentes especializados (`project-scanner`, `file-analyzer`, `architecture-analyzer`, `graph-reviewer`).
- **`/understand-dashboard`:** abre/gera o dashboard visual interativo para explorar o grafo no navegador.
- **`/understand-chat` / `/understand-explain`:** responde perguntas sobre a arquitetura (`/understand-chat`) ou explica um modulo/fluxo especifico (`/understand-explain`).
- **`/understand-onboard`:** cria um guia interativo de onboarding e tour pelo codigo (`tour-builder`).
- **`/understand-diff`:** analisa o impacto de mudancas/diffs sobre o grafo do projeto.
- **`/understand-domain` / `/understand-knowledge` / `/understand-figma`:** extrai conceitos de dominio (`/understand-domain`), indexa bases de conhecimento/artigos (`/understand-knowledge`) ou analisa designs do Figma (`/understand-figma`).

---

## 18. Trail of Bits Security Skills (`97 skills`)

- **Origem:** `https://github.com/trailofbits/skills`
- **Instalacao:** `~/.gemini/config/skills/` (instalado via `npx -y skills add trailofbits/skills -g -a antigravity -s '*' --copy -y`)
- **Objetivo:** biblioteca profissional de seguranca ofensiva/defensiva, auditoria de codigo, analise estatica, triagem de vulnerabilidades e revisao de linguagens de sistemas.

- **Auditoria, contexto e triagem:** `/audit-context-building`, `/audit-prep-assistant`, `/entry-point-analyzer`, `/differential-review`, `/variant-analysis`, `/taint-trace`, `/slicing-code-context`, `/cvss-scoring`, `/fp-check`, `/vulnerability-triage-brocards`, `/sharp-edges`, `/supply-chain-risk-auditor`, `/agentic-actions-auditor`.
- **Analise estatica, regras e testes:** `/semgrep`, `/codeql`, `/semgrep-rule-creator`, `/semgrep-rule-variant-creator`, `/yara-rule-authoring`, `/property-based-testing`, `/mutation-testing`, `/spec-to-code-compliance`, `/patching-bugs`, `/post-patch-validation`, `/regression-hunt`, `/constant-time-analysis`, `/zeroize-audit`.
- **Trailmark (fluxo estruturado de auditoria):** `/trailmark`, `/trailmark-structural`, `/trailmark-finding-triage`, `/trailmark-review-gate`, `/trailmark-summary`, `/trailmark-variant-neighborhood`.
- **Revisao por linguagem e contratos:** `/c-review`, `/modern-cpp`, `/rust-review`, `/modern-python`, `/solana-vulnerability-scanner`, `/ton-vulnerability-scanner`, `/cairo-vulnerability-scanner`, `/firebase-apk-scanner`, `/burpsuite-project-parser`, `/dwarf-expert`.
- **Qualidade e produtividade de engenharia:** `/code-improver`, `/pr-improver`, `/skill-improver`, `/review-walkthrough`, `/second-opinion`, `/diagramming-code`, `/github-triage`, `/open-sourcing`.

---

## 19. Servidores MCP Adicionais (`task-master-ai` e `blender`)

- **Arquivo global:** `~/.gemini/config/mcp_config.json` (`windows-mcp` e `task-master-ai`).
- **Arquivo de plugin:** `~/.gemini/config/plugins/blender-skills/mcp_config.json` (`blender`).

- **`task-master-ai` (`eyaltoledano/claude-task-master`, v0.43.1)**
  - **O que faz:** expoe ferramentas MCP para quebrar PRDs em tarefas e subtarefas, gerenciar dependencias, prioridades e acompanhar o progresso do projeto diretamente pelo agente.
  - **Comando configurado:** `npx -y task-master-ai`

- **`blender` (`arjun988/blender-skills` / `blender-mcp`)**
  - **O que faz:** conecta o agente ao Blender local (`localhost:9876`) via addon BlenderMCP para criar/editar cenas, materiais, cameras, luzes e executar scripts Python diretamente no Blender.
  - **Comando configurado:** `cmd /c uvx --python 3.11 blender-mcp`

---

## 20. Ferramentas CLI de Engenharia e Seguranca (`specify` e `strix`)

- **`specify` (`github/spec-kit`, `specify-cli` v1.4.9)**
  - **Instalacao:** `~/.local/bin/specify` (`uv tool install specify-cli --from git+https://github.com/github/spec-kit.git`)
  - **O que faz:** inicializa projetos com Spec-Driven Development (SDD), templates de especificacao, extensoes de bug-fixing/avaliacao e integracao com agentes de codigo.
  - **Exemplos no terminal:** `specify init <nome-projeto>`, `specify check`, `specify extension search`.

- **`strix` (`usestrix/strix`, `strix-agent` v1.8.0)**
  - **Instalacao:** `~/.local/bin/strix` (`uv tool install strix-agent==1.8.0`)
  - **O que faz:** executa pentesting autonomo com IA sobre diretorios ou aplicacoes alvo para encontrar e propor correcoes de vulnerabilidades.
  - **Pre-requisitos para rodar scans:** **Docker** instalado e rodando + variavel `LLM_API_KEY` (e `STRIX_LLM`) configurada.
  - **Exemplo no terminal:** `strix --target ./app-directory`

---

## 21. Antigravity CLI (`agy v1.5.25`)

- **Executavel:** `agy` (`%LOCALAPPDATA%/agy/bin/agy.exe` no Windows)
- **Objetivo:** operar sessoes, plugins, MCPs e configuracoes do Antigravity direto pelo terminal.

- **`agy`**
  - **O que faz:** inicia uma sessao interativa do Antigravity no terminal atual.
- **`agy -p "<prompt>"`**
  - **O que faz:** executa um unico prompt em modo nao interativo e imprime a resposta no terminal.
- **`agy -c`**
  - **O que faz:** retoma a conversa mais recente no terminal.
- **`agy plugin list`** (ou `agy plugin list --json`)
  - **O que faz:** lista todos os plugins instalados, status (ativo/desativado), versao, origem e skills registradas.
- **`agy plugin install <url-ou-nome>`**
  - **O que faz:** instala um plugin a partir do Marketplace, de um repositorio GitHub ou de uma pasta local.
- **`agy plugin enable <nome>` / `agy plugin disable <nome>`**
  - **O que faz:** ativa ou desativa um plugin instalado sem apagar seus arquivos.
- **`agy plugin uninstall <nome>`**
  - **O que faz:** remove um plugin instalado e limpa seu registro.
- **`agy plugin validate <caminho>`**
  - **O que faz:** valida `plugin.json`, skills, MCPs e hooks de um plugin antes de usar ou publicar.
- **`agy mcp list`**
  - **O que faz:** lista os servidores MCP configurados e seus estados.
- **`agy agents` / `agy models`**
  - **O que faz:** lista os agentes disponiveis e os modelos disponiveis na conta.
- **`agy conversations`**
  - **O que faz:** gerencia conversas salvas (`list`, `clean`, `compact`).
- **`agy update` / `agy usage`**
  - **O que faz:** atualiza o binario do `agy` CLI (`update`) ou exibe o uso atual de cota da conta (`usage`).

---

## 22. Pacote Video, Edicao Local, Pixel Art, 3D Interativo e CLIs de Midia

### Skills Globais (`~/.gemini/config/skills/`)

- **`/ffmpeg-skill`** (`kajisho5/ffmpeg-skill`)
  - **O que faz:** edicao local de video e audio via FFmpeg (41 ferramentas: cortes, legendas, reframe, remocao de silencio, loudness/LUFS, HDR para SDR e exportacao pronta por plataforma, sem nuvem).
- **`/shorts`** (`agricidaniel/claude-shorts`)
  - **O que faz:** transforma videos longos em clipes curtos verticais (YouTube Shorts, TikTok, Reels) com transcricao, pontuacao de trechos e legendas animadas via Remotion + FFmpeg.
- **`/ghost-editor`** (`kurbaitaev/ghost-editor`)
  - **O que faz:** edita gravacoes cruas de talking-head em reels verticais 1080x1920 com selecao de melhores takes, corte de pausas, legendas sincronizadas e 19 estilos visuais prontos.
- **`/make-the-film`** (`JamesDimachkie/make-the-film`)
  - **O que faz:** conduz a producao ponta a ponta de curtas e pecas de motion graphics com imagem e som sincronizados a partir de um brief aberto.
- **`/repo-launch-video`** (`iart-ai/motion-skills`)
  - **O que faz:** gera video de lancamento de repositorio/projeto com ritmo, cenas de codigo/UI e acabamento de motion design.
- **`/pixelcore`** (`xikhar/pixelcore`)
  - **O que faz:** guia a criacao de jogos, sprites e animacoes em pixel art com regras consistentes de paleta, grid e animacao.
- **`/inkworks`** (`Moh4696/inkworks-skill`)
  - **O que faz:** constroi paginas interativas 3D estilo folha de engenharia/blueprint ("como funciona") em Three.js com rotulos numerados, orbita, passo a passo e gravacao de clipe 60 fps.
- **`/video-use`** (`browser-use/video-use`)
  - **O que faz:** pipeline local conversacional de edicao de video (`SKILL.md` + scripts Python em `helpers/` + FFmpeg). Corta vicios de linguagem e pausas, aplica color grade, fades de 30ms em cada corte, legendas queimadas e overlays animados (HyperFrames/Remotion/Manim/PIL). Requer `ELEVENLABS_API_KEY` em `.env` quando usar transcricao via Scribe.
- **`/camera-techniques`** (`skilldb.dev/skills/video-production-skills/camera-techniques`)
  - **O que faz:** tecnicas de operacao de camera para video com intencao narrativa: enquadramento (regra dos tercos, nose room, profundidade), movimento (dolly, handheld, gimbal), exposicao com waveform, foco e cobertura multi-camera/B-roll.
- **`/audio-for-video`** (`skilldb.dev/skills/video-production-skills/audio-for-video`)
  - **O que faz:** tecnicas de captacao, mixagem e masterizacao de audio para video: escolha e posicionamento de microfone (lapela vs boom/shotgun), room tone de 60s, picos de dialogo (-12dB a -6dB), ducking de musica e entrega em -14 LUFS.

### Ferramentas CLI de Midia (`uv tool install`)

- **`yt-dlp`** (`yt-dlp/yt-dlp`) — CLI global para download e extracao de audio/video de centenas de plataformas (`yt-dlp -x --audio-format mp3 <url>`).
- **`whisper`** (`openai/whisper`) — CLI global de transcricao e geracao de legendas (`.srt`/`.vtt`) a partir de audio/video local (`whisper audio.mp3 --language Portuguese`).

### Repositorios de Referencia (`Ferramentas/`)

- **`Ferramentas/MotionClone`** (`LPengYang/MotionClone`) — implementacao ICLR 2025 em PyTorch para clonagem de movimento em geracao de video (indexado localmente com grafo AST em `graphify-out/graph.json`).
- **`Ferramentas/awesome-claude-code`** (`hesreallyhim/awesome-claude-code`) — catalogo de referencia local de skills, plugins e ferramentas da comunidade.
- **`Ferramentas/video-use`** (`browser-use/video-use`) — repositorio local do editor conversacional de video com ambiente Python sincronizado via `uv` (`.venv`), scripts em `helpers/` e grafo AST em `graphify-out/graph.json`.

---

## 23. Modo Deus do Roteador (`/master-router-godmode`)

- **Instalacao:** `~/.gemini/config/skills/master-router-godmode` (espelhado em `./skills/master-router-godmode` no repositorio `master-router`).
- **Ativacao:** estritamente manual (`disable-model-invocation: true`) — so liga quando voce chama `/master-router-godmode`.
- **O que faz:** desliga a economia de tokens e foca 100% em potencia. Analisa o pedido em profundidade, executa `route_lookup.py --godmode` percorrendo **2 saltos completos** no grafo `SKILL_GRAPH.json`, puxa todas as skills conectadas, agentes especializados e servidores MCP em modo `full-read` integral, e **sempre exibe um aviso com a lista completa e pede confirmacao explicita** antes de comecar a executar.

---

## 24. Pacote Psicologia, Psicanalise, Analise Cognitiva e Clonagem de Persona

### Skills Globais (`~/.gemini/config/skills/`)

- **`/jungian-soul-agent-skills`** (`zhwenchao/jungian-soul-agent-skills`)
  - **O que faz:** referencia local do framework de gemeo digital psicologico em psicologia analitica junguiana (pipeline de 6 etapas: replicacao de consciencia, escavacao de subconsciente/complexos, troca de arquetipos, dialogo em espelho, memoria de reflexao e iteracao continua, mais `prompts/text_style_extract.md`).
- **`/sigmund-freud-skill`** (`huangmingche/sigmund-freud-skill`)
  - **O que faz:** aplica lentes psicanaliticas freudianas para explorar motivacoes, ambivalencia, mecanismos de defesa, atos falhos e padroes repetitivos em textos e conversas.
- **`/personality-analyzer`** (`mktbsh/agent-skills`)
  - **O que faz:** processa logs de conversa ou amostras de texto e avalia tracos de personalidade pelos modelos HEXACO e MBTI com saida estruturada.
- **`/cognitive-rhythm-writing`** e **`/deepen`** (`mktbsh/agent-skills`)
  - **O que fazem:** analisam e reproduzem o ritmo cognitivo de escrita (`/cognitive-rhythm-writing`) e aprofundam investigacoes analiticas em camadas (`/deepen`).
- **`/personanexus`** (`PersonaNexus/personanexus`)
  - **O que faz:** define e compila personalidades de agentes em YAML mapeando frameworks OCEAN (Big Five), DISC e tipos junguianos, com modos comportamentais e estados de humor.
- **`/soulcraft`** (`kesslerio/soulcraft-skill`)
  - **O que faz:** cria e refina arquivos `SOUL.md` de identidade e personalidade por conversa guiada.
- **`/persona-compass`** (`snowyowlmia/persona-compass`)
  - **O que faz:** constroi modelos comportamentais de pessoas (OCEAN/DISC), preve reacoes e gera estrategias de comunicacao sob medida.
- **`/mapeamento-persona`** (`joaoalexsandroed/skill-mapeamento-persona`)
  - **O que faz:** estrutura perfis completos de persona cruzando dados objetivos com motivacoes e gatilhos cognitivos.
- **`/dhdna-profiler`**, **`/neurokit2`** e **`/clinical-reports`** (`K-Dense-AI/scientific-agent-skills`)
  - **O que fazem:** inferem estilo cognitivo e atributos psicologicos a partir de texto (`/dhdna-profiler`), processam sinais neurofisiologicos (`/neurokit2`) e estruturam relatorios clinicos (`/clinical-reports`).
- **`/psychologist-analyst`**, **`/sociologist-analyst`**, **`/anthropologist-analyst`**, **`/philosopher-analyst`**, **`/novelist-analyst`** e **`/analyzing-deeply`** (`rysweet/amplihack`)
  - **O que fazem:** conjunto de lentes analiticas humanas (psicologia clinica/cognitiva/neurociencia, sociologia, antropologia, filosofia, construcao de personagem e analise metacognitiva profunda) para mapear vieses, reacoes emocionais e padroes de discurso.

### Repositorios de Referencia (`Ferramentas/`)

- **`Ferramentas/jungian-soul-agent-skills`** (`zhwenchao/jungian-soul-agent-skills`) — framework completo do gemeo digital psicologico junguiano (prompts, templates, runtime Python e grafo AST em `graphify-out/graph.json`).
- **`Ferramentas/personanexus`** (`PersonaNexus/personanexus`) — engine YAML + CLI + exemplos para validar, simular e compilar perfis de personalidade (grafo AST em `graphify-out/graph.json`).

---

## 25. Blender Skills (`v1.3.0`, 95 skills + MCP `blender`)

- **Origem:** `https://github.com/arjun988/blender-skills`
- **Instalacao:** `~/.gemini/config/plugins/blender-skills` (plugin instalado via `agy plugin install`)
- **MCP integrado:** servidor `blender` registrado em `plugins/blender-skills/mcp_config.json` (`uvx --python 3.11 blender-mcp`, `localhost:9876`).
- **Objetivo:** transformar o agente em uma equipe de technical art 3D no Blender, do blockout ate exportacao pronta para engine.

- **Orquestracao e nucleo 3D:** `/blender-director` (roteia automaticamente o pipeline completo), `/blender-modeler`, `/hard-surface`, `/character-artist`, `/creature-artist`, `/environment-artist`, `/prop-artist`, `/vehicle-artist`, `/vegetation-artist`, `/sculpting`, `/retopology`, `/procedural-modeling`, `/geometry-nodes`.
- **Materiais, animacao, simulacao e render:** `/uv-workflow`, `/texture-workflow`, `/materials`, `/lookdev`, `/lighting`, `/camera-cinematography`, `/rigging`, `/animation`, `/cloth-sim`, `/hair-groom`, `/physics-sim`, `/vfx-fx`, `/compositing`, `/rendering`, `/scene-assembly`, `/set-dressing`, `/archviz`.
- **Exportacao para engines e otimizacao:** `/export-pipeline`, `/asset-optimization`, `/lod-pipeline`, `/collision-proxy`, `/unity-export`, `/unreal-export`, `/godot-export`, `/qa-review`, `/meshy-3d`.
- **Estilos, atmosferas, mundos e generos:** 50+ skills de direcao artistica (`/psx-horror-style`, `/lowpoly-style`, `/anime-style`, `/stylized-style`, `/realistic-style`, `/voxel-style`, `/isometric-style`, `/noir-style`, `/hand-painted-style`, `/comic-book-style`, mundos `/biome-worlds`, `/sci-fi-punk-worlds`, `/fantasy-worlds`, `/apocalypse-worlds` e generos `/genre-shooter`, `/genre-rpg`, `/genre-soulslike`, `/genre-survival`, etc.).

---

## 26. Emil Kowalski UI & Motion Skills (`emil`, 23 skills)

- **Origem:** `https://github.com/emilkowalski/skills`
- **Instalacao:** `~/.gemini/config/plugins/emil` (plugin instalado via `agy plugin install`)
- **Objetivo:** conjunto de skills de design engineering, motion, gestos e revisao de UI baseadas na pratica de interfaces de alta precisao (Vercel/Linear/Sonner).

- **Design engineering e gosto visual:** `/emil-design-eng`, `/apple-design`, `/ask-emil`, `/learn-taste`, `/pick-ui-library`, `/ui-research`, `/break-ui`, `/interrupt-ui`, `/prototype`.
- **Animacao, coreografia e gestos:** `/animate`, `/animate-expo`, `/choreograph`, `/gestures`, `/animation-vocabulary`, `/find-animation-opportunities`.
- **Performance, revisao e limpeza de motion:** `/animation-performance`, `/review-animations`, `/improve-animations`, `/remove-animations`, `/fix-layout-shift`.
- **Mobile nativo e bibliotecas:** `/mobile-native`, `/write-swift`, `/ask-sonner`.
