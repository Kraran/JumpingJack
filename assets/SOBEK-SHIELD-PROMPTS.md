# Sobek — bouclier physique, correction anatomique

Outil utilisé : image_gen intégré, fond transparent. Les deux sources finales sont `sobek-shield-actions-source-v3.png` et `sobek-shield-motion-source-v3.png`. Les sources v2 comportaient une erreur anatomique signalée par le joueur ; elles sont conservées comme essais rejetés et ne sont pas chargées par le jeu.

Les sources finales ont été inspectées avant préparation : deux bras par pose, un bras tenant le bouclier à gauche, un bras tenant le sceptre à droite. `tools/prepare_sobek_shield.py` produit l'atlas `sobek-shield-animated-v3.png` et la géométrie opaque correspondante `sobek-shield-geometry-v3.json`. Aucune image n'est créée ou transformée dans le rendu.

## Correction finale de l'animation de mouvement

Référence : `sobek-shield-motion-source-v2.png`.

CORRECT ANATOMY in this existing 8-frame Sobek animation sheet. Mandatory: EXACTLY TWO ARMS TOTAL per character, two shoulders, two elbows, two hands. ONE arm runs from the LEFT visible shoulder directly to the real shield on the LEFT, hand hidden behind shield center; it bends upward as shield rises. The ONLY OTHER arm is on the RIGHT holding the upright staff, wrist wrapped around shaft. REMOVE the erroneous THIRD ARM / extra bent arm / extra fist across the abdomen or near the right hip which is not holding either object. Remove all stray arms behind the shield and all disconnected extra elbows. Restore coherent torso and ivory kilt wherever the extra arm is erased. Keep the eight consecutive shield-lift poses and regular 4-column 2-row layout, upright stable full-body Sobek facing left, planted feet, tail, crown, costume, painted style, transparent background and positions as close to original as possible. Do not add any arms, secondary hands, weapons, glow, circles, captions or background. In every frame there must be only ONE shield-holding arm on left and ONE staff-holding arm on right, nothing resembling a third arm. All body parts entirely visible, preserve crown tips with margin.

## Correction finale des poses de combat

Référence : `sobek-shield-actions-source-v2.png`.

Correct the anatomy of this 3-column x 2-row Sobek sprite sheet. EXACTLY TWO ARMS AND TWO HANDS PER FIGURE. One arm is on LEFT holding the gold shield: this arm must originate at the LEFT visible shoulder, go through one elbow, then ONE hand behind the shield. The ONLY other arm is on RIGHT holding the upright staff, originating at the right shoulder, with one elbow and one hand on the shaft. Particularly inspect bottom-row HIGH GUARD poses: REMOVE any extra arm extending from the right shoulder across the chest into the shield while a separate third arm remains near the left armpit; reconstruct a single anatomically connected LEFT shoulder-elbow-shield wrist. Erase any unused hand or elbow beside the waist, and repaint torso/kilt underneath. Preserve exactly the six original poses and positions, top row shield LOW, bottom row shield HIGH, actions idle/open jaws/summoning. Keep feet fixed, whole character, same shield and staff, ornate illustrated style, transparent background, no text, no glow, no aura. The final figure in EVERY cell has only one shield arm on LEFT and one staff arm on RIGHT. No extra arms or hands, no duplicate forearms, no disconnected limbs.
