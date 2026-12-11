# Niveau 03 — Progression des salles du Temple

Le niveau conserve sa salle hypostyle d’entrée, puis traverse une **galerie de reliefs**, une **salle de niches votives** et l’**approche du sanctuaire solaire**. Les trois nouvelles architectures reprennent la pierre sombre, les pigments atténués et l’éclairage haut du décor existant.

## Ressources

- [reliefs-v1.png](reliefs-v1.png) : murs sculptés de processions et d’offrandes, registres de bateaux et de lotus, pierre érodée et pilastres.
- [niches-v1.png](niches-v1.png) : niches de tailles différentes, statue royale, ibis de pierre, étagère votive et petit autel fixe.
- [sanctum-v1.png](sanctum-v1.png) : relief solaire monté dans la paroi, alcôves sobres et zone plus calme derrière la véritable porte finale.
- [prompts.json](prompts.json) : instructions utilisées avec l’outil intégré **imagegen**, à partir de captures réelles du niveau 03. Les images ne comportent ni HUD, ni héros, ni plateformes, ni flammes incrustées.

Les anciennes ressources sont conservées. Les trois nouvelles salles sont opaques ; leurs murs, leurs piliers et leurs fondations sont continus. Les braseros et les flammes sont dessinés par le jeu devant ces parois.

La marge extérieure très sombre à gauche des images sources est retirée lors de la préparation des textures (16 pixels à l’échelle native). Elle ne forme ainsi plus de bande noire devant les piliers aux raccords. Les sculptures et les ombres intérieures des salles restent conservées ; les fichiers sources ne sont pas retouchés.

## Composition et préservation

`jumpingjack/temple_scenery.py` place les nouvelles travées à des positions fixes du plan intermédiaire. Les piédroits empiètent sur la travée précédente pour masquer les terminaisons par de la maçonnerie, sans apparition temporisée ni fondu à travers les murs. Les vitesses absolues de parallaxe restent **0,08 / 0,24 / 0,48**. La grande colonne et l’amphore du plan intermédiaire ne bouclent plus ; la grande colonne proche n’est utilisée qu’une fois.

Les ressources sont préparées et transférées au GPU pendant le chargement. Le dessin ne charge ni ne transforme les images. `SceneryLayer`, commun aux niveaux 01 et 03, ne fait que placer les textures à partir de la caméra absolue ; revenir en arrière restitue les mêmes pixels.

Plateformes, fosses, piques, passages accroupis, ennemis, objets ramassables, checkpoints, énergie et score restent inchangés. Les positions des braseros, les 48 masques de flammes et leurs collisions sont conservés. La véritable porte, ses marches, le passage du héros derrière le montant et l’animation de sortie restent ceux du jeu. Aucun état de décor à sauvegarder ni aucune migration n’est ajouté.

## Vérification

`python tools/preview_egypt_scenery.py --level 3 --gpu` utilise le rendu réel et des données temporaires. Il capture neuf cadrages, parcourt toute la caméra dans les deux sens et contrôle l’absence de création tardive de texture, de police ou d’image. Il vérifie aussi que la géométrie et les compteurs de partie restent identiques. Les images et le rapport sont dans `output/temple-03-review/`.

Les tests ciblés couvrent les flammes, la géométrie existante du Temple, les reprises, l’entrée et l’animation du sanctuaire, le rendu des deux niveaux égyptiens et le chargement. Ces contrôles de décor ne constituent pas une nouvelle validation de l’équilibrage des combats.

`python tools/preview_temple_ending.py --native-check --output output/temple-03-review/ending` vérifie également la vraie montée des marches et la disparition du héros derrière le montant, avec quatre captures et une vidéo dans un dossier séparé. Les préférences, sauvegardes et scores de cet essai sont temporaires.
