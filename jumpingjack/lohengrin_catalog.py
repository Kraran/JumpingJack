"""Swan Knight captions in the existing interface languages."""
TEXTS=('LOHENGRIN','LE CYGNE DÉCHU','LE SERMENT BRISÉ','LOHENGRIN EST VAINCU')
LABELS={
 'en':('THE FALLEN SWAN','THE BROKEN OATH','LOHENGRIN IS DEFEATED'),
 'de':('DER GEFALLENE SCHWAN','DER GEBROCHENE EID','LOHENGRIN IST BESIEGT'),
 'es':('EL CISNE CAÍDO','EL JURAMENTO ROTO','LOHENGRIN HA SIDO VENCIDO'),
 'it':('IL CIGNO CADUTO','IL GIURAMENTO INFRANTO','LOHENGRIN È SCONFITTO'),
 'pt':('O CISNE CAÍDO','O JURAMENTO QUEBRADO','LOHENGRIN FOI DERROTADO'),
 'nl':('DE GEVALLEN ZWAAN','DE GEBROKEN EED','LOHENGRIN IS VERSLAGEN'),
 'pl':('UPADŁY ŁABĘDŹ','ZŁAMANA PRZYSIĘGA','LOHENGRIN ZOSTAŁ POKONANY'),
 'cs':('PADLÁ LABUŤ','ZLOMENÁ PŘÍSAHA','LOHENGRIN JE PORAŽEN'),
 'ro':('LEBĂDA CĂZUTĂ','JURĂMÂNTUL FRÂNT','LOHENGRIN A FOST ÎNVINS'),
 'hu':('A BUKOTT HATTYÚ','A MEGTÖRT ESKÜ','LOHENGRIN LEGYŐZVE'),
 'tr':('DÜŞMÜŞ KUĞU','BOZULAN YEMİN','LOHENGRIN YENİLDİ'),
 'sv':('DEN FALLNA SVANEN','DEN BRUTNA EDEN','LOHENGRIN ÄR BESEGRAD'),
 'da':('DEN FALDNE SVANE','DEN BRUDTE ED','LOHENGRIN ER BESEJRET'),
 'nb':('DEN FALNE SVANEN','DEN BRUTTE EDEN','LOHENGRIN ER BESEIRET'),
 'fi':('LANGENNUT JOUTSEN','RIKOTTU VALA','LOHENGRIN ON VOITETTU'),
 'is':('FALLNI SVANURINN','ROFNA EIÐURINN','LOHENGRIN ER SIGRAÐUR'),
 'ru':('ПАДШИЙ ЛЕБЕДЬ','НАРУШЕННАЯ КЛЯТВА','ЛОЭНГРИН ПОВЕРЖЕН'),
 'bg':('ПАДНАЛИЯТ ЛЕБЕД','НАРУШЕНАТА КЛЕТВА','ЛОЕНГРИН Е ПОБЕДЕН'),
 'sr':('ПАЛИ ЛАБУД','ПРЕКРШЕНА ЗАКЛЕТВА','ЛОЕНГРИН ЈЕ ПОБЕЂЕН'),
}
ROWS={language:('LOHENGRIN',*values) for language,values in LABELS.items()}

def translated(text,language):
    if language in ROWS and text in TEXTS:return ROWS[language][TEXTS.index(text)]
    return None
