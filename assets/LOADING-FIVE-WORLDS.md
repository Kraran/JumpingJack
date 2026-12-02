# Chargement — cinq mondes et ambiance SF

Les cinq destinations apparaissent sur une seule ligne, traduite dans les vingt langues. Le nom long de Neuschwanstein reste lisible et la ligne est limitée à 1 050 pixels, en ajustant la police au besoin. La version courante vient de `version.VERSION` et figure discrètement dans le coin inférieur droit.

Trois phrases d’ambiance accompagnent les vraies étapes de préparation, sans délai ajouté : « Synchronisation des coordonnées spatio-temporelles… », « Stabilisation du noyau solaire… », puis « Alignement des cinq portails… ». Leurs images de texte sont préparées à l’ouverture de l’écran ; leur sélection dépend de la progression réelle.

Le mode plein écran enregistré est appliqué dès la création de la fenêtre. Le bezel choisi est chargé et transféré en premier, avant la première image de chargement. Les cinq autres sont préparés après cette première image et restent tous disponibles avant les menus et le jeu. Le mode automatique conserve Éclipse solaire au démarrage ; les choix manuels et Aucun restent respectés.

## Optimisations et mesures locales

Le profilage a identifié les masques des fondations bavaroises : les portions transparentes de leurs contours passent par des traits natifs et les colonnes rocheuses utilisent un accès aux pixels préparé plutôt que des créations de couleurs répétées. Les bancs avec et sans bord adouci et les fondations rocheuses ont été comparés au calcul initial, avec égalité exacte des octets RGBA.

Mesure avant/après en processus séparés avec le même outil et le même profilage, mode fenêtré : 38,600 → 35,568 secondes, soit environ 3 secondes ou 7,9 %. La préparation des six panneaux d’approche du château passe de 3,308 à 1,191 seconde sous le profileur. Les mesures incluent le coût du profilage et les variations de cache système ; elles ne constituent pas une moyenne de plusieurs démarrages à froid.

Rapports : `output/loading-polish-before-20261130.json`, `output/loading-polish-after-20261130.json`. Les anciens résultats n’ont pas été remplacés. La capture GPU `output/loading-polish-20261130-opening.png` montre le premier écran à 0 %, en plein écran 2560 × 1080, bezel compris. Les captures des étapes suivantes et le menu portent le même préfixe.

Vérifications : 57 tests chargement, préparation, bezels, intro, traductions et Bavière ; 2 tests d’équivalence de pixels supplémentaires. Captures natives Direct3D11 avec préférences, sauvegardes et scores temporaires. L’introduction reste chargée en fin de préparation et sa sortie au clic est conservée.

Outils : `tools/benchmark_loading.py`, `preview_loading.py --native-check --fullscreen --stem loading-polish-20261130`.
