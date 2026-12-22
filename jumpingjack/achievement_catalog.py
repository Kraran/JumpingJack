"""Achievement copy and badge references. Secret entries appear on discovery."""
from jumpingjack.achievements import TIERS

ICONS=(0,1,16,17,18,19,3,20,21,22,23,5,24,6,7,8,9,10,25,26)
GROUPS=((0,),(1,),(2,3,4,5),(6,),(7,8,9,10),(11,),(12,))
FR=(
 ('La lumière sous le sable','Traverser les grottes d’Horus.'),
 ('À hauteur des dieux','Atteindre la sortie de l’Olympe.'),
 ('La traversée du Styx','Les rives du Styx'),
 ('À l’épreuve du feu','Les forges des damnés'),
 ('Même pas une ombre','La nécropole des ombres'),
 ('Au sommet des Enfers','La tour du Tartare et Hadès'),
 ('Le trésor du cygne','Rapporter un médaillon des cryptes du château.'),
 ('Dans les profondeurs','Le puits des quais'),
 ('Les eaux noires','Le grand collecteur'),
 ('Sous pression','La station des pompes'),
 ('Retour à la surface','Le puits du monte-charge'),
 ('À contre-courant','Traverser Malibu Beach jusqu’à la sortie ouest.'),
 ('Cartographe du Soleil','Terminer les douze niveaux secrets de la partie.'),
 ('Sous le regard d’Horus','Finir l’Égypte sans mourir, Sobek compris.'),
 ('Le bouclier d’Athéna','Finir la Grèce sans mourir, Arès compris.'),
 ('Le serment du chevalier','Finir la Bavière sans mourir, Lohengrin compris.'),
 ('La ville qui ne tombe jamais','Finir New York sans mourir, M-16 compris.'),
 ('Sans doublure','Finir Hollywood sans mourir, Pyroclaste compris.'),
 ('Le ciel et les Enfers','Vaincre Zeus et Hadès au cours de la même partie.'),
 ('Le cycle éternel','Finir un cycle entier sans perdre une seule vie.'),
 ('Les portes des Enfers','Franchir les quatre étapes des Enfers.'),
 ('Sous les pavés','Les quatre secteurs des égouts de New York'))
EN=(
 ('Light beneath the sands','Cross the caves of Horus.'),
 ('Among the gods','Reach the exit of Olympus.'),
 ('Crossing the Styx','The banks of the Styx'),
 ('Trial by fire','The forges of the damned'),
 ('Not even a shadow','The necropolis of shadows'),
 ('At the summit of the underworld','The tower of Tartarus and Hades'),
 ('The swan’s treasure','Bring back a medallion from the castle crypts.'),
 ('Into the depths','The quay shaft'),
 ('Dark waters','The main sewer'),
 ('Under pressure','The pumping station'),
 ('Back to the surface','The freight shaft'),
 ('Against the current','Cross Malibu Beach to the western exit.'),
 ('Cartographer of the Sun','Complete all twelve secret levels in this run.'),
 ('Under the gaze of Horus','Complete Egypt without dying, including Sobek.'),
 ('Athena’s shield','Complete Greece without dying, including Ares.'),
 ('The knight’s oath','Complete Bavaria without dying, including Lohengrin.'),
 ('The city that never falls','Complete New York without dying, including M-16.'),
 ('No stunt double','Complete Hollywood without dying, including Pyroclaste.'),
 ('Heaven and the underworld','Defeat Zeus and Hades in the same run.'),
 ('The eternal cycle','Complete a whole cycle without losing a life.'),
 ('Gates of the underworld','Complete all four stages of the underworld.'),
 ('Beneath the streets','The four sections of the New York sewers'))


class Copy:
    def __init__(self,language):
        self.fr=language=='fr'
        self.entries=FR if self.fr else EN
        self.ranks=('Bronze','Argent','Or','Platine') if self.fr else ('Bronze','Silver','Gold','Platinum')
        self.stats=('Ennemis vaincus','Boss vaincus','Éclats ramassés','Objets brisés') if self.fr else (
            'Enemies defeated','Bosses defeated','Shards collected','Objects broken')

    def tr(self,fr,en):return fr if self.fr else en

    def reward(self,key):
        if key<20:return ICONS[key],self.entries[key][0]
        category,rank=divmod(key-20,4)
        return 12+rank,f'{self.ranks[rank]} · {self.stats[category]} × {TIERS[category][rank]}'
