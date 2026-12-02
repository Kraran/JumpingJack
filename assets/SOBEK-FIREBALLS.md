# Boules de feu de Sobek

Ressource : `assets/sobek-fireballs-v1.png`. Génération imagegen intégré, alpha transparent. Source générée conservée : `C:/Users/ffc59/.codex/generated_images/01a22e00-f8cb-72e3-b651-a97135cd66b9/exec-e7acb78f-d3c8-4473-a021-57bdc4ce80ec.png`.

Huit cellules en grille 4 × 2, préparées au chargement en atlas de 384 × 48 pixels natifs. Animation à 16 images/s, déterminée par l'âge sauvegardé du projectile. Les huit phases sont préchargées ; seul un blit est effectué dans le rendu. Le cœur porte la menace, les flammes extérieures sont décoratives. Ni les trajectoires ni le rayon de collision existant ne sont agrandis. Le format de sauvegarde existant reste utilisé.

Tout impact mortel d'un projectile de Sobek appelle désormais la même mort `fire` que son contact et les braseros, avec déclenchement unique du son `hero-fire-death-v1.ogg`. Les scorpions gardent leurs propres projectiles et morts laser.

Vérification : 32 tests Sobek et 10 tests de mort par brûlure réussis. Capture réelle contrôlée `output/sobek-shield/fireballs.png` inspectée ; contrôle Direct3D 11 sur 720 images avec les huit phases de feu, zéro transfert supplémentaire de textures. Rapports : `output/sobek-fireball-tests.log`, `output/sobek-fireball-burn-tests.log`, `output/sobek-fireball-gpu.log`. Ce contrôle du rendu ne constitue pas un essai d'équilibrage du combat.

## Prompt exact

Production 2D game VFX SPRITE SHEET, transparent background. EXACTLY 8 frames in a perfectly regular 4-column 2-row grid, equal square cells, no gutters, no text, no borders. An animated magical FIREBALL for giant Egyptian crocodile god Sobek in a richly illustrated warm sandstone temple game. Each cell contains ONE small perfectly centered spherical ball of fire, same position and same size across frames. A compact pale yellow incandescent round core, surrounded by irregular curling saturated amber/orange flames with deep orange-red edges and a few tiny glowing embers. Clear readable organic flame tongues, painterly illustrated game rendering, NOT pixel art, NOT photoreal photography. Smooth looping animation sequence left to right then next row; flames subtly curl and flicker in 8 different phases while core remains stable and centered. Fire is spherical with flames all around, no directional tail, no smoke, no opaque background, no blue or green, no magic symbols, no crosshairs, no aiming lines, no characters or environment. Entire flame halo fits within central 80 percent of each square cell with generous fully transparent margins. Strong small-size readability, controlled restrained glow with genuine alpha transparency fading cleanly at all outer edges. Nothing intersects adjacent cells. Every frame equal scale.


## Portée des tirs des boss

Les boules de feu utilisent maintenant `sobek.Fireball`, qui conserve les
champs et les collisions de `LaserBolt` mais dispose d'une durée maximale de
5 s. L'ancienne limite de 2,5 s supprimait certains tirs d'Arès avant qu'ils
atteignent une plateforme ou le mur opposé ; leur expiration ne déclenchait
logiquement aucun impact. À la vitesse minimale de 340 unités/s, la nouvelle
durée suffit pour traverser l'arène. Les lasers des scorpions gardent 2,5 s.

La boule explose une seule fois à sa première collision réelle. Une expiration
hors obstacle ne crée pas de fausse explosion. Vitesses, rayon, visée, dégâts,
protections et effets restent inchangés. Le délai n'est pas multiplié par les
cycles. Les sauvegardes courantes conservent leurs champs : seuls les tirs de
boss acceptent un âge jusqu'à 5 s et sont restaurés avec leur durée adaptée.
Aucune migration n'est ajoutée ; les tirs ordinaires conservent leur validation.

113 tests passent, dont les trajets lointains vers les deux murs, un tir réel
d'Arès vers la plateforme centrale, les impacts uniques, la sauvegarde après
2,5 s de vol et les parcours indépendants en hot seat. Vérification du rendu :
`python tools/verify_boss_fireballs.py`, vidéo et captures dans
`output/boss-fireballs/`. Le scénario contrôlé ne démontre pas l'équilibrage.
