---
name: modular-3d-assets
description: >
  Business rules and modular 3D asset reuse workflow for Godot 4 and Three.js using an optional
  curated 88-item local base library under ./Ferramentas/Godot models base/
  (11 articulated NPC presets on a shared skeleton, 20 reusable animations, 57 modular scenery blocks
  including tiling roads, buildings, vehicles, and setProgress(0..1) construction animations). Use before
  modeling any 3D city, road, building, NPC, prop, or explainer animation from scratch to maximize token
  economy and enforce instancing/modular reuse.
---

# /modular-3d-assets

Regras de negocio e fluxo de trabalho para construir cenarios 3D, NPCs e animacoes (em **Godot 4** ou **Three.js**) **reutilizando blocos modulares existentes** em vez de modelar geometria do zero, economizando tokens e garantindo consistencia visual.

## Biblioteca Base Local

- **Diretorio local opcional:** `./Ferramentas/Godot models base/` (pasta local ignorada pelo `.gitignore`; caso nao esteja presente em um clone externo, aplique as mesmas regras de instanciamento, esqueleto compartilhado e `progress` parametrico abaixo sobre os assets locais do projeto).
- **Leitura obrigatoria inicial (economia de tokens):** leia **apenas** `catalog\RESUMO.md` primeiro (1 pagina com todos os 88 itens, dimensoes em metros e parametros). So abra `catalog\CATALOG.md` ou os arquivos em `assets\` quando precisar inspecionar geometria ou portar parametros exatos.

### O que ja existe pronto na biblioteca
- **11 NPCs no mesmo esqueleto** (`construtor`, `engenheiro`, `engenheira`, `servente`, `homem`, `mulher`, `velhinho`, `velhinha`, `crianca`, `menina`, `motorista`) com variacao por `overrides` (roupa, altura, cabelo, chapeu, oculos, barba, ferramentas).
- **20 clipes de animacao reutilizaveis** (`idle`, `walk`, `run`, `wave`, `point`, `talk`, `hammer`, `carry`, `push`, `dig`, `cheer`, `surprised`, `think`, `look_around`, `nod`, `shake_head`, `shrug`, `crouch`, `sit`, `read_clipboard`) + expressoes faciais e mascaras de osso.
- **57 blocos modulares de cenario:**
  - **Ruas e terreno encaixaveis:** `rua_reta` (`20 m`), `cruzamento` (`27x27 m`), `chao` (`20x20 m`), `campo_futebol`, `muro` (`4 m`), `cerca` (`4 m`).
  - **Casas, predios e pontes:** `casa_simples`, `casa_colonial`, `sobrado`, `casa_moderna`, `predio_apartamentos`, `arranha_ceu`, `loja`, `galpao`, `ponte_viga`.
  - **Construcao animavel por progresso (`setProgress(0..1)`):** `casa_obra` (fundacao -> pilares -> paredes -> laje -> madeiramento -> telhas), `predio_estrutura` (andares subindo), `rua_camadas` (corte de pavimentacao), `corte_terreno`, `guindaste`.
  - **Veiculos e maquinas animadas:** `carro_sedan`, `carro_hatch`, `onibus`, `caminhao_cacamba`, `betoneira`, `rolo_compressor`, `vibroacabadora`, `espargidor`, `escavadeira`, `engrenagem`, `helice`, `esteira`, `misturador`, `tanque`, `monte`, `fabrica_processo`.
  - **Props e pecas livres:** `poste_luz`, `semaforo`, `placa_pare`, `banco`, `hidrante`, `lixeira`, `cone`, `barreira`, `pilha_tijolos`, `saco_cimento`, `carrinho_mao`, `escada`, `caixa_madeira`, `bueiro`, `forma`, `tubo`, alem de 5 arvores/arbustos.

---

## Regras de Negocio Obrigatorias

### 1. Reutilizacao Modular Antes de Modelar do Zero
- **Nunca modele do zero** uma rua, predio, casa, arvore, veiculo, poste ou NPC se um bloco equivalente ja existe na biblioteca base ou no projeto.
- **Encaixe em sequencia (Tiling / Instancing):**
  - Ruas (`rua_reta` de 20 m + `cruzamento` de 27 m), muros (`4 m`), cercas (`4 m`), postes e arvores devem ser montados **encaixando o mesmo bloco um na frente do outro** usando instanciamento:
    - No **Godot 4:** usar `GridMap`, `MultiMeshInstance3D` (para dezenas/centenas de copias estaticas) ou instanciar `PackedScene` com transformacoes regulares (passo fixo de `20.0 m` para ruas, `4.0 m` para muros/cercas).
    - No **Three.js:** usar `InstancedMesh` ou reutilizar `BufferGeometry` + `Material` compartilhados.
- **Variacao por parametro, nao por modelo duplicado:** para gerar varios predios, casas ou NPCs diferentes, varie apenas parametros (numero de andares, cor de parede/telhado, altura, chapeu, item segurado) mantendo a mesma malha/esqueleto base.

### 2. Um Unico Esqueleto para Todos os NPCs
- Todos os personagens humanos/NPCs compartilham a mesma hierarquia de ossos e a mesma biblioteca de clipes de animacao (`AnimationLibrary` no Godot 4; `clips.js` no Three.js).
- Ao criar um novo NPC, reaproveite o esqueleto e o `AnimationPlayer`/`AnimationTree` base e troque apenas materiais/acessorios.

### 3. Progresso Parametrico (`0.0` a `1.0`) para Construcoes e Processos
- Para animar predios, casas, ruas ou terrenos sendo construidos, exponha um unico parametro `progress` (`0.0 -> 1.0`) que revela/escala etapas em ordem (ex.: fundacao -> pilares -> paredes -> laje -> telhado), em vez de criar cenas ou meshes duplicadas manualmente para cada estagio.

### 4. Composicao por Primitivas Quando Faltar um Asset
- Se um objeto especifico nao existir no catalogo, **componha** a partir de primitivas (`forma` + `tubo`, ou `CSGBox3D`/`MeshInstance3D` simples no Godot) antes de gerar geometria complexa.

### 5. Regra Anti-Cena-Estatica (para Animacoes e Videos 3D)
- Consulte `docs\processos.md` ao montar cenas explicativas ou cutscenes.
- **Nunca entregue cena que parece foto** (objeto parado + camera girando) nem fundo de cor solida.
- Toda cena animada deve ter **cenario real ao fundo** + pelo menos **2 tipos de animacao ativa** (movimento de veiculo/NPC, fluxo de particulas, transformacao por `progress`, maquina girando ou acao de personagem).

---

## Ponte Three.js -> Godot 4

Os assets em `assets/` sao escritos em Three.js (JavaScript). Ao trabalhar no **Godot 4**:
1. Use `catalog\RESUMO.md` como especificacao de escala (metros, `giro: 0` -> `+Z`, adulto `1.72 m`, asfalto `y = 0.06`, calcada `y = 0.20`).
2. Para levar qualquer asset pronto para o Godot 4 sem remodelar: rode um script Node/browser com `GLTFExporter` do Three.js para exportar o bloco para `.glb`, importe no Godot 4 e salve como `PackedScene` reutilizavel (ou `MeshLibrary` para `GridMap`).
3. Para fisica/terreno/shaders avancados no Godot 4, combine esta skill com `/godot-pro-stack` e `/router`.
