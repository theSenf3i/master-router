# Roteamento por Dominio e Regras de Desempate

Carregue esta referencia quando houver conflito entre skills semelhantes ou sobreposicao de pacotes.

## 1. Regras de Dominio Prioritarias

- **GameDev (12 engines):** acione `/router` (de `awesome-gamedev-agent-skills`) para detectar a engine e carregar apenas as 2-3 skills certas.
- **Godot 4 Avancado:** adicione `/godot-pro-stack` para `Terrain3D`, `godot_voxel`, `JoltPhysics`, `Effekseer` e `Material Maker` (repos locais + grafos em `C:\Users\arthu\Documents\gamedev-libs\`).
- **C++ Game Engine Nativo:** adicione `/cpp-gamedev-stack` para `JoltPhysics`, `recastnavigation`, `ozz-animation`, `meshoptimizer`, `FastNoiseLite` e `bgfx` (repos locais + grafos em `C:\Users\arthu\Documents\gamedev-libs\`).
- **Modelagem/Cenario/NPC/Animacao 3D (Godot 4 ou Three.js):** acione `/modular-3d-assets` **antes** de criar qualquer rua, predio, casa, arvore, veiculo, obra ou NPC do zero (consulta `Ferramentas\Godot models base\catalog\RESUMO.md` e aplica tiling/instancing).
- **Roblox / Luau / Studio:** use `/roblox-game` como primaria; complemente com `/roblox-*` apenas se precisar de um subtopico especifico.
- **Reels/Shorts Animados por Estilo Pronto:** use `animation-skills` (`/zach-d-films`, `/stick-figure`, `/map-route`, `/breakdown`, `/graph`, `/low-poly`, `/minecraft`, `/kurzgesagt`, `/dan-koe`, `/minimalistic-graphics`).
- **Motion Graphics, Explainers, Anuncios, Manim, Remotion, Web Motion & WebGL:** use os pacotes `iart-ai` (`/explainer-video`, `/short-form-video`, `/ad-creative-video`, `/kinetic-typography`, `/chart-animation`, `/manim`, `/remotion-video`, `/gsap-web`, `/svg-animation`, `/lottie-animation`, `/threejs-animation`, `/generative-illustration`).
- **Adicionar Nova Skill / Plugin / Ferramenta / Repo:** delegue imediatamente para `/add-coisa-top`.
- **Design Visual & MCPs:** use `figma` (`/figma-use`, `/figma-design-to-code`) ou `canva` (`/canva-cli`) quando envolver arquivos nesses servicos; use `windows-mcp` apenas quando precisar interagir com janelas nativas do Windows.

## 2. Tabela de Desempate (Evitar Duplicidade)

| Conflito | Vencedor / Regra |
|---|---|
| `/brainstorming` vs `/plan-prd` vs `/plan` vs `/blueprint` | Ideia aberta -> `/brainstorming`; escopo formal -> `/plan-prd`; plano tecnico unico -> `/plan` (ou `/writing-plans` no fluxo Superpowers); multi-PR/sessoes -> `/blueprint`. |
| `/test-driven-development` vs `/tdd-workflow` | Padrao diario -> `/test-driven-development` (Superpowers); cobertura 80%+ e E2E completo -> `/tdd-workflow` (ECC). |
| `/verification-before-completion` vs `/verification-loop` | `/verification-before-completion` sempre; somar `/verification-loop` ou `/quality-gate` em Tier 2/3. |
| `/godot-*` (global) vs `/godot-patterns` (ECC) | `/godot-*` (global via `/router`) como primarios; ECC apenas como complemento. |
| `/manim` (`manim-skills`) vs `/manim-video` (ECC) | `/manim` (`manim-skills`) tem prioridade. |
| `/remotion-video` (`motion-design-skills`) vs `/remotion-video-creation` (ECC) | `/remotion-video` (`motion-design-skills`) tem prioridade. |
| `/lower-thirds` (`lower-thirds-skills` vs `tiktok-video-skills`) | `lower-thirds-skills` para alpha/OBS/Premiere; `tiktok-video-skills` para shorts verticais. |
| 13 nomes duplicados em `ecc` (`skills/` vs `commands/`) | Nunca carregar ambos no mesmo turno: `skills/` para playbook tecnico, `commands/` para fluxo direto. |
| `/graphify` | NUNCA acionar build sozinho; apenas recomendar em 1 linha. |
| `/i-have-adhd` | NUNCA ativar sozinho (`manual_only`); so ligar se o usuario pedir. |
