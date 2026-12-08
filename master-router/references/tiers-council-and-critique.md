# Tiers, Conselho de Agentes, Times e Critica Rigorosa

Carregue esta referencia em tarefas **Tier 2** ou **Tier 3** quando precisar calibrar conselho, delegacao multi-agente ou portoes de qualidade.

## 1. Quando Acionar o Conselho (`/council` vs. `/council-multi-model`)

- **Quando usar:** decisoes ambiguas com multiplos caminhos validos, tradeoffs arquiteturais, escolha de stack, cortes de escopo ou risco alto de retrabalho.
- **Como funciona (`/council`):** 4 vozes independentes — **Architect** (corretude/manutenibilidade), **Skeptic** (desafia premissas e simplifica), **Pragmatist** (velocidade e realidade operacional) e **Critic** (edge cases e modos de falha).
- **Quando NAO usar:** bugs triviais, perguntas factuais diretas ou revisao de diff simples (para isso use `/code-review` ou `/santa-method`).

## 2. Quando Montar um Time Multi-Agente (Tier 3)

Acione subagentes/time quando houver 2+ frentes independentes, multiplos modulos ou contexto longo:
- **Execucao de plano em tarefas independentes com revisao por tarefa:** `/subagent-driven-development`
- **2+ investigacoes ou modulos em paralelo sem estado compartilhado:** `/dispatching-parallel-agents`
- **Orquestracao completa de equipe de engenharia:** `/dev-team` ou `/team-agent-orchestration`
- **Pipeline programatico com fan-out sobre muitos arquivos:** `/run-workflow` (built-in)
- **Agentes especializados do ECC (`plugins/ecc/agents/`):**
  - `architect` / `code-architect` — desenho de sistema e interfaces
  - `code-explorer` — rastreamento profundo de dependencias e caminhos de execucao
  - `code-reviewer` — revisao tecnica de bugs, seguranca e padroes
  - `code-simplifier` — corte de redundancia e simplificacao preservando comportamento
  - `build-error-resolver` — correcao cirurgica de erros de compilacao/tipos
  - `agent-evaluator` — avaliacao independente nos 5 eixos de qualidade

## 3. Protocolo de Critica e Entrega 100% Pronta (Zero Retrabalho)

1. **Pre-codigo (Tier 3):** Conselho (`/council`) + plano aprovado (`/plan-prd` -> `/plan` ou `/blueprint`).
2. **Durante o codigo (Todos os Tiers):** `/karpathy-guidelines` (minimo de codigo, diff cirurgico, zero abstracao especulativa).
3. **Pos-codigo (Tier 2 e 3):**
   - Revisao critica independente: `/code-review` ou `/requesting-code-review` (ou `/gan-style-harness` em entregas grandes de produto/UI).
   - Limpeza de redundancia: `/refactor-clean` ou agente `code-simplifier`.
   - Autoavaliacao estruturada: `/agent-self-evaluation` (Accuracy, Completeness, Clarity, Actionability, Conciseness). Qualquer eixo <= 3 deve ser corrigido **antes** de entregar ao usuario.
4. **Portao Final Obrigatorio (Todos os Tiers):** `/verification-before-completion` (+ `/quality-gate` ou `/verification-loop` em Tier 2/3). Sem comando executado e lido na hora, nao declare pronto.
