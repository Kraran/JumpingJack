# Zeus — ressources préparées

Direction validée : A, Le Souverain céleste, sans auréole. Référence conservée
dans `output/concepts/zeus-secret-olympus-v1`.

- `guard-source-v1/v2.png` : cinq poses complètes ; v2 nettoie le fond.
- `arena-source-v1.png` : arène séparée des acteurs, plateformes et socle.
- `dais-source-v1.png` : estrade avec retours de roche complets.
- `prompts.json` et `cleanup-prompt.json` : prompts exacts, références et
  provenance de la génération par l’outil imagegen intégré.
- `atlas.png`, `geometry.json` : 37 gardes et 40 poses de dissipation.
- `head-atlas.png`, `head-geometry.json` : 25 inclinaisons de tête par garde,
  cou raccordé, bouclier recomposé devant le portrait et silhouettes physiques
  correspondantes. Inclinaison de 0 à 8°, sans transformation au rendu.
- `charge.png`, `bolts.png`, `impacts.png` : effets électriques résidents.
  Palette jaune et or, cœur blanc-jaune, ramifications irrégulières et halo.
  Douze phases de projectile à 30 images/s, seize directions préparées ;
  charge de 24 images et impacts de 12 images. `--effects` régénère uniquement
  ces trois atlas, sans toucher au corps, à la tête ou aux collisions.

Auteur des atlas : `tools/prepare_zeus.py`. Morphing des poses entières,
corps de référence en garde haute, jambes et pieds fixes sur toute la
transition, bouclier de Méduse rigide, collisions préparées. Le morphing reste
limité à la région du bras ; le rapport vérifie les pixels visibles du bas du
corps sur les 37 images. L’atlas antérieur à cette correction est conservé
dans `output/zeus-leg-before-fix`.
Détails de fonctionnement : `docs/ZEUS-SECRET-BOSS.md`.

La version avant suivi de tête est conservée dans
`output/zeus-before-head-follow` (atlas, géométrie, préparation et modules).
Le suivi utilise exactement le ciblage, le lissage et la vitesse d’Arès.
