"""Secret boss captions in the existing twenty interface languages."""
TEXTS=('ZEUS','LE SOUVERAIN CÉLESTE','LA COLÈRE DU CIEL','ZEUS EST VAINCU')
ROWS={
 'en':('ZEUS','THE CELESTIAL SOVEREIGN','THE WRATH OF THE SKY','ZEUS IS DEFEATED'),
 'de':('ZEUS','DER HIMMLISCHE HERRSCHER','DER ZORN DES HIMMELS','ZEUS IST BESIEGT'),
 'es':('ZEUS','EL SOBERANO CELESTIAL','LA IRA DEL CIELO','ZEUS HA SIDO VENCIDO'),
 'it':('ZEUS','IL SOVRANO CELESTE','L’IRA DEL CIELO','ZEUS È SCONFITTO'),
 'pt':('ZEUS','O SOBERANO CELESTE','A IRA DO CÉU','ZEUS FOI DERROTADO'),
 'nl':('ZEUS','DE HEMELSE HEERSER','DE TOORN VAN DE HEMEL','ZEUS IS VERSLAGEN'),
 'pl':('ZEUS','NIEBIAŃSKI WŁADCA','GNIEW NIEBIOS','ZEUS ZOSTAŁ POKONANY'),
 'cs':('ZEUS','NEBESKÝ VLÁDCE','HNĚV NEBES','ZEUS JE PORAŽEN'),
 'ro':('ZEUS','SUVERANUL CERESC','MÂNIA CERULUI','ZEUS A FOST ÎNVINS'),
 'hu':('ZEUSZ','AZ ÉGI URALKODÓ','AZ ÉG HARAGJA','ZEUSZ LEGYŐZVE'),
 'tr':('ZEUS','GÖKLERİN HÜKÜMDARI','GÖKYÜZÜNÜN GAZABI','ZEUS YENİLDİ'),
 'sv':('ZEUS','HIMLENS HÄRSKARE','HIMLENS VREDE','ZEUS ÄR BESEGRAD'),
 'da':('ZEUS','HIMLENS HERSKER','HIMLENS VREDE','ZEUS ER BESEJRET'),
 'nb':('ZEVS','HIMMELENS HERSKER','HIMMELENS VREDE','ZEVS ER BESEIRET'),
 'fi':('ZEUS','TAIVAALLINEN HALLITSIJA','TAIVAAN VIHA','ZEUS ON LYÖTY'),
 'is':('SEIFUR','HIMNESKI HERRANN','REIÐI HIMINSINS','SEIFUR ER SIGRAÐUR'),
 'ru':('ЗЕВС','НЕБЕСНЫЙ ВЛАДЫКА','ГНЕВ НЕБЕС','ЗЕВС ПОВЕРЖЕН'),
 'bg':('ЗЕВС','НЕБЕСНИЯТ ВЛАДЕТЕЛ','ГНЕВЪТ НА НЕБЕТО','ЗЕВС Е ПОБЕДЕН'),
 'sr':('ЗЕВС','НЕБЕСКИ ВЛАДАР','ГНЕВ НЕБА','ЗЕВС ЈЕ ПОРАЖЕН'),
}


def translated(text,language):
    if language in ROWS and text in TEXTS:return ROWS[language][TEXTS.index(text)]
    return None
