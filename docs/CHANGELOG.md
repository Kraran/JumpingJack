# Historique des versions

## 0.9.1 — 7 décembre 2026

- Rewind sur quinze secondes et avance rapide ×3, avec raccourcis Guide + croix gauche/droite. Toute utilisation exclut la partie des High Scores ; cet état suit les sauvegardes et reste indépendant par joueur en hot seat.
- Préréglage RetroBat activable dans Configuration Commandes, sans application automatique aux affectations existantes. HOTKEY, combinaisons manette et clavier configurables dans quatre onglets.
- Sauvegarde et chargement rapides sur les cinq cases existantes, sélection commune mémorisée, confirmations avant écrasement ou remplacement de la partie, sortie par maintien.
- Raccourcis prioritaires sur les boutons ordinaires ; relâcher Guide ne déclenche pas l’action du bouton encore tenu. Les fonctions de jeu, les commandes historiques et les parcours indépendants sont conservés.
- Chargement optimisé par lecture anticipée bornée des images, limitation des rafraîchissements redondants et préparation des seules poses utiles de l’ancien atlas de Sobek. Mesure GPU sur le poste de développement : 47,71 → 34,11 secondes en fenêtre, hors introduction ; 228 images et 11 captures de référence identiques.
- Nouveaux textes traduits dans les vingt langues. Introduction vidéo, bezels, ressources, animations, sons et sauvegardes actuelles conservés.

## 0.9.0

- Campagne de vingt niveaux dans cinq mondes : Gizeh, Athènes, Neuschwanstein, New York et Hollywood.
- Cinq boss aux arènes fixes : Sobek, Arès, Lohengrin, M-16 et Pyroclaste. Gardes haute/basse, ressources renouvelables, invocations et effets de défaite propres à chaque rencontre.
- Commandes clavier et manette configurables, gestion des conflits, commandes alternatives et restauration des valeurs par défaut.
- Aide illustrée : mécanismes, énergie, vies, boss, barème et cycles.
- Démonstration après douze secondes d’inactivité, tirage parmi vingt niveaux et cinq boss, fondus au noir et transitions sonores.
- Multiplication des nouveaux gains de score par le numéro de cycle, sans modifier les points déjà obtenus.
- Introduction vidéo avec The Lone Flyer, cinq bezels, décors et objets destructibles propres aux mondes.
- Améliorations des animations, collisions, ombres, impacts et bruitages positionnels.
- Traductions des nouvelles interfaces complétées pour les vingt langues disponibles, y compris les explications de l’aide et les commandes réaffectées.
- Sauvegardes, reprises après mort et parcours indépendants à deux joueurs conservés.

La version est définie dans `jumpingjack/version.py` et affichée au chargement ainsi que dans **À propos**. Les préférences, sauvegardes, scores personnels et références de travail ne font pas partie de la publication.
