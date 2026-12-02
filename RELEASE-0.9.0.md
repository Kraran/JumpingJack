# JumpingJack 0.9.0 — contrôles de publication

La version courante est centralisée dans `version.py`. Le chargement et l’écran **À propos** utilisent cette valeur. Les cinq mondes, vingt niveaux et cinq boss font partie de cette publication.

## Code et commentaires

- Suite complète initiale : **1 090 tests réussis**, avant les retouches de traduction de cette publication.
- Contrôles complémentaires des interfaces, commandes, textes, préférences et préchauffage du rendu après ces retouches. La suite GitHub Actions contrôle ensuite l’intégralité du commit publié.
- Analyse syntaxique et compilation des modules Python, contrôle des images et des tailles de fichiers publiables. [Résultat statique](docs/validation/0.9.0/code.json).
- Dépendances de test corrigées dans GitHub Actions : installation de `requirements-dev.txt`, incluant NumPy et Pillow.
- Tests GitHub répartis en quatre groupes, avec un processus neuf par module : les ressources graphiques ne s’accumulent plus entre les modules sur les serveurs de test. Aucun test n’est retiré et le jeu n’est pas modifié par cette isolation.
- Références historiques de version précisées dans les notes de Sobek et chemin personnel retiré de l’outil de montage de l’introduction.
- Métadonnées graphiques préparées conservées sans transformation de fin de ligne : leurs empreintes restent vérifiables après clonage.

## Traductions et rendu

Les nouvelles pages **Aide**, **Commandes**, **À propos**, le barème et l’annonce du mode démonstration disposent de textes dans les **vingt langues** proposées. Le contrôle automatique vérifie les catalogues complets, les nombres du barème et la mise en page de l’aide ainsi que des fenêtres d’affectation.

Le rendu GPU vérifie les vingt langues, les cinq rubriques d’aide, les miniatures et les crédits. Aucun nouvel envoi de texture n’est constaté lors des affichages répétés après préparation. [Rapport GPU](docs/validation/0.9.0/interface.json).

![Commandes configurables](docs/images/0.9.0/commandes.png)

![Boss dans l’aide](docs/images/0.9.0/aide-boss.png)

![Les vingt langues](docs/images/0.9.0/langues.png)

## Niveaux et combats

L’audit de géométrie des vingt niveaux utilise la physique réelle et contrôle les points de reprise, les possibilités de franchissement et les accès aux médaillons. [Résultats](docs/validation/0.9.0/geometrie.json).

Les cinq arènes ont également été rendues sur GPU et parcourues par le pilote de démonstration avec les dégâts actifs. Ces essais sont distincts des vérifications de géométrie : ils ne constituent pas une preuve d’équilibrage humain. [Résultats des arènes](docs/validation/0.9.0/bosses.json).

![Les cinq boss en jeu](docs/images/0.9.0/boss.png)

## Données conservées localement

Les préférences, sauvegardes, scores personnels, captures utilisateur, références fournies et répertoires temporaires ne sont pas inclus dans la publication. Aucune ressource locale n’a été supprimée ni réinitialisée. Les sauvegardes de parties conservent leur format.

Pour lancer le jeu depuis les sources, installer `requirements.txt`, puis utiliser `Lancer.bat` ou `python main.py`. Pour les tests : `python -m pip install -r requirements-dev.txt`, puis `python tools/run_tests_isolated.py`. Chaque module utilise un processus neuf pour borner la mémoire des ressources graphiques.
