# Impacts de feu de Sobek

Ressource : `assets/sobek-fire-impact-v1.png`, 12 cellules en grille 4 × 3. Imagegen intégré avec fond transparent ; source conservée à `C:/Users/ffc59/.codex/generated_images/01a22e00-f8cb-72e3-b651-a97135cd66b9/exec-8bf6d6e5-a886-4501-a2fa-dc81e9913084.png`.

Au chargement, les cellules sont mises à l'échelle à 120 × 120 pixels natifs sans recadrage individuel : la croissance puis l'extinction gardent leur échelle et leur ancre. Atlas de 1440 × 120 pixels préchargé sur GPU. Lecture à 24 images/s, durée 0,5 s, interpolée sur l'âge précédent/courant ; le rendu effectue seulement un blit. Maximum 32 effets résidents, automatiquement supprimés en fin d'animation.

Le callback facultatif `on_impact` de `LaserBolt.update` signale la collision balayée existante au point calculé. Aucun nouvel attribut n'est ajouté au projectile sauvegardé. Seules les boules de Sobek fournissent ce callback. Les autres tirs gardent leur comportement. Les effets sont stockés sur l'instance du boss mais exclus du document sauvegardé, donc ne passent pas d'un joueur à l'autre. Leur horloge avance pendant le combat et la mort du héros, jamais pendant la pause.

Un héros protégé absorbe la boule avec une explosion sans subir de dégât ; un héros vulnérable joue la mort par brûlure et son cri unique. L'explosion ne blesse personne autour. Les éléments de fond et les objets non bloquants ne deviennent pas solides.

## Vérification

36 tests Sobek et 24 tests scorpion réussis : impacts uniques sur les faces solides, absence d'explosion à l'expiration seule, héros vulnérable et protégé, son de brûlure unique, progression de l'effet pendant la mort, pause et disparition des transitoires après restauration. Rapports : `output/sobek-fire-impact-tests.log` et `output/sobek-fire-impact-scorpion-tests.log`.

Captures réelles contrôlées `output/sobek-shield/fire-impacts.png` et `fire-impact-hero.png`, inspectées visuellement. Direct3D 11 : 720 images couvrant l'animation d'impact, zéro transfert supplémentaire de textures (`output/sobek-fire-impact-gpu.log`). Ce contrôle du rendu ne valide pas l'équilibrage humain du combat.

## Prompt exact

Production 2D game VFX animation sprite sheet, transparent background. EXACTLY TWELVE frames in a regular FOUR COLUMN by THREE ROW grid of equal SQUARE cells, read left to right then top to bottom. No text, numbers, borders, no scenery. A small magical FIREBALL IMPACT EXPLOSION for a richly illustrated Egyptian temple platform game. Painted warm orange amber flames with incandescent pale yellow core, orange-red flame edges, a few embers, restrained soft transparent glow, crisp organic tongues, NOT pixel art, NOT photography. This is one coherent evolving ONE-SHOT animation, not twelve identical fireballs: frame 1 small bright impact spark centered; frames 2-3 a compact bursting ball; frames 4-5 maximum blossoming irregular fire bloom; frames 6-8 breaking apart curling tongues and sparks; frames 9-10 thinning separated ember wisps; frame 11 only a few dim orange embers; frame 12 almost fully transparent last tiny embers. NO opaque smoke, no dark cloud. Every frame has exactly the same centered impact anchor and fixed world scale; do not normalize the small late frames to fill the cell! The maximum fire bloom occupies central 75 percent of its cell, all flames and embers fully contained in each cell with transparent margins. Dramatic but small and readable at 80 game pixels, matches painterly orange spherical fireballs. No shockwave rings, no magic symbols, no crosshairs, no blue or green, no damage text, no ground or background. Clean real alpha transparency.
