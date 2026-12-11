# Niveau 13 — quai et fondations

## Version intégrée — Le Quai de granit

Le niveau utilise désormais les matières assorties `new-york-quays-13/granite-paving-v1.png` et `granite-facing-v1.png`. Les hauts socles décoratifs sont recoupés en appuis bas, puis raccordés à une esplanade pavée aux transitions fondues. Le sol et les côtés des fosses partagent le même granit ; la margelle claire reste à la hauteur de collision existante. Ressources, prompts et contrôles : [new-york-quays-13/README.md](new-york-quays-13/README.md).

## Première révision — historique

Les grands décors sont désormais placés une seule fois, avec une halle à toiture en sheds, un hangar métallique et une zone de manutention. Le matériau du quai et les appuis décrits ici sont conservés sur leurs plans respectifs. Ressources et contrôles : [new-york-quays-13/README.md](new-york-quays-13/README.md).

La révision clarifie le sol jouable : margelle de granit claire de 24 pixels natifs, ombre de contact fine et grands blocs bleu-gris plus calmes en dessous. Une seule bande claire correspond à la hauteur réelle de collision. La géométrie, les checkpoints et les objets sont conservés.

Les deux plans décoratifs du 13 conservent leurs rapports 0,24 / 0,48 et leurs supports, descendus à 900 / 938 pixels. Leur maçonnerie est atténuée par un lavis gris-bleu sans margelle. Les grandes bandes de briques identiques ne se superposent plus au quai jouable à 930 pixels.

`assets/new-york-quay-wall-v1.png` est une nouvelle ressource opaque produite avec imagegen intégré à partir de la capture initiale du 13. L’ancien atlas `new-york-materials-v1.png` reste intact. Le chargement normalise margelle et corps, prépare un raccord horizontal par recouvrement puis précharge la texture finale de 672×192. Les faces de fosses du 13 utilisent le corps de cette même pierre, sans répéter la margelle dans leur profondeur. Aucun chargement ni redimensionnement n’est ajouté au dessin.

## Prompt

```text
Use case: stylized-concept. Production opaque HORIZONTALLY TILEABLE QUAY WALL TEXTURE for realistic painted 2D side-scrolling game JumpingJack, New York East River. Wide 3:1 front elevation rectangular material strip, fills all edges. The TOP 12 percent is ONE simple clean continuous warm light-grey GRANITE COPING band with a flat perfectly horizontal upper walking edge, very restrained stone wear, small sparse vertical seams. Directly below: fine narrow dark contact shadow, then large broad darker blue-grey granite foundation blocks in THREE staggered horizontal courses filling remaining height. Large calm blocks with subtle natural stone grain, shallow quiet mortar joints, sparse slight water staining near bottom only. Make the actual walkable upper edge MUCH clearer than the low-contrast stone body. Rich painterly realism matching reference game's foreground but visually restrained, no heavy black grid, no small brickwork, no random noisy details, no cracks crossing walking edge, no repeated stacked bright ledges, no perspective pavement or visible top face. The first and last columns join SEAMLESSLY horizontally: same coping height, aligned course lines and matching edge colors. NOT a scene: no buildings, equipment, people, water, vegetation, platforms, UI, text or labels. Opaque full-canvas texture only. Reference screenshot is style and diagnosis only; do not recreate it.
```

## Inspection

```powershell
python tools/preview_new_york_quay.py --native-check
```

Les vues avant/après sont conservées sous `output/level13-quay/`. Le contrôle utilise des réglages, scores et sauvegardes temporaires. Il examine six cadrages, dont trois fosses et le pylône du pont, et vérifie la phase du soubassement lors du déplacement de la caméra. Rapport : `output/level13-quay-validation.json`.

Résultat : 540 images sur Direct3D 11, zéro mort dans les scènes protégées, zéro nouveau transfert de texture et phase du sol correctement ancrée. Les onze tests New York et les trois tests de bords de fosses passent. Les points de collision et les sauvegardes ne sont pas modifiés.
