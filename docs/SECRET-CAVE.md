# Excursion secrète du niveau 03

Document de conception interne : ne pas ajouter l’entrée secrète à l’aide destinée aux joueurs.

## Parcours et récompenses

À sa première arrivée dans la grotte, le héros tombe depuis l’ouverture du plafond, à x=160, avec la physique et les poses aériennes habituelles. Le point de reprise reste au sol : une mort ou un redémarrage ne rejoue pas cette arrivée. Une restauration en plein vol conserve la position et la vitesse en cours.

Le faisceau peint sous l’ouverture d’entrée est animé par la technique du niveau 07 : trois poses résidentes, balancement doux et poussière en suspension. Son origine reste fixe sur l’ouverture, sur le plan de parallaxe à 0,24, derrière les rochers proches. L’animation suit le temps interpolé du niveau, donc la pause et le Rewind.

L’ouverture au-dessus de la statue dans le sanctuaire final utilise la même animation, inclinée vers la gauche selon les rayons peints. Son origine suit également le panorama à 0,24 et les rochers proches masquent la lumière.

La cascade du lac coule sur le même plan de fond à 0,24, avec filets descendants, petites éclaboussures et rides dans l’eau. Les 48 images sont préparées au chargement ; leur boucle de 1,6 seconde suit la pause et le Rewind. La chute est dégagée du passage rocheux par un recadrage du panorama, sans modifier la géométrie jouable.

L’eau du lac ondule doucement par déplacement des reflets, selon la technique de la mer du niveau 05. Les berges, les îlots et les passages rocheux sont exclus du masque. Les 16 poses préparées bouclent en 6,4 secondes avec fondu entre images ; la pause et le Rewind suivent le temps interpolé du niveau. Le lac reste décoratif, derrière le parcours sec.

Un héros vivant tombant dans la deuxième fosse du temple (x=3500–3740) joue l’animation de chute pendant 0,75 seconde, sans cri ni perte de vie, avant d’entrer dans la grotte. Un corps déjà mort ne déclenche pas l’entrée. Une faible lueur dorée scintille depuis l’ouverture, sur une période de quatre secondes liée au temps du niveau. La progression suit les trois ambiances approuvées : caverne solaire, lac souterrain puis sanctuaire enseveli. Le lac appartient au fond ; le chemin reste sec.

Le niveau mesure 13 200 unités et comporte six fosses, sans pylône ni checkpoint intermédiaire. Trois médaillons facultatifs occupent chacun une corniche de 100 unités, au terme de quatre sauts successifs. Les 24 scorpions robots sont les seuls ennemis : 21 au sol et trois sur les détours élevés. Leurs tirs, dégâts et scores restent ceux du jeu. Les cycles appliquent les règles existantes.

Les 104 éclats fournissent au maximum 1 040 points d’énergie, contre 30 pour un rayon et 720 pour 24 tirs réussis. Une réserve totale ne garantit pas sa disponibilité à tout instant ; des groupes d’éclats précèdent les premiers combats. Les sauts obligatoires et les détours sont possibles sans planage. Les médaillons utilisent le score et la vie supplémentaire habituels.

## Corniches d’Horus

La maquette approuvée est conservée dans
`output/concepts/cave-corniches-horus-v1`. Trois familles remplacent les
anciens dessous arrondis : grès ancien dans A (x < 4400), calcaire humide
dans B (4400 ≤ x < 8800), vestiges enfouis dans C (x ≥ 8800).
Le matériau reste rocheux, avec un dessus chaud lisible ; les teintes plus
froides du lac et les fragments sculptés du sanctuaire restent sous l’appui.

Les six largeurs 100/120/140/180/240/300 sont peintes dans chaque famille,
soit 18 images. Leur préparation hors jeu cadre précisément le dessus opaque
et conserve une profondeur décorative de 78 pixels natifs maximum, avec des
terminaisons rocheuses complètes. Hauteurs, largeurs d’appui, positions,
collisions, fosses, ennemis et objets ne changent pas. Le fichier du parcours
est identique à sa copie d’avant intégration.

Une image contient chaque dalle et son propre soubassement ; tous deux
défilent à 1 avec un unique ancrage. Aucune attache n’est ajoutée aux rochers
du plan à 0,48 ou au panorama à 0,24. Le rendu affiche des PNG déjà préparés,
sans génération ou redimensionnement de ressource. Sources et prompts dans
`assets/secret-cave-03/cornices-prompts.json`, préparation dans
`tools/prepare_cave_cornices.py`, ancrages dans `cornices.json`.

## Retour, vies et états

Les bruitages de jeu utilisent une [banque avec acoustique de grotte](../assets/audio/cave/README.md), préparée avant la lecture : signal direct net, courtes réflexions et réverbération assombrie. La stéréo, le réglage de volume et l’atténuation de la cascade sont conservés. Le même effet s’applique au temple du niveau 03 et aux galeries du niveau 07. Musique et menus gardent leur banque d’origine ; aucun effet n’est sérialisé dans les sauvegardes.

La sortie ramène au temple à x=3810, juste après la fosse. Elle reste ouverte sans les trois médaillons. Des pierres bouchent alors la deuxième fosse et forment un sol solide, sans lueur résiduelle. Ce bouchage est conservé après une mort, un redémarrage du niveau, une restauration et pour le joueur concerné en hot seat. Le temple retrouve ses objets, ennemis et checkpoint ; les gains, le temps et les morts de la grotte rejoignent son bilan. Son médaillon ordinaire reste disponible. L’excursion n’ajoute aucun bonus de fin de niveau.

Les morts gardent les médaillons pris et les scorpions vaincus ; les vies restantes permettent une reprise au début de la grotte. La dernière vie mène au Game Over définitif. Un redémarrage de la grotte garde les médaillons déjà crédités. Après le retour, on ne peut pas réentrer dans la même visite du temple ; un nouveau cycle permet une nouvelle excursion.

L’état de la branche et l’instantané du temple sont propres à chaque joueur du hot seat et inclus dans le Rewind. Les changements de géométrie à l’entrée et au retour effacent l’historique temporel. La sauvegarde reste proposée uniquement entre les niveaux ; le secret n’ajoute pas d’écran de sauvegarde. La sérialisation accepte les sauvegardes ordinaires actuelles, sans migration ni renumérotation des niveaux. Le mode attract reste limité aux 20 niveaux et cinq boss.

## Vérification

Les corniches passent 41 tests ciblés (caverne, Olympe et codes). Leur contrôle
Direct3D11 couvre les 18 modèles, 13 vues, 668 positions de défilement et
720 images vidéo, sans téléversement tardif de textures. Le choix des trois
familles par zone et l’alignement exact des dessus sont vérifiés séparément.
Rapports : `output/secret-cave-03/cornices/gpu` ; ce contrôle graphique n’est
pas une preuve d’équilibrage des combats.

```powershell
.venv-build/Scripts/python.exe -m unittest tests.test_secret_cave
.venv-build/Scripts/python.exe tools/verify_secret_cave.py --combat
.venv-build/Scripts/python.exe tools/preview_secret_cave.py --motion --output output/secret-cave-03/final
.venv-build/Scripts/python.exe tools/preview_secret_cave.py --entry --output output/secret-cave-03/entry-effects
.venv-build/Scripts/python.exe tools/preview_secret_cave.py --cornices --motion --output output/secret-cave-03/cornices/gpu
```

Les audits de géométrie utilisent la physique réelle pour les six fosses et les trois suites de sauts, sans ennemis ni planage. Le pilote de combat démarre avec zéro énergie, sans protection, et parcourt le chemin principal contre les ennemis actifs : retour au temple en 7 643 images, aucune mort, 21 scorpions vaincus et 57 éclats pris. Il ne collecte pas les médaillons : cet essai ne prouve pas l’équilibrage des combats sur les trois détours.

Les captures Direct3D11 contrôlent séparément le rendu, les 13 vues et le scrolling des trois ambiances. Leur placement contrôlé du héros ne constitue pas un essai de combat. Les rapports et la vidéo restent sous `output/secret-cave-03/`.
