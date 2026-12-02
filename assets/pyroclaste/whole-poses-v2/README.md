# Pyroclaste — nouvelles poses complètes

Note ultérieure : ces premières poses sont conservées comme sources. La
version active est maintenant décrite dans `../../PYROCLASTE-BOSS.md` et utilise
les dessins et atlases du dossier voisin `whole-poses-v3`. Les paragraphes
ci-dessous décrivent l'état historique avant reprise de l'intégration.

Ces deux dessins remplacent la direction technique de la tentative articulée rejetée par l'utilisateur. Ils ne sont pas intégrés au jeu. Sources complètes, gardes basse et haute, générées avec image_gen intégré ; aucun bras découpé ni pivot de bras séparé.

Les poses conservent les repères de la tête, des pieds et de la queue. Les bras sont redessinés en continuité avec les épaules. L'interpolation reste à préparer et à inspecter : ne pas considérer ces deux images comme une animation validée. Les hauteurs des gardes doivent aussi être adaptées et vérifiées face aux vrais tirs debout et accroupis de l'arène.

La tentative d'intégration précédente est désactivée : main.py, boss_encounters.py, sobek.py, sobek_game.py et tools/play_sobek.py ont retrouvé leurs contenus sauvegardés avant cette tentative. Les fichiers expérimentaux et images sont conservés sans être chargés par le jeu. Copie des changements rejetés : output/pyroclaste/rejected-articulated-v1/.
