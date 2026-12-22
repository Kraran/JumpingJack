# Menus et découvertes

Les dix sons sont synthétisés avec NumPy par `python tools/prepare_feedback_audio.py`.
Le jeu charge les WAV mono 16 bits à 44,1 kHz. La démonstration
`output/feedback-demo.wav` est amplifiée × 2,5.

| Début | Effet |
|---|---|
| 0 s | Médaille de score Vétéran |
| 1 s | Novice |
| 2 s | Normal |
| 3 s | Vétéran |
| 4 s | Déplacement du curseur sur le clavier |
| 5 s | Frappe |
| 6 s | Effacement |
| 7 s | Validation du nom |
| 8 s | Découverte d'un passage secret |
| 9,13 s | Nouveau record de temps |

Les trois hauteurs de clic, d'impact au plafond et de réception sont préparées
au chargement. Le choix au moment de la lecture utilise son propre générateur
aléatoire pour préserver le déroulement de la partie.
