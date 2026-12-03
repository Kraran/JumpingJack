"""Export the canonical French/English UI sources for translation maintenance."""
import ast
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def assignment(path,name):
    tree=ast.parse((ROOT/'jumpingjack'/path).read_text(encoding='utf-8'))
    return next(node.value for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets))


def sources():
    ui_fr='Aide|AIDE|Énergie et vies|Boss|Partie et cycles|Jeu|Menus|Raccourcis|Aller à gauche|Aller à droite|Menu : haut|Menu : bas|Menu : gauche|Menu : droite|Valider / continuer|Retour / annuler|Recommencer le niveau|Activer / couper le son|Plein écran / fenêtre|Afficher les FPS|Diagnostics|ACTION|Ajouter une commande|Effacer cette case|Rétablir les commandes par défaut|Attribuer Échap|Appuyez sur une commande clavier|Appuyez sur une commande manette|Relâchez d’abord les commandes déjà maintenues.|Boutons, croix, sticks et gâchettes acceptés. Annulation après 10 secondes.|Échap annule. Le bouton « Attribuer Échap » permet de choisir cette touche.|Rétablir les commandes par défaut ?|Clavier et manette uniquement. Les autres réglages seront conservés.|Rétablir|Commande déjà utilisée|Transférer cette commande ou annuler.|Échanger les affectations ou annuler.|Transférer|Échanger|Maximum : 8 commandes par case.|Échec de l’enregistrement des commandes.|Choisir une case puis Entrée / A, ou cliquer. ← → : colonne · ↑ ↓ : ligne · Tab : onglet.'.split('|')
    ui_en='Help|HELP|Energy and lives|Bosses|Games and cycles|Gameplay|Menus|Shortcuts|Move left|Move right|Menu: up|Menu: down|Menu: left|Menu: right|Confirm / continue|Back / cancel|Restart level|Sound on / off|Fullscreen / window|Show FPS|Diagnostics|ACTION|Add a binding|Clear this cell|Restore default controls|Bind Escape|Press a keyboard key|Press a controller button or tilt an axis|Release any held controls first.|Buttons, D-pad, sticks and triggers are accepted. Cancels after 10 seconds.|Escape cancels. Use the Bind Escape button to assign that key.|Restore default controls?|Keyboard and controller only. Other settings will be preserved.|Restore|Binding already in use|Transfer this binding or cancel.|Swap bindings or cancel.|Transfer|Swap|Maximum: 8 bindings per cell.|Could not save controls.|Select a cell and press Enter / A, or click. ← →: column · ↑ ↓: row · Tab: section.'.split('|')
    fr=ast.literal_eval(assignment('game_help.py','FR'));en=ast.literal_eval(assignment('game_help.py','EN'))
    help_fr=[fr[0][0],fr[0][-1],*fr[1],*fr[2],*fr[4]]
    help_en=[en[0][0],en[0][-1],*en[1],*en[2],*en[4]]
    score_fr='BARÈME DU CYCLE 1|Scarabée, crocodile, gardien|Vautour robot|Gyrosphère|Scorpion robot|Éclat solaire|Objet cassable|Médaillon|Vie restante en fin de niveau'.split('|')
    score_en='CYCLE 1 POINTS|Beetle, crocodile, foot guard|Robot vulture|Gyrosphere|Robot scorpion|Solar shard|Breakable object|Medallion|Life left at level end'.split('|')
    tree=ast.parse((ROOT/'jumpingjack'/'game_help.py').read_text(encoding='utf-8'))
    lines=next(n.value for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='lines' for t in n.targets))
    score_fr+=list(ast.literal_eval(lines.body));score_en+=list(ast.literal_eval(lines.orelse))
    about=ast.literal_eval(assignment('about.py','TEXTS'))
    words_fr='Gauche|Droite|Planer (maintenir)|Descendre|Entrée|Entrée pavé|Stick droit|Bouton|Pavé tactile|Cycle suivant|Nouvelle partie|Continuer|Rubriques|Score'.split('|')
    words_en='Left|Right|Glide (hold)|Drop through|Enter|Keypad Enter|Right stick|Button|Touchpad|Next cycle|New game|Continue|Sections|Score'.split('|')
    notice_fr=['DÉMONSTRATION · Clavier, manette ou souris pour revenir au menu']
    notice_en=['DEMO · Press a key, use a controller or move the mouse to return to the menu']
    return {'fr':dict(ui=ui_fr,help=help_fr,score=score_fr,about=list(about),words=words_fr,notice=notice_fr),
            'en':dict(ui=ui_en,help=help_en,score=score_en,about=list(about.values()),words=words_en,notice=notice_en)}


if __name__=='__main__':
    path=ROOT/'assets/i18n/interface.json';path.parent.mkdir(parents=True,exist_ok=True)
    data=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    data.update(sources());path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print({k:len(v) for k,v in data['fr'].items()})
