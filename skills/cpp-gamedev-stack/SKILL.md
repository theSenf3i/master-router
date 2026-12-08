---
name: cpp-gamedev-stack
description: >
  Custom C++ game engine and native systems stack covering JoltPhysics, RecastNavigation (Recast/Detour),
  ozz-animation, meshoptimizer, FastNoiseLite, and bgfx. Use when architecting or implementing C++ physics,
  navigation meshes, skeletal animation, mesh optimization/LOD, procedural noise, or cross-platform rendering,
  especially when consulting the local reference repositories under C:\Users\arthu\Documents\gamedev-libs\.
---

# C++ GameDev Stack (JoltPhysics, Recast, ozz-animation, meshoptimizer, FastNoiseLite, bgfx)

Skill especializada para desenvolvimento de engines e sistemas nativos de jogos em C++ combinando bibliotecas battle-tested de fisica, navegacao, animacao, otimizacao de geometria, ruido procedural e renderizacao cross-platform.

## Regra de Economia de Tokens (Consulta Local)

Os codigos-fonte de referencia estao clonados localmente em `C:\Users\arthu\Documents\gamedev-libs\`:
- `C:\Users\arthu\Documents\gamedev-libs\JoltPhysics`
- `C:\Users\arthu\Documents\gamedev-libs\recastnavigation`
- `C:\Users\arthu\Documents\gamedev-libs\ozz-animation`
- `C:\Users\arthu\Documents\gamedev-libs\meshoptimizer`
- `C:\Users\arthu\Documents\gamedev-libs\FastNoiseLite`
- `C:\Users\arthu\Documents\gamedev-libs\bgfx`

Antes de abrir multiplos headers ou arquivos `.cpp` crus, verifique se existe `graphify-out/graph.json` no repositorio alvo e consulte primeiro via `graphify def`, `graphify callers`, `graphify query` ou `graphify outline`.

## Roteamento de Referencias (Carregue Apenas o Necessario)

| Necessidade | Arquivo de Referencia |
|---|---|
| Fisica 3D multicore, rigid bodies, broadphase, determinismo | `references/jolt-physics.md` |
| NavMesh, pathfinding, agentes e obstaculos dinamicos (Recast/Detour) | `references/recast-detour.md` |
| Animacao esqueletica SIMD, blending, IK e pipeline `gltf2ozz` | `references/ozz-animation.md` |
| Otimizacao de malhas, vertex cache, LOD, simplificacao, meshlets | `references/meshoptimizer.md` |
| Ruido procedural deterministico (Simplex, Perlin, Cellular, Domain Warp) | `references/fastnoiselite.md` |
| Renderizacao cross-platform (DX11/12, Vulkan, Metal, OpenGL) e `shaderc` | `references/bgfx.md` |

## Arquitetura Combinada Recomendada (Pipeline Nativo)

- **Geracao de terreno/mundo:** `FastNoiseLite` -> gera heightfield/SDF -> `meshoptimizer` (LOD + vertex cache + index buffer) -> colisao no `JoltPhysics` + NavMesh no `recastnavigation` -> envio de buffers no `bgfx`.
- **Personagens:** `.gltf`/`.glb` -> `gltf2ozz` (`ozz-animation`) -> `SamplingJob` + `BlendingJob` + `LocalToModelJob` -> skinning matrices para `bgfx` + capsule/ragdoll no `JoltPhysics` + steering no `DetourCrowd`.
- **Qualidade de codigo C++:** combine com `/cpp-coding-standards`, `/cpp-testing` e `/karpathy-guidelines`.
