---
name: master-router
description: >
  Use at the start of any non-trivial request, multi-domain task, or when unsure which installed
  skills, commands, agents, or MCP servers to combine across Superpowers, ECC, Karpathy, GameDev,
  Roblox, Modular 3D Assets, Animation/Video, Figma, or Canva.
---

# /master-router

Roteador mestre do ambiente Antigravity. Consulta deterministicamente o indice `CATALOGO_INDEX.json` (639+ skills/comandos, 72 agentes, 4 MCPs), **carrega e ativa de verdade as skills escolhidas via `read_file`** e executa a tarefa imediatamente em modo direto (Opcao A), com economia maxima de tokens e entrega 100% pronta e verificada na primeira tentativa.

## Regras Inegociaveis

1. **Ativacao real obrigatoria:** o `master-router` TEM que carregar e aplicar as skills escolhidas lendo o arquivo `SKILL.md` / `commands/*.md` no `path` exato retornado pelo `route_lookup.py`. Nunca apenas cite o nome de uma skill sem le-la e segui-la.
2. **Graphify NUNCA aciona sozinho:** jamais execute build/extracao do `/graphify` por conta propria. Em projetos medios/grandes sem `graphify-out/graph.json`, no maximo inclua **1 linha curta de recomendacao** (`Dica: rode /graphify . antes para economizar tokens neste projeto.`). Se o grafo ja existir, apenas consulte (`graphify query/def/callers`) quando util.
3. **Aviso ultra-curto (economia de tokens):** antes de comecar a executar, imprima **no maximo 2 linhas** informando apenas o Tier e as skills/agentes ativados (mais a dica de 1 linha do Graphify, se aplicavel). Proibido escrever justificativas longas, textos de introducao ou listas extensas de descarte.
4. **Modo Opcao A (roteia e ja executa):** apos o aviso curto, carregue as skills e execute direto. So pare para pedir confirmacao em portoes reais (aprovacao de plano em Tier 2/3, instalacao via `/add-coisa-top`, acao destrutiva ou ambiguidade real).
5. **Skills `[manual]` nunca ativam sozinhas:** jamais ative `/i-have-adhd` (ou qualquer skill com `manual_only: true`) a menos que o usuario peca explicitamente na mensagem.
6. **Entrega 100% pronta na primeira (zero retrabalho):** corte redundancia (`/karpathy-guidelines`), critique entregas medias/grandes antes de responder (`/code-review`, `/agent-self-evaluation`, `/gan-style-harness` no Tier 3) e prove que funciona com comando real (`/verification-before-completion`).

---

## Protocolo em 5 Passos

### Passo 1 — Busca Deterministica (nunca leia o catalogo inteiro)

Execute o buscador sobre `CATALOGO_INDEX.json` passando o pedido do usuario (e `--cwd` se houver workspace aberto):

```powershell
py "C:\Users\arthu\Documents\.AI_skills_guide\master-router\scripts\route_lookup.py" "<pedido do usuario>" --cwd "<workspace_se_houver>"
```

O script devolve em menos de 40 linhas: `TIER`, `COUNCIL+TEAM`, `GRAPHIFY`, `CORE_PIPELINE`, `DOMAIN_SKILLS`, `AGENTS` e `MCPS` com os `path` absolutos prontos para `read_file`.

### Passo 2 — Selecionar o Menor Conjunto Certo (Ordem Fixa)

Monte a cadeia na ordem **Processo -> Dominio -> Critica -> Prova Real**, selecionando apenas o necessario (tipicamente 2 a 4 skills em Tier 1/2; conselho + time + critico em Tier 3):

- **Tier 1 (Simples — 1-2 arquivos, escopo fechado):** `/karpathy-guidelines` + 1 skill de dominio (se aplicavel) + `/verification-before-completion`.
- **Tier 2 (Medio — 3-8 arquivos, feature, bug complexo, refactor):** `/brainstorming` ou `/plan` -> `/karpathy-guidelines` + `/test-driven-development` + skill(s) de dominio -> `/code-review` + `/agent-self-evaluation` -> `/verification-before-completion`.
- **Tier 3 (Grande / Complexo / Ambiguo / Multi-modulo):** `/council` (decisao/tradeoffs) -> `/plan-prd` + `/blueprint` -> time paralelo (`/subagent-driven-development`, `/dispatching-parallel-agents`, `/dev-team`, `/team-agent-orchestration`, agentes `architect`/`code-reviewer`/`code-simplifier`/`agent-evaluator`) -> `/gan-style-harness` + `/refactor-clean` + `/agent-self-evaluation` (meta >= 4 em todos os 5 eixos) -> `/verification-before-completion` + `/quality-gate`.

Para detalhes de Conselho, Time, Critica e Desempates, consulte sob demanda:
- `references/tiers-council-and-critique.md`
- `references/domain-routing-and-ties.md`

### Passo 3 — Aviso Curto (formato exato, sem enrolacao)

Envie apenas:

```text
[master-router | Tier X] Ativando: /skill-1, /skill-2, /skill-3 (+ agentes: ...)
(opcional, 1 linha se projeto medio/grande sem grafo) Dica: rode /graphify . antes para economizar tokens neste projeto.
```

### Passo 4 — Carregar e Executar

1. Leia o `SKILL.md` (ou comando `.md`) de cada skill selecionada usando `read_file` no `path` exato retornado no Passo 1.
2. Execute a tarefa seguindo as skills carregadas na ordem definida.
3. Em **Godot 4 / Three.js 3D** envolvendo ruas, predios, casas, NPCs, veiculos ou obras: ative obrigatoriamente `/modular-3d-assets` antes de modelar qualquer coisa do zero.
4. Para **instalar nova skill/plugin/ferramenta/repo**: delegue direto para `/add-coisa-top`.

### Passo 5 — Portao de Critica e Prova Real

Antes de entregar a resposta final:
- Em Tier 2/3, revise redundancias (`/karpathy-guidelines`, `/code-review`) e rode `/agent-self-evaluation` (corrigindo qualquer eixo <= 3 antes de responder).
- Execute o comando real de verificacao (`/verification-before-completion`) e confirme a saida. Nunca entregue pela metade ou com TODO pendente.

---

## Tabela Anti-Racionalizacao (Red Flags)

| Pensamento que indica erro | Regra real |
|---|---|
| "Vou rodar /graphify . sozinho para adiantar" | PROIBIDO. Graphify nunca aciona sozinho — apenas recomende em 1 linha. |
| "Vou ler o CATALOGO_COMPLETO_SKILLS.md inteiro" | PROIBIDO. Queima tokens; rode `scripts/route_lookup.py`. |
| "Vou explicar em 2 paragrafos por que escolhi cada skill" | PROIBIDO. So 1-2 linhas com o que foi ativado e parta para execucao. |
| "Ja sei o que a skill faz, nao preciso dar read_file" | PROIBIDO. Sem `read_file` a skill nao foi realmente ativada. |
| "Tarefa grande mas vou fazer sozinho sem conselho/critica" | PROIBIDO em Tier 3. Acione `/council`, time paralelo e avaliador critico. |
| "Vou modelar essa rua/predio/NPC 3D do zero" | PROIBIDO sem checar `/modular-3d-assets` primeiro. |
| "Vou ligar /i-have-adhd porque parece util" | PROIBIDO. Skill `[manual]` so liga quando o usuario pedir. |
| "Parece certo, posso entregar sem testar" | PROIBIDO. Rode `/verification-before-completion` com evidencia real. |
