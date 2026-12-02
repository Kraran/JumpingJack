# Niveau 17 — Quatre compositions de palmiers

Créées le 30 novembre 2026 avec l'outil intégré `image_gen` (skill imagegen). Référence de style : `assets/hollywood-golden-palms-v1.png`, conservée et utilisée sur le premier panneau.

Les panneaux suivants utilisent respectivement le palmier éventail, le dattier bas à couronne large et le groupe de trois troncs fins. Chaque composition n'apparaît qu'une fois sur la portion parcourue du plan 0,48 : les quatre panneaux de 2 880 pixels couvrent 11 520 pixels, au-delà du champ maximal de ce niveau. Les jardinières restent posées à y=930 sur le socle continu. Les dimensions de préparation varient sans étirement ; toutes les transformations et fondations sont préparées au chargement. Les autres niveaux et le parcours sont conservés.

Les premières versions générées sont conservées. Les variantes fan et triple ont bénéficié d'un second passage de détourage pour retirer les halos extérieurs ; ces versions v2 sont intégrées, avec leur canal alpha d'origine.

Vérification : 13 tests Hollywood réussis (`output/hollywood-palm-variants-tests.log`) ; quatre vues réelles sur GPU, 480 images sans nouveau transfert de texture (`output/hollywood-palm-variants-gpu.json`). Les captures `output/hollywood-palms-*-in-game.png` montrent chaque composition, ses appuis et le paysage à travers les feuilles.

### fan

Fichier intégré : `assets/hollywood-golden-palms-fan-v2.png`.

```text
Use case: stylized-concept. Production sprite for JumpingJack level 17 Hollywood Golden Age, 2D side-scrolling game. The reference image is ONLY the style/material/light reference, not an edit target. Create ONE new fully visible palm-tree planting composition on genuinely transparent background, no scene, no sky, no ground plane, no cast shadow outside planter, no glow or halo behind foliage, no writing. Match reference's richly detailed illustrated semi-realistic game art, warm golden afternoon sunlight from upper left, natural green leaves with delicate golden edges, warm textured trunks, ivory carved stone planter with restrained turquoise and brass Art Deco trim, small bright pink flowers at its foot. Strict straight-on side elevation, vertical upright image, planter bottom horizontal with full visible support, every leaf and complete planter inside canvas with transparent margin. Readable slim silhouette, open air between leaves; preserve reference's palette and fine finish. IMPORTANT must be substantially different from the original two date palms and long rectangular planter. Variant: ONE tall slender Washingtonia fan palm with a gently curved trunk leaning slightly right and a broad asymmetrical crown of distinct round fan-shaped leaves, a few elegant drooping fronds. A compact square ivory planter with chamfered corners and small turquoise inset panels; flowers concentrated on its left side. Clearly single trunk, no second palm.
```

Détourage complémentaire avec la première version comme cible :

```text
Use case: background-extraction. Edit target is the attached palm sprite. Keep the palm trees, all individual leaf blades, trunks, flowers and ivory turquoise brass stone planter EXACTLY the same design, proportions, positions, colors and lighting. Remove ONLY ALL background wash and soft colored glow outside the physical silhouette. Every pixel of the white/yellow/gray gradient background must become alpha=0, including the gaps between fronds, between trunks and around the base. There must be no rectangular translucent cloud, aura, glow, white haze or cast shadow remaining outside physical leaves/flowers/planter. Keep fine antialiased physical leaf edges, no opaque outlines. This is a transparent 2D game asset that will be placed over blue sky. Return actual clean RGBA transparency, not a depiction of transparency.
```

### date

Fichier intégré : `assets/hollywood-golden-palms-date-v1.png`.

```text
Use case: stylized-concept. Production sprite for JumpingJack level 17 Hollywood Golden Age, 2D side-scrolling game. The reference image is ONLY the style/material/light reference, not an edit target. Create ONE new fully visible palm-tree planting composition on genuinely transparent background, no scene, no sky, no ground plane, no cast shadow outside planter, no glow or halo behind foliage, no writing. Match reference's richly detailed illustrated semi-realistic game art, warm golden afternoon sunlight from upper left, natural green leaves with delicate golden edges, warm textured trunks, ivory carved stone planter with restrained turquoise and brass Art Deco trim, small bright pink flowers at its foot. Strict straight-on side elevation, vertical upright image, planter bottom horizontal with full visible support, every leaf and complete planter inside canvas with transparent margin. Readable slim silhouette, open air between leaves; preserve reference's palette and fine finish. IMPORTANT must be substantially different from the original two date palms and long rectangular planter. Variant: ONE mature Phoenix date palm with a thicker short subtly bowed trunk leaning left and a very broad low cascading fountain-shaped crown of long feather fronds. A low broad octagonal ivory planter with stepped stone rim, turquoise medallion and modest brass border; flowers in two uneven clusters. Compact and lush, clearly different height-to-width ratio from tall palms. No paired trunks.
```

### triple

Fichier intégré : `assets/hollywood-golden-palms-triple-v2.png`.

```text
Use case: stylized-concept. Production sprite for JumpingJack level 17 Hollywood Golden Age, 2D side-scrolling game. The reference image is ONLY the style/material/light reference, not an edit target. Create ONE new fully visible palm-tree planting composition on genuinely transparent background, no scene, no sky, no ground plane, no cast shadow outside planter, no glow or halo behind foliage, no writing. Match reference's richly detailed illustrated semi-realistic game art, warm golden afternoon sunlight from upper left, natural green leaves with delicate golden edges, warm textured trunks, ivory carved stone planter with restrained turquoise and brass Art Deco trim, small bright pink flowers at its foot. Strict straight-on side elevation, vertical upright image, planter bottom horizontal with full visible support, every leaf and complete planter inside canvas with transparent margin. Readable slim silhouette, open air between leaves; preserve reference's palette and fine finish. IMPORTANT must be substantially different from the original two date palms and long rectangular planter. Variant: THREE very slim Kentia palms of staggered heights growing together, tallest in the middle-left with a slight S curve, the two others arching outward, airy sparse elegant feather crowns, visibly thinner smoother ringed trunks than the date palm. A rounded oval ivory stone planter on a stepped pedestal with fluted sides and narrow turquoise brass band, trailing pink flowers mostly at right. Graceful narrow vertical group with three clearly separated trunks, not the reference's two bulky trunks.
```

Détourage complémentaire avec la première version comme cible :

```text
Use case: background-extraction. Edit target is the attached palm sprite. Keep the palm trees, all individual leaf blades, trunks, flowers and ivory turquoise brass stone planter EXACTLY the same design, proportions, positions, colors and lighting. Remove ONLY ALL background wash and soft colored glow outside the physical silhouette. Every pixel of the white/yellow/gray gradient background must become alpha=0, including the gaps between fronds, between trunks and around the base. There must be no rectangular translucent cloud, aura, glow, white haze or cast shadow remaining outside physical leaves/flowers/planter. Keep fine antialiased physical leaf edges, no opaque outlines. This is a transparent 2D game asset that will be placed over blue sky. Return actual clean RGBA transparency, not a depiction of transparency.
```
