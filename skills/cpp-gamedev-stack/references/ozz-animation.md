# ozz-animation (Animacao Esqueletica C++)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\ozz-animation`

## Estrutura no Repositorio Local
- `include/ozz/animation/runtime/` — runtime leve, data-oriented e SIMD (`Skeleton`, `Animation`, `SamplingJob`, `BlendingJob`, `LocalToModelJob`, `IKTwoBoneJob`, `IKAimJob`).
- `include/ozz/animation/offline/` — ferramentas de conversao offline (`gltf2ozz`, `fbx2ozz`, otimizacao de keyframes).
- `samples/` e `howtos/` — exemplos completos de blending, partial blending, additive, IK e skinning.
- `CMakeLists.txt` — build CMake na raiz.

## Fluxo Padrao
1. **Offline:** converter modelos `.gltf`/`.glb` para `.ozz` (skeleton + animations) usando `gltf2ozz` para eliminar parsing pesado em runtime e comprimir keyframes.
2. **Runtime por frame (por personagem):**
   - `SamplingJob`: amostra a animacao no tempo `t` para `SoaTransform` (Structure-of-Arrays SIMD).
   - `BlendingJob` (opcional): mistura multiplas camadas/pesos e mascaras parciais.
   - `LocalToModelJob`: converte espaco local SoA para matrizes `Float4x4` em espaco de modelo.
   - Multiplicar pelas `inverse_bind_matrices` para enviar ao vertex shader (skinning).

## Armadilhas Comuns
- **Alocacao por frame:** aloque `SamplingJob::Context`, buffers `SoaTransform` e `Float4x4` uma vez por entidade/pool e reutilize todo frame (zero heap allocations no hot path).
- **Ordem dos ossos:** o esqueleto `.ozz` reordena joints em ordem topologica (pai antes de filho) para vetorizacao; mapeie os indices de skinning do mesh contra `skeleton.joint_names()`.
