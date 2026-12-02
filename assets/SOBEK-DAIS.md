# Estrade de Sobek — finition de la pierre

L'ancienne estrade était construite à partir d'une bande de sol recadrée et étirée, avec deux lignes de corniche. Cela produisait une coupe verticale abrupte à gauche et des assises sans terminaison.

La ressource dédiée `sobek-dais-v2.png` remplace ce recadrage : corniche retournée, angle chanfreiné, petit retour de pierre plus sombre, joints fermés, frise de papyrus et motifs du Nil, soubassement reposant sur le sol. Les deux extrémités sont dessinées entièrement, sans marche ni rampe débordante.

Le gabarit reste 780 × 150 pixels natifs à la position logique (680, 550), soit 520 × 100 unités. Le plan de marche, la dalle supérieure de 32 unités et le passage devant le socle restent identiques. Il s'agit uniquement d'une modification graphique : les collisions, PV, tirs, ressources et reprises ne changent pas. Le découpage transparent et la mise à l'échelle sont préparés au chargement ; l'image est préchargée sur GPU et n'est pas transformée dans le rendu.

## Génération

Ressource intégrée : `assets/sobek-dais-v2.png`, chargée par `sobek_art.py`. Source générée conservée : `C:/Users/ffc59/.codex/generated_images/01a22e00-f8cb-72e3-b651-a97135cd66b9/exec-d83b90e3-ca33-41f4-840f-cce42da2b760.png`.

Vérification : `python tools/verify_sobek.py --gpu`, Direct3D 11, 720 images et zéro transfert de texture supplémentaire. Capture réelle inspectée : `output/sobek-shield/dais-top.png` ; rapport `output/sobek-dais-gpu.log`. Ce contrôle porte sur le rendu, pas sur l'équilibrage du combat.

Outil : image_gen intégré, fond transparent. Référence de style : capture réelle `output/sobek-shield/dais-top.png` antérieure à cette modification.

Prompt exact :

Use case: stylized-concept. Production 2D game ENVIRONMENT SPRITE: ONLY the complete low, long sandstone pedestal under Sobek, redesigned to match this game's Egyptian temple reference. Reference is STYLE AND PALETTE ONLY. No god, hero, crocodile, platforms, doors, walls, HUD or text. Genuinely transparent background. Create a very long LOW rectangular dais/plinth with a 5.2:1 width-to-height silhouette (in-game 780 wide by 150 tall), fully visible with transparent margins. STRICT FLAT 2D side-on game perspective; top walking edge is a straight horizontal line, no tilted top or deep perspective. Warm aged ochre sandstone with restrained old-gold edges and muted turquoise inlay, realistic illustrated carved stone, fine weathering. Crucial LEFT TERMINATION: properly finished rounded/chamfered end cap, the horizontal cornice turns down and around into an engaged corner pier, stone joints close at the edge, a darker narrow return bevel expresses the end, not a brutally cropped slab or a black rectangular cut. Make the right end equally finished. All bevels and returns must stay INSIDE the rectangular footprint, no ramp, no stairs, no projecting wings, no obelisks, no pillars above the deck. A modest thick gold-edged top cornice, calm horizontal frieze of carved papyrus and crocodile-scale / Nile wave motifs, sandstone ashlar body in a few broad courses, continuous stepped plinth foot that clearly rests on the floor. Strong material continuity across the full width, crisp closed ends and intact joints, avoid repeated tiny tiles or excessive decoration. Keep top flat and unobstructed for character feet, top edge at highest visible point. Quiet low contrast body so hero/crocodile moving in front remain legible. No floating cast shadow, no sky, no checkerboard, no artificial outline or labels. Entire sprite, including both ends and base, completely inside image.
