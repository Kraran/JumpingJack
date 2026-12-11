# Niveau 11 — Les Salles du Roi

## Version intégrée — La Grande Galerie royale

La direction approuvée dans `output/concepts/level11-grand-hall-v2/` est intégrée avec les fresques du chevalier, du roi et du cygne. Les trois grands modules détachés de premier plan sont retirés du rendu. Piliers, orgue, balcons sur corbeaux, encadrements, mobilier et fresques appartiennent au même mur ; aucun déplacement différentiel ne sépare leurs attaches.

### Ressources et préparation

- `west-v2.png` : galerie des chevaliers et musique, avec fresques et deux fenêtres claires.
- `east-v2.png` : fresque du cygne et antichambre royale, avec deux fenêtres claires.
- `prompts-v2.json` : prompts exacts de l'outil intégré **imagegen**, références approuvées et paramètres de préparation.
- Les sources magenta sont des fichiers de production : seule la surface vitrée utilise RGB(255,0,255). `open_glass` retire cette couleur et corrige les franges dans quatre régions de vitres explicitement bornées, pendant le chargement. Pierre, meneaux, décoration bleue et fresques restent opaques. Aucune recherche de couleur dans les sculptures ou les peintures.
- Les panneaux sont préparés à 1920 × 1080, raccordés à x=1800 sur leurs piliers. Arase et fondations sont communes à y=930. Le dallage traverse le raccord avec une transition douce vers les sols peints.
- Le sol jouable, son rebord et les bords de fosses utilisent tous le même calcaire extrait du panneau ouest. Le parement est assemblé en assises sans étirer verticalement le grain ; aucune grosse rosace répétée. Les bandes de dallage des plans proches se fondent progressivement dans le sol.

### Parallaxe

Le panorama des Alpes et forêts, sans château, est repris de `bavaria-tower-exterior-v1.png` et défile à **0,025**. Le mur et tous les éléments qui lui sont attachés restent à **0,08**. Les vitres révèlent ce même panorama continu, à horizon commun ; les montagnes ne traversent jamais la pierre ou les meneaux. Les couches intermédiaires **0,24** et proches **0,48** ne portent plus que le grain discret du dallage, avec des bords fondus. Le sol, les plateformes et la porte de tour jouables conservent leurs coordonnées et leur vitesse **1**.

Préparation et transparences sont entièrement calculées au chargement ; les textures sont préchargées avec `BavariaArt.images`. Aucun nouveau champ de sauvegarde. Géométrie, fosses, lames, checkpoints, ennemis, tonnelets cassables et fin de niveau sont conservés. Les ressources et documents de la première version restent disponibles.

### Contrôles

49 tests ciblés réussis, puis cinq contrôles complémentaires sur les salles, les vitres et les bords de fosses après ajustement des matières. Le test du paysage déplace uniquement l'extérieur et compare les pixels opaques : pierre, meneaux et fresques ne changent pas. Le retour de caméra est déterministe.

`python tools/preview_royal_hall_stone.py --output output/royal-hall-unified-final --window-motion` capture six vues sur 360 images Direct3D11 et les huit fosses, puis parcourt la caméra dans les deux sens. La vidéo `window-parallax.mp4` montre 360 images du **décor seul**, sans simulation de combat. Zéro transfert supplémentaire de texture ; géométrie et compteurs inchangés. Réglages, sauvegardes et scores temporaires. Ces contrôles ne prétendent pas valider l'équilibrage des combats.

## Historique de la première intégration

La progression suit la liste de variations retenue : **galerie des chevaliers → salle de musique → salle du cygne → antichambre royale**.

## Ressources

- `music-v1.png` : orgue de chêne et de bronze sur tribune à corbeaux, reliefs musicaux, harpe sur estrade et pupitre.
- `swan-v1.png` : fresque lacustre, vitrail au cygne et alcôve de chêne à rideaux bleus.
- `royal-v1.png` : porte cérémonielle, tapisserie alpine, niche de couronne et draperies.
- `prompts.json` : prompts exacts de l'outil intégré **imagegen**, avec capture réelle du niveau et panorama original comme références.

Les trois PNG sont de nouvelles ressources opaques. Le panorama et les atlas d'origine sont conservés. Le premier panneau reprend seulement le début du panorama existant, avec ses chevaliers peints ; il ne boucle plus.

## Intégration

`jumpingjack/royal_hall_scenery.py` prépare un panorama de 3750 × 1080 pixels : quatre panneaux carrés uniformément ramenés à 960 × 960, aux abscisses natives **0 / 930 / 1860 / 2790**. Le léger recouvrement porte sur les montants latéraux. Le soubassement de pierre continue jusqu'au bas de l'image, également derrière les fosses. Ni les instruments ni les fresques ne sont déformés.

Le fond conserve sa vitesse **0,08**. Les trois grands modules originaux n'apparaissent qu'une fois chacun : arcade d'ivoire à x=1150 sur le plan **0,24**, galerie de chêne à x=3500 sur le plan **0,48**, fenêtre de pierre à x=5000 sur le plan **0,24**. Leurs socles existants restent continus jusqu'au bas du panneau. Les intervalles transparents laissent voir les fresques et le mobilier. Le placement absolu demeure identique dans les deux sens de déplacement, entre joueurs et entre cycles.

Toutes les compositions, découpes et transformations sont réalisées au chargement ; les textures sont enregistrées dans `BavariaArt.images` et les nouveaux PNG dans `assets/startup-images.json`. Aucun état de jeu supplémentaire. Sol sculpté, plateformes de chêne, plafonds, lames, huit fosses, tonnelets cassables, ennemis, checkpoints, porte de la tour, collisions et sauvegardes sont conservés.

## Vérification

- 48 tests ciblés réussis : Bavière, bords de fosses, sortie du château, eau du pont, démarrage et chargement d'images.
- `python tools/preview_royal_hall_stone.py --output output/royal-halls-11-review` : six cadrages sur 360 images Direct3D11, huit captures de fosses et défilement complet dans les deux sens. Aucun transfert supplémentaire de texture ; géométrie et compteurs inchangés.
- Réglages, sauvegardes et scores isolés dans un répertoire temporaire pendant la prévisualisation.
- Il s'agit d'une vérification du décor et du rendu, pas d'un essai d'équilibrage des combats.

Captures réelles et rapport : `output/royal-halls-11-review/`.
