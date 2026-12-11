# Studios des niveaux 18 et 19

Direction approuvée puis intégrée le 10 décembre 2026 à partir des quatre maquettes de `output/concepts/studios-18-19-v1/`. Les maquettes sont des illustrations ; les images de `output/studios-18-19-final/` sont des captures réelles du jeu.

## Parcours visuel

Au **18**, le saloon d'origine apparaît une seule fois, suivi du bureau du shérif et de la banque avec leur réservoir. Un projecteur marque un espace de respiration avant la façade méditerranéenne fleurie, également conservée une seule fois. La nouvelle porte cochère laisse voir les collines au travers de son arche. La fin du parcours révèle les châssis de bois, les toiles peintes et l'atelier ouvert avant l'entrée du studio. Les façades ne bouclent plus sur les mêmes hangars.

Au **19**, le palais sur son châssis est conservé comme décor de film d'aventure unique. Le croiseur rétro, un projecteur, la ville miniature sur tréteaux et un chariot de toiles forment les repères suivants. La taille du croiseur et de la ville a été ajustée dans le moteur pour montrer les ensembles entiers, leurs appuis et la structure du studio autour, conformément aux maquettes. Les grandes parois du hangar constituent une structure commune et calme.

## Ressources de production

Six PNG ont été créés avec **image_gen intégré**. Les références et les prompts exacts sont conservés dans `prompts.json` ; les originaux générés sont conservés sous le dossier de génération Codex. Aucun ancien fichier de décor n'a été remplacé ou supprimé.

| Fichier | Usage |
| --- | --- |
| `western-pair-v1.png` | Bureau du shérif, banque et réservoir sur charpente, alpha réel. |
| `mediterranean-gate-v1.png` | Porte cochère en enduit et terre cuite, passage réellement transparent. |
| `reverse-workshop-v1.png` | Revers de façade, chariots de toiles et atelier ; un chariot est aussi recadré pour la sortie du 19. |
| `starship-set-v1.png` | Décor pratique de passerelle spatiale avec consoles, coque et étais complets. |
| `miniature-city-v1.png` | Ville Art déco réduite et pont sur une table de tournage porteuse. |
| `soundstage-wall-v1.png` | Charpente, paroi, rideaux, lampes et véritable porte ouverte avec masque magenta de production. |

Les objets sont préparés sans personnages, plateformes, ennemis ni interface. Le champ étoilé du croiseur est une toile peinte du plateau, solidaire du décor ; il ne remplace pas le panorama extérieur.

## Sols, supports et parallaxe

`jumpingjack/studio_scenery.py` prépare les plans et les matériaux au chargement. Les sols et leurs raccords ne sont jamais générés pendant le rendu.

- **18** : béton gris chaud continu, partagé avec la famille de sol jouable existante. Les façades et leurs étais restent à **0,48**, leurs pieds à `y=900` natif, sur le même plan de cour. L'arche montre le panorama californien à **0,08**.
- **19** : structure du studio à **0,24**, décors complets avec leurs châssis à **0,48**, paysage extérieur à **0,08**. La porte est masquée uniquement dans la région de production prévue ; jambages, linteau, vantail et rideaux restent opaques et solidaires du mur. Aucun découpage rectangulaire arbitraire ne traverse la structure.
- Le plancher du 19 est repris dans la ressource de charpente ; le même bois est utilisé aux deux profondeurs. L'échantillon comprend plusieurs rangées de lames afin de préserver son grain. Les contours arrière des sols sont fondus sur 22 pixels. L'intérieur des matériaux est rendu opaque avant ce fondu, pour éviter l'arrondi alpha à 254 de certains filtrages SDL.
- Chaque plan dispose d'une assise continue derrière les fosses réelles. Sa face basse est atténuée et dépourvue de seconde margelle claire. La bordure jouable demeure à `y=930` natif ; la géométrie des sols, fosses et plateformes est inchangée.
- Les décors utilisent des positions fixes, sans répétition ni changement au retour de caméra. Le mur de studio emploie trois panneaux de structure de 3 240 pixels, dont le dernier prolonge la couverture jusqu'à la fin du niveau. Les seuils restent au niveau de leur plancher.

Les ressources du premier plan, les collisions, les ennemis, les objets cassables, le score, les capacités et les sauvegardes ne sont pas modifiés. Le rendu des niveaux 17 et 20 a été comparé pixel par pixel à la version précédente sur six vues : identique.

## Vérifications

45 tests ciblés réussis : Hollywood, poubelles métalliques, bords de fosses, chargement des images et préparation au démarrage. Après le dernier ajustement du chariot de service et le nettoyage du code de construction du boulevard, les trois tests spécifiques des studios ont été relancés avec succès. Ils couvrent les repères fixes, la résidence des ressources, l'opacité et la couverture des sols, les vues réversibles, l'absence de matte magenta et le mouvement indépendant du paysage exclusivement dans les ouvertures.

```powershell
.venv-build/Scripts/python.exe tools/preview_hollywood_world.py --studios-only --output output/studios-18-19-final --opening-motion
```

L'outil existant a été étendu et utilise des réglages, sauvegardes et scores temporaires. Vérifications Direct3D 11 : **27 vues réelles, 540 images contrôlées**, dont les douze fosses ; panoramiques complets aller-retour ; **360 images** de vidéo de parallaxe. Aucun nouveau transfert de texture dans ces scènes. Géométrie, score, vies et énergie inchangés.

- `output/studios-18-19-final/verification.json` : contrôle GPU et conservation de l'état.
- `output/studios-18-19-final/preserved-worlds.json` : six comparaisons exactes des niveaux 17 et 20.
- `highlights.jpg`, `level-18-contact-sheet.jpg` et `level-19-contact-sheet.jpg` dans ce même dossier : vues réelles.
- `opening-parallax.mp4` : six secondes du décor réel en mouvement, sans simulation de combat.

Ruff et contrôle des espaces Git réussis ; manifeste de démarrage vérifié, sans chemin absent ni doublon. Ces contrôles portent sur le rendu et la préservation des parcours ; ils ne constituent pas une validation d'équilibrage des combats.
