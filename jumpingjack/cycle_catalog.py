"""Localized cycle HUD label and the endless-campaign continuation prompt."""
CONTINUE='Entrée, Start ou A pour le cycle suivant'
ROWS={
    'en':('CYCLE','Enter, Start or A for the next cycle'),
    'de':('RUNDE','Enter, Start oder A für die nächste Runde'),
    'es':('CICLO','Intro, Start o A para el siguiente ciclo'),
    'it':('CICLO','Invio, Start o A per il ciclo successivo'),
    'pt':('CICLO','Enter, Start ou A para o próximo ciclo'),
    'nl':('RONDE','Enter, Start of A voor de volgende ronde'),
    'pl':('CYKL','Enter, Start lub A, aby rozpocząć kolejny cykl'),
    'cs':('CYKLUS','Enter, Start nebo A pro další cyklus'),
    'ro':('CICLU','Enter, Start sau A pentru ciclul următor'),
    'hu':('CIKLUS','Enter, Start vagy A a következő ciklushoz'),
    'tr':('DÖNGÜ','Sonraki döngü için Enter, Start veya A'),
    'sv':('OMGÅNG','Enter, Start eller A för nästa omgång'),
    'da':('RUNDE','Enter, Start eller A for næste runde'),
    'nb':('RUNDE','Enter, Start eller A for neste runde'),
    'fi':('KIERROS','Enter, Start tai A aloittaa seuraavan kierroksen'),
    'is':('UMFERÐ','Enter, Start eða A fyrir næstu umferð'),
    'ru':('ЦИКЛ','Enter, Start или A — следующий цикл'),
    'bg':('ЦИКЪЛ','Enter, Start или A за следващия цикъл'),
    'sr':('ЦИКЛУС','Enter, Start или A за следећи циклус'),
}


def translated(text,language):
    if language not in ROWS:return None
    if text=='CYCLE':return ROWS[language][0]
    if text==CONTINUE:return ROWS[language][1]
    return None
