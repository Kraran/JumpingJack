# Introduction de JumpingJack

Film de 21 secondes au lancement normal, après le chargement. Il est suivi de [La Fresque solaire](../ui/story/README.md), qui raconte les origines de Captain Solar, puis du menu principal. Un clic gauche, une touche ou un bouton de manette passe immédiatement le film ; une nouvelle action passe la Fresque. F12 conserve la capture d’écran ; la fermeture de la fenêtre quitte. Les entrées sont consommées, sans lancer une partie dans le menu. La vidéo et la Fresque ne sont rejouées ni au retour du jeu, ni dans la pause, ni par l’attract mode. Les lancements directs `--play`, `--level 17` et les captures automatisées `--frames` passent directement à leur destination.

Le volume de musique enregistré s’applique aussi au film. La musique du chargement est suspendue durant l’intro ; elle reprend avec un fondu au menu. Une perte de focus suspend le film et sa bande-son. Aucun état de partie, score ou sauvegarde n’est avancé.

## Ressources

- `opening-v1.mp4` : vidéo seule H.264, 1280 × 720, 24 images/seconde, 21 secondes. Adaptée du montage local `output/JumpingJack-Intro-v1.mp4`, lui-même issu des trois clips Imagine fournis par le propriétaire du projet.
- `opening-v1.ogg` : bande-son du même montage, The Lone Flyer, stéréo, 21 secondes. Les fondus et la normalisation du montage sont conservés.

Le film est lu depuis ces ressources de projet, sans dépendre de Downloads ou du dossier output. `imageio-ffmpeg` fournit le décodeur local et figure dans requirements.txt ; aucune connexion réseau n’est nécessaire à la lecture. Si le film ou le décodeur manque, le menu reste accessible.

Le premier photogramme, le texte d’aide traduit, les surfaces de secours, la texture vidéo et le son sont préparés pendant le chargement. Un thread décode les images dans une file de trois photogrammes maximum. Une texture GPU est réutilisée pendant toute la séance, avec mise à jour de ses pixels. En cas de retard de présentation, les images périmées sont sautées pour conserver l’horloge musicale. Le décodeur, les pixels, le son et la texture sont libérés dès la sortie. Les bezels restent uniquement dans les marges de l’affichage.

## Vérification

`python -m unittest tests.test_startup_intro tests.test_loading tests.test_startup tests.test_menu_music tests.test_localization`

`python tools/verify_startup_intro.py` utilise le véritable rendu GPU et des préférences, scores et sauvegardes temporaires. Il capture le chargement et les trois séquences, vérifie la fin naturelle, les sorties au clic et à Échap, la texture unique, l’absence d’avancement de simulation et le retour au menu. Rapport : `output/startup-intro-validation.json`.
