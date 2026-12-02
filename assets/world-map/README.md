# Atlas d’explorateur — transition entre les mondes

Depuis l'intégration d'Hollywood, les quatre trajets sont raccordés : les bilans des niveaux 04, 08, 12 et 16 déclenchent respectivement les niveaux 05, 09, 13 et 17. Le dernier trajet réutilise le repère Hollywood, sa cinquième illustration et le zoom géographique existants. La campagne se termine au 20, sans voyage supplémentaire. Les mentions ci-dessous de monde Hollywood encore prévu décrivent l'état antérieur de la carte.

## Ressources

- `explorer-paper-v1.png` : parchemin, cadre, titre et rose des vents, dérivés de la proposition A retenue par l’utilisateur.
- `explorer-landmarks-v1.png` : cinq illustrations sur une grille 3×2 avec transparence ; la sixième cellule reste vide.
- `land-50m.geojson` : côtes Natural Earth au 1:50 millions. [Source](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_50m_land.geojson). Données du domaine public : [conditions officielles](https://www.naturalearthdata.com/about/terms-of-use/).

Les deux images ont été préparées avec l’outil intégré `image_gen` à partir de `output/concepts/world-map/world-map-A-v1.png`, conservé intact. Les côtes ne sont pas générées par l’IA : le jeu précalcule la couche cartographique depuis les données géographiques, puis dessine les repères, les noms et les trajets séparément.

## Projection et animation

Projection équirectangulaire, longitudes de −180° à +180°, latitudes de +85° à −60°. Le même calcul place les côtes, les villes et les arcs orthodromiques. Les coordonnées des cinq destinations sont dans `world_journey.py` ; les références sont détaillées dans `output/concepts/world-map/PROMPTS.md`.

Le cadre et le titre restent fixes. La caméra recadre la carte et les repères. Les illustrations sont placées près de leur repère géographique sur une couche séparée, reliées par un discret pointillé. Leurs décalages évitent les chevauchements entre les destinations européennes ; elles suivent leur ancrage pendant le zoom, avec un agrandissement modéré pour garder la carte lisible. Elles sont recadrées aux limites de la carte et ne figurent plus dans une rangée en bas. Carte précalculée en 6864×2760 : à la fin du zoom 4×, le recadrage est à la résolution native de la fenêtre cartographique. Les textures et les libellés sont préparés avant leur utilisation ; l’animation ne charge pas de fichiers et ne recrée pas la carte.

Durée : 0,45 s de présentation, 2,60 s de tracé, 2,30 s de zoom et 1,15 s de maintien, soit 6,5 s. Entrée, Espace, Échap, A, Start ou un clic permettent de passer la séquence après le bref délai initial. La musique conserve le volume des bilans et de la pause (70 % du volume de menu). Une perte de focus suspend la progression de la séquence. Une manette perdue pendant le trajet laisse le niveau suivant en pause.

Les transitions sont déclenchées après le bilan du niveau 04 vers le 05, du 08 vers le 09 et du 12 vers le 13. Les passages à l’intérieur d’un monde restent directs. Les quatre trajets géographiques sont disponibles pour les cinq mondes prévus ; New York est maintenant jouable jusqu’au niveau 16, nouvelle fin provisoire tant que Hollywood (17–20) n’est pas réalisé. Le trajet Bavière → New York réutilise les repères et illustrations existants, sans modifier leurs coordonnées ni le format des sauvegardes.

Une nouvelle partie (ou Recommencer) commence par une introduction de Gizeh seule : repère géographique et illustration des pyramides, sans trajet ni autres destinations, puis zoom vers l’Égypte. Durée : 3,9 s, avec les mêmes commandes pour passer. En hot seat, elle suit la première confirmation du joueur 1 et ne se répète pas aux changements de tour. Elle ne modifie aucune statistique et n’intervient ni après une mort, ni à la reprise d’une sauvegarde, ni dans l’attract mode.

Les vies, l’énergie exacte, le score, les médaillons et le joueur actif sont conservés. Les statistiques du monde quitté sont comptabilisées une seule fois, à l’arrivée. La progression et la physique du héros restent figées pendant la carte. Aucun changement de format de sauvegarde.

## Prompts de préparation des images

### paper

```text
Edit target: the attached Atlas d’explorateur proposal for Jumping Jack. Create its PRODUCTION BACKGROUND LAYER as a flat 16:9 image, in the same gorgeous ivory aged parchment, fine sepia ink and subtle antique gold ornamentation. Preserve the exact style, parchment fibers, aged folds, thin gold corner border, top JUMPING JACK wordmark and subtitle LE VOYAGE DES CINQ MONDES, and the compass rose small in the lower-left corner. Remove the ENTIRE WORLD MAP in the central region, all landmasses, mountains, coastlines and geographic grid lines. Remove EVERY landmark picture (castle, New York skyline, Parthenon, pyramids, Hollywood), all city name banners, all point numbers, all pins, all leaders and the red dotted route. Fill the entire central and lower content area with smooth uninterrupted matching aged ivory parchment, with very faint paper texture only. This blank central parchment is intentional: the real map geometry will be rendered over it by the game. Preserve the outer decorative border; leave large clean usable central space. Header takes at most top 17 percent of the image. Compass takes only bottom-left 10 percent. Absolutely no new symbols or graphics in the cleared central area. No perspective, no desk, no watermark.
```

### landmarks

```text
Edit target/reference: the attached Atlas d’explorateur image for Jumping Jack. Extract and faithfully redraw its FIVE beautiful small engraved landmark illustrations into a production SPRITE ATLAS with a genuinely TRANSPARENT background. Keep exactly the fine sepia copperplate / restrained pale gold hand-colored engraving style of this selected image. Arrange on a precise THREE COLUMNS by TWO ROWS grid, six equal square cells, landscape 3:2. Cell top-left: Giza pyramids with sphinx. Cell top-middle: Athens Parthenon on the Acropolis. Cell top-right: the recognizable Neuschwanstein Bavarian castle on its rocky wooded hill. Cell bottom-left: New York skyline with Statue of Liberty. Cell bottom-middle: Hollywood hillside sign with palms and low hills. Bottom-right cell completely EMPTY and transparent. EACH illustration fits inside its own cell with at least 10 percent clear transparent margin on all four sides; do not touch adjacent cells. Equal visual scale, centered illustrations, common lower baseline within each cell. No frames, no banners, no city labels, no numbers, no world map, no header, no paper rectangle, no background wash: only the five clean illustrations surrounded by alpha transparency. The literal HOLLYWOOD sign on the hillside is allowed and must be spelled correctly. Preserve all five landmark subjects, never replace one by a duplicate.
```
