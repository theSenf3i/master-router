# Effekseer (VFX e Particulas)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\Effekseer`

## O que e
Ferramenta open-source de criacao de efeitos visuais e particulas 3D/2D (`.efkefc`) acompanhada de runtimes para Godot, Unity, Unreal, C++ (DirectX, Vulkan, Metal, OpenGL) e WebGL.

## Estrutura no Repositorio Local
- `Dev/` — codigo-fonte do editor e do runtime C++ (`Dev/Cpp/Effekseer/`, `Dev/Cpp/EffekseerRenderer*`).
- `Examples/` — exemplos de integracao em C++.
- `docs/` — documentacao de runtime, shaders e formato.
- `CMakeLists.txt` e `build.py` — scripts de build.

## Integracao no Godot 4
1. Exporte o efeito no editor Effekseer como `.efkefc` (incluindo texturas e modelos `.efkmodel` referenciados com caminhos relativos).
2. Instale o plugin **EffekseerForGodot4** compativel com sua versao do Godot 4 em `addons/effekseer/`.
3. Use `EffekseerEmitter3D` (ou `EffekseerEmitter2D`) nas cenas, atribuindo o recurso `EffekseerEffect` e controlando com `play()`, `stop()` e triggers.

## Armadilhas Comuns
- **Caminhos de textura quebrados:** mantenha texturas e `.efkmodel` na mesma subpasta relativa do `.efkefc` antes de importar no Godot.
- **Transparencia e distorcao:** efeitos com distorcao (refraction) exigem leitura do depth/screen texture e podem conflitar com transparencia ou MSAA dependendo do renderer (Forward+ vs Compatibility).
- **Pool de emitters:** em jogos de acao com muitos impactos/magias, reutilize `EffekseerEmitter3D` via pool em vez de instanciar e dar `queue_free()` dezenas de vezes por segundo.
