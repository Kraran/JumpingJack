# Rendu, fluidité, vérifications et références

## Fluidité

La simulation fonctionne à **120 Hz**, indépendamment de la fréquence d’affichage. Le rendu interpole les positions du personnage et de la caméra entre les pas de simulation. La caméra anticipe la course, ralentit progressivement et reste à l’intérieur du niveau.

**Trois véritables images indépendantes** composent l’arrière-plan :

| Plan | Contenu | Déplacement par rapport à la caméra |
| --- | --- | --- |
| Lointain | Ciel, pyramides et horizon | 0,08 × |
| Intermédiaire | Sphinx et temple | 0,24 × |
| Proche | Ruines et palmiers | 0,48 × |

Les trois positions proviennent de la même caméra interpolée, au même instant de rendu. Chaque position absolue est arrondie une seule fois au **pixel Full HD** le plus proche : aucune accumulation de petits déplacements susceptible de perdre des fractions de pixel. Les deux plans transparents se répètent sur une largeur entière, sans trou aux raccords. Le terrain jouable utilise sa propre caméra arrondie une seule fois, commune à tous ses objets fixes. Les unités de physique et les proportions du niveau sont conservées ; la projection vers les pixels Full HD se fait directement pour chaque objet.

La boucle utilise une horloge monotone haute précision. **Aucune limite de 240 FPS ne s’ajoute à la VSync.** Sous Windows, le jeu privilégie Direct3D 11, puis le choix automatique SDL, puis l’affichage logiciel si nécessaire. Il demande la VSync lorsque l’option est activée dans la configuration, et vérifie le drapeau de présentation synchronisée du moteur SDL actif. Désactiver la VSync recrée l’affichage avec `vsync=0` si possible ; la physique reste à 120 Hz, et la cadence d’images est alors limitée par la temporisation logicielle à la fréquence du moniteur. La fréquence est lue sur le moniteur contenant la fenêtre ; elle est relue lors des déplacements et des bascules plein écran. Sans VSync disponible, une temporisation par échéances absolues suit la fréquence détectée, ou 60 Hz si elle est inconnue, sans rafales de rattrapage après un retard.

**Rendu GPU natif 1 920 × 1 080** : les trois plans, le terrain, les sprites, les formes et les textes sont composés dans une texture cible Full HD sur le GPU. Les textures sont chargées en mémoire graphique et réutilisées. Les formes courbes sont rasterisées une fois puis mises en cache ; les rectangles sont dessinés directement par le moteur. Le jeu ne redessine pas une image 720p sur le CPU pour l’agrandir, et ne transfère pas une image complète du CPU au GPU à chaque rafraîchissement. La présentation effectue une copie GPU de la cible Full HD vers l’écran, puis un seul échange synchronisé. La lecture des pixels vers le CPU est réservée aux captures explicitement demandées. Un rendu CPU Full HD reste disponible si le moteur accéléré ne peut pas être créé.

**Pixel-perfect** : les coordonnées et rectangles de destination sont entiers dans la cible Full HD. Les textes sont rasterisés à la taille Full HD et les poses du héros sont préparées à cette définition à partir de l’atlas original. Sur un écran 1 920 × 1 080, la présentation est exactement **1:1**, sans les anciennes bandes internes du rendu 720p. Sur un écran 3 840 × 2 160, elle est agrandie exactement **×2 par le GPU**, au plus proche. Sur les formats non multiples, l’image reste centrée avec des bandes pour conserver les pixels et les proportions. La taille minimale de fenêtre est 1 920 × 1 080 lorsque SDL permet de la fixer ; une sortie plus petite peut rogner l’image.

F3 indique les FPS mesurés, le 95e percentile des intervalles entre présentations, la fréquence détectée, le moteur, l’état déclaré par SDL de la VSync, la composition GPU ou le repli CPU, ainsi que le nombre de textures en cache. Ce drapeau confirme l’acceptation de la demande par SDL ; il ne mesure pas physiquement le balayage de l’écran. Une cadence parfaite sans aucune image retardée ne peut pas être garantie face à une surcharge, au pilote ou au compositeur Windows, notamment en fenêtre ou sur un autre moniteur. Les pixels des plans lents se déplacent naturellement moins souvent que ceux des plans proches. La perte de focus met automatiquement la partie en pause.

F11 conserve le moteur de rendu existant pendant la bascule. Si le pilote refuse cette opération, le jeu recrée proprement l’affichage et peut utiliser un mode logiciel de secours. Si aucun mode plein écran n’est accepté, il revient en fenêtre.

Avant la première image jouable, le jeu prépare aussi hors écran l’accueil, le HUD, l’aide et la pause, toutes les valeurs du compteur d’éclats, les avertissements de la jauge, les ombres et les formes courantes des particules. Ces préparations ne font pas avancer la simulation, ne présentent aucune image à l’écran et ne lisent pas les pixels GPU. Elles sont réappliquées après une recréation du moteur de rendu. Un ramasse-miettes est exécuté une fois après le chargement ; il reste actif normalement pendant le jeu.

Le panorama et les textures sont préchargés avant la partie. Les textures sont également utilisées une fois dans la cible GPU hors écran pour préparer leur première apparition, sans présentation parasite ni lecture de pixels vers le CPU. Les sons sont synthétisés localement, sans téléchargement. Il n’y a aucune dépendance réseau pendant le jeu.

La descente volontaire est montrée dans [cet aperçu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-drop-demo.mp4), régénérable avec `python tools/preview_drop.py`. Les dessins et leur prompt sont conservés dans [assets/HERO-DROP-PROMPT.md](../assets/HERO-DROP-PROMPT.md).

## Vérification

`python -m unittest discover -s tests -v`

Les tests couvrent la physique, la collecte, les ennemis, les reprises, la victoire, les manettes, le plein écran et ses replis, les rapports de parallaxe, l’absence de dérive et de trous de raccord, l’interpolation commune, les coordonnées Full HD, la transparence des plans, l’agrandissement entier et la cadence à 60/75/120/144/165/240/360 Hz sans double limiteur. Ils vérifient aussi la réutilisation et le préchauffage hors écran des textures, l’absence de transfert d’image complète ou de lecture GPU dans la boucle de composition, le cycle complet de 24 poses à 60 Hz, la phase indépendante de la cadence de simulation, les transitions aériennes et les ancrages des sprites. La jauge solaire est vérifiée pour la consommation indépendante de la cadence, le coût unique du tir, les réserves insuffisantes, la recharge, la fluidité de la barre, la pause et les commandes de réveil. Pour les crocodiles : patrouille, déclenchement, charge engagée, limites de sol, récupération, collision continue, saut, protection de réapparition, placements, retournement stationnaire, abandon d’une attaque devenue hors de portée, contact pendant la rotation, combustion biologique, cendres persistantes et 56 poses graphiques.

`python tools/profile_startup.py --output output/startup-profile.json` mesure les toutes premières images, sans retirer une période de chauffe. Le rapport distingue mise à jour, composition, présentation synchronisée, créations de textes, formes et transferts de textures ; il compare le premier parcours à une reprise identique. Les mesures de présentation dépendent aussi du système et ne constituent pas une mesure physique du balayage.

`python tools/verify_display.py` ouvre une vraie fenêtre, mesure le défilement en fenêtre, en plein écran et après retour en fenêtre, puis vérifie dix bascules. Échap permet d’interrompre la vérification. Les mesures sont enregistrées dans `output/fullhd-gpu-timing.json`. Le test rapporte aussi les images dont l’intervalle dépasse 1,5 fois la période de l’écran ; il ne masque pas les retards de présentation.

Un essai distinct du démarrage plein écran sur l’écran principal à 60 Hz, avec F3 activé, est enregistré dans `output/fullhd-fullscreen-timing.json` : **59,97 FPS, médiane 16,71 ms, P95 17,72 ms et aucune image au-delà de 25 ms sur 359 intervalles mesurés**. La préparation CPU médiane est de 2,67 ms. Ces chiffres décrivent cette séquence, et ne garantissent pas la même cadence pour tous les moniteurs ou toutes les charges système. La recréation du moteur GPU et le repli après refus du moteur accéléré ont aussi été vérifiés dans une vraie fenêtre.

Pour une capture sans fenêtre : `python -m jumpingjack --headless --play --frames 10 --screenshot capture.png`.

## Assets et références

La musique **JumpingJack – The Lone Flyer**, créée avec Suno et fournie pour le projet, commence pendant le chargement avec un fondu de 1,2 seconde et accompagne les menus et la pause. Elle se poursuit entre les pages, s'efface sur 2 secondes au lancement du jeu et reprend à la même position au retour. Dans la configuration, **Effets sonores** et **Musique des menus** ont chacun un volume mémorisé de 0 à 100 %, réglable avec gauche/droite ; Entrée/A coupe ou rétablit le son. La source reste intacte ; l'adaptation et sa reconstruction sont documentées dans [assets/audio/README.md](../assets/audio/README.md).

Les vidéos et illustrations de référence fournies restent locales et ne sont pas distribuées dans le dépôt. Elles ne sont pas nécessaires au lancement. Les images du jeu et leurs sources générées sont enregistrées dans `assets/`. Les prompts et leur provenance figurent dans [assets/PROMPTS.md](../assets/PROMPTS.md), [assets/PARALLAX-PROMPTS.md](../assets/PARALLAX-PROMPTS.md), [assets/HERO-ANIMATION-PROMPTS.md](../assets/HERO-ANIMATION-PROMPTS.md), [assets/CROCODILE-PROMPTS.md](../assets/CROCODILE-PROMPTS.md) et [assets/HERO-TURN-PROMPTS.md](../assets/HERO-TURN-PROMPTS.md).

Références techniques : [Pygame — affichage et VSync](https://www.pygame.org/docs/ref/display.html), [Pygame 2.6.1 — textures et cibles du moteur SDL2](https://github.com/pygame/pygame/blob/2.6.1/src_c/cython/pygame/_sdl2/video.pyx), [SDL — indicateurs du moteur de rendu](https://wiki.libsdl.org/SDL2/SDL_RendererFlags), [SDL — fréquence du moniteur](https://wiki.libsdl.org/SDL2/SDL_GetCurrentDisplayMode).

Les scarabées utilisent désormais les animations robotiques décrites ci-dessus. Le parcours sert de base pour régler ensemble le ressenti des sauts, la vitesse et la caméra avant de développer d’autres niveaux.

Les 21 tests des Exécuteurs couvrent les angles de tir, la visibilité, les collisions continues, les obstacles, la posture accroupie, la perte de vie avec vibration, la pause, les sauvegardes et la conservation des ennemis détruits. La galerie native est vérifiée sous Direct3D 11, avec 24 poses de marche, les orientations de 0 à 90 degrés, le retournement et aucun nouveau transfert de texture pendant le rendu.

Les sauvegardes sont vérifiées sur les cinq cases, sur les douze niveaux, pendant une chute de plateforme, un tir et la pose assise ; les tests couvrent aussi les ennemis éliminés, les fichiers invalides, l’échec du remplacement atomique, l’annulation d’un écrasement et la consommation de la validation au chargement.
