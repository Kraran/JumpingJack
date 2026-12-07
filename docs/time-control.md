# Rewind et avance rapide

Maintenir **Guide + croix gauche** remonte les **15 dernières secondes**, à vitesse ×3. Relâcher reprend le jeu depuis l’état affiché ; la suite abandonnée n’est pas conservée. Maintenir **Guide + croix droite** accélère la simulation à **×3**. Les déplacements au stick, le saut et le tir restent disponibles pendant l’avance rapide. La vitesse normale revient dès qu’on relâche le raccourci.

Ces combinaisons par défaut utilisent les boutons physiques d’une même manette SDL : Guide et la croix. Le stick gauche ne les déclenche pas. HOTKEY et les raccourcis temporels sont désormais configurables dans l’onglet RetroBat de Configuration Commandes. Le [préréglage RetroBat](retrobat-controls.md) ajoute également Retour arrière pour le Rewind et L pour l’avance rapide au clavier. Le bouton Guide doit être transmis au jeu par le contrôleur et le système.

Dès l’utilisation d’une fonction temporelle, le HUD indique **Score hors classement**. Le score reste affiché mais ne peut plus entrer dans les High Scores pour cette partie, même après une mort, un redémarrage de niveau, un nouveau cycle ou une sauvegarde/reprise. Une nouvelle partie repart sans cette exclusion. En hot seat, chaque joueur garde son propre état d’exclusion.

Le retour arrière restaure le héros, les ennemis, les boss et leurs invocations, les projectiles, les objets détruits, les éclats, l’énergie, les vies, le score, les checkpoints et la caméra. Il peut annuler une mort ou une fin de niveau tant que leur écran n’a pas été validé. Les menus, la pause, les voyages entre mondes et les démonstrations ne sont pas accélérés ni rembobinés.

L’historique reste uniquement en mémoire, à raison de 30 états par seconde et de 451 états au maximum. Il est vidé lors d’un changement de niveau, de l’entrée dans une arène, d’un redémarrage de niveau, d’une reprise de sauvegarde ou d’un changement de joueur. Les textures et les ressources GPU ne sont pas copiées. Les bruitages sont coupés pendant les manipulations temporelles pour éviter les sons d’événements annulés ou superposés. Le pas de physique reste de 1/120 seconde, même en avance rapide.

Les sauvegardes conservent uniquement l’indicateur d’assistance, pas l’historique. Une sauvegarde antérieure à cette fonction reste lisible et sans assistance par défaut. Pendant une même session, recharger une sauvegarde plus ancienne de la même partie ne retire pas l’exclusion déjà acquise.
