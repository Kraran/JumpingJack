"""End-of-level interface in the game's twenty supported languages."""
SOURCES=('BILAN DU NIVEAU','Vies restantes','Éclats ramassés','Médaillons ramassés','Ennemis vaincus',
         'Vies perdues','Objets brisés','Bonus de vies','Continuer',
         'Sauvegardez uniquement depuis le bilan de fin de niveau. Le chargement reprend à l’étape suivante. À deux joueurs, les deux parcours sont enregistrés ensemble.')
ROWS={
 'fr':SOURCES,
 'en':'LEVEL RESULTS|Lives remaining|Shards collected|Medallions collected|Enemies defeated|Lives lost|Objects broken|Life bonus|Continue|Save only from the end-of-level results. Loading resumes at the next stage. In two-player mode, both runs are saved together.',
 'de':'LEVELBILANZ|Verbleibende Leben|Gesammelte Splitter|Gesammelte Medaillons|Besiegte Gegner|Verlorene Leben|Zerstörte Objekte|Lebensbonus|Weiter|Speichern ist nur in der Levelbilanz möglich. Laden führt zum nächsten Abschnitt. Im Zweispielermodus werden beide Spielstände gemeinsam gespeichert.',
 'es':'RESUMEN DEL NIVEL|Vidas restantes|Fragmentos recogidos|Medallones recogidos|Enemigos derrotados|Vidas perdidas|Objetos rotos|Bonificación de vidas|Continuar|Guarda solo desde el resumen del nivel. Al cargar, continúas en la siguiente etapa. Con dos jugadores, ambas partidas se guardan juntas.',
 'it':'RIEPILOGO LIVELLO|Vite rimaste|Frammenti raccolti|Medaglioni raccolti|Nemici sconfitti|Vite perse|Oggetti distrutti|Bonus vite|Continua|Puoi salvare solo dal riepilogo di fine livello. Caricando riparti dalla fase successiva. Con due giocatori si salvano insieme entrambe le partite.',
 'pt':'RESUMO DO NÍVEL|Vidas restantes|Fragmentos recolhidos|Medalhões recolhidos|Inimigos derrotados|Vidas perdidas|Objetos partidos|Bónus de vidas|Continuar|Guarda apenas no resumo de fim de nível. Ao carregar, continuas na etapa seguinte. Com dois jogadores, ambos os percursos são guardados juntos.',
 'nl':'LEVELRESULTATEN|Resterende levens|Verzamelde scherven|Verzamelde medaillons|Verslagen vijanden|Verloren levens|Gebroken voorwerpen|Levensbonus|Doorgaan|Sla alleen op vanuit de levelresultaten. Laden hervat bij de volgende etappe. Bij twee spelers worden beide spelverlopen samen opgeslagen.',
 'pl':'PODSUMOWANIE POZIOMU|Pozostałe życia|Zebrane odłamki|Zebrane medaliony|Pokonani wrogowie|Utracone życia|Zniszczone obiekty|Premia za życia|Kontynuuj|Zapisuj tylko w podsumowaniu poziomu. Wczytanie rozpoczyna następny etap. Przy dwóch graczach oba przebiegi zapisują się razem.',
 'cs':'VÝSLEDKY ÚROVNĚ|Zbývající životy|Sebrané úlomky|Sebrané medailony|Poražení nepřátelé|Ztracené životy|Rozbité předměty|Bonus za životy|Pokračovat|Ukládat lze pouze ve výsledcích úrovně. Načtení pokračuje další etapou. U dvou hráčů se oba postupy ukládají společně.',
 'ro':'REZULTATELE NIVELULUI|Vieți rămase|Fragmente adunate|Medalioane adunate|Inamici învinși|Vieți pierdute|Obiecte distruse|Bonus de vieți|Continuă|Salvează numai din rezultatele de final de nivel. Încărcarea continuă la etapa următoare. Cu doi jucători, ambele parcursuri se salvează împreună.',
 'hu':'PÁLYAEREDMÉNYEK|Megmaradt életek|Gyűjtött szilánkok|Gyűjtött medálok|Legyőzött ellenfelek|Elvesztett életek|Összetört tárgyak|Életbónusz|Folytatás|Csak a pálya végi eredményeknél menthetsz. Betöltéskor a következő szakasz indul. Két játékos esetén mindkét menet együtt mentődik.',
 'tr':'BÖLÜM SONUÇLARI|Kalan canlar|Toplanan parçalar|Toplanan madalyonlar|Yenilen düşmanlar|Kaybedilen canlar|Kırılan nesneler|Can bonusu|Devam|Yalnızca bölüm sonu sonuçlarında kaydedebilirsin. Yükleme sonraki aşamadan devam eder. İki oyuncuda her iki ilerleme birlikte kaydedilir.',
 'sv':'BANRESULTAT|Återstående liv|Samlade skärvor|Samlade medaljonger|Besegrade fiender|Förlorade liv|Krossade föremål|Livsbonus|Fortsätt|Spara endast från banresultatet. Inläsning fortsätter på nästa etapp. Med två spelare sparas båda spelomgångarna tillsammans.',
 'da':'BANERESULTATER|Resterende liv|Samlede skår|Samlede medaljoner|Besejrede fjender|Mistede liv|Ødelagte genstande|Livsbonus|Fortsæt|Gem kun fra baneresultatet. Indlæsning fortsætter på næste etape. Med to spillere gemmes begge forløb sammen.',
 'nb':'BANERESULTATER|Gjenværende liv|Samlede skår|Samlede medaljonger|Beseirede fiender|Tapte liv|Ødelagte gjenstander|Livsbonus|Fortsett|Lagre bare fra baneresultatet. Innlasting fortsetter på neste etappe. Med to spillere lagres begge forløpene sammen.',
 'fi':'TASON TULOKSET|Jäljellä olevat elämät|Kerätyt sirpaleet|Kerätyt medaljongit|Voitetut viholliset|Menetetyt elämät|Rikotut esineet|Elämäbonus|Jatka|Tallenna vain tason lopputuloksista. Lataaminen jatkaa seuraavasta vaiheesta. Kahdella pelaajalla molempien eteneminen tallennetaan yhdessä.',
 'is':'NIÐURSTÖÐUR BORÐS|Líf eftir|Safnaðir molar|Safnaðir gripir|Sigraðir óvinir|Töpuð líf|Brotnir hlutir|Lífabónus|Halda áfram|Aðeins er hægt að vista í lok borðs. Hleðsla heldur áfram á næsta áfanga. Með tveimur leikmönnum eru báðar framvindur vistaðar saman.',
 'ru':'ИТОГИ УРОВНЯ|Осталось жизней|Собрано осколков|Собрано медальонов|Побеждено врагов|Потеряно жизней|Разбито объектов|Бонус за жизни|Продолжить|Сохранение доступно только в итогах уровня. Загрузка продолжает игру со следующего этапа. При двух игроках оба прохождения сохраняются вместе.',
 'bg':'РЕЗУЛТАТИ ОТ НИВОТО|Оставащи животи|Събрани отломки|Събрани медальони|Победени врагове|Загубени животи|Счупени предмети|Бонус за животи|Продължи|Запазването е достъпно само в резултатите от нивото. Зареждането продължава от следващия етап. При двама играчи двата напредъка се запазват заедно.',
 'sr':'РЕЗУЛТАТИ НИВОА|Преостали животи|Сакупљени делићи|Сакупљени медаљони|Побеђени непријатељи|Изгубљени животи|Разбијени предмети|Бонус за животе|Настави|Чување је доступно само у резултатима нивоа. Учитавање наставља од следеће етапе. За два играча оба напретка се чувају заједно.',
}
ROWS={code:row.split('|') if isinstance(row,str) else row for code,row in ROWS.items()}
INDEX={source:index for index,source in enumerate(SOURCES)}
INDEX.update({source:index for index,source in enumerate(ROWS['en'])})
EXTRA_SOURCES=('NIVEAU {level} TERMINÉ','Prochaine étape','Bonus de vies inclus','Cycle suivant')
EXTRA={
 'fr':EXTRA_SOURCES,
 'en':'LEVEL {level} COMPLETE|Next stage|Life bonus included|Next cycle',
 'de':'LEVEL {level} GESCHAFFT|Nächste Etappe|Lebensbonus enthalten|Nächster Zyklus',
 'es':'NIVEL {level} COMPLETADO|Siguiente etapa|Bonificación de vidas incluida|Siguiente ciclo',
 'it':'LIVELLO {level} COMPLETATO|Prossima tappa|Bonus vite incluso|Ciclo successivo',
 'pt':'NÍVEL {level} CONCLUÍDO|Próxima etapa|Bónus de vidas incluído|Próximo ciclo',
 'nl':'LEVEL {level} VOLTOOID|Volgende etappe|Levensbonus inbegrepen|Volgende cyclus',
 'pl':'POZIOM {level} UKOŃCZONY|Następny etap|Premia za życia wliczona|Następny cykl',
 'cs':'ÚROVEŇ {level} DOKONČENA|Další etapa|Bonus za životy zahrnut|Další cyklus',
 'ro':'NIVELUL {level} ÎNCHEIAT|Etapa următoare|Bonus de vieți inclus|Ciclul următor',
 'hu':'{level}. PÁLYA TELJESÍTVE|Következő állomás|Életbónusz beleszámítva|Következő ciklus',
 'tr':'BÖLÜM {level} TAMAMLANDI|Sonraki aşama|Can bonusu dahil|Sonraki döngü',
 'sv':'BANA {level} KLAR|Nästa etapp|Livsbonus ingår|Nästa cykel',
 'da':'BANE {level} GENNEMFØRT|Næste etape|Livsbonus inkluderet|Næste cyklus',
 'nb':'BANE {level} FULLFØRT|Neste etappe|Livsbonus inkludert|Neste syklus',
 'fi':'TASO {level} SUORITETTU|Seuraava etappi|Elämäbonus mukana|Seuraava kierros',
 'is':'BORÐI {level} LOKIÐ|Næsti áfangi|Lífabónus innifalinn|Næsta umferð',
 'ru':'УРОВЕНЬ {level} ПРОЙДЕН|Следующий этап|Бонус за жизни учтён|Следующий цикл',
 'bg':'НИВО {level} ЗАВЪРШЕНО|Следващ етап|Бонусът за животи е включен|Следващ цикъл',
 'sr':'НИВО {level} ЗАВРШЕН|Следећа етапа|Бонус за животе је урачунат|Следећи циклус',
}
EXTRA={code:row.split('|') if isinstance(row,str) else row for code,row in EXTRA.items()}
EXTRA_INDEX={source:index for index,source in enumerate(EXTRA_SOURCES)}
EXTRA_INDEX.update({source:index for index,source in enumerate(EXTRA['en'])})

WORLD_SOURCES=('MONDE {world} TERMINÉ','Points du monde : ','Boss : {name}')
WORLD_ROWS={
 'fr':WORLD_SOURCES,
 'en':('WORLD {world} COMPLETE','World points : ','Boss : {name}'),
 'de':('WELT {world} GESCHAFFT','Weltpunkte : ','Boss : {name}'),
 'es':('MUNDO {world} COMPLETADO','Puntos del mundo : ','Jefe : {name}'),
 'it':('MONDO {world} COMPLETATO','Punti del mondo : ','Boss : {name}'),
 'pt':('MUNDO {world} CONCLUÍDO','Pontos do mundo : ','Chefe : {name}'),
 'nl':('WERELD {world} VOLTOOID','Wereldpunten : ','Eindbaas : {name}'),
 'pl':('ŚWIAT {world} UKOŃCZONY','Punkty świata : ','Boss : {name}'),
 'cs':('SVĚT {world} DOKONČEN','Body světa : ','Boss : {name}'),
 'ro':('LUMEA {world} ÎNCHEIATĂ','Punctele lumii : ','Șef : {name}'),
 'hu':('{world}. VILÁG TELJESÍTVE','A világ pontjai : ','Főellenfél : {name}'),
 'tr':('DÜNYA {world} TAMAMLANDI','Dünya puanları : ','Bölüm sonu canavarı : {name}'),
 'sv':('VÄRLD {world} KLAR','Världspoäng : ','Boss : {name}'),
 'da':('VERDEN {world} GENNEMFØRT','Verdenspoint : ','Boss : {name}'),
 'nb':('VERDEN {world} FULLFØRT','Verdenspoeng : ','Sjef : {name}'),
 'fi':('MAAILMA {world} SUORITETTU','Maailman pisteet : ','Pomo : {name}'),
 'is':('HEIMI {world} LOKIÐ','Stig heims : ','Lokafjandi : {name}'),
 'ru':('МИР {world} ПРОЙДЕН','Очки мира : ','Босс : {name}'),
 'bg':('СВЯТ {world} ЗАВЪРШЕН','Точки за света : ','Бос : {name}'),
 'sr':('СВЕТ {world} ЗАВРШЕН','Поени света : ','Бос : {name}'),
}
WORLD_INDEX={source:index for index,source in enumerate(WORLD_SOURCES)}
WORLD_INDEX.update({source:index for index,source in enumerate(WORLD_ROWS['en'])})

CYCLE_SOURCES=('CYCLE {cycle} ACCOMPLI','LE SOLEIL SE LÈVE À NOUVEAU','POINTS DU CYCLE','TEMPS DU CYCLE',
               '{place} · CYCLE {cycle} · SCORE ×{factor}')
CYCLE_ROWS={
 'fr':CYCLE_SOURCES,
 'en':('CYCLE {cycle} COMPLETE','THE SUN RISES AGAIN','CYCLE POINTS','CYCLE TIME','{place} · CYCLE {cycle} · SCORE ×{factor}'),
 'de':('ZYKLUS {cycle} ABGESCHLOSSEN','DIE SONNE GEHT WIEDER AUF','ZYKLUSPUNKTE','ZYKLUSZEIT','{place} · ZYKLUS {cycle} · PUNKTE ×{factor}'),
 'es':('CICLO {cycle} COMPLETADO','EL SOL VUELVE A SALIR','PUNTOS DEL CICLO','TIEMPO DEL CICLO','{place} · CICLO {cycle} · PUNTOS ×{factor}'),
 'it':('CICLO {cycle} COMPLETATO','IL SOLE SORGE ANCORA','PUNTI DEL CICLO','TEMPO DEL CICLO','{place} · CICLO {cycle} · PUNTI ×{factor}'),
 'pt':('CICLO {cycle} CONCLUÍDO','O SOL VOLTA A NASCER','PONTOS DO CICLO','TEMPO DO CICLO','{place} · CICLO {cycle} · PONTOS ×{factor}'),
 'nl':('CYCLUS {cycle} VOLTOOID','DE ZON KOMT WEER OP','CYCLUSPUNTEN','CYCLUSTIJD','{place} · CYCLUS {cycle} · SCORE ×{factor}'),
 'pl':('CYKL {cycle} UKOŃCZONY','SŁOŃCE ZNÓW WSCHODZI','PUNKTY CYKLU','CZAS CYKLU','{place} · CYKL {cycle} · PUNKTY ×{factor}'),
 'cs':('CYKLUS {cycle} DOKONČEN','SLUNCE ZNOVU VYCHÁZÍ','BODY CYKLU','ČAS CYKLU','{place} · CYKLUS {cycle} · BODY ×{factor}'),
 'ro':('CICLUL {cycle} ÎNCHEIAT','SOARELE RĂSARE DIN NOU','PUNCTELE CICLULUI','DURATA CICLULUI','{place} · CICLUL {cycle} · PUNCTE ×{factor}'),
 'hu':('{cycle}. CIKLUS TELJESÍTVE','ÚJRA FELKEL A NAP','A CIKLUS PONTJAI','A CIKLUS IDEJE','{place} · {cycle}. CIKLUS · PONTOK ×{factor}'),
 'tr':('DÖNGÜ {cycle} TAMAMLANDI','GÜNEŞ YENİDEN DOĞUYOR','DÖNGÜ PUANLARI','DÖNGÜ SÜRESİ','{place} · DÖNGÜ {cycle} · PUAN ×{factor}'),
 'sv':('OMGÅNG {cycle} KLAR','SOLEN STIGER IGEN','OMGÅNGSPOÄNG','OMGÅNGSTID','{place} · OMGÅNG {cycle} · POÄNG ×{factor}'),
 'da':('CYKLUS {cycle} GENNEMFØRT','SOLEN STÅR OP IGEN','CYKLUSPOINT','CYKLUSTID','{place} · CYKLUS {cycle} · POINT ×{factor}'),
 'nb':('RUNDE {cycle} FULLFØRT','SOLEN STIGER IGJEN','RUNDEPOENG','RUNDETID','{place} · RUNDE {cycle} · POENG ×{factor}'),
 'fi':('KIERROS {cycle} SUORITETTU','AURINKO NOUSEE JÄLLEEN','KIERROKSEN PISTEET','KIERROKSEN AIKA','{place} · KIERROS {cycle} · PISTEET ×{factor}'),
 'is':('UMFERÐ {cycle} LOKIÐ','SÓLIN RÍS Á NÝ','STIG UMFERÐAR','TÍMI UMFERÐAR','{place} · UMFERÐ {cycle} · STIG ×{factor}'),
 'ru':('ЦИКЛ {cycle} ПРОЙДЕН','СОЛНЦЕ СНОВА ВСТАЁТ','ОЧКИ ЦИКЛА','ВРЕМЯ ЦИКЛА','{place} · ЦИКЛ {cycle} · ОЧКИ ×{factor}'),
 'bg':('ЦИКЪЛ {cycle} ЗАВЪРШЕН','СЛЪНЦЕТО ИЗГРЯВА ОТНОВО','ТОЧКИ ЗА ЦИКЪЛА','ВРЕМЕ НА ЦИКЪЛА','{place} · ЦИКЪЛ {cycle} · ТОЧКИ ×{factor}'),
 'sr':('ЦИКЛУС {cycle} ЗАВРШЕН','СУНЦЕ ПОНОВО ИЗЛАЗИ','ПОЕНИ ЦИКЛУСА','ВРЕМЕ ЦИКЛУСА','{place} · ЦИКЛУС {cycle} · ПОЕНИ ×{factor}'),
}
CYCLE_INDEX={source:index for index,source in enumerate(CYCLE_SOURCES)}
CYCLE_INDEX.update({source:index for index,source in enumerate(CYCLE_ROWS['en'])})


def translated(text,language):
    if text in CYCLE_INDEX and language in CYCLE_ROWS:return CYCLE_ROWS[language][CYCLE_INDEX[text]]
    if text in WORLD_INDEX and language in WORLD_ROWS:return WORLD_ROWS[language][WORLD_INDEX[text]]
    worlds=('GIZEH','ATHÈNES','NEUSCHWANSTEIN','NEW YORK','HOLLYWOOD')
    if text in worlds and language in ROWS:
        from jumpingjack.startup_catalog import ROWS as STARTUP_ROWS
        return STARTUP_ROWS[language][4].split('|')[worlds.index(text)].upper()
    if text in EXTRA_INDEX and language in EXTRA:return EXTRA[language][EXTRA_INDEX[text]]
    index=INDEX.get(text)
    if index is None or language not in ROWS:return None
    return ROWS[language][index]
