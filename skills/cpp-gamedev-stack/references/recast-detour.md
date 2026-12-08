# RecastNavigation (Recast + Detour)

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\recastnavigation`

## Estrutura no Repositorio Local
- `Recast/` — construcao offline/runtime de NavMesh a partir de triangulos (`rcHeightfield`, `rcCompactHeightfield`, `rcPolyMesh`, `rcPolyMeshDetail`).
- `Detour/` — runtime de consultas espaciais e pathfinding (`dtNavMesh`, `dtNavMeshQuery`, `findPath`, `findStraightPath`).
- `DetourCrowd/` — simulacao de multidões, local avoidance (RVO) e steering para multiplos agentes.
- `DetourTileCache/` — NavMesh em tiles com suporte a obstaculos dinamicos temporarios (portas, caixas).
- `CMakeLists.txt` — build CMake na raiz.

## Fluxo Padrao
1. **Build (Recast):** voxelizar geometria caminhavel -> filtrar areas -> gerar contornos -> gerar `rcPolyMesh` + `rcPolyMeshDetail` -> empacotar via `dtCreateNavMeshData`.
2. **Runtime (Detour):** carregar dados no `dtNavMesh`, criar `dtNavMeshQuery` e consultar `findNearestPoly` -> `findPath` -> `findStraightPath`.
3. **Obstaculos dinamicos:** usar `dtTileCache` (tiles pequenos) em vez de reconstruir a NavMesh inteira do mapa.

## Armadilhas Comuns
- **Unidades e `cs`/`ch`:** `cellSize` (`cs`) e `cellHeight` (`ch`) pequenos demais explodem memoria e tempo de build; grandes demais fecham corredores estreitos. Regra inicial: `cs = agentRadius / 2` ou `/ 3`.
- **Winding order dos triangulos:** Recast assume winding counter-clockwise (CCW) para faces voltadas para cima; se o mapa sair sem poligonos caminhaveis, verifique a orientacao dos indices.
- **Thread safety:** `dtNavMesh` e somente leitura apos carregado, mas cada thread de pathfinding deve ter sua propria instancia de `dtNavMeshQuery`.
