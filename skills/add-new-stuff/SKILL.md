---
name: add-new-stuff
description: >
  Ingests, classifies, installs, indexes, documents, and syncs any new skill, plugin, MCP server,
  CLI tool, program, or code library into Antigravity and the theSenf3i/master-router GitHub repository.
  Uses ./Ferramentas inside the master-router repository as default path for tools/libraries
  unless the user specifies another directory. Always inspects first and waits for confirmation
  before installing.
---

# /add-new-stuff

Skill de ingestao completa para adicionar novas skills, plugins, servidores MCP, ferramentas, programas ou bibliotecas de referencia no ambiente do Antigravity, mantendo o catalogo, o indice JSON, o guia rapido e o repositorio `https://github.com/theSenf3i/master-router` sempre atualizados.

## Caminhos Padrao do Ambiente

- **Repositorio GitHub (local):** raiz do clone `master-router` -> `origin` (`https://github.com/theSenf3i/master-router.git`, branch `main`)
- **Pasta padrao para ferramentas/programas/bibliotecas:** `./Ferramentas` (usar outro caminho apenas se o usuario pedir explicitamente)
- **Skills globais Antigravity:** `~/.gemini/config/skills/`
- **Plugins Antigravity:** `~/.gemini/config/plugins/`
- **MCP global Antigravity:** `~/.gemini/config/mcp_config.json`
- **Script gerador do catalogo e grafo:** `./catalogo/update_catalog.py`
- **Script gerador do grafo 3D, previews do README e contagem:** `./catalogo/build_graph_html.py`
- **Grafo de skills (consumido pelo `/master-router`):** `./catalogo/SKILL_GRAPH.json`
- **Manifesto de fontes:** `./manifests/installed-sources.json`
- **Guia rapido (no repo + espelho opcional no Desktop):** `./GUIA_SKILLS_COMANDOS.md` (sincronizar com `~/Desktop/GUIA_SKILLS_COMANDOS.md` se existir)
- **Antigravity CLI:** `agy` (`%LOCALAPPDATA%/agy/bin/agy.exe` no Windows)

---

## Fluxo Obrigatorio (5 Etapas)

### Etapa 1 - Inspecao (somente leitura)

Antes de baixar ou alterar qualquer arquivo, inspecione o link, repositorio ou nome informado pelo usuario e classifique em um dos 5 tipos:

1. **Plugin Antigravity / Claude Code** (possui `.antigravity-plugin/plugin.json`, `plugin.json` ou `.claude-plugin/plugin.json`):
   - Metodo: `agy plugin install <url>`
2. **Skill isolada ou pacote Agent Skills (`skills.sh`)** (possui `SKILL.md` na raiz, pasta `skills/` ou `.claude-plugin/marketplace.json`):
   - Metodo: `npx -y skills add <owner>/<repo> -g -a antigravity -s '*' --copy -y`
3. **Servidor MCP** (URL Streamable HTTP ou comando stdio `uvx`/`npx`):
   - Metodo: adicionar entrada em `~/.gemini/config/mcp_config.json` preservando os servidores ja existentes.
4. **Ferramenta, programa CLI ou biblioteca/repositorio de codigo** (nao e skill nem plugin):
   - Metodo: clonar (`git clone --depth 1`) ou baixar/instalar em `./Ferramentas/<nome>` (ou no caminho customizado pedido pelo usuario).
   - Se for ferramenta CLI Python/Node (`uv tool install`, `npm install -g`), informar o comando exato.
5. **Pagina web listando varias skills/repositorios:**
   - Extrair todos os links/repositorios reais da pagina antes de propor a instalacao em lote.

### Etapa 2 - Confirmacao Obrigatoria (Gate)

Apresente um resumo curto e objetivo (3 a 5 linhas) contendo:
- O que e o item e qual tipo foi detectado
- O comando exato e o caminho de destino (`Ferramentas/`, `skills/`, `plugins/` ou `mcp_config.json`)
- Quais arquivos de documentacao serao atualizados e se sera feito `git push` para `theSenf3i/master-router`

**Pare e aguarde a confirmacao explicita do usuario** antes de executar downloads, instalacoes ou alteracoes em disco.

### Etapa 3 - Instalacao, Indexacao e Skill de Referencia

Apos confirmacao:
1. Execute a instalacao exatamente conforme confirmado e verifique exit code `0`.
2. Se for repositorio de codigo ou biblioteca grande em `Ferramentas\<nome>`:
   - Execute `graphify update .` dentro da pasta clonada para gerar o grafo AST local (`graphify-out/graph.json`) e economizar tokens.
   - Se fizer sentido para uso recorrente, crie ou atualize uma skill de referencia enxuta em `~/.gemini/config/skills/<nome>/SKILL.md` e espelhe em `./skills/<nome>/`.

### Etapa 4 - Atualizacao Obrigatoria da Documentacao e do Grafo

1. Atualize `./manifests/installed-sources.json` registrando nome, URL/origem, versao/commit pinado, caminho local (se aplicavel) e comando de instalacao.
2. Se o novo item tiver relacoes fortes de composicao ou substituicao com skills existentes (ex.: `composes_with` ou `supersedes`), adicione a aresta em `CURATED_EDGES` (e classifique em `CARD_MODE_SKILLS` ou `FULL_MODE_SKILLS` se necessario) dentro de `./catalogo/update_catalog.py`.
3. Execute o gerador permanente do catalogo e do grafo de skills:
   ```powershell
   py catalogo/update_catalog.py
   ```
   Confirme na saida que `empty_item_descriptions` e `escaped_quote_glitches` estao vazios, que o novo item aparece no total e que `graph.nodes` e `graph.edges` em `SKILL_GRAPH.json` foram regenerados com sucesso.
4. **OBRIGATORIO — Atualizar grafo 3D, previews, banners SVG e contagens dos READMEs:** sempre que adicionar ou remover qualquer skill, plugin ou MCP, execute:
   ```powershell
   py catalogo/build_graph_html.py --render-previews --sync-readme
   ```
   Confirme que `docs/index.html`, `assets/master-router-3d-dark.png`, `assets/master-router-3d-light.png`, `assets/banner-dark.svg`, `assets/banner-light.svg`, `README.md` e `README.en.md` foram regenerados com os numeros novos (e atualize a lista de colecoes nos READMEs quando entrar um pacote/categoria relevante).
5. Atualize `./GUIA_SKILLS_COMANDOS.md` no padrao direto, expositivo, objetivo e sem emojis (explicando claramente o que cada comando/ferramenta faz) e, se existir copia em `~/Desktop/GUIA_SKILLS_COMANDOS.md`, sincronize-a tambem.

### Etapa 5 - Commit e Push para `theSenf3i/master-router`

1. Na raiz do repositorio `master-router`, rode `git status --short` e confirme que nenhum binario pesado ou clone dentro de `Ferramentas/` foi adicionado (apenas `Ferramentas/README.md`, `manifests/`, `catalogo/`, `docs/`, `assets/`, `skills/`, `tests/`, `README.md`, `README.en.md` e `GUIA_SKILLS_COMANDOS.md`).
2. Faca commit usando Conventional Commits em minusculas e **sem emojis**:
   ```powershell
   git add .
   git commit -m "feat(skills): adiciona <nome> e atualiza catalogo e guia"
   git push origin main
   ```
3. Confirme que `git push` finalizou com codigo `0` e reporte ao usuario: o que foi instalado, onde ficou no disco, a nova contagem do catalogo e o hash do commit enviado ao GitHub.

## Regras de Seguranca e Qualidade

- Nunca instale ou modifique arquivos antes da confirmacao do usuario na Etapa 2.
- Nunca exponha credenciais, tokens ou `.env` no repositorio `master-router`.
- Nunca inclua skills, plugins ou servidores MCP listados em `catalogo/.local-exclude.json` no repositorio publico `master-router` (eles permanecem estritamente locais).
- Zero emojis em commits, no catalogo e no guia de comandos.
