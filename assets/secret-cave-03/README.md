# Les grottes d’Horus — ressources

Illustrations préparées avec **imagegen**, d’après les trois maquettes A → B → C approuvées dans `output/concepts/secret-cave-03-v1/`. Les maquettes sont des propositions ; les captures sous `output/secret-cave-03/final/` montrent le rendu réel du jeu. Les instructions de génération sont archivées dans [prompts.json](prompts.json).

Les trois panoramas opaques montrent la caverne solaire, le lac des profondeurs et le sanctuaire enseveli. Deux masses rocheuses opaques masquent leurs raccords : aucun fondu ne rend la pierre transparente. Trois groupes de rochers et vestiges constituent le plan plus proche ; la texture commune fournit le terrain.

`jumpingjack/secret_cave_art.py` prépare les images à leur taille finale au chargement. Panorama à 0,24, rochers et assise continue à 0,48, terrain jouable et porte à 1. Chaque groupe est placé une seule fois ; les appuis restent solidaires de leur plan. Le lac est derrière le chemin sec. Aucun chargement ni redimensionnement de ressource dans le rendu.

La porte réutilise le dessin existant du temple. Les ennemis et les objets utilisent leurs ressources actuelles.

La cascade possède une [ambiance d’eau originale](../audio/secret-cave-waterfall-v1.md), chargée une fois au démarrage. Sa position stéréo suit la cascade visible ; son volume diminue progressivement avec la distance au héros. Elle utilise une seule voix du système audio existant et respecte le réglage des bruitages, la pause, les contrôles temporels et les changements de joueur.

Le lac utilise `CaveLake` dans `jumpingjack/secret_cave_water.py`. Les reflets peints se décalent horizontalement de quelques pixels et verticalement d’un pixel au maximum, avec une amplitude croissante vers le premier plan. Un masque adouci vers l’intérieur protège les berges et les îlots ; les pixels du panorama recouverts par les passages rocheux sont exclus. Les 16 poses résidentes se fondent sur une boucle de 6,4 secondes. Aucun redimensionnement, déformation ou création de surface pendant le rendu. Le lac est dessiné avant la cascade et les rochers proches, sur le plan à 0,24, avec le temps interpolé du jeu.

La cascade utilise `jumpingjack/secret_cave_water.py` : 48 images sur 1,6 seconde, avec variations descendantes dans les filets, éclaboussures et rides au pied de la chute. Le masque combine le contour de l’eau et ses teintes froides pour garder la roche fixe. Le panorama du lac est recadré de 360 pixels natifs à gauche afin de dégager la cascade du raccord opaque vers le sanctuaire ; les raccords et les appuis conservent leurs positions. L’animation reste sur le plan à 0,24, derrière les rochers proches, et suit le temps interpolé du jeu.

Les rayons des ouvertures d’entrée et du sanctuaire final utilisent `GallerySunlight`, avec leurs origines adaptées aux trous peints : inclinaison vers la droite à l’entrée, vers la gauche dans le sanctuaire. Les trois poses de chaque faisceau et la poussière sont préparées au chargement ; leur fondu suit le temps du jeu. Les effets sont dessinés après le panorama à 0,24 et avant le plan rocheux à 0,48. Le réglage par défaut du niveau 07 reste identique.

Les six fosses ont des parois différentes, découpées dans la texture du terrain au chargement. Les lèvres restent alignées sur les limites physiques des sauts ; des retraits, cassures et fractures donnent une silhouette irrégulière sous le sol. La pénombre est dessinée derrière les berges pour épouser ces contours, sans bande noire rectangulaire sur les flancs. Aucun pylône ni checkpoint intermédiaire dans la grotte.

Les passerelles suivent la maquette « Les Corniches d’Horus » : grès sec
dans la section A, calcaire humide dans B, vestiges sculptés dans C.
`cornices-dry/wet/buried-source-v1.png` sont les trois sources imagegen
intégrées ; références et prompts exacts dans `cornices-prompts.json`.
`tools/prepare_cave_cornices.py` prépare six largeurs par style en PNG natifs
de 78 pixels de hauteur maximum. `cornices.json` ancre le dessus opaque sur
les dimensions physiques originales ; dalle et roche sont réunies dans la
même image sur le plan jouable à 1. Les reliefs sont décoratifs. Les sources
et l’ancien module sont conservés (`output/cave-corniches-before`).

`jumpingjack/secret_entry_art.py` prépare aussi un atlas de 48 images pour la faible lumière dorée de l’entrée du temple, ainsi qu’un bouchage en pierres taillées dans la texture rocheuse commune. La lumière utilise le temps interpolé du niveau ; elle disparaît quand les pierres ferment l’ouverture au retour. Le bouchage possède une surface de collision plane au niveau du sol existant. Les masques, tailles et textures sont tous préparés au chargement.
