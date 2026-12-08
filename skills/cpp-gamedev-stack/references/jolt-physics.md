# JoltPhysics (C++ Nativo)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\JoltPhysics`

## Estrutura no Repositorio Local
- `Jolt/` — biblioteca principal (`Jolt/Jolt.h`, `Physics/`, `Core/`, `Math/`).
- `Build/CMakeLists.txt` — configuracao CMake (note que o `CMakeLists.txt` fica dentro de `Build/`, nao na raiz).
- `HelloWorld/HelloWorld.cpp` — exemplo minimo canonico de inicializacao e simulacao.
- `Docs/` — arquitetura, determinismo, camadas e performance.

## Fluxo Basico de Inicializacao
1. `JPH::RegisterDefaultAllocator()`, `JPH::Factory::sInstance = new JPH::Factory()`, `JPH::RegisterTypes()`.
2. Criar `TempAllocatorImpl`, `JobSystemThreadPool` e implementacoes de `BroadPhaseLayerInterface`, `ObjectVsBroadPhaseLayerFilter`, `ObjectLayerPairFilter`.
3. Inicializar `JPH::PhysicsSystem::Init(...)` e interagir via `BodyInterface` (`CreateAndAddBody`, `SetLinearVelocity`, etc.).
4. Rodar `PhysicsSystem::Update(deltaTime, collisionSteps, &tempAllocator, &jobSystem)` em timestep fixo (ex.: `1.0f / 60.0f`).

## Armadilhas Comuns
- **Macro flags inconsistentes entre biblioteca e app:** defines como `JPH_DOUBLE_PRECISION`, `JPH_PROFILE_ENABLED` e `JPH_DEBUG_RENDERER` precisam bater exatamente entre o build da lib Jolt e o executavel consumidor (caso contrario gera UB/crash em ABI).
- **Chamadas fora da ordem de registro:** criar shapes ou bodies antes de `JPH::RegisterTypes()` causa falha imediata.
- **OptimizeBroadPhase:** apos carregar um cenario estatico com muitos corpos, chame `physics_system.OptimizeBroadPhase()` uma vez antes do loop principal.
