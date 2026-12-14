# Ambiance de la cascade secrète

`secret-cave-waterfall-v1.ogg` est un son original synthétisé par `tools/prepare_cave_water_sound.py`, sans enregistrement externe. Bruit d’eau filtré, fond doux et petites bulles ; boucle périodique de 6,4 secondes, mono 44,1 kHz pour le placement stéréo. Niveau moyen du fichier à −20 dBFS, crête à environ −10,4 dBFS. Vorbis qualité 3, environ 56 Kio.

La lecture utilise une voix normale de `SpatialAudio`, sans voler les canaux occupés. Une entrée progressive de 180 ms évite une attaque brusque. Le gain maximal vaut 0,22, avant le réglage de volume des bruitages et le panoramique stéréo. L’atténuation suit une courbe douce jusqu’au silence à 1 000 unités de distance horizontale apparente. La source suit la projection de la cascade sur son plan de parallaxe à 0,24, pour rester cohérente avec l’image.

Une seule boucle par partie active. Elle s’arrête hors du bonus, dans les menus, en pause, lorsque le son est coupé et pendant Rewind/Fast forward. Les réinitialisations et changements de joueur utilisent l’arrêt des voix existant. Aucun état audio ajouté aux sauvegardes ni à l’historique temporel.
