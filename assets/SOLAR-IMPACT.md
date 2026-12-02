# Contact du rayon solaire avec les solides

`solar_impact.py` prépare un atlas de 48 images à 120 images/s, puis sa version
miroir. Ce sont deux textures résidentes de 3072 × 3072 pixels, ajoutées au
préchargement dans `main.py`. Les filaments, le point chaud et les étincelles
sont dessinés une fois pendant la préparation, jamais pendant la partie.

La terminaison lumineuse apporte un court canal dense jusqu'au pixel de
contact : la coupure du plasma ne laisse plus une extrémité atténuée sans
liaison visuelle avec l'obstacle. Un flash initial plus large et une demi-onde
lumineuse marquent l'explosion. Une première gerbe de 48 étincelles est suivie
de six salves de 20 : 168 étincelles au total, plus rapides, avec des traînées
plus longues, un halo et une tête blanche pour les plus chaudes. Elles partent
majoritairement vers le côté libre, avec gravité et extinction progressive.
Un quart des étincelles passe devant la surface de la plateforme, donnant
de la profondeur à l'explosion et supprimant la limite verticale artificielle
au contact. Le tir vers la gauche utilise l'atlas miroir. Le cadre de
512 × 384 réserve 168 pixels devant le contact pour éviter de couper cette
projection au bord de la texture. Le rayon et ses dégâts restent bloqués.

## Direction C — arcs de surface

La proposition C de `output/concepts/solar-endpoint/` est intégrée dans l'atlas.
Cinq ramifications blanc-or partent du contact et se divisent en petits arcs
sur la face visible de l'obstacle, jusqu'à environ 80 unités de jeu du point
d'impact. Leurs tracés irréguliers ondulent de façon continue et leur lumière
s'atténue vers les extrémités. Ils apparaissent rapidement à l'arrivée du rayon
puis s'éteignent avec le plasma. Ce prolongement lumineux en avant du contact
casse la terminaison rectiligne du rayon ; il ne prolonge pas sa zone de dégâts.
La gerbe de 168 étincelles reste identique. Les tracés et leurs versions miroir
sont préparés au chargement dans les mêmes deux textures, sans travail de
dessin supplémentaire pendant le jeu.

Le point de contact est recherché sur le solide qui arrête le rayon. Si le
rayon frôle un bord, le point est placé sur ce bord, plutôt qu'au centre du
rayon dans le vide. Pour les dunes, il repose sur le profil réel du terrain.
L'effet commence lorsque le front du plasma atteint la surface, en utilisant
la même vitesse et la même conversion source/atlas. Les tirs libres ne
produisent aucune étincelle. Le contact fonctionne aussi à portée maximale.

Les dommages, la portée, le coût en énergie et la géométrie de blocage restent
inchangés. La lumière sur la surface ne permet pas de toucher un ennemi derrière.
L'animation utilise le temps interpolé du rayon ; elle se fige avec la pause et
disparaît avec le rayon lorsqu'il est annulé. La translation verticale de la
tour et la caméra horizontale déplacent le point d'impact avec son obstacle.

Contrôles : `tests/test_solar_impact.py` et les suites solar/plasma, accroupissement,
dunes et audio spatial. `tools/preview_solar_impact.py` capture quatre scènes
GPU, avec tir vers la droite, vers la gauche, contact rasant et pilier du 16.
Les scènes utilisent des réglages, sauvegardes et scores temporaires.
Résultat : `output/solar-impact-validation.json` ; vidéo :
`output/solar-impact/solar-impact.mp4`.
