# Vol, énergie et réceptions

Les 39 effets mono PCM 16 bits à 44,1 kHz sont synthétisés hors jeu avec NumPy.
Depuis la racine du dépôt, `python tools/prepare_movement_audio.py` régénère les WAV
et la démonstration `output/movement-demo.wav`. Seul l'extrait est amplifié (× 2,8).

| Début | Effet |
|---|---|
| 0 s | Épuisement en vol |
| 1 s | Tir sans énergie |
| 2 s | Rayon de nouveau disponible, sans le son du cristal |
| 3 s | Sable |
| 5 s | Pierre |
| 7 s | Marbre |
| 9 s | Bois |
| 11 s | Béton |
| 13 s | Métal |

Chaque surface présente trois impacts de force croissante. En jeu, deux prises
alternent et le choix de l'intensité suit l'animation de réception. Un contact
plané conserve la prise légère. Les déplacements verticaux de moins de 12 pixels
hors vol restent silencieux pour éviter les bruits parasites sur les raccords du sol.
