# Fixations des lames — niveaux 13 à 16

Les consoles Art déco et les renforts diagonaux des passerelles descendent
sous la poutre horizontale. Accrocher les lames au bas de leur rectangle de
32 unités laissait donc un espace visible sous cette poutre.

`CityPlatforms` prépare maintenant un atlas composite au chargement. Pour
chaque style et chaque largeur, la dernière ligne opaque sur au moins 80 %
de la plateforme donne le dessous de la poutre. La fixation supérieure de
chaque lame est prolongée jusqu'à cette ligne, avec un léger recouvrement.
La plateforme est ensuite dessinée devant les fixations pour conserver ses
consoles et ses renforts au premier plan.

Chaque rangée new-yorkaise compte une lame de moins que la version précédente
(`int(largeur / 24) - 2`, avec un minimum d'une lame). Le pas reste identique,
la rangée est centrée et les deux marges augmentent d'un demi-pas. Le calcul
commun dans `spikes.py` sert au rendu et aux collisions pour éviter des dangers
invisibles à l'ancien emplacement. Les autres mondes conservent leur nombre.

## Contour de collision et densité

Les collisions n'utilisent plus un triangle idéal. Au chargement, `spikes.py`
relève le dernier pixel opaque de chaque colonne de l'image mise à sa taille
réelle. Le seuil alpha 96 ignore les franges transparentes. Pour New York,
le profil est extrait du composite terminé, y compris les fixations prolongées,
à partir du dessous physique de la plateforme. Le test vertical du saut suit
ce profil, avec la largeur physique habituelle de la tête du héros.

Les profils de toutes les largeurs sont préparés avec les atlas. En jeu, la
collision ne charge aucune image et ne crée ni surface, masque ou texture.
Les audits de physique sans instance du jeu préparent les seuls atlas de
plateformes nécessaires, sans ouvrir de fenêtre ni charger les décors.

Le monde comporte désormais 5, 7, 9 et 18 plateformes armées aux niveaux 13,
14, 15 et 16. Les nouveaux pièges occupent surtout les passerelles hautes ;
les supports des médaillons et les départs/checkpoints sont conservés. Dans
la tour, les nouveaux pièges sont sur les branches latérales. Les trois
balcons armés de canons, la terrasse et les 96 étapes principales restent
sans lames. Les rangées gardent leur nombre réduit et leurs marges centrées.

La grande plateforme de pierre avait aussi deux fragments de ses voisines
dans sa case de texture, dont une barre verticale à gauche. Le recadrage retient
désormais le composant opaque principal de chaque plateforme. Le défaut est
donc corrigé sur les versions normales et armées, sans retoucher la planche.

Seule la partie supérieure de fixation est prolongée : à partir du huitième
pixel de la lame d'origine, sa forme et sa hauteur restent intactes jusqu'à la
pointe. Le placement horizontal suit la rangée centrée. Les dimensions physiques
des plateformes et les itinéraires restent inchangés ; la profondeur exacte
du contact suit désormais le dernier pixel opaque plutôt que le bas théorique
du rectangle. Les autres mondes gardent leur rendu habituel et bénéficient
aussi du profil de collision issu de l'image.

Les versions normales et armées sont toutes préchargées. Le dessin utilise
une région d'atlas, sans nouvelle texture, image, découpe ou mise à l'échelle
pendant le jeu. Le rendu horizontal et celui de l'ascension du 16 utilisent
le même composite, sans deuxième dessin des lames.

`tests/test_city_spikes.py` contrôle les attaches des dangers réels des quatre
niveaux, le nombre de lames, les marges égales, la concordance des collisions,
l'identité des parties pointues, l'absence de barre parasite et le dessin sans allocation.
`tools/preview_city_spikes.py` capture les vues avant/après et le défilement
GPU, avec fichiers de réglages, scores et sauvegardes temporaires.
