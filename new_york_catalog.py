"""World-four names and clear announcements for all supported languages."""
TITLES=('LES QUAIS DE L’EAST RIVER','SOUS LES RAILS DE MANHATTAN','LES PORTES DU CIEL','LA COURONNE DE MANHATTAN')
VICTORIES=('LES QUAIS SONT FRANCHIS','LA VILLE EST TRAVERSÉE','LE HALL EST FRANCHI','MANHATTAN EST À VOS PIEDS')
ROWS={
 'en':'East River Quays|Under the Rails of Manhattan|The Gates of the Sky|The Crown of Manhattan|Manhattan Heights|Stage cleared',
 'de':'Die Kais am East River|Unter Manhattans Gleisen|Die Tore zum Himmel|Die Krone Manhattans|Manhattans Höhen|Etappe geschafft',
 'es':'Los muelles del East River|Bajo los raíles de Manhattan|Las puertas del cielo|La corona de Manhattan|Las alturas de Manhattan|Etapa superada',
 'it':'Le banchine dell’East River|Sotto i binari di Manhattan|Le porte del cielo|La corona di Manhattan|Le altezze di Manhattan|Tappa superata',
 'pt':'Os cais do East River|Sob os carris de Manhattan|As portas do céu|A coroa de Manhattan|As alturas de Manhattan|Etapa concluída',
 'nl':'De kades van de East River|Onder de rails van Manhattan|De poorten van de hemel|De kroon van Manhattan|De hoogten van Manhattan|Etappe voltooid',
 'pl':'Nabrzeża East River|Pod torami Manhattanu|Bramy nieba|Korona Manhattanu|Wyżyny Manhattanu|Etap ukończony',
 'cs':'Nábřeží East River|Pod kolejemi Manhattanu|Brány nebes|Koruna Manhattanu|Výšiny Manhattanu|Etapa dokončena',
 'ro':'Cheiurile East River|Sub șinele Manhattanului|Porțile cerului|Coroana Manhattanului|Înălțimile Manhattanului|Etapă încheiată',
 'hu':'Az East River rakpartjai|Manhattan sínjei alatt|Az ég kapui|Manhattan koronája|Manhattan magaslatai|Szakasz teljesítve',
 'tr':'East River rıhtımları|Manhattan raylarının altında|Gökyüzünün kapıları|Manhattan’ın tacı|Manhattan’ın yüksekleri|Etap tamamlandı',
 'sv':'East Rivers kajer|Under Manhattans räls|Himlens portar|Manhattans krona|Manhattans höjder|Etappen avklarad',
 'da':'East Rivers kajer|Under Manhattans skinner|Himlens porte|Manhattans krone|Manhattans højder|Etape gennemført',
 'nb':'East Rivers kaier|Under Manhattans skinner|Himmelens porter|Manhattans krone|Manhattans høyder|Etappe fullført',
 'fi':'East Riverin laiturit|Manhattanin raiteiden alla|Taivaan portit|Manhattanin kruunu|Manhattanin korkeudet|Etappi suoritettu',
 'is':'Bryggjur East River|Undir teinum Manhattan|Hlið himinsins|Kóróna Manhattan|Hæðir Manhattan|Áfanga lokið',
 'ru':'Причалы Ист-Ривер|Под путями Манхэттена|Врата неба|Корона Манхэттена|Высоты Манхэттена|Этап пройден',
 'bg':'Кейовете на Ийст Ривър|Под релсите на Манхатън|Небесните порти|Короната на Манхатън|Височините на Манхатън|Етапът е завършен',
 'sr':'Кејови Ист Ривера|Под шинама Менхетна|Небеске капије|Круна Менхетна|Висине Менхетна|Етапа завршена',
}


def translated(text,language,level_word):
    if language not in ROWS:return None
    row=ROWS[language].split('|')
    if text=='LES HAUTS DE MANHATTAN':return row[4].upper()
    if text in VICTORIES:return row[5].upper()
    for level,title in enumerate(TITLES,13):
        for separator in ('  /  ',' · '):
            if text==f'NIVEAU {level:02}{separator}{title}':return f'{level_word} {level:02}{separator}{row[level-13]}'.upper()
    return None
