# Mort par brûlure — son utilisateur

Source : `reference/audio/Brulure.m4a`, copie intacte du fichier fourni depuis Downloads. Le fichier original n'est pas modifié. Empreinte SHA-256 : `1648a109cc145ac2c1a4708c0ab5b1a6e553a74536f52e249b13cf20b2121953`.

Préparation reproductible : `python tools/prepare_fire_death_sound.py`. Réutilise la chaîne audio du projet : détection du silence initial (115 ms retirées), ajustement temporel à 1,6 s sans changement de hauteur (facteur 1,3043), filtrage 80 Hz / 9 kHz, réduction de 2 dB vers 250 Hz, présence +1,5 dB vers 2,5 kHz, compression douce 1,8:1, suppression de la composante continue, attaque de 6 ms et extinction de 120 ms. Pic du fichier Vorbis décodé : 0,387, sans saturation ; dernière crête : 0,0000061.

Master : `hero-fire-death-master-v1.wav`, PCM 24 bits, 48 kHz stéréo. Ressource préchargée : `hero-fire-death-v1.ogg`, 29 071 octets. Aucun décodage ni traitement audio dans la simulation. Démonstration : `output/hero-fire-death-demo-v1.mp3`. Rapport : `output/hero-fire-death-validation.json`.

`Game.kill_hero` déclenche une seule fois `fire_death` au début de toute mort de type `fire`, y compris les braseros des niveaux 03/04 et le contact avec Sobek. Le son reste centré sur le héros, respecte le volume et le mode muet existants. Une sauvegarde restaurée en cours d'animation ne relance pas le cri. La durée physique de la chute peut prolonger l'animation ; le cri n'est ni bouclé ni étiré pendant le jeu. Les autres causes de mort gardent leurs propres sons.
