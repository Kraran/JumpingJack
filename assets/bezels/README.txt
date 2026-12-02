JUMPINGJACK — BEZELS

Six atlas originaux générés avec imagegen à partir des concepts approuvés :
- egypt-v1.png : Les Portes d’Horus. Grès, colonnes de papyrus, Horus,
  disque solaire ailé, scarabées, reliefs et feuillage de palmier.
- greece-v1.png : Les Portes de l’Olympe. Marbre, colonnes doriques,
  méandres, lauriers, boucliers solaires de bronze et oliviers.
- solar-v1.png : L’Éclipse solaire (proposition C conservée). Pierre
  bleu-vert sombre, gravures solaires dorées et motifs de plumes discrets.
- bavaria-v1.png : Pierre et chêne (proposition A retenue). Pierre sculptée,
  montants en chêne aux feuilles et glands, ferronnerie et blasons au cygne.
  Source identique à output/concepts/bezel-bavaria-v1/A-pierre-et-chene-atlas.png.
  Les trois propositions et leurs prompts restent dans ce même dossier.
- new-york-v1.png : Empire Art déco (proposition A retenue). Calcaire clair,
  bronze, marbre noir et reliefs de gratte-ciel.
  Source identique à output/concepts/bezel-new-york-v1/A-empire-art-deco-atlas.png.
  Les trois propositions et leurs prompts restent dans ce même dossier.
- hollywood-v1.png : Âge d’or (proposition A retenue). Pierre ivoire,
  turquoise, laiton, palmes, pellicules et ampoules de cinéma.
  Source identique à output/concepts/bezel-hollywood-v1/A-age-d-or-atlas.png.
  Les trois propositions et leurs prompts restent dans ce même dossier.

Sources visuelles : assets/concepts/bezel-egypt-v2.png,
assets/concepts/bezel-greece-v2.png, assets/concepts/bezel-proposals-v1.png.
Noms du menu : Or d’Horus (Égypte), Marbre et lauriers (Grèce).
Les concepts restent intacts. Les atlas de production ne contiennent ni
texte, ni zone de jeu fictive, ni interface.

Chaque atlas est partagé en deux moitiés égales : panneau gauche puis droit.
Le bord intérieur de chaque panneau se trouve au centre de l’atlas. Le moteur
utilise une mise à l’échelle proportionnelle de type cover, puis recadre la
source sur chaque marge. Le bord intérieur est conservé ; le surplus est coupé
vers l’extérieur. Les marges hautes et basses utilisent des bandes du même atlas.
Les décors restent fixes et ne recouvrent aucun pixel de la zone de jeu.

Rendu : six textures GPU préchargées, sans lecture GPU pendant le jeu.
Le repli logiciel conserve un petit cache des recadrages par taille.
La définition et la mise à l’échelle entière existantes du jeu sont conservées.
Mode automatique : niveaux 1–4 égyptiens, 5–8 grecs, 9–12 Pierre et chêne,
13–16 Empire Art déco, 17–20 Âge d’or.
Menus de démarrage et Atlas : Éclipse solaire.
Pierre et chêne peut aussi être choisi manuellement pour tout le jeu.
Empire Art déco peut également être choisi manuellement pour tout le jeu.
Âge d’or peut également être choisi manuellement pour tout le jeu.
Le choix global est indépendant des fichiers de sauvegarde de partie.

Contrôles : Configuration / Cadre d’écran. Entrée/A/clic pour choisir ;
Échap/B pour revenir. Gauche/droite permet aussi de parcourir les choix.
Le mode Automatique est la valeur par défaut des anciennes préférences.

Vérification native : python tools/verify_bezels.py
Rapport actualisé : output/bezel-hollywood-validation.json

Intégration Âge d’or, 30 novembre 2026 : 56 tests ciblés réussis
(output/bezel-hollywood-tests.log). Contrôle Direct3D 11 sur cinq résolutions
et sept modes, plus le choix automatique des vingt niveaux : pixels du jeu
inchangés, aucun transfert supplémentaire de texture et souris correctement
alignée. Les neuf lignes du menu restent visibles. Captures :
output/bezel-hollywood-2560.png, output/bezel-hollywood-3840.png
et output/bezel-hollywood-selection-menu.png.

Intégration Empire Art déco, 30 novembre 2026 : 56 tests ciblés réussis
(output/bezel-new-york-tests.log). Contrôle Direct3D 11 sur cinq résolutions
et six modes, plus le choix automatique des vingt niveaux : pixels du jeu
inchangés, aucun transfert supplémentaire de texture et souris correctement
alignée. Les huit lignes du menu restent visibles. Captures :
output/bezel-new-york-2560.png, output/bezel-new-york-3840.png
et output/bezel-new-york-selection-menu.png.

Intégration Pierre et chêne, 30 novembre 2026 : 56 tests ciblés réussis
(output/bezel-bavaria-tests.log). Contrôle Direct3D 11 sur cinq résolutions
et cinq modes, plus le choix automatique des vingt niveaux : pixels de jeu
inchangés, aucun transfert de texture supplémentaire et coordonnées souris
correctes. Captures : output/bezel-bavaria-2560.png,
output/bezel-bavaria-3840.png et output/bezel-bavaria-selection-menu.png.
