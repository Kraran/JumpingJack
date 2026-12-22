# Requin robot volant de Malibu

Design retenu par Franck le 18/12/2026 : piste B « Chrome du bestiaire », argent poli et cyan comme la gyrosphère et le vautour. Les lumières passent à l'orange (œil jaune) du repérage à la fin de la charge.

- `shark-robot-cut-v1.png` : la photo fournie par Franck, détourée de son ciel (rembg), réduite à 696 px.
- `shark-robot-v1.png` conserve les six poses de référence du premier modèle.
- `python tools/prepare_shark_flight.py` prépare les deux planches utilisées à Malibu avec NumPy et Pillow. Pour chaque couleur, `shark-flight-v2.png` contient 40 poses de nage articulée et 30 vues du profil jusqu'à la face. Le jeu utilise la symétrie du requin pour terminer le virage. En patrouille, le requin fait face à la caméra au point où sa vitesse horizontale s'annule.
- `shark-jets-v2.png` contient 32 phases de poussée par couleur. Chaque réacteur a son propre décalage temporel. La tuyère arrière suit la première articulation de la queue.
- `audio/shark-spool-v1.wav` (réacteurs qui montent pendant le piqué, annonce aussi une attaque par derrière) et `audio/shark-rush-v1.wav` (charge) : synthétisés par `python tools/prepare_shark_sound.py`.

Comportement (`jumpingjack/shark.py`) : patrouille haute en S au-dessus de la mer, piqué vers le couloir de Jack (sans danger, 600 px/s), repérage 0,42 s, charge horizontale à 820 px/s à 50 px au-dessus de ses pieds (s'accroupir ou sauter), freinage en U, réarmement 3 s. Une attaque sur deux arrive dans le dos de Jack. Un coup de rayon solaire le détruit : 400 points.

Placement : 3 requins à Malibu (`malibu_level.SHARKS`), et à partir du cycle 2 seulement (`CYCLE_SHARKS` des niveaux grecs) 2 au niveau 05 et 1 au début du niveau 08, où l'on voit la mer. Les sprites sont chargés avec le socle commun, pas avec un monde.

## Prompt pour une future planche animée

Use case: stylized-concept. Asset type: 6 COLUMN by 4 ROW animation sprite sheet, 24 frames, 1536x1024, TRUE transparent background. Reference: the approved robot shark (polished silver chrome armor plates, exposed black turbine ribs mid-body, cyan luminous circuit lines on head, flank and dorsal fin, small red eye, open jaw with steel teeth, two rear blue-cyan jet nozzles), side view facing right. Animate a smooth swimming flight cycle: the tail fin and rear body sway gently up and down, pectoral fins flex slightly, jaw opens and closes once, jets flicker. Same scale, same body axis and pivot in every cell, warm sunset light from upper left. No text, no ground, no shadow, no checkerboard.
