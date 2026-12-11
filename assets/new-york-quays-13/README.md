# Niveau 13 — Les Quais de l'East River

## Sol intégré — Le Quai de granit

La direction approuvée dans `output/concepts/level13-quay-floor-v2/` est intégrée. Les socles hauts des décors et la bande grise plate sont remplacés par une esplanade pavée cohérente. Les structures gardent leurs semelles, leurs seuils et leurs attaches ; seuls les grands parements décoratifs sous les pieds sont retirés pendant la préparation. Les PNG d'origine restent intacts.

### Nouvelles matières

- `granite-paving-v1.png` : pavement de granit gris-beige, joints discrets et usure sobre.
- `granite-facing-v1.png` : parement de granit en assises, avec une margelle claire mince.
- `granite-prompts.json` : prompts exacts de l'outil intégré **imagegen**, référence approuvée et paramètres de préparation.

`jumpingjack/quay_granite.py` prépare une texture de sol de 1440 × 240 pixels. La margelle de 16 pixels est préparée séparément ; le grain du parement est réduit uniformément, sans étirement vertical. `NewYorkArt` et les bords de fosses `PitRims` utilisent cette même famille de granit. Une seule ligne claire correspond au bord jouable, qui reste à y=930 natif.

Les plans 0,24 et 0,48 portent le même pavement, avec des pierres visuellement plus fines au loin. Les bandes commencent à y=855 et y=870 et deviennent opaques sur 20 pixels, ce qui fond les profondeurs sans rideau gris. Les pieds des bâtiments sont à y=875 et ceux des éléments proches à y=890, avec de petites ombres de contact. Chaque pied et son support voyagent sur le même plan. Le fond sous les fosses est assombri, sans seconde margelle ; les trous restent lisibles. Le recul de l'esplanade laisse l'eau visible au pied du pont.

Toutes les compositions, découpes, fondus et ombres sont préparés au chargement et exposés dans `NewYorkArt.images`. Positions horizontales et tailles des grands repères conservées ; les seuils de leurs décors sont ajustés au pavement. Aucune modification du sol de collision, des plateformes, des lames, des fosses, des ennemis, des bornes cassables, des checkpoints ou des sauvegardes. Panorama, pont, eau et drapeau animés conservés.

### Vérifications du sol

45 tests ciblés réussis, avec contrôles complémentaires des fondus, des fosses et des animations après les retouches finales. Le contrôle GPU comporte 18 vues incluant les six fosses, les six repères et le défilement dans les deux sens : zéro transfert supplémentaire de texture, aucun chargement ou redimensionnement pendant le dessin, géométrie et compteurs inchangés. La phase de la pierre reste ancrée au sol jouable.

Commande : `python tools/preview_new_york_quay.py --native-check --scenery-only --output output/quay-granite-final`. Les captures réelles et le rapport sont dans `output/quay-granite-final/`. Ces vérifications du rendu et de géométrie ne sont pas un essai d'équilibrage des combats.

## Première intégration des repères — historique

Le retour du même entrepôt est remplacé par une progression fixe : **entrepôt d'origine → halle à toiture en sheds → zone de manutention → hangar métallique et approche du pont**. Les intervalles entre les bâtiments laissent voir la rivière et Manhattan. Le pylône du pont reste dégagé dans le dernier cadrage.

## Ressources

- `sawtooth-warehouse-v1.png` : trois travées de toiture en sheds, portes de chargement, auvent et intérieur reculé.
- `metal-transit-shed-v1.png` : halle basse en tôle nervurée, toiture courbe et poulie de chargement.
- `cargo-gantry-v1.png` : grue sur portique, cabine, treuil, crochet et cargaison entre les jambes.
- `dock-cargo-v1.png` : caisses de bois, tonneaux de fret, touret et cordages sur palette.
- `prompts.json` : prompts exacts de l'outil intégré **imagegen**, avec capture réelle du niveau et atlas existant comme références. Les quatre PNG possèdent une véritable transparence extérieure et dans les ouvertures de la grue.

Les images et atlas antérieurs sont conservés. L'entrepôt d'origine et le réservoir d'eau sont réutilisés chacun une seule fois.

## Placement et cohérence

`jumpingjack/quay_scenery.py` prépare les tailles et les textures au chargement, sans déformation de proportions. Chaque grand élément a un seul emplacement absolu :

| Plan | Élément | Abscisse native | Taille maximale |
|---|---|---:|---:|
| 0,24 | Entrepôt d'origine | 350 | 1100 × 680 |
| 0,24 | Halle à toiture en sheds | 2100 | 1360 × 570 |
| 0,24 | Hangar métallique | 4150 | 1300 × 520 |
| 0,48 | Cargaison basse | 1300 | 620 × 230 |
| 0,48 | Grue de manutention | 5600 | 1100 × 780 |
| 0,48 | Réservoir et local de service | 8600 | 700 × 700 |

Les fondations de pierre existantes sont continues sur chacun des deux plans, aux bases natives 900 et 938, et enfouissent les huit derniers pixels des pieds. Elles restent opaques derrière les fosses et ne se séparent jamais des bâtiments au retour de caméra. Les sprites ont leurs supports visibles et leurs terminaisons complètes contre le ciel. Seule la matière de fondation se répète, jamais les grands repères. Les variantes des niveaux 14–16 sont conservées.

Le panorama de l'East River reste le même, à vitesse 0,08, avec son cadrage, son pont, ses reflets et son drapeau animés. La margelle jouable à y=930 et la texture du quai restent inchangées. Plateformes, lames, ennemis, bornes de presse cassables, checkpoints, médaillon, score, cycles, hot seat et sauvegardes ne sont pas modifiés. Les sources sont préchargées par `assets/startup-images.json` et les surfaces préparées par `NewYorkArt.images` ; aucun chargement ou redimensionnement dans le dessin.

## Contrôles

- 45 tests réussis : New York, eau de l'East River, drapeau du pont, fosses, joints du métro, fumée, démarrage et chargement d'images. Les nouveaux tests couvrent les repères uniques, le retour arrière, le clipping, les fondations de chaque plan et le temps interpolé des animations.
- `python tools/preview_new_york_quay.py --native-check --scenery-only --output output/new-york-quays-13-review` : **18 captures Direct3D11**, avec les six fosses et les six repères. Défilement complet dans les deux sens sans transformation ni chargement de ressources ; zéro transfert supplémentaire de texture, géométrie et compteurs inchangés.
- Le contrôle de phase du quai confirme que sa pierre suit les coordonnées du sol jouable. Les données du joueur sont isolées dans un répertoire temporaire.
- Les scènes et audits graphiques ne constituent pas une validation d'équilibrage des combats.

Rapport et captures réelles : `output/new-york-quays-13-review/verification.json` et `contact-sheet.jpg`.
