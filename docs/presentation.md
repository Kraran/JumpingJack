# Présentation de la version 1.0.1

Version actuelle : **1.0.1**. Le numéro est défini dans `jumpingjack/version.py` et affiché au **chargement** et dans **À propos**.

Cette version ajoute les bilans avant les boss, les statistiques cumulées de chaque monde et le Triomphe du Soleil à la fin de chaque cycle. La campagne, les commandes temporelles, le préréglage RetroBat et les autres fonctionnalités sont conservés. [Nouveautés](CHANGELOG.md) · [Contrôles de publication](RELEASE-1.0.1.md).

Le [Rewind et l’avance rapide](time-control.md) excluent la partie des High Scores dès leur utilisation. Le [profil RetroBat](retrobat-controls.md) s’active dans Configuration Commandes. Les gains mesurés et les comparaisons d’images figurent dans le [rapport de chargement](loading-optimization.md).

L’entrée **Aide**, accessible depuis le menu principal et la pause, présente cinq rubriques : commandes, énergie et vies, boss, score illustré par les sprites du jeu, puis parties et cycles. La lecture suspend la simulation et ne déclenche pas la démonstration automatique. Les miniatures et les pages sont préparées au chargement.

À la fin de chaque niveau, un bilan présente les objets ramassés, ennemis vaincus, vies, durée et points. Les niveaux 04, 08, 12, 16 et 20 proposent ce bilan avant leur boss ; la victoire sur le boss résume les quatre niveaux et le combat. Après le monde 5, le Triomphe du Soleil présente les totaux du cycle. **Continuer** lance la suite ; **Sauvegarder** ouvre les cinq cases. Le chargement reprend à l’étape suivante sans répéter les gains. La pause permet de charger une partie avec confirmation. Les deux parcours du hot seat restent indépendants et sont enregistrés ensemble. [Bilans et sauvegardes](level-results.md).

Le chargement présente les cinq mondes, puis une introduction vidéo de 21 secondes précède le menu. Un clic, une touche ou un bouton de manette permet de la passer. Elle respecte le volume de musique et n’est pas rejouée en revenant au menu. [Ressources et fonctionnement](../assets/intro/README.md).

L'équilibrage prévoit **cinq mondes de quatre niveaux**. Les vingt niveaux disposent de poursuites et de délais d’attaque progressifs, jusqu’à la cible finale d’Hollywood. Les paramètres, l'audit des franchissements et les règles de conservation des sauvegardes sont détaillés dans [BALANCING.md](BALANCING.md).

Après le niveau 20, la même partie reprend au niveau 01 : les ennemis et leurs tirs vont à **×2 au deuxième cycle, ×3 au troisième**, et ainsi de suite, jusqu’à **×10**. **Tous les gains de score suivent aussi ce multiplicateur**, y compris les objets, ennemis, médaillons et bonus de fin de niveau : barème du cycle 1 × numéro du cycle. Les points déjà acquis, les vies restantes et les codes sont conservés ; le numéro de cycle apparaît sur le HUD et suit les sauvegardes ainsi que chaque joueur en hot seat. Valider le Game Over termine la partie ; avant validation, l’historique disponible peut encore être rembobiné. [Règles des cycles](CAMPAIGN-CYCLES.md).

Jeu de plateforme développé en Python / Pygame. Le déplacement s’inspire du grand saut et du contrôle aérien de Mighty Bomb Jack ; la caméra amortie et le défilement continu recherchent la souplesse de Hollow Knight. Le jeu propose sa propre physique, sans prétendre reproduire exactement celle des références.

![Le héros dans le désert égyptien](images/readme/hero-animation-game.png)
