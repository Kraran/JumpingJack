# Ombre du héros au bord des plateformes

L’ellipse de contact est préparée une fois par `ContactShadow`, puis préchargée avec les autres textures. Sa forme et sa largeur sont conservées ; seules les portions présentes au-dessus des surfaces d’appui sont dessinées. L’ombre ne se comprime donc pas quand le héros s’approche d’un bord, et ne se prolonge ni au-dessus d’une fosse, ni vers une plateforme plus basse.

Les intervalles de sols adjacents au même niveau sont réunis, pour éviter les raccords visibles. Les positions physiques interpolées servent à identifier les appuis, indépendamment du déplacement de caméra. Les tours utilisent le même découpage avec leur translation verticale. Les vases encore intacts restent des appuis possibles, comme dans les collisions. Les dunes conservent leur projection spécifique suivant le relief, déjà limitée au terrain.

Aucune modification de la physique ou des niveaux. Aucun nouveau raster, changement d’image ou transfert de texture pendant le dessin de l’ombre : le moteur ne soumet que des rectangles sources découpés dans l’image préparée.

Vérification : `python -m unittest tests.test_contact_shadow tests.test_dune_shadow tests.test_startup`. L’outil `tools/verify_contact_shadow.py` complète ces contrôles avec des pixels GPU isolés et des captures en jeu sur les deux bords de plateformes des niveaux 01, 05, 09, 13, 16, 17 et 20. Préférences, sauvegardes et scores temporaires ; rapport dans `output/contact-shadow-validation.json`.
