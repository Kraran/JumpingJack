# JumpingJack 0.9.1

Cette version regroupe les commandes temporelles, le préréglage RetroBat et l’optimisation du chargement. Le numéro est commun à `jumpingjack/version.py`, `pyproject.toml`, l’écran de chargement, **À propos** et les métadonnées Windows produites par la compilation.

## Nouveautés

- [Rewind et avance rapide](time-control.md) : quinze secondes d’historique, vitesse ×3 et exclusion des High Scores persistante, indépendante par joueur.
- [Préréglage RetroBat](retrobat-controls.md) : activation volontaire, HOTKEY et combinaisons configurables, raccourcis clavier, cases de sauvegarde communes et confirmations.
- [Chargement optimisé](loading-optimization.md) : décodage anticipé borné, opérations graphiques sur le fil principal, images identiques et préchauffage GPU conservé.

## Vérifications

Les contrôles locaux couvrent 171 tests ciblés : chargement et annulation, introduction, bezels, animations, Sobek, commandes RetroBat, Rewind, effets et démonstration. Les données de test sont temporaires. La suite complète est exécutée par GitHub Actions sur Windows avec Python 3.13 et sur Ubuntu avec Python 3.10 et 3.13, en processus isolés et quatre groupes par configuration.

La comparaison des 228 images anticipées conserve les pixels RGBA, dimensions, masques, alpha et couleurs transparentes. Onze captures Full HD du rendu GPU sont identiques : menu, cinq mondes et cinq boss. Les six images conservées pour la défaite de Sobek correspondent à leur préparation précédente. L’introduction complète a été vérifiée sur Direct3D11 : fin naturelle en 21,04 secondes, une texture vidéo, simulation inchangée et saut clavier/souris consommé.

Sur le poste de développement, le chargement GPU en fenêtre est passé de 47,71 à 34,11 secondes, hors introduction, sur des relances sans purge du cache Windows. Le résultat en plein écran est de 32,69 secondes. Ces mesures dépendent de la machine.

## Distribution

**Compiler.bat** prépare le dossier Windows autonome. L’archive doit être extraite en entier avant de lancer `JumpingJack.exe`. Les préférences, scores, sauvegardes et captures restent dans `data/`, à côté du jeu. Les données personnelles, références de travail et anciennes compilations ne sont pas publiées.

Les ressources et leurs fichiers sources sont conservés. Les affectations existantes ne sont pas remplacées automatiquement : choisir **Configuration → Commandes → Profil RetroBat → Appliquer** pour adopter le nouveau préréglage.
