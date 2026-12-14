# Olympe — ressources de production

Direction : propositions A/B/C approuvées, marches des nuées, jardins
d’ambroisie et palais des immortels. Peinture illustrée grecque, marbre crème,
or discret, reliefs bleutés et océan de nuages.

Génération : outil intégré imagegen. `prompts.json` décrit chaque génération
et sa référence ; `cleanup-prompts.json` conserve les demandes de transparence.
Les v1 originales restent disponibles, les trois décors v2 sont utilisés.

`secret_olympus_art.py` prépare le ciel, les peintures avec leurs propres
fondations, les dalles et les retours de roche. Rien n’est généré ni transformé
dans la boucle de rendu. Détails et vérifications : `docs/SECRET-OLYMPUS.md`.

`secret_olympus_water.py` prépare quatre atlas à partir de la peinture
du jardin : trois écoulements et la surface du bassin. Les masques écartent
les vasques et les nénuphars. Les PNG originaux restent inchangés.

Les cascades utilisent désormais 72 poses : filets accélérés, remous et écume.
`secret_olympus_fire.py` adapte les flammes du temple aux deux braseros, avec
des phases distinctes. La nouvelle image `braziers-cleanplate-v1.png` a été
préparée par imagegen ; seules deux petites zones y sont prélevées pour retirer
les flammes fixes, sans remplacer le reste du jardin. Prompt et provenance :
`braziers-prompt.json`.

## Passerelles — Les Balcons des Immortels

La maquette approuvée est conservée dans
`output/concepts/olympus-balcons-immortels-v1`.
`balconies-source-v1.png` contient six modèles peints avec imagegen intégré ;
`balconies-prompt.json` conserve le prompt et la référence exacts.
`tools/prepare_olympus_balconies.py` retire le fond faible, cadre le dessus de
marbre et prépare `balcony-100/120/140/180/240/300.png` à la résolution native.
Le support rocheux et la dalle font partie de la même image ; `balconies.json`
ancre le dessus opaque sur la largeur de collision originale. Les petites
volutes décoratives sont exclusivement sous le dessus. Pas de transformation
ou de génération de ressource dans le rendu ; géométrie du niveau inchangée.
La version du module avant intégration est conservée dans
`output/olympus-balcons-before`.

Prévisualisation réelle et contrôle du défilement :
`tools/preview_secret_olympus.py --balconies --motion`.
