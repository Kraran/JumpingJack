# Origines de Captain Solar

- `fresque-v1.png` : proposition A approuvée, utilisée après le film et avant le menu principal.
- `fresque-jenny-v1.png` reprend cette composition avec la capitaine Jenny lorsque son choix a été mémorisé au démarrage.
- `journal-jenny-v1.png` accompagne le récit de Jenny dans l’aide.
- `journal-v1.png` : proposition C approuvée, utilisée dans le premier onglet **Histoire** de l’Aide, depuis le menu principal ou la pause.

Les deux illustrations ont été dérivées des maquettes approuvées avec l’outil intégré **imagegen** : suppression du texte incrusté, conservation de la composition, du héros, des cadres et des matériaux. Le petit emblème supérieur du Journal a été retiré pour dégager les onglets. Les fichiers sont préparés en 1920 × 1080 avant utilisation ; les maquettes originales sont conservées dans `output/intro-story-proposals-v1/`, hors distribution.

[Prompts imagegen](prompts.json) · [Fresque](fresque-v1.png) · [Journal](journal-v1.png)

Le récit, le titre, la devise et les légendes sont composés au chargement dans les vingt langues, depuis `jumpingjack/story_catalog.py`. Aucun texte narratif n’est figé dans les images. `jumpingjack/origin_story.py` prépare la fresque et le journal des deux personnages pour la langue courante.

La Fresque reste affichée jusqu’à une touche, un clic ou un bouton. L’action est consommée avant le menu. F12 (ou sa touche configurée) conserve sa fonction de capture. Le film et la Fresque ne sont présentés qu’au lancement interactif ordinaire ; ni les démarrages directs, ni les captures automatisées, ni le retour d’une partie ne les rejouent. La lecture n’avance ni la simulation ni l’attract mode. La musique du menu accompagne la Fresque.

Vérification : `python tools/verify_startup_intro.py --story-only` utilise le GPU et des données temporaires pour contrôler les vingt langues, les six onglets, les captures et l’absence de nouveaux transferts de textures pendant la lecture. `tests/test_origin_story.py` contrôle l’ordre des écrans, les entrées, la fermeture, les marges et les traductions.
