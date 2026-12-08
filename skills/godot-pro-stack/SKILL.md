---
name: godot-pro-stack
description: >
  Advanced Godot 4 C++/GDExtension and 3D production stack covering Terrain3D, godot_voxel,
  JoltPhysics, Effekseer, and Material Maker. Use when building large 3D worlds, voxel terrains,
  high-performance physics, Effekseer VFX, or procedural PBR shaders/materials in Godot 4,
  especially when consulting the local reference repositories under C:\Users\arthu\Documents\gamedev-libs\.
---

# Godot Pro Stack (Terrain3D, godot_voxel, JoltPhysics, Effekseer, Material Maker)

Skill especializada para producao 3D avancada em Godot 4 utilizando extensoes C++, motores de terreno/voxel, fisica Jolt, VFX Effekseer e materiais procedurais do Material Maker.

## Regra de Economia de Tokens (Consulta Local)

Os codigos-fonte de referencia estao clonados localmente em `C:\Users\arthu\Documents\gamedev-libs\`:
- `C:\Users\arthu\Documents\gamedev-libs\Terrain3D`
- `C:\Users\arthu\Documents\gamedev-libs\godot_voxel`
- `C:\Users\arthu\Documents\gamedev-libs\JoltPhysics`
- `C:\Users\arthu\Documents\gamedev-libs\Effekseer`
- `C:\Users\arthu\Documents\gamedev-libs\material-maker`

Antes de ler arquivos crus desses repositorios, verifique se existe `graphify-out/graph.json` dentro da pasta do repo alvo e consulte primeiro com `graphify query`, `graphify def`, `graphify callers` ou `graphify outline`.

## Roteamento de Referencias (Carregue Apenas o Necessario)

| Necessidade | Arquivo de Referencia |
|---|---|
| Terreno 3D de grande escala, clipmaps, pintura de texturas, colisao | `references/terrain3d.md` |
| Mundos voxel infinitos, Transvoxel, blocos, LOD, streaming | `references/godot-voxel.md` |
| Fisica 3D com Jolt no Godot 4, migracao, joints, performance | `references/jolt-godot.md` |
| Particulas e VFX 3D/2D com Effekseer (`.efkefc`) no Godot 4 | `references/effekseer.md` |
| Texturas PBR procedurais e shaders GLSL com Material Maker (`.ptex`) | `references/material-maker.md` |

## Regras Gerais de Integracao no Godot 4

1. **Alinhamento de versao:** sempre confirme a versao exata do Godot (`project.godot` -> `config/features`) antes de baixar binarios GDExtension (`Terrain3D`, `godot_voxel`, `EffekseerForGodot4`).
2. **Combinacao recomendada para mundo aberto:** `Terrain3D` (ou `godot_voxel`) + `JoltPhysics` (fisica 3D) + `Material Maker` (texturas PBR/shaders) + `Effekseer` (VFX de combate/ambiente).
3. **Fisica deterministica e streaming:** desative colisoes fora da distancia ativa de render/LOD e evite recriar shapes pesados no frame principal.
4. **Complemento:** para fundamentos gerais de Godot 4 (GDScript, cenas, sinais, exportacao), combine com `/router` e os `/godot-*` correspondentes.
