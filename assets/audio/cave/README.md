# Acoustique du temple et des galeries

Versions traitées de 20 bruitages pour le niveau 03 (temple et bonus) et le niveau 07 (galeries du marbre). Interactions du héros, objets, rayon, tirs et explosions des robots, hoplites et morts bénéficient du même effet ; la cascade du bonus conserve son ambiance traitée. Les originaux restent inchangés. Musique, sons des menus et bilan Game Over utilisent leur son normal.

`tools/prepare_cave_reverb.py` lit la banque réelle du jeu et prépare les fichiers Vorbis stéréo à l’avance. Le signal direct est conservé, avec de courtes réflexions à 37, 71, 113 et 173 ms, puis une traîne diffuse et assombrie de 0,72 seconde. Pas de mélange entre les canaux gauche et droit ; marge de crête à −1 dBFS avant encodage lorsque nécessaire. La cascade est traitée par convolution circulaire, pour garder exactement sa boucle de 6,4 secondes.

`manifest.json` conserve les empreintes des PCM sources, les durées, les crêtes et les tailles. Aucun traitement numérique ni construction de son pendant la lecture. `jumpingjack/cave_audio.py` charge les fichiers au démarrage ; `Game.sound` sélectionne la variante uniquement pendant le jeu aux niveaux 03 et 07, bonus compris. Les volumes des bruitages et les gains particuliers sont appliqués aux deux banques.

La traîne du rayon conserve son dernier panoramique quand son émission visuelle se termine ; les arrêts existants du mixeur restent effectifs pour la pause, le Rewind, les changements de joueur et la sortie. L’ambiance d’eau conserve son atténuation selon la distance.
