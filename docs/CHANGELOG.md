# Historique des versions

## 1.0.1 — 8 décembre 2026

- Bilan de niveau et sauvegarde avant chacun des cinq boss : niveaux 04, 08, 12, 16 et 20. Le bonus est attribué une seule fois.
- Après les boss, les bilans résument les quatre niveaux du monde et le combat : points, objets, ennemis, vies perdues et durée. Le message de sauvegarde garde une marge dans le panneau.
- Le Triomphe du Soleil conclut chaque cycle après le bilan du monde 5 : panorama des cinq mondes, soleil ailé, halo et poussières animés, statistiques du cycle et annonce du retour à Gizeh.
- Sauvegardes avant boss, après boss et après le Triomphe reprenant à l’étape suivante ; vies, énergie, score total et multiplicateur réel conservés, sans gain supplémentaire. Les nouveaux compteurs suivent les sauvegardes, le hot seat et le Rewind.
- Textes et marges des cadres vérifiés dans les vingt langues. Images, chiffres et effets préparés en amont ; rendu GPU contrôlé sans nouveaux transferts de textures pendant les animations.
- Préparation du cache de texte corrigée : les anciens écrans de victoire ne prennent plus la place des compteurs du HUD, y compris après un changement de langue.
- Sauvegardes existantes chargeables sans conversion ; un historique de monde ou de cycle absent n’est pas reconstitué.

## 1.0.0 — 7 décembre 2026

- Sauvegardes proposées uniquement dans le bilan de fin de niveau, après le boss lorsqu’il y en a un. Le chargement reprend au niveau suivant sans doubler les points ni le bonus.
- Deux présentations illustrées : tableau des trophées pour les niveaux ordinaires, scène de victoire et statistiques à droite après les cinq boss. Ornements, miniatures, chiffres dorés et palettes propres aux mondes sont préparés en amont.
- Bilan des vies, éclats, médaillons, ennemis vaincus, objets brisés, morts, durée et score. Les compteurs suivent les reprises, le hot seat et le Rewind.
- Décompte animé, premier appui pour l’achever, puis validation séparée ; prochaine destination et nouveau cycle affichés. Après sauvegarde, Continuer est sélectionné.
- Chargement accessible depuis la pause, avec confirmation avant remplacement de la partie. Retour revient à la pause et la démonstration automatique reste désactivée dans ces écrans.
- Correction du chargement à froid depuis l’accueil : l’introduction du monde est initialisée au démarrage et réinitialisée lors du chargement.
- Aide et bilans vérifiés dans les vingt langues, alias anglais corrigés et contrôle des paramètres de traduction ajouté à l’audit de publication. Commentaires et documentation actualisés.
- Sauvegardes actuelles, progression entre mondes, cycles, score, vies restantes, ressources, commandes et données privées préservés.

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
