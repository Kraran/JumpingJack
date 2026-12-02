# Fumée des trois cheminées — niveau 14

`chimney_smoke.py` prépare un atlas transparent de 96 images bouclant sur
quatre secondes. Les petits volumes doux de fumée grise montent, se dilatent,
se décalent légèrement vers la droite et se dissipent. Chaque cheminée a un
décalage de phase ; l'interpolation entre images conserve une animation fluide.

Les bouches sont repérées dans la façade industrielle originale, puis mises
à l'échelle avec le bâtiment. Les trois copies de cette façade dans le cycle
de panneaux ont chacune leurs trois cheminées animées. La fumée utilise le
même ratio de parallaxe 0,48 et le même arrondi que ces façades. Elle est
dessinée avant elles pour que les couronnements masquent naturellement sa base.

La ressource est préchargée avec les décors. En jeu : aucun chargement,
redimensionnement ou création de surface/texture. L'animation prend le temps
interpolé du niveau et se fige donc avec la pause. La texture originale de la
façade reste inchangée.

Contrôles : `tests/test_chimney_smoke.py` (bouches, parallaxe, boucle, retour
arrière, bâtiments fixes, absence d'allocation), `tools/preview_chimney_smoke.py`
(capture GPU fixe et en défilement avec paramètres et sauvegardes temporaires).
Vidéo : `output/chimney-smoke/chimney-smoke.mp4`.
