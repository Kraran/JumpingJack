# Variantes du fond de la tour égyptienne — niveau 04

Les raccords latéraux utilisent des piliers engagés opaques, tirés des colonnes du mur d'origine, plutôt que des bandes de maçonnerie translucides. Leur ombre intérieure masque la transition vers les panneaux éloignés. Une fine arête et une ombre de contact relient le mur jouable aux piliers ; les joints de plans différents ne se voient plus par transparence. Le fond reste à 0,18, les piliers à 0,42 et les murs jouables à 1,0. Ces éléments sont précalculés et préchargés sur GPU.

Quatre murs supplémentaires, générés avec l'outil intégré `image_gen` à partir du style de `tower-interior-v1.png` :

- `tower-interior-royal-reliefs-v1.png` : souverain et procession d'offrandes.
- `tower-interior-statue-niches-v1.png` : statues assises dans leurs niches, sur des socles visibles.
- `tower-interior-scarab-panels-v1.png` : scarabée ailé et symboles sculptés.
- `tower-interior-night-openings-v1.png` : ouvertures à linteaux vers un ciel étoilé discret.

Le mur d'origine est conservé et participe à la séquence. `TowerArt.FAR_NAMES` définit l'ordre absolu, du sommet vers la base. La caméra conserve les rapports de parallaxe 0,18 pour le fond et 0,42 pour les piliers intermédiaires. Le choix d'un panneau dépend uniquement de l'altitude de la caméra ; revenir en arrière retrouve le même décor.

Les panneaux sont ajustés uniformément dans un cadre de 1920 × 1120 pixels. La pierre complète les marges latérales, derrière les structures proches, sans écraser les proportions de l'architecture. Un raccord précalculé de 96 pixels prolonge le panneau précédent puis introduit le suivant. La période de 1024 pixels permet de voir les cinq compositions dans l'ascension jouable. Les colonnes engagées et les statues reposent sur les assises représentées dans chaque source.

Toutes les variantes sont préchargées sur GPU. Le tracé, les collisions, les ennemis et les identifiants de sauvegarde sont conservés.

Prompts exacts : `output/concepts/tower-backgrounds/prompts.md`.
Aperçu isolé : `python tools/preview_tower_variants.py` ; vidéo `output/tower-backgrounds-demo.mp4`, mesures `output/tower-backgrounds-validation.json`.
