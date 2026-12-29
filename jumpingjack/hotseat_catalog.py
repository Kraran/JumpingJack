"""Local multiplayer labels, with a shared English fallback."""
TEXTS={
    'F5 ou tir pour sauvegarder':'F5 or fire to save',
    'Deux joueurs simultanés':'Two players, simultaneous',
    'Déplacement, bas, saut, tir   •   Une manette pour Jenny ou deux dans l’ordre Jack, Jenny.':'Move, down, jump, fire   •   One controller for Jenny or two for Jack and Jenny.',
    'Échap pour reprendre   •   Entrée pour quitter':'Esc to resume   •   Enter to quit',
    'Entrée pour revenir au menu':'Enter to return to the menu',
    'Choix du personnage':'Choose your character','Capitaine Jack':'Captain Jack','Capitaine Jenny':'Captain Jenny',
    'Un joueur':'One player','Deux joueurs à tour de rôle':'Two players, alternating turns',
    'Commencer mon tour':'Start my turn','NOMBRE DE JOUEURS':'NUMBER OF PLAYERS',
    'FIN DE LA PARTIE':'MATCH COMPLETE','À vous de jouer !':'Your turn!',
    'Une vie perdue : on change de joueur.':'Lose a life: switch players.',
    'Clavier et toutes les manettes : contrôles libres ou partagés.':'Keyboard and all controllers: use separate or shared controls.',
    'Passez le clavier ou la manette, puis confirmez.':'Pass the keyboard or controller, then confirm.',
    'Entrée, Start ou A pour continuer':'Enter, Start or A to continue',
}
PLAYERS=dict(en='PLAYER',de='SPIELER',es='JUGADOR',it='GIOCATORE',pt='JOGADOR',nl='SPELER',
             pl='GRACZ',cs='HRÁČ',ro='JUCĂTOR',hu='JÁTÉKOS',tr='OYUNCU',sv='SPELARE',da='SPILLER',
             nb='SPILLER',fi='PELAAJA',ru='ИГРОК',bg='ИГРАЧ',sr='ИГРАЧ',**{'is':'LEIKMAÐUR'})


def translated(text,language):
    if language=='fr':return None
    if text in ('JOUEUR 1','JOUEUR 2'):return PLAYERS.get(language,'PLAYER')+' '+text[-1]
    return TEXTS.get(text)
