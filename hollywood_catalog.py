"""Hollywood level names and campaign conclusion in every supported language."""
TITLES=('LE BOULEVARD DES PREMIÈRES','L’ENVERS DES DÉCORS','SOUS LES PROJECTEURS','LE DERNIER PLAN')
VICTORIES=('LE BOULEVARD EST FRANCHI','LES STUDIOS SONT TRAVERSÉS','LE PLATEAU EST FRANCHI','LE DERNIER PLAN EST DANS LA BOÎTE')
WORLD='HOLLYWOOD · L’ENVERS DU RÊVE'
ENDING='LE VOYAGE DES CINQ MONDES EST ACCOMPLI'
# Four names, world title, stage announcement, final announcement, final subtitle.
ROWS={
 'en':'Premiere Boulevard|Behind the Sets|Under the Spotlights|The Final Take|Hollywood · Behind the Dream|Stage cleared|The final take is in the can|The journey through five worlds is complete',
 'de':'Boulevard der Premieren|Hinter den Kulissen|Unter den Scheinwerfern|Die letzte Einstellung|Hollywood · Hinter dem Traum|Etappe geschafft|Die letzte Einstellung ist im Kasten|Die Reise durch fünf Welten ist vollendet',
 'es':'El bulevar de los estrenos|Detrás de los decorados|Bajo los focos|La última toma|Hollywood · Detrás del sueño|Etapa superada|La última toma está lista|El viaje por los cinco mundos ha terminado',
 'it':'Il viale delle prime|Dietro le scenografie|Sotto i riflettori|L’ultima ripresa|Hollywood · Dietro il sogno|Tappa superata|L’ultima ripresa è pronta|Il viaggio nei cinque mondi è compiuto',
 'pt':'O boulevard das estreias|Por trás dos cenários|Sob os refletores|A última tomada|Hollywood · Por trás do sonho|Etapa concluída|A última tomada está pronta|A viagem pelos cinco mundos está concluída',
 'nl':'De premièreboulevard|Achter de decors|Onder de schijnwerpers|De laatste opname|Hollywood · Achter de droom|Etappe voltooid|De laatste opname staat erop|De reis door vijf werelden is voltooid',
 'pl':'Bulwar premier|Za kulisami|W świetle reflektorów|Ostatnie ujęcie|Hollywood · Za kulisami marzeń|Etap ukończony|Ostatnie ujęcie gotowe|Podróż przez pięć światów dobiegła końca',
 'cs':'Bulvár premiér|Za kulisami|Pod reflektory|Poslední záběr|Hollywood · Za oponou snů|Etapa dokončena|Poslední záběr je hotov|Cesta pěti světy je u konce',
 'ro':'Bulevardul premierelor|În spatele decorurilor|Sub reflectoare|Ultimul cadru|Hollywood · În spatele visului|Etapă încheiată|Ultimul cadru este gata|Călătoria prin cele cinci lumi s-a încheiat',
 'hu':'A premierek sugárútja|A díszletek mögött|A reflektorok alatt|Az utolsó felvétel|Hollywood · Az álom mögött|Szakasz teljesítve|Az utolsó felvétel elkészült|Az öt világon át vezető utazás véget ért',
 'tr':'Galalar bulvarı|Dekorların ardında|Spotların altında|Son çekim|Hollywood · Rüyanın ardında|Etap tamamlandı|Son çekim tamamlandı|Beş dünyadaki yolculuk tamamlandı',
 'sv':'Premiärernas boulevard|Bakom kulisserna|Under strålkastarna|Den sista tagningen|Hollywood · Bakom drömmen|Etappen avklarad|Den sista tagningen är klar|Resan genom fem världar är fullbordad',
 'da':'Premierernes boulevard|Bag kulisserne|Under projektørerne|Den sidste optagelse|Hollywood · Bag drømmen|Etape gennemført|Den sidste optagelse er i kassen|Rejsen gennem fem verdener er fuldført',
 'nb':'Premierenes boulevard|Bak kulissene|Under lyskasterne|Det siste opptaket|Hollywood · Bak drømmen|Etappe fullført|Det siste opptaket er i boks|Reisen gjennom fem verdener er fullført',
 'fi':'Ensi-iltojen bulevardi|Lavasteiden takana|Valonheittimien alla|Viimeinen otto|Hollywood · Unelman takana|Etappi suoritettu|Viimeinen otto on valmis|Matka viiden maailman halki on päättynyt',
 'is':'Breiðgata frumsýninganna|Bak við leikmyndina|Undir kastljósunum|Síðasta takan|Hollywood · Bak við drauminn|Áfanga lokið|Síðasta takan er tilbúin|Ferðinni um fimm heima er lokið',
 'ru':'Бульвар премьер|За декорациями|Под прожекторами|Последний дубль|Голливуд · За кулисами мечты|Этап пройден|Последний дубль снят|Путешествие по пяти мирам завершено',
 'bg':'Булевардът на премиерите|Зад декорите|Под прожекторите|Последният дубъл|Холивуд · Зад мечтата|Етапът е завършен|Последният дубъл е заснет|Пътешествието през петте свята е завършено',
 'sr':'Булевар премијера|Иза кулиса|Под рефлекторима|Последњи кадар|Холивуд · Иза сна|Етапа завршена|Последњи кадар је снимљен|Путовање кроз пет светова је завршено',
}


def translated(text,language,level_word):
    if language not in ROWS:return None
    row=ROWS[language].split('|')
    if text==WORLD:return row[4].upper()
    if text==ENDING:return row[7].upper()
    if text==VICTORIES[-1]:return row[6].upper()
    if text in VICTORIES:return row[5].upper()
    for level,title in enumerate(TITLES,17):
        for separator in ('  /  ',' · '):
            if text==f'NIVEAU {level:02}{separator}{title}':
                return f'{level_word} {level:02}{separator}{row[level-17]}'.upper()
    return None
