"""Stable save identifiers and localized character-selection labels."""
from functools import lru_cache

MODES=('novice','normal','veteran')
LABELS={
    'fr':('Novice','Normal','Vétéran'),
    'en':('Novice','Normal','Veteran'),
    'de':('Anfänger','Normal','Veteran'),
    'es':('Novato','Normal','Veterano'),
    'it':('Principiante','Normale','Veterano'),
    'pt':('Iniciante','Normal','Veterano'),
    'nl':('Beginner','Normaal','Veteraan'),
    'pl':('Nowicjusz','Normalny','Weteran'),
    'cs':('Nováček','Normální','Veterán'),
    'ro':('Începător','Normal','Veteran'),
    'hu':('Kezdő','Normál','Veterán'),
    'tr':('Acemi','Normal','Veteran'),
    'sv':('Nybörjare','Normal','Veteran'),
    'da':('Begynder','Normal','Veteran'),
    'nb':('Nybegynner','Normal','Veteran'),
    'fi':('Aloittelija','Normaali','Veteraani'),
    'is':('Byrjandi','Venjulegt','Reyndur'),
    'ru':('Новичок','Обычный','Ветеран'),
    'bg':('Начинаещ','Нормален','Ветеран'),
    'sr':('Почетник','Нормално','Ветеран'),
}


def label(mode,language):
    return LABELS.get(language,LABELS['en'])[MODES.index(mode)]


# Starting lives, glide cost per second, ray cost and ranking status.
_DESCRIPTIONS={
    'fr':('5 vies','3 vies','1 vie','Vol','Rayon','Hors classement (aucun High Score)','High Score','Médaille au classement'),
    'en':('5 lives','3 lives','1 life','Glide','Ray','No high scores','Ranked','High score medal'),
    'de':('5 Leben','3 Leben','1 Leben','Gleiten','Strahl','Keine Bestenliste','Bestenliste','Medaille in der Bestenliste'),
    'es':('5 vidas','3 vidas','1 vida','Vuelo','Rayo','Sin clasificación','Clasificación','Medalla en la clasificación'),
    'it':('5 vite','3 vite','1 vita','Volo','Raggio','Fuori classifica','In classifica','Medaglia in classifica'),
    'pt':('5 vidas','3 vidas','1 vida','Voo','Raio','Sem classificação','Classificado','Medalha na classificação'),
    'nl':('5 levens','3 levens','1 leven','Zweven','Straal','Geen topscore','Ranglijst','Medaille op de ranglijst'),
    'pl':('5 żyć','3 życia','1 życie','Lot','Promień','Poza rankingiem','Ranking','Medal w rankingu'),
    'cs':('5 životů','3 životy','1 život','Let','Paprsek','Bez žebříčku','Žebříček','Medaile v žebříčku'),
    'ro':('5 vieți','3 vieți','1 viață','Zbor','Rază','Fără clasament','Clasament','Medalie în clasament'),
    'hu':('5 élet','3 élet','1 élet','Repülés','Sugár','Nincs ranglista','Ranglista','Érem a ranglistán'),
    'tr':('5 can','3 can','1 can','Uçuş','Işın','Sıralama dışı','Sıralama','Sıralamada madalya'),
    'sv':('5 liv','3 liv','1 liv','Flygning','Stråle','Ingen topplista','Topplista','Medalj på topplistan'),
    'da':('5 liv','3 liv','1 liv','Flyvning','Stråle','Ingen highscore','Highscore','Medalje på toplisten'),
    'nb':('5 liv','3 liv','1 liv','Flyging','Stråle','Ingen toppliste','Toppliste','Medalje på topplisten'),
    'fi':('5 elämää','3 elämää','1 elämä','Liito','Säde','Ei tuloslistaa','Tuloslista','Mitali tuloslistalla'),
    'is':('5 líf','3 líf','1 líf','Flug','Geisli','Enginn stigalisti','Stigalisti','Verðlaun á stigalista'),
    'ru':('5 жизней','3 жизни','1 жизнь','Полёт','Луч','Вне рейтинга','Рейтинг','Медаль в рейтинге'),
    'bg':('5 живота','3 живота','1 живот','Полет','Лъч','Без класиране','Класиране','Медал в класирането'),
    'sr':('5 живота','3 живота','1 живот','Лет','Зрак','Без рангирања','Ранг-листа','Медаља на ранг-листи'),
}


@lru_cache(maxsize=64)
def description(mode,language):
    from jumpingjack.energy import SolarEnergy
    energy=SolarEnergy()
    energy.difficulty=mode
    i=MODES.index(mode)
    words=_DESCRIPTIONS.get(language,_DESCRIPTIONS['en'])
    cycle=2 if mode=='veteran' else 1
    return (f'{words[i]} · Cycle {cycle} · {words[3]} −{energy.glide_rate:g}/s · '
            f'{words[4]} −{energy.ray_cost:g} · {words[5+i]}')
