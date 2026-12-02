"""Arès encounter captions in the existing interface languages."""
TEXTS=('ARÈS','LE STRATÈGE DE BRONZE','LA FUREUR DE LA GUERRE','ARÈS EST VAINCU')
ROWS={
 'en':('ARES','THE BRONZE STRATEGIST','THE FURY OF WAR','ARES IS DEFEATED'),
 'de':('ARES','DER BRONZENE STRATEGE','DIE WUT DES KRIEGES','ARES IST BESIEGT'),
 'es':('ARES','EL ESTRATEGA DE BRONCE','LA FURIA DE LA GUERRA','ARES HA SIDO VENCIDO'),
 'it':('ARES','LO STRATEGA DI BRONZO','LA FURIA DELLA GUERRA','ARES È SCONFITTO'),
 'pt':('ARES','O ESTRATEGA DE BRONZE','A FÚRIA DA GUERRA','ARES FOI DERROTADO'),
 'nl':('ARES','DE BRONZEN STRATEEG','DE WOEDE VAN DE OORLOG','ARES IS VERSLAGEN'),
 'pl':('ARES','STRATEG Z BRĄZU','FURIA WOJNY','ARES ZOSTAŁ POKONANY'),
 'cs':('ARES','BRONZOVÝ STRATÉG','ZUŘIVOST VÁLKY','ARES JE PORAŽEN'),
 'ro':('ARES','STRATEGUL DE BRONZ','FURIA RĂZBOIULUI','ARES A FOST ÎNVINS'),
 'hu':('ARÉSZ','A BRONZ STRATÉGA','A HÁBORÚ DÜHE','ARÉSZ LEGYŐZVE'),
 'tr':('ARES','BRONZ STRATEJİ USTASI','SAVAŞIN ÖFKESİ','ARES YENİLDİ'),
 'sv':('ARES','BRONSSTRATEGEN','KRIGETS RASERI','ARES ÄR BESEGRAD'),
 'da':('ARES','BRONZESTRATEGEN','KRIGENS RASERI','ARES ER BESEJRET'),
 'nb':('ARES','BRONSESTRATEGEN','KRIGENS RASERI','ARES ER BESEIRET'),
 'fi':('ARES','PRONSSISTRATEGI','SODAN RAIVO','ARES ON VOITETTU'),
 'is':('ARES','HERSTJÓRI BRONSSINS','HEIFT STRÍÐSINS','ARES ER SIGRAÐUR'),
 'ru':('АРЕС','БРОНЗОВЫЙ СТРАТЕГ','ЯРОСТЬ ВОЙНЫ','АРЕС ПОВЕРЖЕН'),
 'bg':('АРЕС','БРОНЗОВИЯТ СТРАТЕГ','ЯРОСТТА НА ВОЙНАТА','АРЕС Е ПОБЕДЕН'),
 'sr':('АРЕС','БРОНЗАНИ СТРАТЕГ','БЕС РАТА','АРЕС ЈЕ ПОБЕЂЕН'),
}


def translated(text,language):
    if language in ROWS and text in TEXTS:return ROWS[language][TEXTS.index(text)]
    return None
