# Niveau 14 — Sous les rails de Manhattan

Intégration des quatre séquences A → B → C → D approuvées : commerces, maintenance du métro, cours de service et parvis Art déco. Les maquettes locales sont conservées sous `output/concepts/level14-rails-v1/` ; elles ne sont pas des captures du jeu.

## Ressources

- `shops-v2.png` : kiosque, quincaillerie sous store bordeaux, immeuble à escalier de secours et pharmacie en pierre claire.
- `maintenance-v2.png` : atelier de briques, fenêtres cintrées, porte métallique, cheminée et annexe électrique.
- `courtyards-v2.png` : immeuble arrière, buanderie, portail, cour et petit réservoir sur supports.
- `street-paving-v1.png` : pavement gris commun aux plans, sans bordure ni soubassement intégrés dans la texture.

Les premières extractions `*-v1.png` restent conservées. Les versions `v2` sont les ressources utilisées par le jeu, préparées avec l’outil intégré **imagegen** à partir des maquettes approuvées. Les instructions exactes, références et origines sont dans [prompts.json](prompts.json).

La façade calcaire, le dernier immeuble de briques, l’annexe à trois cheminées, les rails, le train et la porte Art déco réutilisent les illustrations existantes. Chaque grand groupe architectural a une position fixe et unique ; le train n’est placé qu’une fois.

## Sols et profondeur

`jumpingjack/street_scenery.py` prépare deux plans absolus à 0,24 et 0,48. Le premier porte le viaduc, avec les travées d’origine chevauchées de 20 pixels. Le second porte les groupes de façades. Chaque plan dispose d’un pavement continu, entièrement opaque sous les pieds des constructions et prolongé par la matière de béton du sol existant. Leur bord arrière est fondu ; aucune seconde margelle claire n’est ajoutée au décor.

Les appuis des rails sont à y=875 et ceux des façades à y=900, en pixels natifs. Le trottoir jouable conserve sa hauteur y=930 et sa géométrie. Le parvis de la porte reste solidaire de celle-ci à vitesse 1, avec des raccords latéraux fondus ; la porte elle-même et son seuil sont inchangés. Le paysage lointain conserve son rapport 0,08.

La fumée est ancrée à la cheminée de l’atelier et aux trois bouches de l’annexe finale. Ces quatre sources ne rebouclent pas avec la caméra. Elles gardent l’horloge interpolée du niveau, la pause et le Rewind existants.

## Lampes et lanternes

`jumpingjack/street_lights.py` prépare le scintillement de 29 luminaires : petites ampoules sous les stores, appliques et globes, lampes de l’atelier, lanternes des cours et luminaires Art déco. Les masques sont limités au verre lumineux des appareils ; ni les vitres des fenêtres, ni les façades, ni leur éclairage général ne sont animés. Les cages métalliques et les supports restent fixes. Les petits luminaires visibles à travers certaines vitrines ont leur propre masque, sans faire varier la vitrine autour.

Les rythmes sont doux, décalés entre appareils et sans extinction complète. Les atlas de 96 images sur 4,8 secondes sont préparés au chargement ; ils reprennent les pixels des luminaires ajustés à leur taille finale. Le rendu ne crée ni ne transforme de ressource. La parallaxe reste celle du bâtiment à 0,48 et celle de la porte à 1. La pause et le Rewind suivent l’horloge interpolée du niveau.

```powershell
.venv-build/Scripts/python.exe tools/preview_new_york_street.py --lamps-motion --output output/street-14-lights/final
```

Cette prévisualisation GPU isole l’animation des lampes en figeant l’horloge de la fumée. Les comparaisons de pixels masquent uniquement les petits rectangles des luminaires, puis vérifient que le reste des fenêtres et des façades est identique. Ce contrôle est distinct de la prévisualisation générale du niveau.

Validation des luminaires : **43 tests ciblés réussis**, Ruff et contrôle des différences sans erreur. **1 152 images Direct3D 11**, quatre secteurs, sans nouveau transfert de texture ; les fenêtres et murs hors luminaires restent identiques pixel par pixel. Géométrie, score, vies et énergie inchangés. Le rendu CPU vérifie aussi le décalage exact des lumières avec leur façade, leur boucle et le retour à un temps antérieur.

Toutes les compositions, textures et masques sont préparés au chargement, puis préchargés sur le GPU. Le rendu ne fait que découper et afficher ces ressources. Plateformes, fosses, dangers, ennemis, objets, sortie, progression et sauvegardes sont conservés.

## Vérification

```powershell
.venv-build/Scripts/python.exe -m unittest -q tests.test_new_york tests.test_chimney_smoke tests.test_pit_rims tests.test_bridge_water tests.test_image_loading
.venv-build/Scripts/python.exe tools/preview_new_york_street.py --authored --output output/street-14-final --motion
```

La prévisualisation nécessite les références locales `output/street-14-baseline/`, prises avant intégration : géométrie et neuf vues des niveaux adjacents. Les captures, rapports et vidéos restent sous `output/`, exclus de Git. Les inspections de décor et les tests de géométrie ne constituent pas des essais d’équilibrage des combats.

Validation de l’intégration : **40 tests ciblés réussis**, Ruff et `git diff --check` sans erreur. **13 cadrages Direct3D 11**, dont les sept fosses, sur 260 images ; vidéo de parallaxe sur 960 images supplémentaires et balayage du niveau dans les deux sens, sans nouveau transfert de texture. Géométrie et compteurs inchangés. Les neuf vues de comparaison des niveaux 13, 15 et 16 sont identiques pixel par pixel aux références prises avant modification.
