<p align="right">
  <a href="./README.md"><strong>Português (Brasil)</strong></a> |
  <a href="./README.en.md">Inglês</a>
</p>

<div align="center">

# As Habilidades do Pera

**Um sistema organizado em grafo para o Antigravity: 817 habilidades e comandos, 84 agentes especializados e economia real de cota sem abrir mão da qualidade.**

![Habilidades](https://img.shields.io/badge/Habilidades_e_Comandos-817-0f172a?style=for-the-badge)
![Grafo](https://img.shields.io/badge/Grafo-798_nos_e_380_conexoes-0284c7?style=for-the-badge)
![Agentes](https://img.shields.io/badge/Agentes-84-16a34a?style=for-the-badge)
![Extensoes](https://img.shields.io/badge/Extensoes-31-7c3aed?style=for-the-badge)
![Idiomas](https://img.shields.io/badge/Idiomas-Portugues_e_Ingles-ea580c?style=for-the-badge)

</div>

---

## O que existe neste repositório

Quando começamos a juntar muitas habilidades, extensões e agentes de inteligência artificial, aparece um problema bem chato logo no começo: você até tem dezenas de ferramentas boas instaladas na máquina, mas na hora de trabalhar a inteligência artificial esquece que elas existem ou então queima boa parte da sua cota só lendo manuais enormes antes de escrever a primeira linha de código.

Este repositório nasceu para resolver isso de um jeito direto, transparente e fácil de manter.

- **Para quem não programa:** imagine uma oficina gigante com um mapa muito bem organizado na entrada. Quando você pede para fazer um jogo no Roblox com áudio, criar uma página limpa ou editar um vídeo curto, ninguém precisa sair abrindo oitocentas gavetas no escuro. Um programa local consulta o mapa em menos de um segundo e entrega para a inteligência artificial apenas as instruções exatas daquele assunto.
- **Para quem já trabalha com código:** este é um acervo versionado para o **Antigravity** (tanto no aplicativo quanto na linha de comando `agy`), apoiado por um **grafo determinístico de habilidades** (`SKILL_GRAPH.json`) montado em Python sem gastar um único token de modelo de linguagem. O roteador (`/master-router`) extrai palavras-chave em Português e em Inglês, navega pelas conexões entre ferramentas complementares e decide o que entra como resumo curto e o que precisa de leitura integral.

---

## Como o sistema funciona por dentro

```mermaid
flowchart LR
    A["Pedido em Português ou Inglês"] --> B["Extração de Palavras-Chave"]
    B --> C["Busca Determinística (route_lookup.py)"]
    C --> D["Grafo de Habilidades (798 nós e 380 conexões)"]
    D --> E["Expansão por Vizinhança e Remoção de Duplicatas"]
    E --> F["Cartões Resumidos (regras direto na resposta)"]
    E --> G["Leitura Completa (apenas instruções técnicas densas)"]
    F --> H["Execução e Verificação Real"]
    G --> H
```

### Leitura em dois níveis (qualidade alta sem desperdiçar cota)

Em vez de escolher entre ler tudo e gastar cota demais ou cortar habilidades importantes e perder qualidade, o grafo separa cada habilidade em dois níveis bem claros:

| Nível no Grafo | Quantidade Atual | Para que serve | Custo de Leitura |
|---|---:|---|---|
| **Cartão resumido (`[card]`)** | 289 nós | Regras de disciplina, revisão de código, polimento de interface visual, áudio e listas curtas de verificação | **Nenhuma leitura extra de arquivo**, porque as regras essenciais já chegam prontas na saída da busca |
| **Leitura completa (`[full-read]`)** | 509 nós | Guias técnicos densos com receitas específicas de código, edição de vídeo, jogos, segurança ou fluxos rígidos | **Leitura cirúrgica**, abrindo o manual completo apenas quando aquela habilidade realmente entra no pedido |

> [!IMPORTANT]
> **Sem limite artificial de ferramentas:** se um pedido mistura várias áreas ao mesmo tempo (por exemplo, um jogo no Roblox com sistema de áudio, salvamento de dados, física e interface visual), o grafo libera todo o conjunto necessário sem cortar nada importante. Ao mesmo tempo, o filtro de palavras genéricas evita falsos positivos, garantindo que o pedido de uma página comum nunca puxe instruções de jogos por engano.

---

## Números reais do acervo

| Componente | Quantidade | Detalhes |
|---|---:|---|
| **Itens invocáveis no catálogo** | **817** | 701 habilidades, 17 nativas do Antigravity e 99 comandos ([CATALOGO_INDEX.json](./catalogo/CATALOGO_INDEX.json)) |
| **Nós no grafo de habilidades** | **798** | 289 em cartão resumido e 509 em leitura completa ([SKILL_GRAPH.json](./catalogo/SKILL_GRAPH.json)) |
| **Conexões no grafo** | **380** | Ligações de composição entre ferramentas, referências cruzadas e regras de prioridade |
| **Agentes especializados** | **84** | Revisores, arquitetos e especialistas distribuídos nas extensões |
| **Extensões instaladas** | **31** | Registradas de forma reproduzível em [installed-sources.json](./manifests/installed-sources.json) |
| **Arquivos de regras ativas** | **123** | Padrões organizados por linguagem e pilha tecnológica |
| **Bibliotecas e projetos locais** | **10 repositórios + 88 modelos** | Coleção de bibliotecas de jogos, modelos tridimensionais modulares e referências locais |

---

## Organização das pastas

```text
my-skills/
├── master-router/
│   ├── SKILL.md                     # Roteador principal em Português e Inglês
│   ├── scripts/route_lookup.py      # Motor de busca no grafo com filtro de ruído
│   └── references/                  # Cenários de teste, níveis de complexidade e desempates
├── catalogo/
│   ├── update_catalog.py            # Gerador automático do catálogo, índice e grafo
│   ├── SKILL_GRAPH.json             # Grafo completo com nós, conexões e cartões resumidos
│   ├── CATALOGO_INDEX.json          # Índice estruturado de todo o ambiente
│   └── CATALOGO_COMPLETO_SKILLS.md  # Inventário completo para leitura humana
├── skills/
│   ├── add-coisa-top/               # Fluxo guiado para instalar, catalogar, atualizar o grafo e publicar
│   ├── godot-pro-stack/             # Extensões avançadas para Godot 4 (terreno, física e efeitos)
│   ├── cpp-gamedev-stack/           # Pilha nativa em C++ para física, navegação, malhas e animação
│   └── modular-3d-assets/           # Reaproveitamento organizado de 88 modelos tridimensionais modulares
├── manifests/
│   └── installed-sources.json       # Registro completo das origens e comandos de instalação
├── GUIA_SKILLS_COMANDOS.md          # Guia expositivo com os comandos usados no dia a dia
└── Ferramentas/                     # Pasta local para programas e clones pesados (fora do Git)
```

---

## Coleções integradas por área

<details>
<summary><strong>Abrir lista completa das coleções instaladas</strong></summary>

- **Engenharia, disciplina e verificação:** `Superpowers`, `Everything Claude Code`, `Andrej Karpathy Skills`, `Ponytail` e `Matt Pocock Skills`.
- **Interfaces visuais, páginas e acabamento:** `Impeccable`, `Hallmark`, `UI/UX Pro Max`, `Anti-Slop`, `Figma`, `Canva` e `Inkworks`.
- **Desenvolvimento de jogos e Roblox:** `awesome-gamedev-agent-skills` (oitenta habilidades cobrindo doze motores de jogo), `roblox-game`, `pixelcore`, `godot-pro-stack`, `cpp-gamedev-stack` e `modular-3d-assets`.
- **Vídeo, animação, cortes e áudio:** `ffmpeg-skill`, `shorts`, `ghost-editor`, `make-the-film`, `repo-launch-video`, `claude-animation-skills` e os pacotes do `iart.ai` (Remotion, Manim, animações na web e formatos verticais).
- **Segurança e auditoria de código:** `Cloudflare security-audit`, `Trail of Bits skills`, `Strix` e agentes revisores de segurança.
- **Grafos de código, planejamento e utilitários de linha de comando:** `Graphify` (mapas estruturais locais de repositórios), `Understand-Anything`, `Spec-Kit`, `Task Master`, `yt-dlp` e `Whisper`.
- **Produtividade sob demanda:** `i-have-adhd` (configurada para ativação estritamente manual com `/i-have-adhd`).

</details>

---

## Como usar no dia a dia

### Consultar o grafo direto no terminal

Você pode testar a busca em Português ou em Inglês a qualquer momento:

```powershell
# Exemplo em Português: jogo no Roblox com áudio, dados, interface e física
py master-router/scripts/route_lookup.py "jogo no roblox com sistema de audio, datastore, ui e fisica"

# Exemplo em Inglês: serviço em Python com validação rigorosa e testes
py master-router/scripts/route_lookup.py "build a python fastapi api with strict url validation security and pytest"
```

### Atualizar o catálogo e o grafo após qualquer mudança

```powershell
py catalogo/update_catalog.py
```

Esse comando varre os arquivos reais instalados no computador, regenera `CATALOGO_COMPLETO_SKILLS.md`, `CATALOGO_INDEX.json` e `SKILL_GRAPH.json` em poucos segundos, e ainda confere se ficou alguma descrição vazia ou erro de formatação.

### Adicionar novas habilidades, extensões ou ferramentas

Para incluir qualquer item novo sem esquecer nenhum arquivo, basta chamar `/add-coisa-top` passando o endereço do repositório ou o nome da ferramenta. O fluxo inspeciona tudo primeiro, pede confirmação antes de baixar qualquer coisa, instala no diretório correto, atualiza o manifesto, reconstrói o catálogo e o grafo, sincroniza o guia de comandos e envia as alterações para o GitHub.

> [!TIP]
> **Controle de cota na prática:** o mapeamento de código com `/graphify` nunca dispara sozinho em projetos comuns; ele aparece apenas como recomendação em uma linha quando o projeto é grande o suficiente para compensar. Já o grafo das próprias habilidades (`SKILL_GRAPH.json`) é gerado localmente em Python e não consome nada da sua cota para atualizar.
