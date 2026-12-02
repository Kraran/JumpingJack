"""Sobek encounter captions in the existing interface languages."""
TEXTS=('LE GARDIEN DES EAUX','LA COLÈRE DU NIL','SOBEK EST VAINCU')
ROWS={
 'en':('GUARDIAN OF THE WATERS','WRATH OF THE NILE','SOBEK IS DEFEATED'),
 'de':('WÄCHTER DER GEWÄSSER','ZORN DES NILS','SOBEK IST BESIEGT'),
 'es':('EL GUARDIÁN DE LAS AGUAS','LA IRA DEL NILO','SOBEK HA SIDO VENCIDO'),
 'it':('IL GUARDIANO DELLE ACQUE','L’IRA DEL NILO','SOBEK È SCONFITTO'),
 'pt':('O GUARDIÃO DAS ÁGUAS','A IRA DO NILO','SOBEK FOI DERROTADO'),
 'nl':('DE WACHTER VAN HET WATER','DE TOORN VAN DE NIJL','SOBEK IS VERSLAGEN'),
 'pl':('STRAŻNIK WÓD','GNIEW NILU','SOBEK ZOSTAŁ POKONANY'),
 'cs':('STRÁŽCE VOD','HNĚV NILU','SOBEK JE PORAŽEN'),
 'ro':('PAZNICUL APELOR','FURIA NILULUI','SOBEK A FOST ÎNVINS'),
 'hu':('A VIZEK ŐRE','A NÍLUS HARAGJA','SZOBEK LEGYŐZVE'),
 'tr':('SULARIN MUHAFIZI','NİL’İN GAZABI','SOBEK YENİLDİ'),
 'sv':('VATTNETS VÄKTARE','NILENS VREDE','SOBEK ÄR BESEGRAD'),
 'da':('VANDETS VOGTER','NILENS VREDE','SOBEK ER BESEJRET'),
 'nb':('VANNETS VOKTER','NILENS VREDE','SOBEK ER BESEIRET'),
 'fi':('VESIEN VARTIJA','NIILIN VIHA','SOBEK ON VOITETTU'),
 'is':('VÖRÐUR VATNANNA','REIÐI NÍLAR','SOBEK ER SIGRAÐUR'),
 'ru':('ХРАНИТЕЛЬ ВОД','ГНЕВ НИЛА','СОБЕК ПОВЕРЖЕН'),
 'bg':('ПАЗИТЕЛЯТ НА ВОДИТЕ','ГНЕВЪТ НА НИЛ','СОБЕК Е ПОБЕДЕН'),
 'sr':('ЧУВАР ВОДА','ГНЕВ НИЛА','СОБЕК ЈЕ ПОБЕЂЕН'),
}


def translated(text,language):
    if language in ROWS and text in TEXTS:return ROWS[language][TEXTS.index(text)]
    return None
