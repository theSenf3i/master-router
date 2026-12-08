# JoltPhysics no Godot 4

Repositorio local: `C:\Users\arthu\Documents\gamedev-libs\JoltPhysics`

## O que e
Motor de fisica 3D multicore escrito em C++ de alta estabilidade e desempenho, adotado como alternativa/padrao moderno no Godot 4 no lugar do GodotPhysics3D.

## Configuracao no Godot 4
1. Em **Project Settings -> Physics -> 3D -> Physics Engine**, selecione `Jolt Physics` (em versoes do Godot 4.4+ ja integrado nativamente; em versoes anteriores, via addon `godot-jolt`).
2. Revise **Project Settings -> Physics -> Jolt Physics 3D** para limites de corpos, contatos, threads e margens de colisao.

## Diferencas e Armadilhas Comuns
- **Escala de objetos:** Jolt e otimizado para objetos entre ~0.1 m e ~10 m com gravidade ~9.8 m/s2. Objetos muito pequenos (<0.05 m) ou gigantes (>100 m) podem ter instabilidade; divida malhas gigantes de colisao.
- **Collision Margins:** Jolt trata margens de forma diferente do GodotPhysics (shapes convexos podem encolher ou expandir dependendo da configuracao). Evite margens zeradas em convex hulls.
- **Area3D e RigidBody3D:** verifique `report_all_kinematic_contacts` quando precisar que `CharacterBody3D` ou corpos cinematicos disparem sinais de sobreposicao com outros corpos estaticos/cinematicos.
- **Joints e Ragdolls:** prefira limites angulares realistas e massas proporcionais (evite razoes de massa acima de 1:10 entre elos conectados).
- **Inspecao de baixo nivel:** consulte `C:\Users\arthu\Documents\gamedev-libs\JoltPhysics\Docs\` e `HelloWorld/` quando precisar entender comportamento interno de solvers ou broadphase.
