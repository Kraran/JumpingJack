# Objets cassables des parcours secrets

| Parcours | Objet | Ressource | Quantité |
|---|---|---|---|
| Olympe | Amphore d’ambroisie | `amphora` | 12 |
| Hadès | Reliquaire des âmes | `reliquary` | 6, 6, 5, 5 |
| Égouts de New York | Réservoir sous pression | `tank` | 6, 6, 6, 5 |

Les positions sont les couples centre et sol de `VASES` dans
`secret_olympus_level.py`, `hades_levels.py` et `sewer_levels.py`.
L’ordre fixe l’indice dans les sauvegardes. Ajouter les nouveaux emplacements
à la fin de chaque liste pour conserver les indices existants.
Une liste vide dans une ancienne sauvegarde laisse tous les objets intacts.

Le rayon solaire brise l’objet, crédite 10 points et incrémente le compteur
du bilan. L’obstacle solide mesure 38 × 64 unités. Les fragments sont décoratifs.

## Préparation

Les trois dessins transparents `*-v1.png` proviennent des modèles validés
créés avec imagegen. Lancer `python tools/prepare_secret_props.py` depuis
la racine avec NumPy et Pygame pour reconstruire les sprites de 57 × 96 pixels,
les atlas de 40 images sur 0,8 seconde et les trois WAV stéréo à 44,1 kHz.
Les effets visuels et sonores sont calculés hors jeu. Les atlas sont chargés
avec les ressources de la Grèce et de New York.

Les tests de `tests/test_secret_props.py` vérifient les appuis, les sauts
sans vol dans les deux sens, les distances aux patrouilles et aux objets
à collecter, les limites des images, le tir, les sons et les sauvegardes.
