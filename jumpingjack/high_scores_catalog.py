"""Short score-page labels; existing catalog supplies save/back/level controls."""
TEXTS=('High Score','Vos initiales','Aucun score enregistré.','Enregistrer','Ignorer',
       'Score enregistré.','Impossible d’enregistrer le score. Réessayez.',
       'Clavier : tapez vos trois lettres puis Entrée.',
       'Manette : ↑ ↓ lettre · ← → position · A suivante · Start valider · B retour')
EN=('High Score','Your initials','No scores recorded.','Save','Skip',
    'Score saved.','Could not save the score. Please retry.',
    'Keyboard: type three letters, then Enter.',
    'Controller: ↑ ↓ letter · ← → position · A next · Start save · B back')

# Initials, empty table, save, skip, saved, write error, letter, position, next.
WORDS={
 'de':'Deine Initialen|Noch keine Ergebnisse.|Speichern|Überspringen|Ergebnis gespeichert.|Speichern fehlgeschlagen. Erneut versuchen.|Buchstabe|Position|weiter',
 'es':'Tus iniciales|No hay puntuaciones.|Guardar|Omitir|Puntuación guardada.|No se pudo guardar. Inténtalo de nuevo.|letra|posición|siguiente',
 'it':'Le tue iniziali|Nessun punteggio registrato.|Salva|Salta|Punteggio salvato.|Salvataggio non riuscito. Riprova.|lettera|posizione|avanti',
 'pt':'As tuas iniciais|Nenhuma pontuação registada.|Guardar|Ignorar|Pontuação guardada.|Não foi possível guardar. Tenta novamente.|letra|posição|seguinte',
 'nl':'Je initialen|Nog geen scores.|Opslaan|Overslaan|Score opgeslagen.|Opslaan mislukt. Probeer opnieuw.|letter|positie|volgende',
 'pl':'Twoje inicjały|Brak zapisanych wyników.|Zapisz|Pomiń|Wynik zapisany.|Nie można zapisać. Spróbuj ponownie.|litera|pozycja|dalej',
 'cs':'Vaše iniciály|Žádná uložená skóre.|Uložit|Přeskočit|Skóre uloženo.|Skóre nelze uložit. Zkuste to znovu.|písmeno|pozice|další',
 'ro':'Inițialele tale|Niciun scor înregistrat.|Salvează|Omite|Scor salvat.|Salvarea a eșuat. Încearcă din nou.|literă|poziție|următoarea',
 'hu':'Monogramod|Még nincs mentett pontszám.|Mentés|Kihagyás|Pontszám mentve.|A mentés sikertelen. Próbáld újra.|betű|hely|következő',
 'tr':'Baş harflerin|Kayıtlı skor yok.|Kaydet|Atla|Skor kaydedildi.|Skor kaydedilemedi. Tekrar dene.|harf|konum|sonraki',
 'sv':'Dina initialer|Inga sparade poäng.|Spara|Hoppa över|Poängen sparad.|Kunde inte spara. Försök igen.|bokstav|position|nästa',
 'da':'Dine initialer|Ingen gemte point.|Gem|Spring over|Point gemt.|Kunne ikke gemme. Prøv igen.|bogstav|position|næste',
 'nb':'Initialene dine|Ingen lagrede poeng.|Lagre|Hopp over|Poeng lagret.|Kunne ikke lagre. Prøv igjen.|bokstav|posisjon|neste',
 'fi':'Nimikirjaimesi|Ei tallennettuja pisteitä.|Tallenna|Ohita|Pisteet tallennettu.|Tallennus epäonnistui. Yritä uudelleen.|kirjain|paikka|seuraava',
 'is':'Upphafsstafir þínir|Engin stig vistuð.|Vista|Sleppa|Stig vistuð.|Ekki tókst að vista. Reyndu aftur.|stafur|staða|næsti',
 'ru':'Ваши инициалы|Нет сохранённых результатов.|Сохранить|Пропустить|Результат сохранён.|Не удалось сохранить. Повторите попытку.|буква|позиция|далее',
 'bg':'Вашите инициали|Няма записани резултати.|Запази|Пропусни|Резултатът е записан.|Записът е неуспешен. Опитайте отново.|буква|позиция|напред',
 'sr':'Ваши иницијали|Нема сачуваних резултата.|Сачувај|Прескочи|Резултат је сачуван.|Чување није успело. Покушајте поново.|слово|позиција|даље',
}


def translated(text,language):
    if text=='NOM':
        return {'fr':'NOM','en':'NAME','de':'NAME','es':'NOMBRE','it':'NOME','pt':'NOME','nl':'NAAM',
                'pl':'NAZWA','cs':'JMÉNO','ro':'NUME','hu':'NÉV','tr':'İSİM','sv':'NAMN','da':'NAVN',
                'nb':'NAVN','fi':'NIMI','is':'NAFN','ru':'ИМЯ','bg':'ИМЕ','sr':'ИМЕ'}.get(language,text)
    if text=='NIVEAU':
        from jumpingjack.localization import translate,_upper
        return _upper(translate('Niveau',language),language)
    if text not in TEXTS:return None
    if language=='fr':return text
    if language=='en':return EN[TEXTS.index(text)]
    if language not in WORDS:return None
    from jumpingjack.localization import translate
    initials,empty,save,skip,saved,error,letter,position,next_letter=WORDS[language].split('|')
    rows=('High Score',initials,empty,save,skip,saved,error,
          f'{translate("Clavier",language)} : ABC → Enter',
          f'{translate("Manette",language)} : ↑ ↓ {letter} · ← → {position} · A {next_letter} · Start {save} · B {translate("Retour",language)}')
    return rows[TEXTS.index(text)]
