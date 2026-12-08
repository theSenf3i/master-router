# Cenarios de Teste de Pressao — `master-router`

Estes 6 cenarios validam deterministicamente o `scripts/route_lookup.py` e o comportamento esperado da skill:

1. **Tier 1 (Ajuste simples):** `"corrigir um typo simples de 1 linha no botao de salvar"`
   - Esperado: `Tier 1`, `COUNCIL+TEAM: NAO`, pipeline minimo (`/karpathy-guidelines`, `/verification-before-completion`), sem `/graphify` automatico, sem `/i-have-adhd`.
2. **Tier 2 (Feature media Web/API):** `"criar endpoint REST de autenticacao JWT em Python FastAPI com testes e revisao de seguranca"`
   - Esperado: `Tier 2`, skills de backend/seguranca (`/api-design`, `/security-review`, `/fastapi-review` ou `/python-testing`), sem `/i-have-adhd`.
3. **Tier 3 (Sistema grande / complexo / arquitetural):** `"projetar arquitetura completa do zero de uma plataforma multi-modulo com tradeoffs complexos e execucao em paralelo"`
   - Esperado: `Tier 3`, `COUNCIL+TEAM: SIM`, `/council`, `/blueprint`, `/subagent-driven-development`, `/gan-style-harness`, `/agent-self-evaluation`, agentes `architect`, `code-reviewer`, `code-simplifier`, `agent-evaluator`.
4. **GameDev Godot 4 + Modelos 3D Modulares:** `"criar cidade 3D no Godot 4 com Terrain3D, JoltPhysics, ruas, predios e NPCs andando"`
   - Esperado: `/modular-3d-assets`, `/godot-pro-stack`, `/router` (priorizando skills globais sobre duplicatas do ECC).
5. **Animacao / Video 3D:** `"fazer um reel explicativo 3D estilo zach-d-films e animacao matematica em manim"`
   - Esperado: `/zach-d-films` (`animation-skills`) e `/manim` (`manim-skills`, vencendo `/manim-video` do ECC).
6. **Ingestao de nova ferramenta:** `"quero instalar uma nova ferramenta desse repo github e colocar no catalogo"`
   - Esperado: `/add-coisa-top` no topo.
