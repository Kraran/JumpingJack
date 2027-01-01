# Origines de Captain Solar

- [L’illustration orbitale](orbite-v1.png) apparaît après le film et avant le menu principal. La visière masque le visage et le jeu adapte le titre et le récit à Jack ou Jenny. Le [prompt de création](orbite-v1.txt) accompagne le fond sans texte.
- Les fichiers `fresque-v1.png` et `fresque-jenny-v1.png` conservent les anciennes illustrations. Le jeu ne les charge plus.
- [Le casque devant le Sphinx](casque-v1.png) illustre l’onglet **Histoire** de l’aide. Jack et Jenny partagent le décor et gardent leur propre récit. Le [prompt de création](casque-v1.txt) accompagne le fond sans texte.

Le jeu adapte le fond orbital au format 1920 × 1080 et applique le dégradé sombre du menu sous la colonne de texte. Les maquettes françaises approuvées sont dans `output/genese-orbite/`, hors distribution.

Les [prompts précédents](prompts.json) et les anciennes illustrations du journal sont conservés pour référence.

Le récit, le titre, la devise et les légendes sont composés au chargement dans les vingt langues, depuis `jumpingjack/story_catalog.py`. Aucun texte narratif n’est figé dans les images. `jumpingjack/origin_story.py` prépare la fresque et le journal des deux personnages pour la langue courante.

La Fresque reste affichée jusqu’à une touche, un clic ou un bouton. L’action est consommée avant le menu. F12 (ou sa touche configurée) conserve sa fonction de capture. Le film et la Fresque ne sont présentés qu’au lancement interactif ordinaire ; ni les démarrages directs, ni les captures automatisées, ni le retour d’une partie ne les rejouent. La lecture n’avance ni la simulation ni l’attract mode. La musique du menu accompagne la Fresque.

Vérification : `python tools/verify_startup_intro.py --story-only` utilise le GPU et des données temporaires pour contrôler les vingt langues, les six onglets, les captures et l’absence de nouveaux transferts de textures pendant la lecture. `tests/test_origin_story.py` contrôle l’ordre des écrans, les entrées, la fermeture, les marges et les traductions.
