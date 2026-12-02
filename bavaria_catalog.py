"""World-three labels for all supported menu languages."""
TITLES=('LES SENTIERS DE BAVIÈRE','LA ROUTE DES HAUTES PORTES','LES SALLES DU ROI','LA TOUR DES CIMES')
VICTORIES=('LE BELVÉDÈRE EST ATTEINT','LES PORTES SONT FRANCHIES','LES SALLES SONT FRANCHIES','LES CIMES SONT ATTEINTES')
# Four level names, the world title, and the shared level-clear announcement.
ROWS={
 'en':'Bavarian Trails|The Road to the High Gates|The Royal Halls|The Tower of Peaks|The King’s Peaks|Stage cleared',
 'de':'Bayerische Pfade|Der Weg zum Hohen Tor|Die Königssäle|Der Gipfelturm|Die Gipfel des Königs|Etappe geschafft',
 'es':'Los senderos de Baviera|La ruta de las altas puertas|Las salas del rey|La torre de las cumbres|Las cumbres del rey|Etapa superada',
 'it':'I sentieri della Baviera|La via delle alte porte|Le sale del re|La torre delle cime|Le cime del re|Tappa superata',
 'pt':'Os trilhos da Baviera|O caminho das altas portas|As salas do rei|A torre dos cumes|Os cumes do rei|Etapa concluída',
 'nl':'De Beierse paden|De weg naar de hoge poorten|De koninklijke zalen|De bergtoren|De toppen van de koning|Etappe voltooid',
 'pl':'Bawarskie szlaki|Droga do wysokich bram|Królewskie sale|Wieża szczytów|Szczyty króla|Etap ukończony',
 'cs':'Bavorské stezky|Cesta k vysokým branám|Královské sály|Věž vrcholů|Královy vrcholy|Etapa dokončena',
 'ro':'Potecile Bavariei|Drumul porților înalte|Sălile regelui|Turnul culmilor|Culmile regelui|Etapă încheiată',
 'hu':'Bajor ösvények|Út a magas kapukhoz|A király termei|A csúcsok tornya|A király csúcsai|Szakasz teljesítve',
 'tr':'Bavyera patikaları|Yüksek kapılara giden yol|Kralın salonları|Zirveler kulesi|Kralın zirveleri|Etap tamamlandı',
 'sv':'Bayerns stigar|Vägen till de höga portarna|Kungens salar|Topparnas torn|Kungens toppar|Etappen avklarad',
 'da':'Bayerns stier|Vejen til de høje porte|Kongens sale|Tindenes tårn|Kongens tinder|Etape gennemført',
 'nb':'Bayerns stier|Veien til de høye portene|Kongens saler|Tindenes tårn|Kongens tinder|Etappe fullført',
 'fi':'Baijerin polut|Korkeiden porttien tie|Kuninkaan salit|Huippujen torni|Kuninkaan huiput|Etappi suoritettu',
 'is':'Stígar Bæjaralands|Leiðin að háu hliðunum|Salir konungs|Turn tindanna|Tindar konungs|Áfanga lokið',
 'ru':'Баварские тропы|Дорога к высоким воротам|Королевские залы|Башня вершин|Вершины короля|Этап пройден',
 'bg':'Баварските пътеки|Пътят към високите порти|Кралските зали|Кулата на върховете|Върховете на краля|Етапът е завършен',
 'sr':'Баварске стазе|Пут до високих капија|Краљевске дворане|Кула врхова|Краљеви врхови|Етапа завршена',
}


def translated(text,language,level_word):
    if language not in ROWS:return None
    row=ROWS[language].split('|')
    if text=='LES CIMES DU ROI':return row[4].upper()
    if text in VICTORIES:return row[5].upper()
    for level,title in enumerate(TITLES,9):
        for separator in ('  /  ',' · '):
            if text==f'NIVEAU {level:02}{separator}{title}':return f'{level_word} {level:02}{separator}{row[level-9]}'.upper()
    return None
