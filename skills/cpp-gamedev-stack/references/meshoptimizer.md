# meshoptimizer (Otimizacao de Malhas C/C++)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\meshoptimizer`

## Estrutura no Repositorio Local
- `src/meshoptimizer.h` — API principal C/C++ (integravel direto via CMake ou copiando os arquivos de `src/`).
- `gltf/` — ferramenta `gltfpack` para otimizacao/compressao completa de arquivos glTF/GLB.
- `CMakeLists.txt` — build CMake na raiz.

## Pipeline Recomendado (Ordem Importa)
1. **Indexing:** `meshopt_generateVertexRemap` + `meshopt_remapIndexBuffer` + `meshopt_remapVertexBuffer` (remove vertices duplicados).
2. **Vertex cache:** `meshopt_optimizeVertexCache` (reordena triangulos para melhor aproveitamento do post-transform cache da GPU).
3. **Overdraw:** `meshopt_optimizeOverdraw` (reordena clusters para reduzir pixel overdraw; passe `threshold` ~`1.05f`).
4. **Vertex fetch:** `meshopt_optimizeVertexFetch` (reordena vertices na memoria seguindo a ordem de acesso dos indices).
5. **LOD / Simplificacao:** `meshopt_simplify` (ou `meshopt_simplifySloppy` para LODs distantes).
6. **Mesh shaders / culling:** `meshopt_buildMeshlets` + `meshopt_computeMeshletBounds`.

## Armadilhas Comuns
- **Ordem errada:** rodar `optimizeVertexFetch` antes de `optimizeVertexCache` desperdiça o ganho de localidade de memoria.
- **Simplificacao sem lock de bordas:** em chunks de terreno/voxel ou costuras UV, use `meshopt_SimplifyLockBorder` para evitar rachaduras (cracks) entre tiles vizinhos.
- **Quantizacao:** ao comprimir posicoes/normais (`meshopt_quantizeHalf`, `meshopt_quantizeSnorm`), atualize o `VertexLayout` correspondente no renderer (`bgfx`).
