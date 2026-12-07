# Chargement : mesures et optimisations du 7 décembre 2026

Mesures sur le poste Windows actuel, avec le rendu GPU Direct3D et des préférences, scores et sauvegardes temporaires. Le temps va du début de construction du jeu jusqu’à son état prêt, **hors lecture de l’introduction vidéo**. Le cache de fichiers de Windows n’a pas été purgé : ce sont des relances, pas des mesures de démarrage à froid du système.

| Mesure | Temps |
| --- | ---: |
| Avant, fenêtre, sans profileur | 47,71 s |
| Après, fenêtre, version finale | 34,11 s |
| Après, plein écran, version finale | 32,69 s |

Le gain mesuré dans le même mode fenêtre est de **13,60 secondes, soit environ 28,5 %**. Les durées varient selon le poste et son activité. Un premier essai intermédiaire sans le plafond mémoire final avait donné 32,17 secondes ; il n’est pas utilisé pour calculer le gain ci-dessus.

## Changements

- Les images sont décodées par au plus quatre lecteurs, pendant que le fil principal prépare les ressources précédentes. Les conversions de surface, les transformations et toutes les opérations GPU restent sur le fil principal.
- La file anticipée contient au plus six images et vise un maximum de **192 Mio de pixels RGBA estimés**. Un atlas qui dépasse ce budget peut être décodé seul. Cette limite concerne la file, pas la mémoire totale du jeu. Tous les lecteurs sont arrêtés et leurs résultats inutilisés libérés avant de quitter le chargement ou de fermer SDL.
- Les rafraîchissements successifs du même libellé de chargement sont limités à 20 par seconde. Les changements d’étape et les 100 % sont affichés immédiatement. Les événements de fermeture et Échap sont toujours contrôlés, même lorsqu’aucune nouvelle image de progression n’est présentée.
- Sobek ne prépare plus deux anciens atlas de 36 poses : le combat utilise déjà son atlas animé actuel. Les six images de sa défaite sont toujours préparées avec le même découpage et le même redimensionnement. Cela retire environ 71 Mio d’atlas CPU inutilisés, sans supprimer les fichiers sources.

Il n’y a pas de cache disque supplémentaire, de nouvelle dépendance, de réduction de résolution ou de préparation reportée au rendu en jeu. Les ressources et leur préchauffage GPU restent prêts avant le jeu. La vidéo, sa musique, les commandes, les modes de jeu et les données du joueur sont conservés.

## Vérifications

- Comparaison des **228 images** du plan : pixels RGBA, dimensions, masques de format, alpha global et couleur transparente identiques au chargement direct de Pygame.
- **11 captures Full HD du vrai rendu GPU identiques pixel par pixel** : menu, un niveau de chacun des cinq mondes et les cinq boss.
- Les six images de défaite de Sobek correspondent exactement à leur préparation précédente.
- **171 tests ciblés réussis** : chargement, annulation, bezels, introduction, animations, Sobek, Rewind, commandes RetroBat et effets. Les tests qui importent `tests/support.py` doivent être lancés par découverte ou avec `tests/` dans le chemin de recherche Python.
- Introduction complète vérifiée sur le GPU : fin naturelle en 21,04 secondes, une seule texture vidéo, simulation inchangée et saut clavier/souris consommé en moins de 0,5 seconde.
- Les rapports, profils et captures de cette intervention restent dans `build/loading-optimization/` et les journaux dans `build/loading-*.log`.

## Reproduire et maintenir

```powershell
python tools/benchmark_loading.py build/loading-check/windowed.json
python tools/benchmark_loading.py build/loading-check/fullscreen.json --fullscreen
python tools/benchmark_loading.py build/loading-check/sequential.json --no-prefetch
python tools/benchmark_loading.py build/loading-check/profile.json --profile build/loading-check/startup.prof
python tools/verify_startup_intro.py --output build/loading-check/intro
```

Le plan `assets/startup-images.json` est une anticipation de l’ordre des lectures, pas une liste des seuls fichiers autorisés. Une ressource absente du plan, un plan absent/invalide, un objet fichier ou un indice de format continue à utiliser la lecture habituelle de Pygame. Un fichier demandé qui ne peut pas être décodé garde son erreur de chargement habituelle.

Après une modification des ressources ou de leur ordre de chargement, le plan peut être régénéré explicitement :

```powershell
python tools/benchmark_loading.py build/loading-check/new-plan.json --no-prefetch --write-image-plan
```
