# Niveau 10 — Roche et végétation

La proposition A est intégrée aux plans inférieurs de la route des Hautes Portes.

## Ressources

- `assets/bavaria-castle-approach-ground-v1.png` : calcaire alpin, quelques blocs de fondation et mince rebord de gravier clair. Texture opaque créée avec l’outil imagegen intégré.
- `assets/bavaria-castle-foundations-v1.png` : trois variantes transparentes de rochers, anciennes pierres, mousse et fougères, créées avec le même outil à partir de la maquette A comme référence de style.

Les ressources précédentes sont conservées. `castle_approach_art.py` prépare au chargement un sol de 1440 × 240 pixels, avec fondu de raccord horizontal sur 96 pixels, son rebord et les six panneaux de décor de 2880 × 1080 pixels. Les variantes se succèdent sur une période de 8640 pixels. Le profil ondulé des talus utilise cette même période pour raccorder les panneaux.

Chaque plan conserve sa vitesse (0,24 et 0,48). Les pieds des arbres et des tours possèdent une fondation continue sur toute leur largeur, adoucie sur les côtés et recouverte d’un affleurement irrégulier. Les plans sont légèrement refroidis et atténués pour garder le sol et les plateformes lisibles. Les anciennes lignes vertes horizontales du niveau 10 sont supprimées.

Le gros rocher moussu et ses petites occurrences possèdent aussi un raccord
calculé depuis leur contour inférieur opaque, colonne par colonne : la roche
texturée se prolonge jusqu'au talus, même sous les extrémités relevées de la
silhouette. Ce raccord est incorporé aux panneaux au chargement et défile avec
le rocher. Il ne modifie pas les fosses ni les collisions.

Le sol et les bords des fosses utilisent la même matière : une ligne supplémentaire dans l’atlas `PitRims` est réservée au niveau 10, sans remplacer les matières des autres niveaux. Les hauteurs, collisions, fosses, passerelles et l’entrée animée du château restent inchangées. Toutes les images utilisées pendant le rendu sont préchargées via `BavariaArt.images` et l’atlas des bords de fosses ; aucune image n’est créée pendant le jeu.

## Vérification

- 32 tests ciblés réussis : Bavière, bords de fosses, entrée du château et eau du pont.
- `python tools/preview_castle_approach.py` : six vues du niveau, 360 images sous Direct3D 11, aucun nouveau transfert de texture après préparation. Il s’agit de vues contrôlées du rendu, sans validation de combat.
- Captures dans `output/castle-approach/` et rapport `output/castle-approach-validation.json`.

## Prompts de production

### Sol

Use case: stylized-concept. Supporting style reference: approved JumpingJack level10 concept A. Generate a NEW opaque production terrain texture, landscape about1536x1024, orthographic FRONT CUTAWAY of the walking ground, filling every pixel. The upper 6% is a THIN FLAT HORIZONTAL walking lip of pale warm gravel, small irregular worn limestone coping fragments and a very few moss traces, clean and readable; no tall grass above it. Beneath is a broad natural grey-beige alpine limestone face with large varied geological masses, fractured stratification and about20% embedded weathered castle foundation blocks that naturally interlock with the bedrock. Subtle green moss and tiny ivy only in a few crevices; don't cover the face with vegetation. Materials match Neuschwanstein's grey warm pale stone in late afternoon, realistic hand-painted platform-game style. Large calm stone shapes, no tiny repeated brick grid, no continuous decorative carved frieze, no repeated horizontal bands or extra walk lines, no arches or holes. Keep the top-edge height absolutely level from left to right so the engine can align feet to it. Mild highlights at the top; lower rock slightly darker and less contrast, no deep black patches. Seamless horizontally, compatible left/right edges. No castle, trees, hero, platforms, HUD, sky, text, border, perspective ground plane or scenic panorama. Only a terrain material cross-section with thin path lip.

### Affleurements et fondations

Use case: stylized-concept. Supporting reference: approved JumpingJack level10 concept A. Create one NEW PRODUCTION SPRITE SHEET on genuine transparent background, landscape1536x1024. THREE WIDE LOW GROUND OUTCROPS stacked as horizontal rows, each about1450 wide and240 high with transparent margins between rows. Orthographic front side view, no isometric perspective. These are foundation mounds placed in the lower background under castle towers and trees. Each mound consists of broad pale grey alpine limestone bedrock, some worn castle foundation blocks merging naturally into rock, moss, restrained low dark green shrubs, a few ferns and small ivy strands. Irregular sloping upper silhouette, no flat walkable-looking top, highest region in the broad middle to visually embed a tower foot; taper lower to the sides. Dense connected rock mass in the lower half, never floating disconnected stones. Variant1: limestone ledges with low moss and sparse fern; variant2: larger angular boulders interlocked with old foundation stones, little ivy; variant3: softer green grassy bank with small exposed limestone masses. Natural warm evening highlights, subdued shadows, rich realistic hand-painted 2D platform-game style matching reference. Quiet broad readable forms, not a field of tiny rocks. No tower, no building, no trees or tall vegetation, no path, no parapet, no river, no sky, no hero, no text or labels. No atmospheric glow, no large cast shadow outside the object, no opaque background in transparent margins. All three objects fully visible inside their own rows. Preserve plentiful transparent space above each irregular mound.
