# JumpingJack 1.1.0

Cette version enrichit l’identité visuelle de la campagne : les origines de Captain Solar prennent vie, les monuments deviennent des repères uniques et les sols relient naturellement les différents plans de décor.

## Nouveautés

- **La Fresque solaire** raconte les origines de Jumping Jack après le film d’introduction. Le **Journal de bord**, premier onglet de l’Aide, permet de relire son histoire dans les vingt langues du jeu.
- **Égypte, niveaux 01 et 03** : Sphinx, ruines ensablées, sanctuaire solaire, salle hypostyle et reliefs rythment le parcours sans répétition des grands monuments. Les raccords noirs des piliers du temple sont corrigés.
- **Grèce, niveaux 05 à 08** : monuments et statues répartis en séquences distinctes, terrain continu derrière les fosses, mer animée au niveau 05 et galeries variées au niveau 07, avec rayons de soleil et poussières animés. Le sanctuaire d’Athéna du niveau 08 retrouve des proportions et une assise cohérentes dans le paysage.
- **Bavière, niveaux 09 à 11** : forêt alpine, clairière du pont et affleurements rocheux ; arrivée progressive au château par les soutènements, jardins, dépendances et grande porterie ; Grande Galerie royale avec ses fresques, sa salle de musique et ses vues alpines en parallaxe.
- **Au niveau 10**, les constructions disposent de leurs propres assises et de terminaisons naturelles. L’eau coule des deux bouches du premier soutènement, les lanternes brillent, quelques feuilles dérivent et les oiseaux volent sur un plan de parallaxe lointain indépendant. Les arbres restent fixes.
- **New York, niveaux 13 et 15** : quai de granit avec repères portuaires variés et Grand Hall de Manhattan avec vestibule solaire, ascenseurs et grandes baies. Pavements harmonisés et parallaxe conservée derrière les fenêtres.
- **Hollywood, niveaux 18 et 19** : rues de cinéma, coulisses et ateliers, puis palais, croiseur rétro et ville miniature. Sols continus et paysage en parallaxe dans les ouvertures.
- **Niveau 02** : le corps d’un héros déjà mort qui tombe entre les passerelles entre dans l’eau avec éclaboussures et plouf, puis coule, sans nouvelle attaque de crocodile ni seconde perte de vie.

Les parcours, collisions, commandes, combats de boss, scores, cycles, sauvegardes, Rewind et parties indépendantes en hot seat sont conservés. Les effets de décor suivent la pause et le temps de jeu ; leurs ressources sont préparées au chargement.

## Vérification

La publication est contrôlée par Ruff, l’audit des sources et ressources, les catalogues des vingt langues, la suite de tests en processus isolés et un essai du programme Windows compilé. Les outils de prévisualisation existants ont servi aux captures GPU et aux contrôles de parallaxe, de raccords et de transferts de textures pendant les travaux graphiques. Ces contrôles de décor ne constituent pas des essais d’équilibrage des combats.

Les rapports détaillés et les captures de travail restent locaux sous `output/`. GitHub Actions vérifie également le code et les tests sur Windows et Linux.

## Windows

Extraire l’archive entière puis lancer `JumpingJack.exe`. Le fichier `.sha256` permet de vérifier le téléchargement. La compilation de publication utilise un dossier isolé sous `build/` ; les sauvegardes, préférences, scores et captures personnels ne font partie ni du dépôt ni de l’archive.

[Historique complet](CHANGELOG.md) · [Guide du jeu](guide-du-jeu.md)
