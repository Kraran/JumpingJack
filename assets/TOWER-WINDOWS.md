# Fenêtres de la tour new-yorkaise — niveau 16

`new-york-tower-view-v1.png` est un panorama original de Manhattan au crépuscule,
généré pour cette ascension : ciel, silhouette urbaine puis quartiers et toits
vus en plongée. Il ne contient aucun encadrement intérieur.

`tower_windows.py` prépare au chargement une texture opaque de 1920 × 2560,
sans étirer les proportions, avec un léger voile bleu-violet pour garder une
bonne lisibilité du jeu. La texture fait partie des ressources préchargées.

La paroi défile verticalement à 0,24 de la caméra, la ville à 0,06. Tous les
carreaux voient le même plan extérieur continu. Les découpes suivent les vitres
des grandes baies rectangulaires, des baies à couronnement Art déco et des deux
petites fenêtres métalliques, ainsi que leur variante inversée. Les portes
pleines restent opaques. Les montants et les traverses peints sont conservés.

Les vitres se trouvent hors des bandes de raccord de 160 pixels des six
registres : le fondu des murs n'est donc pas perturbé. Le panorama couvre
l'ensemble du trajet sans répétition verticale ; remonter ou redescendre donne
exactement la même phase. L'ouverture du toit est dessinée ensuite et garde
son raccord à la hauteur réelle du sommet.

En jeu, seules des régions de la texture résidente sont dessinées : aucun
chargement, redimensionnement ou création de surface/texture.

Vérification : `tests/test_tower_windows.py` contrôle le confinement aux vitres,
la différence de vitesse, toute l'amplitude de caméra, le retour arrière et
l'absence d'allocations d'images. `tools/preview_tower_windows.py --video`
capture trois ascensions courtes avec la physique réelle et protection contre
les ennemis. Les réglages, sauvegardes et scores de cette prévisualisation sont
temporaires ; elle ne constitue pas un parcours complet de combat.
