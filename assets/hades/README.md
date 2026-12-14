# Hadès — ressources de production

Peintures créées avec l’outil imagegen intégré à partir des quatre propositions
approuvées. Les prompts exacts et références sont dans `prompts.json` ; les
sources `*-background-v1.png`, `ledges-source-v1.png`, `gates-source-v1.png`
et `ground-source-v1.png` sont conservées sans transformation destructive.

`tools/prepare_hades.py` prépare hors jeu les quatre panoramas, quatre sols,
et les passerelles adaptées aux largeurs physiques.
Les anciennes petites portes restent archivées sans être chargées.
Les battants de la peinture de H4 s’ouvrent sur `arena-vista.png`.
`arena.png` reprend ce trône en vue large. `tools/prepare_hades_king.py`
extrait de `king.png` le corps, les inclinaisons de tête, le bouclier et
les contours de collision des 37 positions de garde.

Dans l’arène, `royal-dais.png` est une création imagegen sur fond transparent
inspirée du marbre et des frises du trône. Le plan de contact traverse le
dessus poli à 11 pixels du bord supérieur de l’image ajustée. Les dix coupes
réutilisent les 120 poses de `necropolis-fire.png`. Les cinq tailles et les
reflets sont préparés au chargement, puis animés par l’horloge du combat.
Les dalles, frises et supports sont réunis dans chaque image transparente.
`ledges.json` indique les ancrages et largeurs. La voûte de H3 est préparée
séparément avec ses pieds à hauteur du sol.

Au chargement, `hades_art.py` assemble les sols, fracture les rives et prépare
les parois de la tour avec raccords verticaux continus. Aucune ressource n’est
créée, chargée ou redimensionnée dans le rendu. Le manifeste
`assets/startup-images.json` recense les images préparées.

Architecture, progression et limites des essais : `docs/HADES-WORLD.md`.
Captures réelles Direct3D11 : `output/hades/gpu` ; ce sont des scènes contrôlées,
distinctes des maquettes et des essais de combat non protégés.
