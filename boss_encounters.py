"""One registry for implemented campaign encounters and saved boss keys."""
LEVELS={'sobek':4,'ares':8,'lohengrin':12,'m16':16,'pyroclaste':20}

def encounter_class(level_id):
    if level_id==4:
        from sobek import Sobek
        return Sobek
    if level_id==8:
        from ares import Ares
        return Ares
    if level_id==12:
        from lohengrin import Lohengrin
        return Lohengrin
    if level_id==16:
        from m16 import M16
        return M16
    if level_id==20:
        from pyroclaste import Pyroclaste
        return Pyroclaste
    return None

def encounter_keys(data):return [key for key in LEVELS if key in data]
