---
name: master-router
description: >
  Bilingual (PT-BR / EN) graph-powered master router for Antigravity. Extracts technical keywords
  from any non-trivial request, traverses SKILL_GRAPH.json with no artificial skill cap for maximum
  potency, applies inline [card] micro-rules to save tokens, and loads [full-read] technical skills
  only where deep guidance is needed.
---

# /master-router (PT-BR / EN)

Roteador mestre bilingue baseado no grafo `SKILL_GRAPH.json` + `CATALOGO_INDEX.json`. Prioriza **potencia maxima e qualidade** ativando todo o cluster necessario sem limite artificial de skills, mantendo economia de tokens via leitura em 2 niveis (`[card]` inline vs `[full-read]` sob demanda).

## Regras Inegociaveis / Non-Negotiable Rules

1. **Adaptacao do prompt (Keyword Extraction):** antes de chamar `route_lookup.py`, extraia as palavras-chave tecnicas e de dominio do pedido (em PT-BR e/ou EN) para maximizar precisao e evitar falsos positivos.
2. **Potencia sem limite artificial de skills:** ative **todas** as skills relevantes retornadas pelo grafo para o dominio e subdominios envolvidos (ex.: jogo no Roblox com audio ativa o cluster `roblox-*` completo + `audio-design` + verificacao).
3. **Leitura em 2 niveis (economia + potencia):**
   - Skills **`[card]`**: aplique direto pelo micro-card embutido na saida do grafo — **nao gaste `read_file`**.
   - Skills **`[full-read]`**: leia com `read_file` no `path` exato retornado antes de executar.
4. **Graphify nunca aciona sozinho:** jamais rode build de `/graphify` sem pedido explicito; em projetos medios/grandes sem grafo local, apenas recomende em 1 linha (`Dica: rode /graphify . antes para economizar tokens neste projeto.`).
5. **Aviso ultra-curto (max 2 linhas):** informe Tier + skills ativadas e execute direto (Modo Opcao A). So pare em portoes reais (plano Tier 3, instalacao `/add-coisa-top`, acao destrutiva ou ambiguidade real).
6. **Skills `[manual]` nunca ativam sozinhas** (ex.: `/i-have-adhd` so liga se o usuario pedir).
7. **Prova real obrigatoria:** rode o comando real de verificacao (`pytest`, `node --test`, `ffprobe`, build, etc.) antes de concluir.

## Protocolo em 4 Passos / 4-Step Protocol

1. **Extrair keywords + consultar grafo (nunca leia o catalogo inteiro):**
   ```powershell
   py "C:\Users\arthu\Documents\.AI_skills_guide\master-router\scripts\route_lookup.py" "<keywords PT-BR/EN extraidas do pedido>" --cwd "<workspace_se_houver>"
   ```
2. **Aviso curto (1-2 linhas):**
   ```text
   [master-router | Tier X] Ativando: /skill-1, /skill-2, ...
   ```
3. **Carregar e executar:**
   - Aplique direto os micro-cards `[card]`.
   - De `read_file` nas skills `[full-read]` necessarias para a tarefa.
   - Em 3D (Godot 4 / Three.js) com cidades, ruas, predios, NPCs ou veiculos: cheque `/modular-3d-assets` antes de modelar do zero.
   - Para instalar novas skills/ferramentas/repos: delegue para `/add-coisa-top`.
4. **Critica e prova real:**
   - Em Tier 2/3, revise edge cases e simplicidade (`/karpathy-guidelines`, `/code-review`).
   - Execute o verificador real (`/verification-before-completion`) e confirme a saida.

## Red Flags (Proibido)

| Erro comum | Regra |
|---|---|
| Dar `read_file` em skills `[card]` | PROIBIDO — use o micro-card embutido pelo grafo. |
| Pular `read_file` em skill `[full-read]` selecionada | PROIBIDO — leia antes de codar. |
| Limitar artificialmente skills em tarefas multi-dominio | PROIBIDO — ative todo o cluster necessario para maxima qualidade. |
| Rodar `/graphify .` sozinho ou ler o catalogo inteiro | PROIBIDO — use `route_lookup.py`. |
| Entregar sem comando real de verificacao | PROIBIDO — prove que funciona antes de responder. |
