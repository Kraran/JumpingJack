# Niveau 01 — Sphinx, ruines, sanctuaire et pharaons

La progression graphique approuvée remplace le retour périodique du Sphinx par quatre ensembles placés dans un ordre fixe : **Sphinx unique → ruines ensablées → sanctuaire solaire → ensemble monumental**.

## Ressources

- [ruins-v1.png](ruins-v1.png) : stèle inclinée, colonne couchée et tête royale brisée, issus de la maquette B.
- [sanctuary-v1.png](sanctuary-v1.png) : chapelle, petit obélisque, stèle et palmiers, issus de la maquette C.
- [pharaohs-v1.png](pharaohs-v1.png) : pylône, mur sculpté et pharaon assis, issus de la maquette A.
- [prompts.json](prompts.json) : instructions de préparation avec l’outil intégré **imagegen**, à partir des trois maquettes approuvées conservées dans `output/concepts/level01-variants-v1/`.

Les trois nouveaux ensembles ont une véritable couche alpha, sans ciel, HUD, héros ou plateformes incrustés. Les ressources d’origine sont conservées. Le Sphinx reprend les pixels et l’échelle de la partie gauche du plan intermédiaire d’origine. Les trois groupes proches d’anciennes ruines sont espacés et utilisés une seule fois chacun.

## Composition

`jumpingjack/egypt_scenery.py` conserve les vitesses de parallaxe absolues **0,08 / 0,24 / 0,48**. Les monuments sont des objets fixes du plan intermédiaire, sans retour modulo ; les ruines proches occupent le troisième plan. Le ciel et le lointain sont inchangés. Les compositions sont déterministes, y compris au retour en arrière, au chargement, en hot seat, dans l’attract mode et aux cycles suivants.

Les découpes de textures, tailles et fondations sont préparés pendant le chargement. Les fondations prolongent les pieds réels des décors, grâce à la préparation de supports déjà utilisée par Hollywood. Leur pierre assombrie les distingue des surfaces jouables dans les fosses. Aucun chargement, découpage ou changement de taille de ressource ne se produit pendant le dessin.

Le niveau 01 utilise ce décor en jeu et en pause. Les menus gardent leur composition d’origine. Plateformes, fosses, dangers, collisions, objets, ennemis, checkpoints, score et sauvegardes ne sont pas modifiés ; aucune migration n’est ajoutée.

## Vérification

`python tools/preview_egypt_scenery.py --gpu` utilise le rendu réel et des données de joueur temporaires. Il capture neuf cadrages, parcourt toute la caméra dans les deux sens, interdit les chargements et transformations pendant le rendu, et contrôle qu’aucune texture supplémentaire n’est transférée. Il vérifie également que la géométrie des plateformes et les compteurs de partie restent identiques. Les captures et le rapport sont dans `output/egypt-01-review/`.

Ces contrôles portent sur le décor et le rendu. Ils ne constituent pas une nouvelle validation de l’équilibrage des combats.
