# Niveau 13 — drapeau américain du pont

`bridge_flag.py` anime le tissu déjà peint dans `new-york-east-river-v1.png`, sans remplacer ni modifier cette ressource. Un masque distingue l’étoffe du ciel à droite du mât ; le ciel voisin restitue l’empreinte de l’ancien drapeau derrière les plis pour éviter une silhouette immobile en doublon. Le mât et son sommet restent ceux du panorama.

Une légère compression et des plis progressifs déforment les colonnes du tissu, avec amplitude nulle à l’attache et croissante vers le bord libre. Un ombrage discret souligne les plis. Les trente-six images de la boucle de 2,4 secondes sont préparées au chargement dans un seul atlas RGBA de 130×3 780 pixels, avec mélange entre images successives.

Le drapeau suit exactement le mât dans le plan 0,08 du panorama. Il utilise le temps interpolé du niveau, comme l’eau : phase figée en pause, conservée lors des sauvegardes et indépendante pour chaque parcours. Aucun nouveau champ de sauvegarde, ni chargement ou création d’image pendant le dessin.

```powershell
python -m unittest discover -s tests -p test_bridge_flag.py -v
python -m unittest discover -s tests -p test_east_river_water.py -v
python tools/preview_bridge_flag.py --video
```

Les tests contrôlent le mouvement du tissu, le mât et le pont fixes, le raccord de boucle, l’interpolation, le scrolling, le préchargement et la phase après pause/sauvegarde. La prévisualisation utilise une fenêtre cachée et ne touche pas les parties du joueur. Vidéo rapprochée : `output/bridge-flag-demo.mp4`. Rapport : `output/bridge-flag-validation.json`.

Résultat : quatre tests de drapeau et cinq tests d’eau/horloge réussis. L’aperçu Direct3D 11 contrôle 360 images sans nouveau transfert de texture ; les comparaisons confirment le mouvement du tissu et la stabilité du mât et du pont. Vidéo de six secondes à 60 images/s, sans audio.
