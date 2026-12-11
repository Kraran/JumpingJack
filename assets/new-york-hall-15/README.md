# Niveau 15 — Le Grand Hall de Manhattan

Direction approuvée puis intégrée le 10 décembre 2026. Le décor passe du vestibule solaire aux ascenseurs, puis à l'horloge, aux grandes baies et à l'accès de service. Les grands éventails ne sont plus répétés dans chaque travée. Le pavement noir et ivoire forme une assise commune aux colonnes, avec un soubassement bas et une seule bordure jouable.

## Ressources

- `west-v1.png` : entrée, deux ascenseurs et travée géométrique.
- `east-v1.png` : horloge, deux baies et mezzanine de service soutenue par des consoles.
- `prompts.json` : prompts exacts et références des deux ressources, générées avec **image_gen intégré**. Les images de production ne contiennent ni héros, ni plateformes, ni interface.

Maquettes approuvées : `output/concepts/level15-art-deco-v2/A-vestibule-et-ascenseurs.png` et `B-horloge-et-baies.png`. Elles illustrent la direction, sans définir un nouveau parcours. La ressource historique `new-york-hall-v1.png` est conservée.

## Plans et préparation

`art_deco_hall.py` assemble deux panneaux de 1 920 × 1 080 dans un décor fixe de 3 720 × 1 080, avec recouvrement de 120 pixels. L'architecture, ses colonnes, grilles et consoles restent sur le même plan **0,08**. Une corniche commune et un pavement fondu à son bord arrière évitent les raccords abrupts entre les deux vues.

Les aplats magenta de production sont retirés uniquement dans les deux rectangles de vitrage prévus de `east-v1.png`. Les montants, croisillons, rivets et murs restent opaques. Chaque vitre reçoit le panorama Manhattan existant sur son plan indépendant **0,025**, avant le dessin du mur. Un recouvrement de deux pixels derrière le contour adouci évite les liserés noirs. Le déplacement dépend de la position absolue de caméra : revenir en arrière retrouve exactement la même vue. Le masquage n'effectue aucune recherche de couleur dans les murs ou l'horloge.

`art_deco_ground.py` prépare une texture commune de 1 440 × 240 pour la margelle en marbre et la face en travertin. Les bords de fosses utilisent cette même famille de pierre ; les dimensions et contours des collisions restent inchangés. Le soubassement décoratif visible au fond des fosses est atténué, sans nouvelle margelle claire derrière le vide. Les plateformes surélevées et le niveau 16 conservent leurs ressources actuelles.

Toutes les conversions, découpes, mises à l'échelle, masques et fondus sont calculés au chargement ; les textures sont inscrites dans le manifeste de démarrage. Aucun chargement ou redimensionnement de ressource dans le rendu.

## Contrôles

40 tests ciblés réussis : fenêtres, monde New York, entrée 14→15, bords de fosses et chargement d'images. Après correction du contour partiellement transparent des vitres, les sept tests de fenêtres et les quatre tests de préparation au démarrage ont été relancés : 11 réussites. Cela couvre 44 tests distincts au total.

L'outil existant a été étendu :

```powershell
.venv-build/Scripts/python.exe tools/preview_new_york_world.py --hall-only --output output/art-deco-hall-15-final --window-motion
```

Il utilise des réglages, sauvegardes et scores temporaires. Vérifications : 13 vues réelles, dont les sept fosses ; 390 images de rendu GPU, panoramique complet aller-retour et 360 images de mouvement devant les fenêtres. Géométrie, score, vies et énergie inchangés ; aucune nouvelle texture transférée pendant les scènes ou le défilement. Rapport : `output/art-deco-hall-15-final/verification.json`.

Captures : `entrance.png`, `clock.png`, `city-windows.png`, `service.png` et `contact-sheet.jpg` dans ce même dossier. `window-parallax.mp4` montre six secondes du décor réel en mouvement, sans simulation de combat. Cette vérification du rendu ne constitue pas un essai d'équilibrage.
