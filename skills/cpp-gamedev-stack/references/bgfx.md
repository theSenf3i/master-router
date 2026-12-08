# bgfx (Renderer Cross-Platform C++)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\bgfx`

## Estrutura no Repositorio Local
- `include/bgfx/bgfx.h` — API principal C++ (e `c99/bgfx.h` para C).
- `src/` — backends DirectX 11/12, Vulkan, Metal, OpenGL/GLES, WebGPU.
- `examples/` — catalogo extenso de exemplos (PBR, shadows, compute, instancing, deferred).
- `docs/` — documentacao oficial, arquitetura de views e `shaderc`.

## Dependencias e Build
- `bgfx` depende das bibliotecas irmas `bx` (utilitarios) e `bimg` (imagens/texturas). Em projetos CMake modernos, prefira o wrapper `bgfx.cmake` ou compile via `makefile`/GENie conforme `docs/build.rst`.

## Conceitos Fundamentais
1. **Views (`bgfx::ViewId`):** todas as draw calls sao submetidas a um `ViewId` (0..255) com viewport, framebuffer, clear e matrizes view/proj proprios; o bgfx ordena internamente por view/state/depth.
2. **VertexLayout:** defina `bgfx::VertexLayout` explicitamente (`begin().add(...).end()`) casando byte a byte com a struct C++ (e com o shader `varying.def.sc`).
3. **Shaders (`shaderc`):** escreva shaders em linguagem estilo GLSL do bgfx (`vs_*.sc`, `fs_*.sc`, `varying.def.sc`) e compile offline com `shaderc` para cada backend alvo (DXBC/DXIL, SPIR-V, MSL, GLSL).
4. **Loop por frame:** configurar views (`setViewRect`, `setViewTransform`) -> submeter draws (`setVertexBuffer`, `setIndexBuffer`, `setState`, `submit`) -> chamar `bgfx::frame()` uma vez no fim do frame.

## Armadilhas Comuns
- **Coordenadas de profundidade / origem UV:** OpenGL usa NDC Z `[-1, 1]` e origem bottom-left; DirectX/Vulkan/Metal usam `[0, 1]` e top-left. Use `bgfx::getCaps()->homogeneousDepth` e `originBottomLeft` ao montar projecoes e render targets.
- **Transient buffers:** para geometria dinamica (debug lines, UI, particulas), use `allocTransientVertexBuffer` / `allocTransientIndexBuffer` (validos apenas para o frame atual) em vez de criar/destruir buffers estaticos todo frame.
- **Multithreading:** `bgfx` ja possui render thread dedicada; evite chamar funcoes de API grafica nativa diretamente fora do fluxo do `bgfx`.
