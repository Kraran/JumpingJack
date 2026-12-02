"""Localized five-world loading captions and opening-film hint."""
ROWS={
'fr':('Cinq mondes, une aventure','Cliquez ou appuyez sur une touche pour passer','Ouverture des cinq mondes…','Préparation de l’introduction…','Gizeh|Athènes|Neuschwanstein|New York|Hollywood','Préparation : {}…'),
'en':('Five worlds, one adventure','Click or press a button to skip','Opening the five worlds…','Preparing the introduction…','Giza|Athens|Neuschwanstein|New York|Hollywood','Preparing: {}…'),
'de':('Fünf Welten, ein Abenteuer','Klicken oder Taste drücken zum Überspringen','Die fünf Welten öffnen sich…','Intro wird vorbereitet…','Gizeh|Athen|Neuschwanstein|New York|Hollywood','Vorbereitung: {}…'),
'es':('Cinco mundos, una aventura','Haz clic o pulsa un botón para saltar','Abriendo los cinco mundos…','Preparando la introducción…','Guiza|Atenas|Neuschwanstein|Nueva York|Hollywood','Preparando: {}…'),
'it':('Cinque mondi, un’avventura','Fai clic o premi un tasto per saltare','Apertura dei cinque mondi…','Preparazione dell’introduzione…','Giza|Atene|Neuschwanstein|New York|Hollywood','Preparazione: {}…'),
'pt':('Cinco mundos, uma aventura','Clica ou prime um botão para saltar','A abrir os cinco mundos…','A preparar a introdução…','Gizé|Atenas|Neuschwanstein|Nova Iorque|Hollywood','A preparar: {}…'),
'nl':('Vijf werelden, één avontuur','Klik of druk op een knop om over te slaan','De vijf werelden openen…','Intro voorbereiden…','Gizeh|Athene|Neuschwanstein|New York|Hollywood','Voorbereiden: {}…'),
'pl':('Pięć światów, jedna przygoda','Kliknij lub naciśnij przycisk, aby pominąć','Otwieranie pięciu światów…','Przygotowywanie wprowadzenia…','Giza|Ateny|Neuschwanstein|Nowy Jork|Hollywood','Przygotowywanie: {}…'),
'cs':('Pět světů, jedno dobrodružství','Kliknutím nebo tlačítkem přeskočíte úvod','Otevírání pěti světů…','Příprava úvodu…','Gíza|Atény|Neuschwanstein|New York|Hollywood','Příprava: {}…'),
'ro':('Cinci lumi, o aventură','Clic sau apăsați un buton pentru a sări','Deschiderea celor cinci lumi…','Se pregătește introducerea…','Giza|Atena|Neuschwanstein|New York|Hollywood','Se pregătește: {}…'),
'hu':('Öt világ, egy kaland','Kattints vagy nyomj gombot a kihagyáshoz','Az öt világ megnyitása…','A bevezető előkészítése…','Gíza|Athén|Neuschwanstein|New York|Hollywood','Előkészítés: {}…'),
'tr':('Beş dünya, tek macera','Atlamak için tıklayın veya bir tuşa basın','Beş dünya açılıyor…','Giriş hazırlanıyor…','Gize|Atina|Neuschwanstein|New York|Hollywood','Hazırlanıyor: {}…'),
'sv':('Fem världar, ett äventyr','Klicka eller tryck på en knapp för att hoppa över','Öppnar de fem världarna…','Förbereder introduktionen…','Giza|Aten|Neuschwanstein|New York|Hollywood','Förbereder: {}…'),
'da':('Fem verdener, ét eventyr','Klik eller tryk på en knap for at springe over','Åbner de fem verdener…','Forbereder introduktionen…','Giza|Athen|Neuschwanstein|New York|Hollywood','Forbereder: {}…'),
'nb':('Fem verdener, ett eventyr','Klikk eller trykk på en knapp for å hoppe over','Åpner de fem verdenene…','Forbereder introduksjonen…','Giza|Aten|Neuschwanstein|New York|Hollywood','Forbereder: {}…'),
'fi':('Viisi maailmaa, yksi seikkailu','Ohita napsauttamalla tai painamalla painiketta','Avataan viisi maailmaa…','Valmistellaan alkua…','Giza|Ateena|Neuschwanstein|New York|Hollywood','Valmistellaan: {}…'),
'is':('Fimm heimar, eitt ævintýri','Smelltu eða ýttu á hnapp til að sleppa','Opna heimana fimm…','Undirbý inngang…','Gísa|Aþena|Neuschwanstein|New York|Hollywood','Undirbý: {}…'),
'ru':('Пять миров, одно приключение','Щёлкните или нажмите кнопку, чтобы пропустить','Открываем пять миров…','Подготовка вступления…','Гиза|Афины|Нойшванштайн|Нью-Йорк|Голливуд','Подготовка: {}…'),
'bg':('Пет свята, едно приключение','Щракнете или натиснете бутон за пропускане','Отваряне на петте свята…','Подготовка на въведението…','Гиза|Атина|Нойшванщайн|Ню Йорк|Холивуд','Подготовка: {}…'),
'sr':('Пет светова, једна авантура','Кликните или притисните дугме за прескакање','Отварање пет светова…','Припрема увода…','Гиза|Атина|Нојшванштајн|Њујорк|Холивуд','Припрема: {}…'),
}

SF_ROWS={
'fr':('Synchronisation des coordonnées spatio-temporelles…','Stabilisation du noyau solaire…','Alignement des cinq portails…'),
'en':('Synchronizing space-time coordinates…','Stabilizing the solar core…','Aligning the five portals…'),
'de':('Raumzeitkoordinaten synchronisieren…','Sonnenkern stabilisieren…','Die fünf Portale ausrichten…'),
'es':('Sincronizando coordenadas espaciotemporales…','Estabilizando el núcleo solar…','Alineando los cinco portales…'),
'it':('Sincronizzazione delle coordinate spaziotemporali…','Stabilizzazione del nucleo solare…','Allineamento dei cinque portali…'),
'pt':('A sincronizar coordenadas espaciotemporais…','A estabilizar o núcleo solar…','A alinhar os cinco portais…'),
'nl':('Ruimtetijdcoördinaten synchroniseren…','De zonnekern stabiliseren…','De vijf portalen uitlijnen…'),
'pl':('Synchronizacja współrzędnych czasoprzestrzennych…','Stabilizacja jądra słonecznego…','Ustawianie pięciu portali…'),
'cs':('Synchronizace časoprostorových souřadnic…','Stabilizace slunečního jádra…','Zarovnávání pěti portálů…'),
'ro':('Sincronizarea coordonatelor spațiu-timp…','Stabilizarea nucleului solar…','Alinierea celor cinci portaluri…'),
'hu':('Téridő-koordináták szinkronizálása…','A napmag stabilizálása…','Az öt portál összehangolása…'),
'tr':('Uzay-zaman koordinatları eşitleniyor…','Güneş çekirdeği dengeleniyor…','Beş geçit hizalanıyor…'),
'sv':('Synkroniserar rumtidskoordinater…','Stabiliserar solkärnan…','Riktar in de fem portalerna…'),
'da':('Synkroniserer rumtidskoordinater…','Stabiliserer solkernen…','Justerer de fem portaler…'),
'nb':('Synkroniserer romtidskoordinater…','Stabiliserer solkjernen…','Justerer de fem portalene…'),
'fi':('Synkronoidaan aika-avaruuskoordinaatteja…','Vakautetaan aurinkoydintä…','Kohdistetaan viisi portaalia…'),
'is':('Samstilli rúmtímahnit…','Stöðga sólkjarnann…','Stilli gáttirnar fimm…'),
'ru':('Синхронизация пространственно-временных координат…','Стабилизация солнечного ядра…','Выравнивание пяти порталов…'),
'bg':('Синхронизиране на пространствено-времевите координати…','Стабилизиране на слънчевото ядро…','Подравняване на петте портала…'),
'sr':('Синхронизација просторно-временских координата…','Стабилизација сунчевог језгра…','Поравнавање пет портала…'),
}


def translated(text,language):
    if text in SF_ROWS['fr']:return SF_ROWS.get(language,SF_ROWS['en'])[SF_ROWS['fr'].index(text)]
    source=ROWS['fr'];row=ROWS.get(language,ROWS['en'])
    if text in source[:4]:return row[source.index(text)]
    worlds=source[4].split('|');localized=row[4].split('|')
    for start,end in ((0,3),(3,5),(0,5)):
        if text==' · '.join(worlds[start:end]):return ' · '.join(localized[start:end])
    for index,world in enumerate(worlds):
        if text==source[5].format(world):return row[5].format(localized[index])
    return None
