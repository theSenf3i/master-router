---
name: master-router-godmode
description: >
  Maximum-potency Godmode for /master-router (manual invocation only). Disables token economy,
  deeply analyzes the user request, traverses SKILL_GRAPH.json across 2 hops to pull every
  connected skill, agent, and MCP, requires full-read of all chosen skills, and ALWAYS presents
  a warning + confirmation gate before executing anything.
disable-model-invocation: true
---

# /master-router-godmode (MODO DEUS — 100% POTENCIA)

Modo extremo do `/master-router` focado **100% em qualidade e potencia**, desligando a economia de tokens. Ele analisa profundamente o pedido, percorre o grafo `SKILL_GRAPH.json` em **2 saltos completos** puxando todas as skills conectadas, agentes especializados e servidores MCP pertinentes, e exige leitura integral (`read_file`) de tudo antes de executar.

**Ativacao estritamente manual:** este modo so liga quando o usuario invoca `/master-router-godmode` explicitamente.

---

## Fluxo Obrigatorio em 4 Etapas

### Etapa 1 — Analise Profunda do Pedido + Extracao Completa de Keywords (PT-BR / EN)

1. Leia o pedido completo do usuario e decomponha em:
   - Objetivo principal e entregavel final esperado.
   - Todos os subdominios envolvidos (codigo, arquitetura, interface visual, audio, video, fisica, banco de dados, seguranca, testes, deploy, etc.).
   - Restricoes, edge cases e criterios de qualidade.
2. Monte uma lista abrangente de palavras-chave tecnicas em PT-BR e EN cobrindo TODOS os subdominios detectados.

### Etapa 2 — Travessia Completa do Grafo (`--godmode`)

Execute o buscador em modo Deus para percorrer 2 saltos completos no grafo `SKILL_GRAPH.json`:

```powershell
py "C:\Users\arthu\Documents\.AI_skills_guide\master-router\scripts\route_lookup.py" "<keywords completas PT-BR/EN>" --godmode --cwd "<workspace_se_houver>"
```

Analise cuidadosamente:
- **Hop 0 (Ancoras diretas):** skills principais que casaram com o pedido.
- **Hop 1 (`composes_with` / `references`):** skills complementares ligadas diretamente as ancoras.
- **Hop 2 (`composes_with` secundario):** skills indiretas que fecham lacunas de qualidade, polimento, audio, seguranca ou verificacao.
- **Agentes e MCPs:** conselho, revisores de dominio, arquitetos e servidores MCP ativos.
- **Revisao critica da lista:** se o pedido mencionar algum requisito especifico que nao apareceu no retorno, consulte `CATALOGO_INDEX.json` pontualmente para adicionar a skill que faltou (nunca ignore uma skill util por medo de gastar tokens).

### Etapa 3 — Aviso e Portao de Confirmacao Obrigatorio (GATE)

**PROIBIDO comecar a ler todas as skills pesadas ou escrever codigo antes da aprovacao do usuario.**

Exiba o bloco de aviso abaixo de forma clara, direta e sem emojis:

```text
[AVISO — MODO DEUS (/master-router-godmode)]
Economia de tokens DESLIGADA. Prioridade absoluta: qualidade e potencia maxima.
Todas as skills abaixo serao lidas integralmente (read_file completo) antes da execucao.

1. Entendimento do pedido:
   - <resumo claro do que sera construido/resolvido>

2. Skills selecionadas no grafo (Hop 0 -> Hop 1 -> Hop 2):
   - Core (Tier 3 / Conselho / Critica / Prova Real): /council, /plan-prd, /karpathy-guidelines, ...
   - Dominio e conexoes do grafo:
     - /skill-a (ancora)
     - /skill-b (via hop1: skill-a -> composes_with)
     - /skill-c (via hop2: skill-a -> skill-b -> skill-c)

3. Agentes e ferramentas que serao acionados:
   - Agentes: <lista>
   - MCPs / Verificadores: <lista>

Confirma a execucao em Modo Deus com esse conjunto (ou quer adicionar/remover alguma skill antes)?
```

**PARE AQUI e aguarde a aprovacao explicita do usuario.**

### Etapa 4 — Execucao em Potencia Maxima (Somente Apos Aprovacao)

Assim que o usuario aprovar (com eventuais ajustes na lista):
1. **Leitura integral obrigatoria:** execute `read_file` completo em TODAS as skills aprovadas (ignorando resumos `[card]`).
2. **Arquitetura e Conselho (Tier 3):** alinhe decisoes e tradeoffs (`/council`, `/plan-prd` ou `/blueprint`) antes de codar quando houver decisoes arquiteturais relevantes.
3. **Implementacao de maxima qualidade:** aplique cada skill de dominio na integra (sem atalhos, sem codigo pela metade, sem TODO pendente), usando execucao paralela/subagentes quando dividir o trabalho aumentar a qualidade.
4. **Critica adversarial e autoavaliacao:** rode revisao rigorosa (`/code-review`, `/refactor-clean`, `/agent-self-evaluation` com meta >= 4 em todos os eixos) e corrija qualquer ponto fraco antes de responder.
5. **Prova real obrigatoria:** execute os comandos reais de verificacao (`/verification-before-completion`, testes unitarios, build, lint, `ffprobe`, etc.) e apresente a evidencia real na resposta final.

---

## Regras Inegociaveis do Modo Deus

- **Nunca execute antes da confirmacao na Etapa 3.**
- **Nunca economize pulando `read_file` apos a aprovacao** — no Modo Deus, profundidade vence economia.
- **Graphify continua sob demanda:** nunca rode build de `/graphify .` sozinho; apenas recomende em 1 linha se o repositorio for grande e nao tiver grafo local.
- **Skills `[manual]` (como `/i-have-adhd`) continuam desligadas** a menos que o usuario peca explicitamente.
- **Zero emojis** em commits, logs, avisos e documentacao.
