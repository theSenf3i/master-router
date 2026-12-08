# Terrain3D (Godot 4 GDExtension)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\Terrain3D`

## O que e
Extensao C++ (GDExtension) de terreno 3D de alta performance para Godot 4, baseada em clipmaps com LOD continuo, pintura de texturas, buracos/cavernas, vegetacao/instancing e integracao de colisao.

## Estrutura no Repositorio Local
- `src/` — codigo C++ da GDExtension (`terrain_3d.cpp`, `terrain_3d_data.cpp`, `terrain_3d_material.cpp`, `terrain_3d_collision.cpp`, `terrain_3d_instancer.cpp`).
- `project/` — projeto demo oficial com cenas e scripts de exemplo.
- `doc/` — documentacao oficial em Markdown/RST.
- `SConstruct` — build C++ via SCons contra `godot-cpp/`.

## Padroes de Uso
1. Instale o addon oficial (release pre-compilado para sua versao do Godot 4) em `addons/terrain_3d/` ou compile via `scons`.
2. Organize o terreno em regioes (`Terrain3DData` / diretorio de dados) em vez de um unico heightmap monolitico.
3. Configure `Terrain3DAssets` (texturas albedo/normal/roughness com mesmo tamanho e formato) antes de pintar.
4. Use `Terrain3DInstancer` para folhagem/pedras com MultiMesh em vez de colocar milhares de `MeshInstance3D` individuais.

## Armadilhas Comuns
- **Colisao lenta ou fora de sincronia:** prefira colisao dinamica ao redor do jogador (Dynamic Collision) em mapas enormes ou gere `CollisionShape3D` apenas onde necessario; teste junto com `JoltPhysics`.
- **Incompatibilidade de texturas:** todas as texturas de um array de material devem compartilhar resolucao e formato de compressao compativeis.
- **Shader customizado:** ao sobrescrever o shader do `Terrain3DMaterial`, preserve os uniforms internos gerados pela extensao (`doc/` detalha hooks de shader).
