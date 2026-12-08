# godot_voxel (Voxel Tools for Godot 4)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\godot_voxel`

## O que e
Modulo C++ / GDExtension para criar terrenos e mundos volumetricos (voxels) no Godot 4, suportando terrenos suaves (Transvoxel/SDF), terrenos em blocos (estilo Minecraft), LOD hierarquico, streaming assincrono em threads e edicao em tempo real.

## Estrutura no Repositorio Local
- `terrain/` e `engine/` — nucleo de streaming, blocos e threading (`VoxelTerrain`, `VoxelLodTerrain`).
- `meshers/` — geradores de malha (`VoxelMesherBlocky`, `VoxelMesherTransvoxel`, `VoxelMesherCubes`).
- `generators/` — geradores procedurais (`VoxelGeneratorNoise2D`, `VoxelGeneratorGraph`, integracao com FastNoise).
- `streams/` — persistencia em disco (`VoxelStreamRegionFiles`, `VoxelStreamSQLite`).
- `doc/` — documentacao completa de classes e tutoriais.

## Padroes de Uso
1. Escolha o tipo de terreno certo:
   - `VoxelTerrain`: distancia fixa, ideal para mundos em blocos (`VoxelMesherBlocky`).
   - `VoxelLodTerrain`: mundos enormes/planetas com LOD suave (`VoxelMesherTransvoxel`).
2. Adicione um no `VoxelViewer` como filho do jogador/camera para controlar quais blocos sao carregados e gerados.
3. Use `VoxelGeneratorGraph` para prototipar terrenos SDF/ruido visualmente em C++ sem gargalo de GDScript.
4. Para edicao em runtime, obtenha `var vt = terrain.get_voxel_tool()` e aplique operacoes (`do_sphere`, `do_box`, `set_voxel`) respeitando limites de area carregada (`is_area_editable`).

## Armadilhas Comuns
- **GDScript no gerador por voxel:** gerar voxel por voxel em GDScript e lento; use `VoxelGeneratorGraph` ou C++ para geracao em escala.
- **Modulo vs. GDExtension:** o modo Modulo (build customizado do Godot) oferece melhor integracao e menor overhead; GDExtension e mais facil de adotar com builds oficiais do Godot.
- **Colisoes pesadas em edicao rapida:** agrupe edicoes proximas e evite recalcular malhas de colisao a cada frame em areas gigantes.
