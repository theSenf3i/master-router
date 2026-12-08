# FastNoiseLite (Ruido Procedural Multi-Linguagem)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\FastNoiseLite`

## Estrutura no Repositorio Local
- `Cpp/FastNoiseLite.h` — header-only C++ (basta incluir o arquivo unico).
- `C/FastNoiseLite.h` — versao C puro.
- `CSharp/FastNoiseLite.cs` — versao C# (Unity / Godot C#).
- `GLSL/FastNoiseLite.glsl` e `HLSL/FastNoiseLite.hlsl` — versoes para shaders GPU.

## Padroes de Uso (C++)
```cpp
FastNoiseLite noise;
noise.SetSeed(1337);
noise.SetNoiseType(FastNoiseLite::NoiseType_OpenSimplex2);
noise.SetFractalType(FastNoiseLite::FractalType_FBm);
noise.SetFractalOctaves(5);
noise.SetFrequency(0.01f);
float h = noise.GetNoise(x, z); // retorna tipicamente [-1, 1]
```

## Boas Praticas
- **Domain Warping:** use uma segunda instancia configurada com `SetDomainWarpType` + `DomainWarp(x, y)` antes de amostrar o terreno para quebrar padroes repetitivos.
- **Thread safety:** uma vez configurada (`Set*`), a instancia de `FastNoiseLite` e segura para chamadas concorrentes somente-leitura (`GetNoise`) a partir de varias worker threads (ex.: geracao paralela de chunks).
- **Determinismo:** fixe `seed` e evite `fast-math` agressivo se precisar de terreno identico entre plataformas/multiplayer.
