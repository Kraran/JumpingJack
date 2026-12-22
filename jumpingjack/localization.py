"""Offline Latin/Cyrillic interface catalog and reusable UI formatters."""
import re
from functools import lru_cache

LANGUAGES=(('fr','Français'),('en','English'),('de','Deutsch'),('es','Español'),
           ('it','Italiano'),('pt','Português'),('nl','Nederlands'),('pl','Polski'),
           ('cs','Čeština'),('ro','Română'),('hu','Magyar'),('tr','Türkçe'),
           ('sv','Svenska'),('da','Dansk'),('nb','Norsk (bokmål)'),('fi','Suomi'),
           ('is','Íslenska'),('ru','Русский'),('bg','Български'),('sr','Српски'))
CODES=tuple(code for code,name in LANGUAGES)
CORE_KEYS='play|settings|load|quit|resume|save|main_menu|display|sound|rumble|fps_counter|controls|back|language|fullscreen|windowed|on|off|shown|hidden|overwrite|cancel|slot|empty_slot|corrupt_slot|incompatible_slot|level|lives|progress|shards|medallions|energy|time|keyboard|controller|move|jump_glide|drop|crouch|solar_ray|space|down|choose|confirm|restart|shoot|hold|glide|loading|ready|scenery|river_dunes|temple_interior|world|hero_animations|crocodiles|scarabs|platforms_traps|guardians|collectibles|menus_sound|textures|warmup|saved|left_stick|dpad|up|jump|vsync'.split('|')
CORE_ROWS={
'fr':'Jouer|Configuration|Charger une partie|Quitter|Reprendre|Sauvegarder|Menu principal|Affichage|Effets sonores|Vibrations manette|Compteur FPS|Commandes|Retour|Langue|Plein écran|Fenêtre|Activés|Coupés|Affiché|Masqué|Écraser cette sauvegarde|Annuler|Emplacement|Case vide|Fichier illisible ou endommagé|Version de sauvegarde incompatible|Niveau|Vies|Parcours|Éclats|Médaillons|Énergie|Temps|Clavier|Manette|Se déplacer|Sauter / planer|Descendre d’une plateforme|S’accroupir|Rayon solaire|Espace|Bas|Choisir|Valider|Recommencer|Tir|Maintenir|Planer|Chargement|Prêt pour l’aventure|Décors|Nil et dunes|Intérieur du temple|Monde|Animations du héros|Crocodiles|Scarabées|Plateformes et pièges|Gardiens solaires|Cristaux et médaillons|Menus et sons|Textures|Préchauffage du rendu|Sauvegardé|Stick gauche|Croix|Haut|Saut|Synchro verticale',
'en':'Play|Settings|Load game|Quit|Resume|Save game|Main menu|Display|Sound effects|Controller vibration|FPS counter|Controls|Back|Language|Fullscreen|Windowed|On|Off|Shown|Hidden|Overwrite save|Cancel|Slot|Empty slot|Unreadable or damaged file|Incompatible save version|Level|Lives|Progress|Shards|Medallions|Energy|Time|Keyboard|Controller|Move|Jump / glide|Drop through platform|Crouch|Solar ray|Space|Down|Choose|Confirm|Restart|Fire|Hold|Glide|Loading|Ready for adventure|Scenery|Nile and dunes|Temple interior|World|Hero animations|Crocodiles|Scarabs|Platforms and traps|Solar guardians|Crystals and medallions|Menus and sound|Textures|Renderer warmup|Saved|Left stick|D-pad|Up|Jump|VSync',
'de':'Spielen|Einstellungen|Spiel laden|Beenden|Fortsetzen|Spiel speichern|Hauptmenü|Anzeige|Soundeffekte|Controller-Vibration|FPS-Anzeige|Steuerung|Zurück|Sprache|Vollbild|Fenster|Ein|Aus|Sichtbar|Ausgeblendet|Spielstand überschreiben|Abbrechen|Speicherplatz|Leer|Datei unlesbar oder beschädigt|Inkompatible Spielstandversion|Level|Leben|Fortschritt|Splitter|Medaillons|Energie|Zeit|Tastatur|Controller|Bewegen|Springen / Gleiten|Plattform verlassen|Ducken|Sonnenstrahl|Leertaste|Unten|Wählen|Bestätigen|Neustart|Schießen|Halten|Gleiten|Laden|Bereit fürs Abenteuer|Kulissen|Nil und Dünen|Tempelinneres|Welt|Heldenanimationen|Krokodile|Skarabäen|Plattformen und Fallen|Sonnenwächter|Kristalle und Medaillons|Menüs und Ton|Texturen|Grafik vorbereiten|Gespeichert|Linker Stick|Steuerkreuz|Oben|Sprung|VSync',
'es':'Jugar|Configuración|Cargar partida|Salir|Continuar|Guardar partida|Menú principal|Pantalla|Efectos de sonido|Vibración del mando|Contador FPS|Controles|Volver|Idioma|Pantalla completa|Ventana|Activado|Desactivado|Visible|Oculto|Sobrescribir partida|Cancelar|Ranura|Ranura vacía|Archivo ilegible o dañado|Versión de guardado incompatible|Nivel|Vidas|Progreso|Fragmentos|Medallones|Energía|Tiempo|Teclado|Mando|Moverse|Saltar / planear|Bajar de plataforma|Agacharse|Rayo solar|Espacio|Abajo|Elegir|Confirmar|Reiniciar|Disparar|Mantener|Planear|Cargando|Listo para la aventura|Escenarios|Nilo y dunas|Interior del templo|Mundo|Animaciones del héroe|Cocodrilos|Escarabajos|Plataformas y trampas|Guardianes solares|Cristales y medallones|Menús y sonido|Texturas|Preparación del renderizado|Guardado|Palanca izquierda|Cruceta|Arriba|Salto|Sincro vertical',
'it':'Gioca|Impostazioni|Carica partita|Esci|Riprendi|Salva partita|Menu principale|Schermo|Effetti sonori|Vibrazione controller|Contatore FPS|Comandi|Indietro|Lingua|Schermo intero|Finestra|Attivo|Disattivo|Visibile|Nascosto|Sovrascrivi salvataggio|Annulla|Slot|Slot vuoto|File illeggibile o danneggiato|Versione di salvataggio incompatibile|Livello|Vite|Progresso|Frammenti|Medaglioni|Energia|Tempo|Tastiera|Controller|Muoviti|Salta / plana|Scendi dalla piattaforma|Accovacciati|Raggio solare|Spazio|Giù|Scegli|Conferma|Ricomincia|Spara|Tieni premuto|Plana|Caricamento|Pronto per l’avventura|Scenari|Nilo e dune|Interno del tempio|Mondo|Animazioni dell’eroe|Coccodrilli|Scarabei|Piattaforme e trappole|Guardiani solari|Cristalli e medaglioni|Menu e suoni|Texture|Preparazione grafica|Salvato|Stick sinistro|Croce direzionale|Su|Salto|Sincro verticale',
'pt':'Jogar|Definições|Carregar jogo|Sair|Continuar|Guardar jogo|Menu principal|Ecrã|Efeitos sonoros|Vibração do comando|Contador FPS|Controlos|Voltar|Idioma|Ecrã inteiro|Janela|Ativado|Desativado|Visível|Oculto|Substituir gravação|Cancelar|Posição|Posição vazia|Ficheiro ilegível ou danificado|Versão da gravação incompatível|Nível|Vidas|Progresso|Fragmentos|Medalhões|Energia|Tempo|Teclado|Comando|Mover|Saltar / planar|Descer da plataforma|Agachar|Raio solar|Espaço|Baixo|Escolher|Confirmar|Recomeçar|Disparar|Manter|Planar|A carregar|Pronto para a aventura|Cenários|Nilo e dunas|Interior do templo|Mundo|Animações do herói|Crocodilos|Escaravelhos|Plataformas e armadilhas|Guardiões solares|Cristais e medalhões|Menus e sons|Texturas|Preparação gráfica|Guardado|Manípulo esquerdo|Botões direcionais|Cima|Salto|Sincro vertical',
'nl':'Spelen|Instellingen|Spel laden|Afsluiten|Hervatten|Spel opslaan|Hoofdmenu|Beeld|Geluidseffecten|Controllertrilling|FPS-teller|Besturing|Terug|Taal|Volledig scherm|Venster|Aan|Uit|Zichtbaar|Verborgen|Opslag overschrijven|Annuleren|Vak|Leeg vak|Onleesbaar of beschadigd bestand|Niet-compatibele opslagversie|Level|Levens|Voortgang|Scherven|Medaillons|Energie|Tijd|Toetsenbord|Controller|Bewegen|Springen / zweven|Door platform zakken|Hurken|Zonnestraal|Spatie|Omlaag|Kiezen|Bevestigen|Herstarten|Schieten|Vasthouden|Zweven|Laden|Klaar voor het avontuur|Omgeving|Nijl en duinen|Tempelinterieur|Wereld|Heldanimaties|Krokodillen|Scarabeeën|Platformen en vallen|Zonnewachters|Kristallen en medaillons|Menu’s en geluid|Texturen|Beeld voorbereiden|Opgeslagen|Linkerstick|Richtingsknoppen|Omhoog|Sprong|VSync',
'pl':'Graj|Ustawienia|Wczytaj grę|Wyjdź|Wznów|Zapisz grę|Menu główne|Obraz|Efekty dźwiękowe|Wibracje kontrolera|Licznik FPS|Sterowanie|Wstecz|Język|Pełny ekran|Okno|Włączone|Wyłączone|Widoczny|Ukryty|Nadpisz zapis|Anuluj|Miejsce|Puste miejsce|Plik nieczytelny lub uszkodzony|Niezgodna wersja zapisu|Poziom|Życia|Postęp|Odłamki|Medaliony|Energia|Czas|Klawiatura|Kontroler|Ruch|Skok / szybowanie|Zejdź z platformy|Kucnij|Promień słoneczny|Spacja|Dół|Wybierz|Potwierdź|Zacznij od nowa|Strzał|Przytrzymaj|Szybuj|Wczytywanie|Przygoda czeka|Sceneria|Nil i wydmy|Wnętrze świątyni|Świat|Animacje bohatera|Krokodyle|Skarabeusze|Platformy i pułapki|Słoneczni strażnicy|Kryształy i medaliony|Menu i dźwięki|Tekstury|Przygotowanie grafiki|Zapisano|Lewy drążek|Krzyżak|Góra|Skok|VSync',
'cs':'Hrát|Nastavení|Načíst hru|Ukončit|Pokračovat|Uložit hru|Hlavní nabídka|Obraz|Zvukové efekty|Vibrace ovladače|Počítadlo FPS|Ovládání|Zpět|Jazyk|Celá obrazovka|Okno|Zapnuto|Vypnuto|Zobrazeno|Skryto|Přepsat pozici|Zrušit|Pozice|Prázdná pozice|Nečitelný nebo poškozený soubor|Nekompatibilní verze pozice|Úroveň|Životy|Postup|Úlomky|Medailony|Energie|Čas|Klávesnice|Ovladač|Pohyb|Skok / plachtění|Seskočit z plošiny|Přikrčit se|Sluneční paprsek|Mezerník|Dolů|Vybrat|Potvrdit|Restartovat|Střelba|Držet|Plachtit|Načítání|Dobrodružství čeká|Prostředí|Nil a duny|Vnitřek chrámu|Svět|Animace hrdiny|Krokodýli|Skarabové|Plošiny a pasti|Sluneční strážci|Krystaly a medailony|Nabídky a zvuky|Textury|Příprava grafiky|Uloženo|Levá páčka|Směrový kříž|Nahoru|Skok|VSync',
'ro':'Joacă|Configurare|Încarcă jocul|Ieșire|Continuă|Salvează jocul|Meniu principal|Afișare|Efecte sonore|Vibrații controler|Contor FPS|Comenzi|Înapoi|Limbă|Ecran complet|Fereastră|Activat|Dezactivat|Vizibil|Ascuns|Suprascrie salvarea|Anulează|Slot|Slot gol|Fișier ilizibil sau deteriorat|Versiune de salvare incompatibilă|Nivel|Vieți|Progres|Fragmente|Medalioane|Energie|Timp|Tastatură|Controler|Deplasare|Salt / planare|Coboară de pe platformă|Ghemuire|Rază solară|Spațiu|Jos|Alege|Confirmă|Reîncepe|Trage|Ține apăsat|Planează|Se încarcă|Gata de aventură|Decoruri|Nil și dune|Interiorul templului|Lume|Animațiile eroului|Crocodili|Scarabei|Platforme și capcane|Gardieni solari|Cristale și medalioane|Meniuri și sunete|Texturi|Pregătire grafică|Salvat|Manetă stângă|Butoane direcționale|Sus|Salt|Sincro verticală',
'hu':'Játék|Beállítások|Játék betöltése|Kilépés|Folytatás|Játék mentése|Főmenü|Kép|Hangeffektusok|Kontrollerrezgés|FPS-számláló|Irányítás|Vissza|Nyelv|Teljes képernyő|Ablak|Be|Ki|Látható|Rejtett|Mentés felülírása|Mégse|Hely|Üres hely|Olvashatatlan vagy sérült fájl|Nem kompatibilis mentésverzió|Pálya|Életek|Haladás|Szilánkok|Medálok|Energia|Idő|Billentyűzet|Kontroller|Mozgás|Ugrás / siklás|Leugrás a platformról|Guggolás|Napsugár|Szóköz|Le|Választás|Megerősítés|Újrakezdés|Lövés|Nyomva tartás|Siklás|Betöltés|Kalandra kész|Díszletek|Nílus és dűnék|Templombelső|Világ|Hősanimációk|Krokodilok|Szkarabeuszok|Platformok és csapdák|Napőrzők|Kristályok és medálok|Menük és hangok|Textúrák|Grafika előkészítése|Mentve|Bal kar|Iránygombok|Fel|Ugrás|VSync',
'tr':'Oyna|Ayarlar|Oyunu yükle|Çıkış|Devam et|Oyunu kaydet|Ana menü|Görüntü|Ses efektleri|Kontrolcü titreşimi|FPS sayacı|Kontroller|Geri|Dil|Tam ekran|Pencere|Açık|Kapalı|Görünür|Gizli|Kaydın üzerine yaz|İptal|Yuva|Boş yuva|Dosya okunamıyor veya bozuk|Uyumsuz kayıt sürümü|Bölüm|Canlar|İlerleme|Parçalar|Madalyonlar|Enerji|Süre|Klavye|Kontrolcü|Hareket|Zıpla / süzül|Platformdan in|Çömel|Güneş ışını|Boşluk|Aşağı|Seç|Onayla|Yeniden başlat|Ateş|Basılı tut|Süzül|Yükleniyor|Maceraya hazır|Dekorlar|Nil ve kumullar|Tapınağın içi|Dünya|Kahraman animasyonları|Timsahlar|Böcekler|Platformlar ve tuzaklar|Güneş muhafızları|Kristaller ve madalyonlar|Menüler ve sesler|Dokular|Grafik hazırlığı|Kaydedildi|Sol çubuk|Yön tuşları|Yukarı|Zıpla|VSync',
'ru':'Играть|Настройки|Загрузить игру|Выход|Продолжить|Сохранить игру|Главное меню|Экран|Звуковые эффекты|Вибрация геймпада|Счётчик FPS|Управление|Назад|Язык|Полный экран|Окно|Включено|Выключено|Показан|Скрыт|Перезаписать сохранение|Отмена|Ячейка|Пустая ячейка|Файл не читается или повреждён|Несовместимая версия сохранения|Уровень|Жизни|Прогресс|Осколки|Медальоны|Энергия|Время|Клавиатура|Геймпад|Движение|Прыжок / парение|Спуститься с платформы|Присесть|Солнечный луч|Пробел|Вниз|Выбрать|Подтвердить|Начать заново|Выстрел|Удерживать|Парить|Загрузка|Всё готово к приключению|Декорации|Нил и дюны|Внутри храма|Мир|Анимации героя|Крокодилы|Скарабеи|Платформы и ловушки|Солнечные стражи|Кристаллы и медальоны|Меню и звуки|Текстуры|Подготовка графики|Сохранено|Левый стик|Крестовина|Вверх|Прыжок|Верт. синхр.',
'bg':'Играй|Настройки|Зареди игра|Изход|Продължи|Запази игра|Главно меню|Екран|Звукови ефекти|Вибрация на контролера|Брояч FPS|Управление|Назад|Език|Цял екран|Прозорец|Включено|Изключено|Показан|Скрит|Презапиши записа|Отказ|Слот|Празен слот|Нечетим или повреден файл|Несъвместима версия на записа|Ниво|Животи|Напредък|Отломки|Медальони|Енергия|Време|Клавиатура|Контролер|Движение|Скок / реене|Слез от платформата|Клекни|Слънчев лъч|Интервал|Надолу|Избери|Потвърди|Започни отново|Стрелба|Задръж|Рей се|Зареждане|Готово за приключение|Декори|Нил и дюни|Вътрешност на храма|Свят|Анимации на героя|Крокодили|Скарабеи|Платформи и капани|Слънчеви пазители|Кристали и медальони|Менюта и звуци|Текстури|Подготовка на графиката|Запазено|Ляв стик|Кръстачка|Нагоре|Скок|Верт. синхр.',
'sr':'Играј|Подешавања|Учитај игру|Излаз|Настави|Сачувај игру|Главни мени|Приказ|Звучни ефекти|Вибрација контролера|Бројач FPS|Контроле|Назад|Језик|Цео екран|Прозор|Укључено|Искључено|Приказано|Скривено|Препиши сачувану игру|Откажи|Место|Празно место|Нечитљива или оштећена датотека|Некомпатибилна верзија записа|Ниво|Животи|Напредак|Крхотине|Медаљони|Енергија|Време|Тастатура|Контролер|Кретање|Скок / лебдење|Сиђи са платформе|Чучни|Сунчев зрак|Размак|Доле|Изабери|Потврди|Почни поново|Пуцај|Држи|Лебди|Учитавање|Спремно за авантуру|Сценографија|Нил и дине|Унутрашњост храма|Свет|Анимације јунака|Крокодили|Скарабеји|Платформе и замке|Сунчеви чувари|Кристали и медаљони|Менији и звуци|Текстуре|Припрема графике|Сачувано|Лева палица|Смерни тастери|Горе|Скок|Верт. синхр.',
}

CORE_ROWS.update({
'sv':'Spela|Inställningar|Läs in spel|Avsluta|Fortsätt|Spara spel|Huvudmeny|Bild|Ljudeffekter|Handkontrollens vibration|FPS-räknare|Kontroller|Tillbaka|Språk|Helskärm|Fönster|På|Av|Visad|Dold|Skriv över sparfil|Avbryt|Plats|Tom plats|Oläslig eller skadad fil|Inkompatibel sparversion|Nivå|Liv|Framsteg|Skärvor|Medaljonger|Energi|Tid|Tangentbord|Handkontroll|Förflytta dig|Hoppa / glidflyg|Hoppa ner från plattform|Huka dig|Solstråle|Mellanslag|Ner|Välj|Bekräfta|Börja om|Skjut|Håll inne|Glidflyg|Läser in|Redo för äventyret|Miljöer|Nilen och sanddynerna|Templets inre|Värld|Hjältens animationer|Krokodiler|Skarabéer|Plattformar och fällor|Solväktare|Kristaller och medaljonger|Menyer och ljud|Texturer|Förbereder grafiken|Sparat|Vänster spak|Styrkors|Upp|Hopp|VSync',
'da':'Spil|Indstillinger|Indlæs spil|Afslut|Fortsæt|Gem spil|Hovedmenu|Skærm|Lydeffekter|Controllerens vibration|FPS-tæller|Styring|Tilbage|Sprog|Fuld skærm|Vindue|Til|Fra|Vist|Skjult|Overskriv gemt spil|Annuller|Plads|Tom plads|Ulæselig eller beskadiget fil|Inkompatibel gemmeversion|Niveau|Liv|Fremskridt|Skår|Medaljoner|Energi|Tid|Tastatur|Controller|Bevæg dig|Hop / svæv|Hop ned fra platform|Sæt dig på hug|Solstråle|Mellemrum|Ned|Vælg|Bekræft|Start forfra|Skyd|Hold inde|Svæv|Indlæser|Klar til eventyret|Omgivelser|Nilen og klitterne|Templets indre|Verden|Heltens animationer|Krokodiller|Skarabæer|Platforme og fælder|Solvogtere|Krystaller og medaljoner|Menuer og lyd|Teksturer|Forbereder grafikken|Gemt|Venstre pind|Retningsknapper|Op|Hop|VSync',
'nb':'Spill|Innstillinger|Last inn spill|Avslutt|Fortsett|Lagre spill|Hovedmeny|Skjerm|Lydeffekter|Kontrollervibrasjon|FPS-teller|Kontroller|Tilbake|Språk|Fullskjerm|Vindu|På|Av|Vist|Skjult|Overskriv lagring|Avbryt|Plass|Tom plass|Uleselig eller skadet fil|Inkompatibel lagringsversjon|Nivå|Liv|Fremdrift|Skår|Medaljonger|Energi|Tid|Tastatur|Kontroller|Beveg deg|Hopp / svev|Hopp ned fra plattform|Sett deg på huk|Solstråle|Mellomrom|Ned|Velg|Bekreft|Start på nytt|Skyt|Hold inne|Svev|Laster inn|Klar for eventyret|Omgivelser|Nilen og sanddynene|Tempelets indre|Verden|Heltens animasjoner|Krokodiller|Skarabeer|Plattformer og feller|Solvoktere|Krystaller og medaljonger|Menyer og lyd|Teksturer|Forbereder grafikken|Lagret|Venstre spak|Retningsknapper|Opp|Hopp|VSync',
'fi':'Pelaa|Asetukset|Lataa peli|Lopeta|Jatka|Tallenna peli|Päävalikko|Näyttö|Äänitehosteet|Ohjaimen värinä|FPS-laskuri|Ohjaimet|Takaisin|Kieli|Koko näyttö|Ikkuna|Päällä|Pois|Näkyvissä|Piilotettu|Korvaa tallennus|Peruuta|Paikka|Tyhjä paikka|Tiedostoa ei voi lukea tai se on vioittunut|Yhteensopimaton tallennusversio|Taso|Elämät|Edistyminen|Sirpaleet|Medaljongit|Energia|Aika|Näppäimistö|Ohjain|Liiku|Hyppää / liidä|Hyppää alas tasanteelta|Kyykisty|Aurinkosäde|Välilyönti|Alas|Valitse|Vahvista|Aloita alusta|Ammu|Pidä painettuna|Liidä|Ladataan|Valmiina seikkailuun|Maisemat|Niili ja dyynit|Temppelin sisätilat|Maailma|Sankarin animaatiot|Krokotiilit|Skarabeet|Tasanteet ja ansat|Auringonvartijat|Kristallit ja medaljongit|Valikot ja äänet|Tekstuurit|Grafiikan valmistelu|Tallennettu|Vasen sauva|Ristiohjain|Ylös|Hyppy|VSync',
'is':'Spila|Stillingar|Hlaða leik|Hætta|Halda áfram|Vista leik|Aðalvalmynd|Skjár|Hljóðbrellur|Titringur stýringar|FPS-teljari|Stýringar|Til baka|Tungumál|Heill skjár|Gluggi|Kveikt|Slökkt|Sýnilegt|Falið|Yfirskrifa vistun|Hætta við|Reitur|Tómur reitur|Ólæsileg eða skemmd skrá|Ósamhæf útgáfa vistunar|Borð|Líf|Framvinda|Brot|Hengiskraut|Orka|Tími|Lyklaborð|Stýring|Hreyfa sig|Stökkva / svífa|Stökkva niður af palli|Setjast á hækjur|Sólargeisli|Bilslá|Niður|Velja|Staðfesta|Byrja aftur|Skjóta|Halda inni|Svífa|Hleður|Tilbúið í ævintýri|Umhverfi|Níl og sandöldur|Inni í musterinu|Heimur|Hreyfingar hetjunnar|Krókódílar|Skarabear|Pallar og gildrur|Sólverðir|Kristallar og hengiskraut|Valmyndir og hljóð|Áferðir|Undirbúningur grafíkur|Vistað|Vinstri stýripinni|Stefnuhnappar|Upp|Stökk|VSync',
})

CORE={}
for code,row in CORE_ROWS.items():
    values=row.split('|')
    if len(values)!=len(CORE_KEYS):raise ValueError(f'{code}: {len(values)} labels, expected {len(CORE_KEYS)}')
    CORE[code]=dict(zip(CORE_KEYS,values))

SENTENCE_KEYS='brand|tagline|three_lives|wait|adjust|preferences1|preferences2|connected|disconnected|choose_save|choose_load|overwrite_title|overwrite_explain|settings_error|save_error|load_error|unavailable|lost_lives|level1|level2|level3|end1|end2|end3|checkpoint|extra_life|solar_energy|empty_energy|low_energy|river_warning|language_hint|prepare_adventure|escape_quit|game_over'.split('|')
SENTENCE_ROWS={
'fr':'Les sables d’Horus|Un saut vers les dieux. Une cape contre le vent.|Trois vies. Un désert à traverser.|L’aventure vous attend.|Réglez votre aventure.|Les choix sont conservés|au prochain lancement.|Manette connectée|Manette déconnectée. Rebranchez-la ou reprenez au clavier.|Choisissez un emplacement.|Choisissez la partie à reprendre.|Remplacer la sauvegarde ?|Cette action remplace uniquement cette case.|Impossible d’enregistrer les réglages.|Échec de la sauvegarde. La case précédente est conservée.|Impossible de charger cette sauvegarde.|Cette case est vide ou ne peut pas être chargée.|Vous avez perdu toutes vos vies.|Le seuil du désert|Le désert|Le temple|Le seuil est franchi|Le temple est atteint|Le sanctuaire est atteint|Point de reprise activé|Vie +1 obtenue|Énergie solaire|Énergie solaire épuisée|Énergie insuffisante|La rivière est mortelle · Empruntez les passerelles|Le changement est immédiat et conservé.|Préparation de votre aventure|Échap pour quitter|Game Over',
'en':'The Sands of Horus|A leap towards the gods. A cape against the wind.|Three lives. A desert to cross.|Your adventure awaits.|Tailor your adventure.|Your choices are kept|for the next launch.|Controller connected|Controller disconnected. Reconnect it or resume using the keyboard.|Choose a slot.|Choose a game to resume.|Overwrite this save?|Only this slot will be replaced.|Unable to save settings.|Save failed. The previous save is preserved.|Unable to load this save.|This slot is empty or cannot be loaded.|You have lost all your lives.|The Desert Threshold|The Desert|The Temple|The threshold is crossed|The temple is reached|The sanctuary is reached|Checkpoint activated|Extra life earned|Solar energy|Solar energy depleted|Not enough energy|The river is deadly · Use the footbridges|Changes apply immediately and are saved.|Preparing your adventure|Esc to quit|Game Over',
'de':'Die Sande des Horus|Ein Sprung zu den Göttern. Ein Umhang gegen den Wind.|Drei Leben. Eine Wüste zu durchqueren.|Dein Abenteuer wartet.|Gestalte dein Abenteuer.|Deine Auswahl bleibt|beim nächsten Start erhalten.|Controller verbunden|Controller getrennt. Verbinde ihn erneut oder nutze die Tastatur.|Wähle einen Speicherplatz.|Wähle einen Spielstand.|Spielstand ersetzen?|Nur dieser Speicherplatz wird ersetzt.|Einstellungen konnten nicht gespeichert werden.|Speichern fehlgeschlagen. Der alte Spielstand bleibt erhalten.|Dieser Spielstand konnte nicht geladen werden.|Dieser Platz ist leer oder nicht lesbar.|Du hast alle Leben verloren.|Die Schwelle zur Wüste|Die Wüste|Der Tempel|Die Schwelle ist überwunden|Der Tempel ist erreicht|Das Heiligtum ist erreicht|Kontrollpunkt aktiviert|Zusatzleben erhalten|Sonnenenergie|Sonnenenergie erschöpft|Nicht genug Energie|Der Fluss ist tödlich · Nutze die Stege|Änderungen gelten sofort und werden gespeichert.|Dein Abenteuer wird vorbereitet|Esc zum Beenden|Spiel vorbei',
'es':'Las arenas de Horus|Un salto hacia los dioses. Una capa contra el viento.|Tres vidas. Un desierto por cruzar.|Tu aventura te espera.|Ajusta tu aventura.|Tus ajustes se conservan|para el próximo inicio.|Mando conectado|Mando desconectado. Reconéctalo o continúa con el teclado.|Elige una ranura.|Elige una partida para continuar.|¿Sobrescribir esta partida?|Solo se reemplazará esta ranura.|No se pudieron guardar los ajustes.|Error al guardar. Se conserva la partida anterior.|No se pudo cargar esta partida.|La ranura está vacía o no se puede cargar.|Has perdido todas tus vidas.|El umbral del desierto|El desierto|El templo|Has cruzado el umbral|Has llegado al templo|Has llegado al santuario|Punto de control activado|Vida extra conseguida|Energía solar|Energía solar agotada|Energía insuficiente|El río es mortal · Usa las pasarelas|Los cambios se aplican y guardan al instante.|Preparando tu aventura|Esc para salir|Fin de la partida',
'it':'Le sabbie di Horus|Un salto verso gli dei. Un mantello contro il vento.|Tre vite. Un deserto da attraversare.|La tua avventura ti aspetta.|Personalizza la tua avventura.|Le scelte saranno mantenute|al prossimo avvio.|Controller connesso|Controller disconnesso. Ricollegalo o riprendi con la tastiera.|Scegli uno slot.|Scegli la partita da riprendere.|Sovrascrivere la partita?|Verrà sostituito solo questo slot.|Impossibile salvare le impostazioni.|Salvataggio fallito. La partita precedente è conservata.|Impossibile caricare questa partita.|Lo slot è vuoto o non può essere caricato.|Hai perso tutte le vite.|La soglia del deserto|Il deserto|Il tempio|La soglia è superata|Il tempio è raggiunto|Il santuario è raggiunto|Punto di controllo attivato|Vita extra ottenuta|Energia solare|Energia solare esaurita|Energia insufficiente|Il fiume è mortale · Usa le passerelle|Le modifiche sono immediate e vengono salvate.|Preparazione della tua avventura|Esc per uscire|Fine partita',
'pt':'As areias de Hórus|Um salto até aos deuses. Uma capa contra o vento.|Três vidas. Um deserto para atravessar.|A tua aventura espera por ti.|Ajusta a tua aventura.|As escolhas são mantidas|no próximo arranque.|Comando ligado|Comando desligado. Volta a ligá-lo ou continua pelo teclado.|Escolhe uma posição.|Escolhe o jogo a continuar.|Substituir esta gravação?|Só esta posição será substituída.|Não foi possível guardar as definições.|Falha ao guardar. A gravação anterior foi preservada.|Não foi possível carregar esta gravação.|A posição está vazia ou não pode ser carregada.|Perdeste todas as vidas.|O limiar do deserto|O deserto|O templo|O limiar foi atravessado|Chegaste ao templo|Chegaste ao santuário|Ponto de controlo ativado|Vida extra obtida|Energia solar|Energia solar esgotada|Energia insuficiente|O rio é mortal · Usa as passarelas|As alterações são imediatas e ficam guardadas.|A preparar a tua aventura|Esc para sair|Fim do jogo',
'nl':'Het zand van Horus|Een sprong naar de goden. Een cape tegen de wind.|Drie levens. Een woestijn om te doorkruisen.|Je avontuur wacht.|Pas je avontuur aan.|Je keuzes blijven bewaard|voor de volgende start.|Controller verbonden|Controller losgekoppeld. Verbind hem opnieuw of gebruik het toetsenbord.|Kies een vak.|Kies een spel om te hervatten.|Deze opslag overschrijven?|Alleen dit vak wordt vervangen.|Instellingen opslaan mislukt.|Opslaan mislukt. De vorige opslag blijft behouden.|Deze opslag kan niet worden geladen.|Dit vak is leeg of kan niet worden geladen.|Je hebt al je levens verloren.|De drempel van de woestijn|De woestijn|De tempel|De drempel is overgestoken|De tempel is bereikt|Het heiligdom is bereikt|Controlepunt geactiveerd|Extra leven verdiend|Zonne-energie|Zonne-energie uitgeput|Onvoldoende energie|De rivier is dodelijk · Gebruik de loopbruggen|Wijzigingen gelden direct en worden opgeslagen.|Je avontuur wordt voorbereid|Esc om af te sluiten|Spel afgelopen',
'pl':'Piaski Horusa|Skok ku bogom. Peleryna na przekór wiatrowi.|Trzy życia. Pustynia do przebycia.|Przygoda czeka.|Dostosuj swoją przygodę.|Ustawienia są zachowywane|do następnego uruchomienia.|Kontroler podłączony|Kontroler odłączony. Podłącz go ponownie lub użyj klawiatury.|Wybierz miejsce zapisu.|Wybierz grę do wznowienia.|Nadpisać zapis?|Zastąpione zostanie tylko to miejsce.|Nie można zapisać ustawień.|Zapis nieudany. Poprzedni zapis został zachowany.|Nie można wczytać tego zapisu.|To miejsce jest puste lub nie można go wczytać.|Wszystkie życia zostały utracone.|Próg pustyni|Pustynia|Świątynia|Próg został przekroczony|Dotarto do świątyni|Dotarto do sanktuarium|Punkt kontrolny aktywowany|Zdobyto dodatkowe życie|Energia słoneczna|Energia słoneczna wyczerpana|Za mało energii|Rzeka jest śmiertelna · Korzystaj z kładek|Zmiany są natychmiastowe i zapisywane.|Przygotowanie przygody|Esc, aby wyjść|Koniec gry',
'cs':'Písky Hora|Skok k bohům. Plášť proti větru.|Tři životy. Poušť k překonání.|Dobrodružství čeká.|Uprav si dobrodružství.|Volby se uchovají|pro příští spuštění.|Ovladač připojen|Ovladač odpojen. Připoj ho znovu nebo použij klávesnici.|Vyber pozici.|Vyber hru k pokračování.|Přepsat uloženou hru?|Nahradí se pouze tato pozice.|Nastavení nelze uložit.|Uložení selhalo. Předchozí pozice je zachována.|Tuto pozici nelze načíst.|Pozice je prázdná nebo ji nelze načíst.|Ztratil jsi všechny životy.|Práh pouště|Poušť|Chrám|Práh byl překročen|Chrám byl dosažen|Svatyně byla dosažena|Kontrolní bod aktivován|Získán další život|Sluneční energie|Sluneční energie vyčerpána|Nedostatek energie|Řeka je smrtící · Použij lávky|Změny platí okamžitě a ukládají se.|Příprava dobrodružství|Esc pro ukončení|Konec hry',
'ro':'Nisipurile lui Horus|Un salt spre zei. O pelerină împotriva vântului.|Trei vieți. Un deșert de traversat.|Aventura te așteaptă.|Configurează-ți aventura.|Alegerile sunt păstrate|la următoarea pornire.|Controler conectat|Controler deconectat. Reconectează-l sau folosește tastatura.|Alege un slot.|Alege jocul pe care îl continui.|Suprascrii salvarea?|Doar acest slot va fi înlocuit.|Nu se pot salva setările.|Salvarea a eșuat. Salvarea anterioară este păstrată.|Nu se poate încărca această salvare.|Slotul este gol sau nu poate fi încărcat.|Ai pierdut toate viețile.|Pragul deșertului|Deșertul|Templul|Pragul a fost trecut|Ai ajuns la templu|Ai ajuns la sanctuar|Punct de control activat|Viață suplimentară obținută|Energie solară|Energie solară epuizată|Energie insuficientă|Râul este mortal · Folosește pasarelele|Modificările sunt imediate și se salvează.|Se pregătește aventura|Esc pentru ieșire|Joc terminat',
'hu':'Hórusz homokja|Ugrás az istenek felé. Köpeny a szél ellen.|Három élet. Egy átszelendő sivatag.|Vár a kaland.|Állítsd be a kalandot.|A választások megmaradnak|a következő indításra.|Kontroller csatlakoztatva|A kontroller levált. Csatlakoztasd újra, vagy használd a billentyűzetet.|Válassz mentési helyet.|Válaszd ki a folytatandó játékot.|Felülírod a mentést?|Csak ez a mentési hely lesz lecserélve.|A beállítások nem menthetők.|A mentés sikertelen. A korábbi mentés megmaradt.|Ez a mentés nem tölthető be.|A hely üres vagy nem tölthető be.|Minden életed elfogyott.|A sivatag küszöbe|A sivatag|A templom|Átlépted a küszöböt|Elérted a templomot|Elérted a szentélyt|Ellenőrzőpont aktiválva|Extra élet megszerezve|Napenergia|Elfogyott a napenergia|Nincs elég energia|A folyó halálos · Használd a hidakat|A módosítások azonnal érvényesek és megmaradnak.|A kaland előkészítése|Esc a kilépéshez|Vége a játéknak',
'tr':'Horus’un Kumları|Tanrılara bir sıçrayış. Rüzgâra karşı bir pelerin.|Üç can. Aşılacak bir çöl.|Maceran seni bekliyor.|Maceranı ayarla.|Seçimlerin korunur|bir sonraki açılışta.|Kontrolcü bağlandı|Kontrolcü bağlantısı kesildi. Yeniden bağla veya klavyeyle devam et.|Bir yuva seç.|Devam edilecek oyunu seç.|Kaydın üzerine yazılsın mı?|Yalnızca bu yuva değiştirilecek.|Ayarlar kaydedilemiyor.|Kayıt başarısız. Önceki kayıt korundu.|Bu kayıt yüklenemiyor.|Bu yuva boş veya yüklenemiyor.|Tüm canlarını kaybettin.|Çölün eşiği|Çöl|Tapınak|Eşik aşıldı|Tapınağa ulaşıldı|Kutsal alana ulaşıldı|Kontrol noktası etkin|Ekstra can kazanıldı|Güneş enerjisi|Güneş enerjisi tükendi|Yetersiz enerji|Nehir ölümcül · Köprüleri kullan|Değişiklikler hemen uygulanır ve kaydedilir.|Maceran hazırlanıyor|Çıkmak için Esc|Oyun bitti',
'ru':'Пески Гора|Прыжок навстречу богам. Плащ наперекор ветру.|Три жизни. Пустыня впереди.|Приключение ждёт.|Настройте своё приключение.|Ваш выбор сохраняется|до следующего запуска.|Геймпад подключён|Геймпад отключён. Подключите его или продолжите с клавиатурой.|Выберите ячейку.|Выберите игру для продолжения.|Перезаписать сохранение?|Будет заменена только эта ячейка.|Не удалось сохранить настройки.|Ошибка сохранения. Предыдущее сохранение не изменено.|Не удалось загрузить это сохранение.|Эта ячейка пуста или не читается.|Вы потеряли все жизни.|На пороге пустыни|Пустыня|Храм|Порог пройден|Храм достигнут|Святилище достигнуто|Контрольная точка активирована|Получена дополнительная жизнь|Солнечная энергия|Солнечная энергия исчерпана|Недостаточно энергии|Река смертельно опасна · Идите по мосткам|Изменения применяются сразу и сохраняются.|Подготовка приключения|Esc — выход|Конец игры',
'bg':'Пясъците на Хор|Скок към боговете. Пелерина срещу вятъра.|Три живота. Пустиня за прекосяване.|Приключението те чака.|Настрой приключението си.|Изборът се запазва|за следващото стартиране.|Контролерът е свързан|Контролерът е изключен. Свържи го отново или използвай клавиатурата.|Избери слот.|Избери игра за продължаване.|Да се презапише ли записът?|Ще бъде заменен само този слот.|Настройките не могат да се запазят.|Неуспешен запис. Предишният запис е запазен.|Този запис не може да се зареди.|Слотът е празен или не може да се зареди.|Загуби всички животи.|Прагът на пустинята|Пустинята|Храмът|Прагът е преминат|Храмът е достигнат|Светилището е достигнато|Контролната точка е активирана|Получен е допълнителен живот|Слънчева енергия|Слънчевата енергия е изчерпана|Недостатъчна енергия|Реката е смъртоносна · Използвай мостчетата|Промените важат веднага и се запазват.|Подготовка на приключението|Esc за изход|Край на играта',
'sr':'Хорусови пескови|Скок ка боговима. Плашт против ветра.|Три живота. Пустиња за прелазак.|Авантура те чека.|Подеси своју авантуру.|Избори се чувају|за следеће покретање.|Контролер је повезан|Контролер је искључен. Повежи га поново или користи тастатуру.|Изабери место.|Изабери игру за наставак.|Преписати сачувану игру?|Биће замењено само ово место.|Подешавања не могу да се сачувају.|Чување није успело. Претходни запис је сачуван.|Овај запис не може да се учита.|Место је празно или не може да се учита.|Изгубио си све животе.|Праг пустиње|Пустиња|Храм|Праг је пређен|Храм је достигнут|Светилиште је достигнуто|Контролна тачка је активирана|Добијен је додатни живот|Сунчева енергија|Сунчева енергија је потрошена|Недовољно енергије|Река је смртоносна · Користи мостиће|Промене важе одмах и чувају се.|Припрема авантуре|Esc за излаз|Крај игре',
}
SENTENCE_ROWS.update({
'sv':'Horus sand|Ett språng mot gudarna. En mantel mot vinden.|Tre liv. En öken att korsa.|Ditt äventyr väntar.|Anpassa ditt äventyr.|Dina val sparas|till nästa start.|Handkontroll ansluten|Handkontrollen kopplades från. Anslut den igen eller fortsätt med tangentbordet.|Välj en plats.|Välj ett spel att fortsätta.|Skriva över sparfilen?|Bara den här platsen ersätts.|Det gick inte att spara inställningarna.|Sparandet misslyckades. Den förra sparfilen är kvar.|Det gick inte att läsa in sparfilen.|Platsen är tom eller kan inte läsas in.|Du har förlorat alla dina liv.|Öknens tröskel|Öknen|Templet|Tröskeln är passerad|Templet är nått|Helgedomen är nådd|Kontrollpunkt aktiverad|Extra liv intjänat|Solenergi|Solenergin är slut|Inte tillräckligt med energi|Floden är dödlig · Använd gångbroarna|Ändringar gäller direkt och sparas.|Förbereder ditt äventyr|Esc för att avsluta|Spelet är slut',
'da':'Horus’ sand|Et spring mod guderne. En kappe mod vinden.|Tre liv. En ørken at krydse.|Dit eventyr venter.|Tilpas dit eventyr.|Dine valg gemmes|til næste start.|Controller tilsluttet|Controlleren blev afbrudt. Tilslut den igen, eller fortsæt med tastaturet.|Vælg en plads.|Vælg et spil at fortsætte.|Overskriv det gemte spil?|Kun denne plads erstattes.|Indstillingerne kunne ikke gemmes.|Spillet kunne ikke gemmes. Den tidligere gemning bevares.|Det gemte spil kunne ikke indlæses.|Pladsen er tom eller kan ikke indlæses.|Du har mistet alle dine liv.|Ørkenens tærskel|Ørkenen|Templet|Tærsklen er passeret|Templet er nået|Helligdommen er nået|Kontrolpunkt aktiveret|Ekstra liv opnået|Solenergi|Solenergien er opbrugt|Ikke nok energi|Floden er dødelig · Brug gangbroerne|Ændringer gælder straks og gemmes.|Forbereder dit eventyr|Esc for at afslutte|Spillet er slut',
'nb':'Horus’ sand|Et sprang mot gudene. En kappe mot vinden.|Tre liv. En ørken å krysse.|Eventyret ditt venter.|Tilpass eventyret ditt.|Valgene dine lagres|til neste oppstart.|Kontroller tilkoblet|Kontrolleren ble koblet fra. Koble den til igjen, eller fortsett med tastaturet.|Velg en plass.|Velg et spill å fortsette.|Overskrive lagringen?|Bare denne plassen erstattes.|Kunne ikke lagre innstillingene.|Lagringen mislyktes. Den forrige lagringen beholdes.|Kunne ikke laste inn lagringen.|Plassen er tom eller kan ikke lastes inn.|Du har mistet alle livene dine.|Ørkenens terskel|Ørkenen|Tempelet|Terskelen er passert|Tempelet er nådd|Helligdommen er nådd|Kontrollpunkt aktivert|Ekstra liv opptjent|Solenergi|Solenergien er brukt opp|Ikke nok energi|Elven er dødelig · Bruk gangbroene|Endringer gjelder straks og lagres.|Forbereder eventyret ditt|Esc for å avslutte|Spillet er over',
'fi':'Horuksen hiekat|Hyppy kohti jumalia. Viitta vasten tuulta.|Kolme elämää. Ylitettävä aavikko.|Seikkailusi odottaa.|Mukauta seikkailuasi.|Valintasi säilyvät|seuraavaan käynnistykseen.|Ohjain yhdistetty|Ohjaimen yhteys katkesi. Yhdistä se uudelleen tai jatka näppäimistöllä.|Valitse paikka.|Valitse jatkettava peli.|Korvataanko tallennus?|Vain tämä paikka korvataan.|Asetuksia ei voitu tallentaa.|Tallennus epäonnistui. Edellinen tallennus säilyy.|Tätä tallennusta ei voitu ladata.|Paikka on tyhjä tai sitä ei voi ladata.|Menetit kaikki elämäsi.|Aavikon kynnys|Aavikko|Temppeli|Kynnys on ylitetty|Temppeli on saavutettu|Pyhäkkö on saavutettu|Tarkistuspiste aktivoitu|Lisäelämä ansaittu|Aurinkoenergia|Aurinkoenergia on loppu|Ei tarpeeksi energiaa|Joki on tappava · Käytä kävelysiltoja|Muutokset tulevat heti voimaan ja tallentuvat.|Seikkailusi valmistelu|Lopeta painamalla Esc|Peli ohi',
'is':'Sandar Hórusar|Stökk til guðanna. Skikkja gegn vindinum.|Þrjú líf. Eyðimörk að fara yfir.|Ævintýrið þitt bíður.|Stilltu ævintýrið þitt.|Val þitt er vistað|fyrir næstu ræsingu.|Stýring tengd|Stýringin aftengdist. Tengdu hana aftur eða haltu áfram með lyklaborðinu.|Veldu reit.|Veldu leik til að halda áfram.|Yfirskrifa vistunina?|Aðeins þessum reit verður skipt út.|Ekki tókst að vista stillingar.|Vistun mistókst. Fyrri vistun helst óbreytt.|Ekki tókst að hlaða þessa vistun.|Reiturinn er tómur eða ekki hægt að hlaða honum.|Þú hefur misst öll lífin.|Þröskuldur eyðimerkurinnar|Eyðimörkin|Musterið|Þröskuldurinn er yfirstiginn|Musterinu er náð|Helgidóminum er náð|Varðstöð virkjuð|Aukalíf fengið|Sólarorka|Sólarorkan er búin|Ekki næg orka|Áin er banvæn · Notaðu göngubrýrnar|Breytingar taka strax gildi og vistast.|Undirbúningur ævintýrisins|Esc til að hætta|Leik lokið',
})

SENTENCES={}
for code,row in SENTENCE_ROWS.items():
    values=row.split('|')
    if len(values)!=len(SENTENCE_KEYS):raise ValueError(f'{code}: incomplete sentences')
    SENTENCES[code]=dict(zip(SENTENCE_KEYS,values))

SOURCES={value:('core',key) for key,value in CORE['fr'].items()}
SOURCES.update({value:('sentence',key) for key,value in SENTENCES['fr'].items()})
SOURCES.update({value.upper():target for value,target in list(SOURCES.items())})
SOURCES.update({'Activées':('core','on'),'Coupées':('core','off'),'Activée':('core','on'),'Coupée':('core','off'),'SAUVEGARDER':('core','save'),
                'CHARGER UNE PARTIE':('core','load'),'COMMANDES':('core','controls'),
                'CONFIGURATION':('core','settings')})
LOADING_CATEGORIES={
    'Ouverture du temple…':'loading','Préparation des décors…':'scenery','Création du Nil et des dunes…':'river_dunes',
    'Préparation de l’intérieur du temple…':'temple_interior','Assemblage du monde…':'world',
    'Préparation des animations du héros…':'hero_animations','Préparation des crocodiles…':'crocodiles',
    'Préparation des scarabées…':'scarabs','Préparation des plateformes et des pièges…':'platforms_traps',
    'Préparation des gardiens solaires…':'guardians','Préparation des cristaux et des médaillons…':'collectibles',
    'Préparation des menus et des sons…':'menus_sound','Transfert des textures vers le rendu…':'textures',
    'Préchauffage du rendu et des animations…':'warmup'}


TOWER_ROWS={
    'fr':('La tour','Le sommet est atteint','L’ascension est terminée','Ascension'),
    'en':('The Tower','The summit is reached','The ascent is complete','Ascent'),
    'de':('Der Turm','Der Gipfel ist erreicht','Der Aufstieg ist geschafft','Aufstieg'),
    'es':('La torre','Cima alcanzada','El ascenso ha terminado','Ascenso'),
    'it':('La torre','La cima è raggiunta','La salita è completata','Salita'),
    'pt':('A torre','O cume foi alcançado','A subida terminou','Subida'),
    'nl':('De toren','De top is bereikt','De klim is voltooid','Klim'),
    'pl':('Wieża','Szczyt osiągnięty','Wspinaczka zakończona','Wspinaczka'),
    'cs':('Věž','Vrchol je dosažen','Výstup je dokončen','Výstup'),
    'ro':('Turnul','Vârful a fost atins','Ascensiunea s-a încheiat','Ascensiune'),
    'hu':('A torony','Elérted a csúcsot','A mászás véget ért','Mászás'),
    'tr':('Kule','Zirveye ulaşıldı','Tırmanış tamamlandı','Tırmanış'),
    'sv':('Tornet','Toppen är nådd','Klättringen är klar','Klättring'),
    'da':('Tårnet','Toppen er nået','Opstigningen er fuldført','Opstigning'),
    'nb':('Tårnet','Toppen er nådd','Oppstigningen er fullført','Oppstigning'),
    'fi':('Torni','Huippu on saavutettu','Nousu on valmis','Nousu'),
    'is':('Turninn','Toppnum er náð','Uppgöngunni er lokið','Uppganga'),
    'ru':('Башня','Вершина достигнута','Подъём завершён','Подъём'),
    'bg':('Кулата','Върхът е достигнат','Изкачването е завършено','Изкачване'),
    'sr':('Кула','Врх је достигнут','Успон је завршен','Успон'),
}


def _upper(text,language):
    if language=='tr':text=text.replace('i','İ').replace('ı','I')
    return text.upper()


GREEK_ROWS = {
    'en':('The Shores of Helios','The Way of Statues','The Marble Galleries','The Sunlit Acropolis','The Heights of Helios','Level complete'),
    'de':('Die Küsten des Helios','Der Weg der Statuen','Die Marmorgalerien','Die Akropolis der Sonne','Die Höhen des Helios','Level abgeschlossen'),
    'es':('Las costas de Helios','La vía de las estatuas','Las galerías de mármol','La Acrópolis del Sol','Las alturas de Helios','Nivel completado'),
    'it':('Le rive di Elio','La via delle statue','Le gallerie di marmo','L’Acropoli del Sole','Le alture di Elio','Livello completato'),
    'pt':('As margens de Hélio','A via das estátuas','As galerias de mármore','A Acrópole do Sol','As alturas de Hélio','Nível concluído'),
    'nl':('De kusten van Helios','De weg der standbeelden','De marmeren galerijen','De Akropolis van de zon','De hoogten van Helios','Level voltooid'),
    'pl':('Wybrzeża Heliosa','Droga posągów','Marmurowe galerie','Akropol Słońca','Wzgórza Heliosa','Poziom ukończony'),
    'cs':('Héliovy břehy','Cesta soch','Mramorové galerie','Sluneční Akropole','Héliovy výšiny','Úroveň dokončena'),
    'ro':('Țărmurile lui Helios','Calea statuilor','Galeriile de marmură','Acropola Soarelui','Înălțimile lui Helios','Nivel terminat'),
    'hu':('Héliosz partjai','A szobrok útja','A márványgalériák','A Nap Akropolisza','Héliosz magaslatai','Pálya teljesítve'),
    'tr':('Helios kıyıları','Heykeller yolu','Mermer galeriler','Güneş Akropolisi','Helios tepeleri','Bölüm tamamlandı'),
    'sv':('Helios stränder','Statyernas väg','Marmorgallerierna','Solens Akropolis','Helios höjder','Banan avklarad'),
    'da':('Helios’ kyster','Statuernes vej','Marmorgallerierne','Solens Akropolis','Helios’ højder','Banen gennemført'),
    'nb':('Helios’ strender','Statuenes vei','Marmorgalleriene','Solens Akropolis','Helios’ høyder','Banen fullført'),
    'fi':('Helioksen rannat','Patsaiden tie','Marmorigalleriat','Auringon Akropolis','Helioksen kukkulat','Taso suoritettu'),
    'is':('Strendur Helíosar','Styttuvegurinn','Marmaragöngin','Sólarkastalinn','Hæðir Helíosar','Borði lokið'),
    'ru':('Берега Гелиоса','Путь статуй','Мраморные галереи','Акрополь Солнца','Высоты Гелиоса','Уровень пройден'),
    'bg':('Бреговете на Хелиос','Пътят на статуите','Мраморните галерии','Акрополът на Слънцето','Височините на Хелиос','Нивото е завършено'),
    'sr':('Хелиосове обале','Пут статуа','Мермерне галерије','Акропољ Сунца','Хелиосове висине','Ниво је завршен'),
}


@lru_cache(maxsize=8192)
def translate(text,language='fr'):
    if text=='Nouveau record !':
        labels=('Nouveau record !','New record!','Neuer Rekord!','¡Nuevo récord!','Nuovo record!','Novo recorde!',
                'Nieuw record!','Nowy rekord!','Nový rekord!','Record nou!','Új rekord!','Yeni rekor!',
                'Nytt rekord!','Ny rekord!','Ny rekord!','Uusi ennätys!','Nýtt met!','Новый рекорд!','Нов рекорд!','Нови рекорд!')
        return labels[CODES.index(language) if language in CODES else 0]
    if text=='Meilleur temps':
        labels=('Meilleur temps','Best time','Bestzeit','Mejor tiempo','Miglior tempo','Melhor tempo',
                'Beste tijd','Najlepszy czas','Nejlepší čas','Cel mai bun timp','Legjobb idő','En iyi süre',
                'Bästa tid','Bedste tid','Beste tid','Paras aika','Besti tími','Лучшее время','Най-добро време','Најбоље време')
        return labels[CODES.index(language) if language in CODES else 0]
    if text=='Normal':
        from jumpingjack.difficulty import label
        return label('normal',language)
    if text=='Complet':
        labels=('Complet','Full','Vollständig','Completo','Completo','Completo','Volledig','Pełny',
                'Úplný','Complet','Teljes','Tam','Fullständig','Komplet','Full','Täysi','Ítarlegt',
                'Полный','Пълен','Потпун')
        return labels[CODES.index(language) if language in CODES else 0]
    if text in AUTO_TEXT:
        return AUTO_TEXT[text][CODES.index(language) if language in CODES else 0]
    if text in ('Hauts faits','Hauts faits  →'):
        labels=('Hauts faits','Achievements','Erfolge','Logros','Obiettivi','Conquistas',
                'Prestaties','Osiągnięcia','Úspěchy','Realizări','Eredmények','Başarımlar',
                'Prestationer','Præstationer','Prestasjoner','Saavutukset','Afrek','Достижения',
                'Постижения','Достигнућа')
        return labels[CODES.index(language) if language in CODES else 0]+text[len('Hauts faits'):]
    from jumpingjack.hades_catalog import translated as hades_text
    hades=hades_text(text,language)
    if hades is not None:return hades
    from jumpingjack.zeus_catalog import translated as zeus_text
    zeus=zeus_text(text,language)
    if zeus is not None:return zeus
    from jumpingjack.story_catalog import translated as story_text
    story=story_text(text,language)
    if story is not None:return story
    from jumpingjack.level_results_catalog import translated as results_text
    results=results_text(text,language)
    if results is not None:return results
    if text=='POINTS DU NIVEAU':return translate('Points du niveau : ',language).split(' : ')[0].upper()
    match=re.fullmatch(r'NIVEAU (\d{2}) TERMINÉ(.*)',text)
    if match:
        return translate('NIVEAU {level} TERMINÉ',language).format(level=match[1])+translate(match[2],language)
    match=re.fullmatch(r'(Prochaine étape|Cycle suivant) : (?:(\d+) · )?(.+) · Niveau (\d{2})',text)
    if match:
        label,cycle,city,level=match.groups()
        return translate(label,language)+' : '+(cycle+' · ' if cycle else '')+translate(city,language)+' · '+translate('Niveau',language)+' '+level
    match=re.fullmatch(r'(GIZEH|ATHÈNES|NEUSCHWANSTEIN|NEW YORK|HOLLYWOOD) · CYCLE (\d+)',text)
    if match:return translate(match[1],language)+' · '+translate('CYCLE',language)+' '+match[2]
    match=re.fullmatch(r'Niveau (\d{2}) · CYCLE (\d+)(.*)',text)
    if match:
        return f'{translate("Niveau",language)} {match[1]} · {translate("CYCLE",language)} {match[2]}'+translate(match[3],language)
    for label in ('Objets brisés','Bonus de vies'):
        if text.startswith(label+' : '):return translate(label,language)+text[len(label):]
    from jumpingjack.ui_catalog import translated as ui_text
    interface=ui_text(text,language)
    if interface is not None:return interface
    if language!='fr' and text=='Sauter':return translate('Saut',language)
    if language!='fr' and text=='← → / Stick : rubriques · Échap / B : retour':
        return '← → · '+translate('Rubriques',language)+' · '+translate('Échap',language)+' / B · '+translate('Retour',language)
    from jumpingjack.pyroclaste_catalog import translated as pyroclaste_text
    encounter=pyroclaste_text(text,language)
    if encounter is not None:return encounter
    from jumpingjack.m16_catalog import translated as m16_text
    encounter=m16_text(text,language)
    if encounter is not None:return encounter
    from jumpingjack.lohengrin_catalog import translated as lohengrin_text
    encounter=lohengrin_text(text,language)
    if encounter is not None:return encounter
    from jumpingjack.ares_catalog import translated as ares_text
    encounter=ares_text(text,language)
    if encounter is not None:return encounter
    from jumpingjack.sobek_catalog import translated as sobek_text
    encounter=sobek_text(text,language)
    if encounter is not None:return encounter
    from jumpingjack.startup_catalog import translated as startup_text
    startup=startup_text(text,language)
    if startup is not None:return startup
    from jumpingjack.cycle_catalog import translated as cycle_text
    cycling=cycle_text(text,language)
    if cycling is not None:return cycling
    from jumpingjack.hotseat_catalog import translated as hotseat_text
    multiplayer=hotseat_text(text,language)
    if multiplayer is not None:return multiplayer
    from jumpingjack.high_scores_catalog import translated
    score_text=translated(text,language)
    if score_text is not None:return score_text
    if language not in CODES or language=='fr':return text
    if text.startswith('Niveau ') and text[7:].isdigit():return translate('Niveau',language)+' '+text[7:]
    from jumpingjack.screenshots_catalog import TEXTS as CAPTURE_TEXTS,ROWS as CAPTURE_ROWS
    if text in CAPTURE_TEXTS:return CAPTURE_ROWS[language][CAPTURE_TEXTS.index(text)]
    from jumpingjack.bezel_catalog import TEXTS,ROWS
    if text in TEXTS:return ROWS[language][TEXTS.index(text)]
    if text=='CADRE D’ÉCRAN':return ROWS[language][0].upper()
    if text.startswith('Rendu ') and ' × ' in text:
        width,height=text.replace('Rendu ','').split(' × ')
        templates={'en':'Render {width} × {height}','de':'Bild {width} × {height}',
                   'es':'Render {width} × {height}','it':'Rendering {width} × {height}',
                   'pt':'Imagem {width} × {height}','nl':'Beeld {width} × {height}',
                   'pl':'Obraz {width} × {height}','cs':'Obraz {width} × {height}',
                   'ro':'Imagine {width} × {height}','hu':'Kép {width} × {height}',
                   'tr':'Görüntü {width} × {height}','sv':'Bild {width} × {height}',
                   'da':'Billede {width} × {height}','nb':'Bilde {width} × {height}',
                   'fi':'Kuva {width} × {height}','is':'Mynd {width} × {height}',
                   'ru':'Кадр {width} × {height}','bg':'Кадър {width} × {height}',
                   'sr':'Кадар {width} × {height}'}
        return text if language=='fr' else templates[language].format(width=width,height=height)
    if text=='VSync : cadence logicielle':
        return {'en':'VSync: software cap','de':'VSync: Software-Limit','es':'VSync: límite por software',
                'it':'VSync: limite software','pt':'VSync: limite por software','nl':'VSync: softwarelimiet',
                'pl':'VSync: limit programowy','cs':'VSync: softwarový limit','ro':'VSync: limită software',
                'hu':'VSync: szoftveres limit','tr':'VSync: yazılım sınırı','sv':'VSync: programgräns',
                'da':'VSync: softwaregrænse','nb':'VSync: programvaregrense','fi':'VSync: ohjelmistorajoitus',
                'is':'VSync: hugbúnaðartak','ru':'VSync: программный лимит','bg':'VSync: програмен лимит',
                'sr':'VSync: програмски лимит'}[language]
    if text=='VSync au prochain changement':
        return {'en':'VSync on next change','de':'VSync beim nächsten Wechsel','es':'VSync al siguiente cambio',
                'it':'VSync al prossimo cambio','pt':'VSync na próxima mudança','nl':'VSync bij volgende wijziging',
                'pl':'VSync przy następnej zmianie','cs':'VSync při další změně','ro':'VSync la următoarea schimbare',
                'hu':'VSync a következő váltáskor','tr':'VSync sonraki değişimde','sv':'VSync vid nästa byte',
                'da':'VSync ved næste skift','nb':'VSync ved neste bytte','fi':'VSync seuraavassa vaihdossa',
                'is':'VSync við næstu breytingu','ru':'VSync при следующей смене','bg':'VSync при следващата смяна',
                'sr':'VSync при следећој промени'}[language]
    if text=='Musique des menus':

        return {'en':'Menu music','de':'Menümusik','es':'Música de los menús','it':'Musica dei menu',
                'pt':'Música dos menus','nl':'Menumuziek','pl':'Muzyka menu','cs':'Hudba v menu',
                'ro':'Muzica meniului','hu':'Menüzene','tr':'Menü müziği','sv':'Menymusik',
                'da':'Menumusik','nb':'Menymusikk','fi':'Valikkomusiikki','is':'Valmyndatónlist',
                'ru':'Музыка меню','bg':'Музика в менюто','sr':'Музика менија'}[language]
    c=CORE[language];s=SENTENCES[language]
    from jumpingjack.bavaria_catalog import translated as bavaria_text
    from jumpingjack.new_york_catalog import translated as city_text
    from jumpingjack.hollywood_catalog import translated as film_text
    film=film_text(text,language,c['level'])
    if film is not None:return film
    city=city_text(text,language,c['level'])
    if city is not None:return city
    bavarian=bavaria_text(text,language,c['level'])
    if bavarian is not None:return bavarian
    greek=GREEK_ROWS[language]
    greek_titles=('LES RIVAGES D’HÉLIOS','LA VOIE DES STATUES','LES GALERIES DU MARBRE','L’ACROPOLE DU SOLEIL')
    for index,title in enumerate(greek_titles,5):
        if text in (f'NIVEAU {index:02}  /  {title}',f'NIVEAU {index:02} · {title}'):
            separator='  /  ' if '/' in text else ' · '
            return _upper(f'{c["level"]} {index:02}{separator}{greek[index-5]}',language)
    if text=='LES HAUTEURS D’HÉLIOS':return _upper(greek[4],language)
    if text in ('LE RIVAGE EST FRANCHI','LA VOIE EST FRANCHIE','LES GALERIES SONT FRANCHIES','L’ACROPOLE EST ATTEINTE'):
        return _upper(greek[5],language)
    if text=='ÉPUISÉE':
        return {'en':'DEPLETED','de':'LEER','es':'AGOTADA','it':'ESAURITA','pt':'ESGOTADA',
                'nl':'LEEG','pl':'WYCZERPANA','cs':'VYČERPÁNA','ro':'EPUIZATĂ','hu':'ELFOGYOTT',
                'tr':'TÜKENDİ','sv':'SLUT','da':'OPBRUGT','nb':'OPPBRUKT','fi':'LOPUSSA',
                'is':'UPPURIN','ru':'ИСЧЕРПАНА','bg':'ИЗЧЕРПАНА','sr':'ИСЦРПЉЕНА'}[language]
    for index,prefix in enumerate(('Score total : ','Points du niveau : ')):
        if text.startswith(prefix):
            labels={
                'en':('Total score','Level points'),'de':('Gesamtpunktzahl','Punkte im Level'),
                'es':('Puntuación total','Puntos del nivel'),'it':('Punteggio totale','Punti del livello'),
                'pt':('Pontuação total','Pontos do nível'),'nl':('Totale score','Levelpunten'),
                'pl':('Wynik łączny','Punkty za poziom'),'cs':('Celkové skóre','Body za úroveň'),
                'ro':('Scor total','Puncte în nivel'),'hu':('Összpontszám','Pályán szerzett pontok'),
                'tr':('Toplam puan','Bölüm puanı'),'sv':('Totalpoäng','Banpoäng'),
                'da':('Samlet score','Banepoint'),'nb':('Samlet poengsum','Banepoeng'),
                'fi':('Kokonaispisteet','Tason pisteet'),'is':('Heildarstig','Stig á borði'),
                'ru':('Общий счёт','Очки за уровень'),'bg':('Общ резултат','Точки за нивото'),
                'sr':('Укупан резултат','Поени на нивоу'),
            }
            return labels[language][index]+' : '+text[len(prefix):]
    if text.startswith('SCORE  '):
        label={'en':'Score','de':'Punkte','es':'Puntos','it':'Punteggio','pt':'Pontos','nl':'Score',
               'pl':'Punkty','cs':'Skóre','ro':'Scor','hu':'Pontszám','tr':'Puan',
               'sv':'Poäng','da':'Point','nb':'Poeng','fi':'Pisteet','is':'Stig',
               'ru':'Счёт','bg':'Точки','sr':'Поени'}[language]
        return _upper(label,language)+text[5:]
    tower,summit,ending,ascent=TOWER_ROWS[language]
    if text in ('NIVEAU 04  /  LA TOUR','NIVEAU 04 · LA TOUR'):
        separator='  /  ' if '/' in text else ' · '
        return _upper(f'{c["level"]} 04{separator}{tower}',language)
    if text=='LE SOMMET EST ATTEINT':return _upper(summit,language)
    if text=='L’ASCENSION EST TERMINÉE':return _upper(ending,language)
    if text.startswith('ASCENSION : '):return _upper(ascent,language)+' : '+text.split(' : ',1)[1]
    if text in ('Pause','PAUSE'):
        label={'en':'Pause','de':'Pause','es':'Pausa','it':'Pausa','pt':'Pausa','nl':'Pauze','pl':'Pauza',
               'cs':'Pauza','ro':'Pauză','hu':'Szünet','tr':'Duraklat','sv':'Paus','da':'Pause','nb':'Pause','fi':'Tauko','is':'Hlé',
               'ru':'Пауза','bg':'Пауза','sr':'Пауза'}[language]
        return _upper(label,language) if text.isupper() else label
    if text in SOURCES:
        group,key=SOURCES[text];result=(c if group=='core' else s)[key]
        return _upper(result,language) if text.isupper() else result
    if text in LOADING_CATEGORIES:
        category=LOADING_CATEGORIES[text]
        return f'{c["loading"]}…' if category=='loading' else f'{c["loading"]} · {c[category]}…'
    if text=='ÉCHAP / START':return 'ESC / START'
    for index,key in ((1,'level1'),(2,'level2'),(3,'level3')):
        if text in (f'NIVEAU {index:02}  /  {SENTENCES["fr"][key].upper()}',f'NIVEAU {index:02} · {SENTENCES["fr"][key].upper()}'):
            separator='  /  ' if '/' in text else ' · '
            return _upper(f'{c["level"]} {index:02}{separator}{s[key]}',language)
    if text=='01  /  LE SEUIL DU DÉSERT':return _upper(f'01  /  {s["level1"]}',language)
    if text.startswith('Entrée, Start ou A pour '):
        key='resume' if text.endswith('continuer') else 'restart' if text.endswith('rejouer') else 'play'
        return f'Enter / Start / A · {c[key]}'
    if text.startswith(('↑ ↓ / Stick  Choisir','← → / Stick  Choisir')):
        back=text.rsplit('  ',1)[-1]
        return f'{text[:3]} / Stick  {c["choose"]}     Enter / A  {c["confirm"]}     Esc / B  {translate(back,language)}'
    if text.startswith('Stick / ← →  Bouger'):
        return f'← →  {c["move"]}    A / {c["space"]}  {c["jump"]}    ↓ / S  {c["crouch"]}    RT / B / F  {c["shoot"]}    A  {c["glide"]}'
    controls={'Stick gauche / croix':f'{c["left_stick"]} / {c["dpad"]}',
              'A / croix haut':f'A / {c["dpad"]} ↑','Bas + saut':f'{c["down"]} + {c["jump"]}',
              'Bas + A':f'{c["down"]} + A','Bas / S':f'{c["down"]} / S',
              'Stick / croix bas':f'Stick / {c["dpad"]} ↓','Espace / ↑':f'{c["space"]} / ↑','Échap':'Esc'}
    if text in controls:return controls[text]
    return text


def fill(template,language,**values):
    """Traduit un gabarit du catalogue puis remplit ses champs {nom}."""
    return translate(template,language).format(**values)


AUTO_TEXT={
    'Sauvegarde automatique':(
        'Sauvegarde automatique','Autosave','Automatischer Spielstand','Guardado automático',
        'Salvataggio automatico','Gravação automática','Automatische opslag','Autozapis',
        'Automatické uložení','Salvare automată','Automatikus mentés','Otomatik kayıt',
        'Automatisk sparning','Automatisk lagring','Automatisk lagring','Automaattitallennus',
        'Sjálfvirk vistun','Автосохранение','Автоматичен запис','Аутоматско чување'),
    'Sauvegarde automatique effectuée.':(
        'Sauvegarde automatique effectuée.','Game saved automatically.','Spiel automatisch gespeichert.',
        'Partida guardada automáticamente.','Partita salvata automaticamente.','Jogo guardado automaticamente.',
        'Spel automatisch opgeslagen.','Gra zapisana automatycznie.','Hra automaticky uložena.',
        'Joc salvat automat.','Játék automatikusan mentve.','Oyun otomatik olarak kaydedildi.',
        'Spelet sparades automatiskt.','Spillet blev gemt automatisk.','Spillet ble lagret automatisk.',
        'Peli tallennettu automaattisesti.','Leikur vistaður sjálfkrafa.','Игра сохранена автоматически.',
        'Играта е запазена автоматично.','Игра је аутоматски сачувана.'),
    'Reprendre la sauvegarde automatique et remplacer la partie en cours.':(
        'Reprendre la sauvegarde automatique et remplacer la partie en cours.',
        'Load the autosave and replace the current game.',
        'Automatischen Spielstand laden und aktuelles Spiel ersetzen.',
        'Cargar el guardado automático y sustituir la partida actual.',
        'Carica il salvataggio automatico e sostituisci la partita in corso.',
        'Carregar a gravação automática e substituir o jogo atual.',
        'Laad de automatische opslag en vervang het huidige spel.',
        'Wczytaj autozapis i zastąp bieżącą grę.',
        'Načíst automatickou pozici a nahradit aktuální hru.',
        'Încarcă salvarea automată și înlocuiește jocul curent.',
        'Az automatikus mentés betöltése a jelenlegi játék helyére.',
        'Otomatik kaydı yükle ve mevcut oyunun yerine geç.',
        'Läs in den automatiska sparningen och ersätt det pågående spelet.',
        'Indlæs det automatisk gemte spil og erstat det nuværende spil.',
        'Last inn den automatiske lagringen og erstatt gjeldende spill.',
        'Lataa automaattitallennus ja korvaa nykyinen peli.',
        'Hlaða sjálfvirkri vistun í stað núverandi leiks.',
        'Загрузить автосохранение вместо текущей игры.',
        'Зареди автоматичния запис вместо текущата игра.',
        'Учитај аутоматски сачувану игру уместо тренутне.'),
}
