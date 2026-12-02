"""Finale labels in the existing interface languages."""
TEXTS=('PYROCLASTE','LE TITAN DES BRAISES','LE CŒUR DU BRASIER','LE TITAN S’ÉTEINT — CYCLE ACCOMPLI')
LABELS={
 'en':('THE EMBER TITAN','HEART OF THE INFERNO','THE TITAN FALLS — CYCLE COMPLETE'),
 'de':('DER GLUTTITAN','HERZ DES INFERNOS','DER TITAN FÄLLT — RUNDE GESCHAFFT'),
 'es':('EL TITÁN DE LAS BRASAS','EL CORAZÓN DEL INFIERNO','EL TITÁN CAE — CICLO COMPLETADO'),
 'it':('IL TITANO DELLE BRACI','IL CUORE DEL ROGO','IL TITANO CADE — CICLO COMPLETATO'),
 'pt':('O TITÃ DAS BRASAS','O CORAÇÃO DO INFERNO','O TITÃ CAI — CICLO CONCLUÍDO'),
 'nl':('DE GLOEDTITAAN','HET HART VAN HET INFERNO','DE TITAAN VALT — CYCLUS VOLTOOID'),
 'pl':('TYTAN ŻARU','SERCE POŻOGI','TYTAN UPADA — CYKL UKOŃCZONY'),
 'cs':('TITÁN ŽHAVÝCH UHLÍKŮ','SRDCE POŽÁRU','TITÁN PADÁ — CYKL DOKONČEN'),
 'ro':('TITANUL JĂRATICULUI','INIMA VÂLVĂTĂII','TITANUL CADE — CICLU ÎNCHEIAT'),
 'hu':('A PARÁZS TITÁNJA','A POKOLTŰZ SZÍVE','A TITÁN ELBUKIK — CIKLUS TELJESÍTVE'),
 'tr':('KÖZ TİTANI','CEHENNEM ATEŞİNİN KALBİ','TİTAN DÜŞTÜ — DÖNGÜ TAMAMLANDI'),
 'sv':('GLÖDENS TITAN','INFERNOTS HJÄRTA','TITANEN FALLER — CYKEL KLAR'),
 'da':('GLØDERNES TITAN','INFERNOETS HJERTE','TITANEN FALDER — CYKLUS FULDFØRT'),
 'nb':('GLØDENES TITAN','INFERNOETS HJERTE','TITANEN FALLER — SYKLUS FULLFØRT'),
 'fi':('HIILLOKSEN TITAANI','ROIHUN SYDÄN','TITAANI KAATUU — KIERROS VALMIS'),
 'is':('GLÓÐARISINN','HJARTA ELDSINS','RISINN FELLUR — UMFERÐ LOKIÐ'),
 'ru':('ТИТАН УГЛЕЙ','СЕРДЦЕ ПОЖАРА','ТИТАН ПАЛ — ЦИКЛ ЗАВЕРШЁН'),
 'bg':('ТИТАНЪТ НА ЖАРАВАТА','СЪРЦЕТО НА ПОЖАРА','ТИТАНЪТ ПАДА — ЦИКЪЛЪТ Е ЗАВЪРШЕН'),
 'sr':('ТИТАН ЖАРА','СРЦЕ ПОЖАРА','ТИТАН ПАДА — ЦИКЛУС ЗАВРШЕН'),
}
ROWS={code:dict(zip(TEXTS,('PYROCLASTE',*row))) for code,row in LABELS.items()}
def translated(text,language):return text if language=='fr' and text in TEXTS else ROWS.get(language,{}).get(text)
