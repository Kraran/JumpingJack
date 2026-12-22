"""Persistent bezel identifiers and menu translations, without rendering dependencies."""
MODES=('none','auto','egypt','greece','bavaria','new-york','hollywood','solar')
LABELS=('Aucun','Automatique','Or d’Horus','Marbre et lauriers','Pierre et chêne','Empire Art déco','Âge d’or','Éclipse solaire')
TEXTS=('Cadre d’écran',*LABELS,'Décor adapté aux marges de l’écran.')
ROWS={
 'en':('Screen bezel','None','Automatic','Egyptian','Greek','Solar eclipse','Artwork fitted to the screen margins.'),
 'de':('Bildschirmrahmen','Keiner','Automatisch','Ägyptisch','Griechisch','Sonnenfinsternis','Dekor für die Bildschirmränder.'),
 'es':('Marco de pantalla','Ninguno','Automático','Egipcio','Griego','Eclipse solar','Decoración adaptada a los márgenes.'),
 'it':('Cornice schermo','Nessuna','Automatica','Egizia','Greca','Eclissi solare','Decorazione adattata ai margini.'),
 'pt':('Moldura do ecrã','Nenhuma','Automática','Egípcia','Grega','Eclipse solar','Decoração adaptada às margens.'),
 'nl':('Schermrand','Geen','Automatisch','Egyptisch','Grieks','Zonsverduistering','Decoratie aangepast aan de schermranden.'),
 'pl':('Ramka ekranu','Brak','Automatyczna','Egipska','Grecka','Zaćmienie Słońca','Dekoracja dopasowana do brzegów ekranu.'),
 'cs':('Rámeček obrazovky','Žádný','Automatický','Egyptský','Řecký','Zatmění Slunce','Dekorace přizpůsobená okrajům obrazovky.'),
 'ro':('Rama ecranului','Fără','Automată','Egipteană','Greacă','Eclipsă solară','Decor adaptat marginilor ecranului.'),
 'hu':('Képernyőkeret','Nincs','Automatikus','Egyiptomi','Görög','Napfogyatkozás','A képernyő széléhez igazított díszítés.'),
 'tr':('Ekran çerçevesi','Yok','Otomatik','Mısır','Yunan','Güneş tutulması','Ekran kenarlarına uyarlanan süsleme.'),
 'sv':('Skärmram','Ingen','Automatisk','Egyptisk','Grekisk','Solförmörkelse','Dekor anpassad till skärmens kanter.'),
 'da':('Skærmramme','Ingen','Automatisk','Egyptisk','Græsk','Solformørkelse','Dekoration tilpasset skærmens kanter.'),
 'nb':('Skjermramme','Ingen','Automatisk','Egyptisk','Gresk','Solformørkelse','Dekor tilpasset skjermens kanter.'),
 'fi':('Näytön kehys','Ei mitään','Automaattinen','Egyptiläinen','Kreikkalainen','Auringonpimennys','Näytön reunoihin sovitettu koriste.'),
 'is':('Skjáumgjörð','Engin','Sjálfvirk','Egypsk','Grísk','Sólmyrkvi','Skraut lagað að jöðrum skjásins.'),
 'ru':('Рамка экрана','Нет','Автоматически','Египетская','Греческая','Солнечное затмение','Оформление по краям экрана.'),
 'bg':('Рамка на екрана','Без','Автоматична','Египетска','Гръцка','Слънчево затъмнение','Украса, съобразена с краищата на екрана.'),
 'sr':('Оквир екрана','Без','Аутоматски','Египатски','Грчки','Помрачење Сунца','Украс прилагођен ивицама екрана.'),
}

BAVARIA_LABELS={
 'en':'Stone and oak','de':'Stein und Eiche','es':'Piedra y roble','it':'Pietra e quercia',
 'pt':'Pedra e carvalho','nl':'Steen en eikenhout','pl':'Kamień i dąb','cs':'Kámen a dub',
 'ro':'Piatră și stejar','hu':'Kő és tölgy','tr':'Taş ve meşe','sv':'Sten och ek',
 'da':'Sten og eg','nb':'Stein og eik','fi':'Kivi ja tammi','is':'Steinn og eik',
 'ru':'Камень и дуб','bg':'Камък и дъб','sr':'Камен и храст',
}
EGYPT_LABELS={
 'en':'Gold of Horus','de':'Gold des Horus','es':'Oro de Horus','it':'Oro di Horus',
 'pt':'Ouro de Hórus','nl':'Goud van Horus','pl':'Złoto Horusa','cs':'Horovo zlato',
 'ro':'Aurul lui Horus','hu':'Hórusz aranya','tr':'Horus’un Altını','sv':'Horus guld',
 'da':'Horus’ guld','nb':'Horus’ gull','fi':'Horuksen kulta','is':'Gull Hórusar',
 'ru':'Золото Гора','bg':'Златото на Хор','sr':'Хорусово злато',
}
GREECE_LABELS={
 'en':'Marble and laurels','de':'Marmor und Lorbeer','es':'Mármol y laureles','it':'Marmo e allori',
 'pt':'Mármore e louros','nl':'Marmer en laurier','pl':'Marmur i laury','cs':'Mramor a vavříny',
 'ro':'Marmură și lauri','hu':'Márvány és babér','tr':'Mermer ve Defne','sv':'Marmor och lager',
 'da':'Marmor og laurbær','nb':'Marmor og laurbær','fi':'Marmori ja laakerit','is':'Marmari og lárviður',
 'ru':'Мрамор и лавры','bg':'Мрамор и лаври','sr':'Мермер и ловор',
}
NEW_YORK_LABELS={
 'en':'Empire Art Deco','de':'Empire-Art-déco','es':'Empire Art Déco','it':'Empire Art Déco',
 'pt':'Empire Art Déco','nl':'Empire Art Deco','pl':'Empire Art Déco','cs':'Empire Art Deco',
 'ro':'Empire Art Deco','hu':'Empire Art Deco','tr':'Empire Art Deco','sv':'Empire Art Deco',
 'da':'Empire Art Deco','nb':'Empire Art Deco','fi':'Empire Art Deco','is':'Empire Art Deco',
 'ru':'Эмпайр ар-деко','bg':'Емпайър Ар деко','sr':'Емпајер Ар деко',
}
HOLLYWOOD_LABELS={
 'en':'Golden Age','de':'Goldenes Zeitalter','es':'Edad de oro','it':'Età d’oro',
 'pt':'Era dourada','nl':'Gouden eeuw','pl':'Złota era','cs':'Zlatý věk',
 'ro':'Epoca de aur','hu':'Aranykor','tr':'Altın Çağ','sv':'Guldåldern',
 'da':'Guldalderen','nb':'Gullalderen','fi':'Kulta-aika','is':'Gullöld',
 'ru':'Золотой век','bg':'Златен век','sr':'Златно доба',
}
ROWS={code:(*row[:3],EGYPT_LABELS[code],GREECE_LABELS[code],BAVARIA_LABELS[code],NEW_YORK_LABELS[code],HOLLYWOOD_LABELS[code],*row[5:]) for code,row in ROWS.items()}


def theme_for(mode,level,page=None):
    if mode=='auto':
        if page in ('title','settings','controls','languages','bezels','load','highscores','initials','character','players','matchover','about','travel'):return 'solar'
        return 'hollywood' if 17<=level<=20 else 'new-york' if 13<=level<=16 else 'bavaria' if 9<=level<=12 else 'greece' if 5<=level<=8 else 'egypt'
    return mode if mode in ('egypt','greece','bavaria','new-york','hollywood','solar') else None
