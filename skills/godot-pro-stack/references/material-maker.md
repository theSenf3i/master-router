# Material Maker (Materiais PBR Procedurais e Shaders)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\material-maker`

## O que e
Ferramenta open-source construida sobre o Godot Engine para criar texturas PBR procedurais e pintar modelos 3D usando grafos de nos (`.ptex`), com exportacao direta para Godot (texturas + `.tres` + shaders GLSL), Unity e Unreal.

## Estrutura no Repositorio Local
- `material_maker/` — nucleo de geracao de grafos, biblioteca de nos (`nodes/`) e exportadores.
- `addons/` — plugins internos do projeto.
- `demo/` — exemplos de materiais.

## Fluxo de Trabalho com Godot 4
1. Crie o material procedural em grafos `.ptex` (Albedo, Metallic, Roughness, Normal, Ambient Occlusion, Height/Depth).
2. Escolha o modo de exportacao:
   - **Texturas PBR + `.tres` (recomendado para producao):** bake em resolucao controlada (512/1024/2048) com compressao VRAM no Godot; menor custo em runtime.
   - **Shader procedural exportado (`.gdshader`):** util para superficies infinitas ou materiais parametrizaveis sem tiling, mas controle o numero de amostras de ruido para nao pesar no fragment shader.
3. Combine com `Terrain3D` exportando mapas PBR com a mesma resolucao e formato de canal para o `Terrain3DAssets`.

## Armadilhas Comuns
- **Normal Map OpenGL vs DirectX:** Godot usa convencao OpenGL (canal Y+ para cima). Confirme a orientacao da normal na exportacao para nao inverter relevo.
- **Channel Packing:** empacote AO/Roughness/Metallic (ORM) quando o shader suportar para reduzir texture fetches e VRAM.
- **Custo de GPU em shaders procedurais:** evite usar grafos complexos diretamente como fragment shader em objetos de tela cheia ou mobile — faca bake para textura.
