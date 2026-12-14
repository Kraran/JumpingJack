"""One registry for implemented campaign encounters and saved boss keys."""
LEVELS={'sobek':4,'ares':8,'lohengrin':12,'m16':16,'pyroclaste':20}
SAVED_LEVELS={**LEVELS,'zeus':8,'hades':8}


def class_for_key(key):
    if key=='hades':
        from jumpingjack.hades import Hades
        return Hades
    if key=='zeus':
        from jumpingjack.zeus import Zeus
        return Zeus
    return encounter_class(LEVELS[key])

def encounter_class(level_id):
    if level_id==4:
        from jumpingjack.sobek import Sobek
        return Sobek
    if level_id==8:
        from jumpingjack.ares import Ares
        return Ares
    if level_id==12:
        from jumpingjack.lohengrin import Lohengrin
        return Lohengrin
    if level_id==16:
        from jumpingjack.m16 import M16
        return M16
    if level_id==20:
        from jumpingjack.pyroclaste import Pyroclaste
        return Pyroclaste
    return None

def encounter_keys(data):return [key for key in SAVED_LEVELS if key in data]
