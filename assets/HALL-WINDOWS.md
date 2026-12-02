# Baies du hall — niveau 15

Les deux couches d’équipements techniques et leurs soubassements superposés au hall ont été retirés. Le mur, ses colonnes, les ascenseurs et les encadrements restent dans le panorama architectural à 0,08. Manhattan se déplace à 0,025 derrière les vitres ; les plateformes et le sol restent à 1,00.

`hall_windows.py` prépare une vue extérieure de 2 800 × 1 080 pixels depuis `new-york-rooftop-v1.png`, avec une teinte de vitrage adaptée au hall. Les intérieurs des 36 carreaux sont décrits dans les coordonnées de `new-york-hall-v1.png` (2 172 × 724), puis convertis au format natif du panorama. Les montants, traverses, rivets et murs gardent leurs pixels d’origine et leur déplacement commun.

Le rendu du panorama architectural précède celui de la vue extérieure, limitée aux rectangles des vitrages. Les deux déplacements sont calculés depuis la position absolue de la caméra ; revenir en arrière retrouve la même vue. Les découpes sont limitées au champ visible et à la texture extérieure, sans création d’image, mise à l’échelle ni nouveau transfert GPU pendant le scrolling. La texture est enregistrée dans les images préchargées de `NewYorkArt`.

Les autres niveaux, les plateformes, collisions, checkpoints, ennemis et l’entrée animée 14→15 conservent leurs règles.

## Contrôle

```powershell
python tools/preview_hall_windows.py --video
python -m unittest discover -s tests -p test_hall_windows.py -v
```

- Comparaisons avant/après : `output/hall-windows/`.
- Vidéo de déplacement aller/retour : `output/hall-windows/hall-windows-demo.mp4`, 6 secondes, 1 920 × 1 080 à 60 images/s.
- Rapport GPU : `output/hall-windows-validation.json`, 360 images Direct3D 11, aucun décès ni nouveau transfert de texture, 4 179 textures résidentes.
- Régression ciblée : 23 tests réussis dans `output/hall-windows-regression.log` (baies, monde New York et entrée de l’immeuble).

Les tests comparent les images pixel par pixel en dehors des vitrages, vérifient le mouvement différentiel sans déplacement des montants, les limites de toutes les découpes, le retour à la même position et le rendu sans création de surfaces. Les captures utilisent des réglages, scores et sauvegardes temporaires ; la vidéo protège le héros des ennemis et ne constitue pas une traversée complète de combat.
