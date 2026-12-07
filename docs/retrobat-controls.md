# Préréglage RetroBat

Dans **Configuration → Commandes**, choisir **Profil RetroBat**, puis **Appliquer**. Le jeu ne sélectionne jamais ce profil automatiquement lors du chargement d’une configuration existante. L’application du profil remplace les affectations après confirmation, sans changer les volumes, l’affichage ou la partie en cours. **Rétablir les commandes par défaut** retrouve les commandes historiques de JumpingJack.

Quatre onglets permettent ensuite de personnaliser chaque action : **Jeu**, **Menus**, **Raccourcis** et **RetroBat**. HOTKEY est réglé sur **Guide** à la manette et **Ctrl droit** au clavier. Les raccourcis clavier du profil sont des touches directes, sauf Ctrl + F12. Pour créer sa propre combinaison, maintenir HOTKEY puis presser le second bouton pendant la capture. Les combinaisons clavier avec Ctrl, Alt ou Shift sont également reconnues. Pour affecter une touche modificatrice seule, la presser puis la relâcher.

Les noms ci-dessous suivent les positions Xbox : A en bas, B à droite, X à gauche, Y en haut. Les manettes reconnues par SDL utilisent les mêmes positions logiques.

| Action | Manette | Clavier |
| --- | --- | --- |
| Navigation | Croix ou stick gauche | Flèches |
| Valider | A | X |
| Retour / annuler | B | Échap, Z ou W |
| Menu principal / pause | Start | Entrée |
| Pause / reprise | Guide + A | Échap, F1 ou P |
| Configuration | View ou Guide + B | Ctrl + F12 |
| Rubrique précédente / suivante | LB / RB | Page précédente / suivante |
| Rewind, maintenir | Guide + gauche | Retour arrière |
| Avance rapide ×3, maintenir | Guide + droite | L |
| Sauvegarder la case sélectionnée | Guide + X | F2 |
| Charger la case sélectionnée | Guide + Y | F4 |
| Case précédente / suivante | Guide + bas / haut | F6 / F7 |
| Capture d’écran | Guide + clic stick droit | F8 ou F12 |
| Plein écran | Guide + clic stick gauche | F11 |
| Couper / rétablir les effets sonores | Configuration | O |
| Quitter, maintenir 0,8 seconde | Guide + Start | Menu Quitter |

Le déplacement, le saut, le plané, l’accroupissement, la descente de plateforme et le tir gardent leurs affectations historiques. **Espace reste le saut et F reste le rayon solaire**. View ne redémarre plus le niveau et RB ne coupe plus le son dans ce profil. Le redémarrage reste accessible par R et le menu.

Start ouvre la pause depuis le jeu et reprend depuis la pause. Depuis les sous-menus, il revient au menu principal ou à la pause selon le contexte. Dans les écrans de fin, il continue la progression comme auparavant. Les écrans de passage de joueur et de voyage gardent leurs règles de validation.

LB/RB et Page précédente/suivante changent les rubriques de l’aide et les onglets des commandes. Dans les listes de langues, cadres et sauvegardes, ils avancent ou reculent de cinq entrées.

## Sauvegardes et protections

Les raccourcis utilisent les **cinq cases existantes**, avec une sélection commune pour sauvegarder et charger. **Sauvegarder fonctionne uniquement depuis le bilan de fin de niveau** ; le chargement reprend au niveau suivant. La sélection est conservée dans les préférences et apparaît brièvement à l’écran quand elle change. Une sauvegarde dans une case vide est immédiate ; une case occupée demande confirmation. Charger une case demande confirmation avant de remplacer la partie en cours. Annuler revient à l’écran précédent. Une case vide, corrompue ou un échec d’écriture ne détruit pas la partie active. [Bilan et sauvegardes](level-results.md).

En hot seat, une sauvegarde enregistre toujours les deux parcours. Le Rewind et l’avance rapide conservent leur exclusion des High Scores, indépendamment pour chaque joueur, sauvegarde/reprise comprise. Les autres raccourcis ne changent pas cette règle.

Les combinaisons ont priorité sur les boutons ordinaires et sont détectées sur une même manette : Guide d’une manette ne se combine pas avec une touche d’une autre. Relâcher seulement Guide ne transforme pas le bouton encore tenu en saut, tir, pause ou validation. La capture des affectations suspend les raccourcis, afin de pouvoir les modifier sans les déclencher.

Guide + Start sélectionne Quitter dans le menu et réutilise la barre de maintien existante. Relâcher, changer de sélection, perdre le focus ou débrancher la manette annule le maintien. Une sortie du processus rend la main au lanceur qui a démarré le jeu.

Ces conventions adaptent la [navigation RetroBat](https://wiki.retrobat.org/navigation/navigation-keys) et les [hotkeys RetroBat](https://wiki.retrobat.org/navigation/hotkeys) aux fonctions de JumpingJack. Les fonctions de disques, shaders, recherche de jeux ou traduction automatique ne sont pas ajoutées.
