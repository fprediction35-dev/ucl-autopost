"""Video overlay strings and caption text per language (league language; European cups English unless a Turkish club plays)."""

OVERLAY = {
    "en": {"hook2": "WHAT'S THE SCORE?", "ask": "GUESS THE SCORE IN THE COMMENTS"},  # other keys: the simulator's built-in English strings (the default for keys missing below)
    "tr": {"hook2": "SKOR NE OLUR?", "ask": "SKOR TAHMİNİNİ YORUMA YAZ", "sub": "ABONE OL", "subSmall": "Her maç, başlamadan tahmin ediliyor", "who": "KİM KAZANIR?", "goal": "GOL!", "half": "DEVRE ARASI", "full": "MAÇ SONU", "pen": "PENALTI!", "saved": "KURTARDI!", "save": "KURTARIŞ!",
           "penMissed": "Penaltı kaçtı · ", "penGoal": "Penaltı · ", "yellow": "SARI KART · ", "red": "KIRMIZI KART · ",
           "live": "CANLI KAZANMA OLASILIĞI", "pre": "KAZANMA OLASILIĞI · VERİ MODELİ", "final": "MAÇ SONUCU", "draw": "BERABERLİK", "pctPre": True,
           "yellows": "SARI KARTLAR", "reds": "KIRMIZI KARTLAR"},
    "es": {"hook2": "¿CUÁL SERÁ EL RESULTADO?", "ask": "TU RESULTADO EN LOS COMENTARIOS", "sub": "SUSCRÍBETE", "subSmall": "Cada partido, pronosticado antes del inicio", "who": "¿QUIÉN GANA?", "goal": "¡GOL!", "half": "DESCANSO", "full": "FINAL", "pen": "¡PENALTI!", "saved": "¡PARADO!", "save": "¡PARADA!",
           "penMissed": "Penalti fallado · ", "penGoal": "Penalti · ", "yellow": "TARJETA AMARILLA · ", "red": "TARJETA ROJA · ",
           "live": "PROBABILIDAD DE VICTORIA EN VIVO", "pre": "PROBABILIDAD DE VICTORIA · MODELO", "final": "RESULTADO FINAL", "draw": "EMPATE",
           "yellows": "AMARILLAS", "reds": "ROJAS"},
    "it": {"hook2": "CHE RISULTATO SARÀ?", "ask": "IL TUO RISULTATO NEI COMMENTI", "sub": "ISCRIVITI", "subSmall": "Ogni partita, pronosticata prima del fischio", "who": "CHI VINCE?", "goal": "GOL!", "half": "INTERVALLO", "full": "FINALE", "pen": "RIGORE!", "saved": "PARATO!", "save": "PARATA!",
           "penMissed": "Rigore sbagliato · ", "penGoal": "Rigore · ", "yellow": "CARTELLINO GIALLO · ", "red": "CARTELLINO ROSSO · ",
           "live": "PROBABILITÀ DI VITTORIA LIVE", "pre": "PROBABILITÀ DI VITTORIA · MODELLO", "final": "RISULTATO FINALE", "draw": "PAREGGIO",
           "yellows": "GIALLI", "reds": "ROSSI"},
    "de": {"hook2": "WIE GEHT ES AUS?", "ask": "SCHREIB DEINEN ERGEBNIS-TIPP", "sub": "ABONNIEREN", "subSmall": "Jedes Spiel, vor dem Anpfiff simuliert", "who": "WER GEWINNT?", "goal": "TOR!", "half": "HALBZEIT", "full": "ABPFIFF", "pen": "ELFMETER!", "saved": "GEHALTEN!", "save": "PARADE!",
           "penMissed": "Elfmeter verschossen · ", "penGoal": "Elfmeter · ", "yellow": "GELBE KARTE · ", "red": "ROTE KARTE · ",
           "live": "LIVE-SIEGWAHRSCHEINLICHKEIT", "pre": "SIEGWAHRSCHEINLICHKEIT · DATENMODELL", "final": "ENDERGEBNIS", "draw": "REMIS",
           "yellows": "GELBE KARTEN", "reds": "ROTE KARTEN"},
    "fr": {"hook2": "QUEL SCORE ?", "ask": "TON SCORE EN COMMENTAIRE", "sub": "ABONNE-TOI", "subSmall": "Chaque match, simulé avant le coup d’envoi", "who": "QUI GAGNE ?", "goal": "BUT !", "half": "MI-TEMPS", "full": "FIN DU MATCH", "pen": "PENALTY !", "saved": "ARRÊTÉ !", "save": "ARRÊT !",
           "penMissed": "Penalty manqué · ", "penGoal": "Penalty · ", "yellow": "CARTON JAUNE · ", "red": "CARTON ROUGE · ",
           "live": "PROBABILITÉ DE VICTOIRE EN DIRECT", "pre": "PROBABILITÉ DE VICTOIRE · MODÈLE", "final": "SCORE FINAL", "draw": "NUL",
           "yellows": "CARTONS JAUNES", "reds": "CARTONS ROUGES"},
}

# Closing call over the full-time screen. The same match is rendered separately per platform run, so the text can
# differ: YouTube gets "subscribe" plus the follow-up promise (autopost/winners.py replies with the real score and the model's verdict),
# other platforms a "follow" call, because nobody announces winners on them.
END_CALL = {
    "en": {"sub": "SUBSCRIBE", "follow": "FOLLOW", "winners": "Was the model right? Real score in the comments after the match", "small": "Every match predicted before kick-off"},
    "tr": {"sub": "ABONE OL", "follow": "TAKİP ET", "winners": "Model tuttu mu? Maçtan sonra gerçek skor yorumlarda", "small": "Her maç, başlamadan tahmin ediliyor"},
    "es": {"sub": "SUSCRÍBETE", "follow": "SÍGUENOS", "winners": "¿Acertó el modelo? Resultado real en los comentarios", "small": "Cada partido, pronosticado antes del inicio"},
    "it": {"sub": "ISCRIVITI", "follow": "SEGUICI", "winners": "Il modello ci ha preso? Risultato vero nei commenti", "small": "Ogni partita, pronosticata prima del fischio"},
    "de": {"sub": "ABONNIEREN", "follow": "FOLGEN", "winners": "Lag das Modell richtig? Echtes Ergebnis in den Kommentaren", "small": "Jedes Spiel, vor dem Anpfiff simuliert"},
    "fr": {"sub": "ABONNE-TOI", "follow": "SUIS-NOUS", "winners": "Le modèle a-t-il eu raison ? Score réel en commentaire", "small": "Chaque match, simulé avant le coup d’envoi"},
}


def overlay(lang, platforms):
    """Overlay strings for one render: the language's strings plus the closing call for the run's platforms."""
    e = END_CALL.get(lang, END_CALL["en"])
    yt = list(platforms) == ["youtube"]
    return {**OVERLAY.get(lang, {}), "endSub": e["sub"] if yt else e["follow"], "endSmall": e["winners"] if yt else e["small"]}


COMP_NAME = {"UCL": "Champions League", "UEL": "Europa League", "UECL": "Conference League", "UNL": "Nations League", "UWCL": "Women's Champions League", "TR1": "Trendyol Süper Lig",
             "EN1": "Premier League", "ES1": "LaLiga", "IT1": "Serie A", "DE1": "Bundesliga", "FR1": "Ligue 1"}
COMP_TAGS = {"UCL": ["UCL", "ChampionsLeague"], "UEL": ["UEL", "EuropaLeague"], "UECL": ["UECL", "ConferenceLeague"],
             "UNL": ["NationsLeague", "UNL"], "UWCL": ["UWCL", "WomensChampionsLeague", "WomensFootball"], "TR1": ["SüperLig", "TrendyolSüperLig"], "EN1": ["PremierLeague", "EPL"], "ES1": ["LaLiga"],
             "IT1": ["SerieA"], "DE1": ["Bundesliga"], "FR1": ["Ligue1"]}
GENERIC_TAGS = {"en": ["football", "soccer", "simulation"], "tr": ["futbol", "simülasyon", "maçtahmini"],
                "es": ["fútbol", "simulación", "pronóstico"], "it": ["calcio", "simulazione", "pronostico"],
                "de": ["fußball", "simulation", "tipp"], "fr": ["football", "simulation", "pronostic"]}

TXT = {
    "en": dict(md_playlist="{c} Matchday {n} Predictions", team_playlist="{t} Match Predictions", playlist='{c} Predictions', comment="Write your exact score below (e.g. 2-1) 👇 After the real match I'll reply here with the real score, whether the model got it right, and everyone who guessed it 🏆", pred="Prediction", who="Who wins?", sim="simulation", model="Model", draw="Draw", md="Matchday", lp="League phase", real="Real match",
               simulated="simulated before kick-off",
               disc="Simulation from real results and an Elo-based model. Not the real match result.", subscribe="🔔 Subscribe: every big match predicted before kick-off",
               days=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
               months=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
               ctas=["Drop your score prediction in the comments 👇", "What's your score? Let's see who guesses it right 👇",
                     "Think the model got it wrong? Tell us your score 👇", "Your prediction vs the simulation: comment below 👇",
                     "Who's winning this one? Write your score 👇", "Guess the final score before kick-off 👇",
                     "Bet you can beat the model. Comment your score 👇", "Meet us in the comments with your prediction 👇"]),
    "tr": dict(md_playlist="{c} {n}. Hafta Maç Tahminleri", team_playlist="{t} Maç Tahminleri", playlist='{c} Maç Tahminleri', comment='Skor tahminini yaz (ör. 2-1) 👇 Gerçek maçtan sonra bu yorumun altına gerçek skoru, modelin tutup tutmadığını ve tam bilenleri yazacağım 🏆', pred="Maç Tahmini", who="Kim kazanır?", sim="simülasyonu", model="Model", draw="Beraberlik", md="Hafta", lp="Lig aşaması", real="Gerçek maç",
               simulated="maç öncesi simüle edildi",
               disc="Gerçek sonuçlar ve Elo tabanlı modelle yapılan simülasyon. Gerçek maç sonucu değildir.", subscribe="🔔 Abone ol: her büyük maçın tahmini maçtan önce burada",
               days=["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"],
               months=["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"],
               ctas=["Sen de skor tahminini yorumlara yaz 👇", "Senin tahminin ne? Bakalım kim bilecek 👇",
                     "Model yanıldı mı? Kendi skorunu yaz 👇", "Senin tahminin mi, simülasyon mu? Yorumlarda buluşalım 👇",
                     "Bu maçı kim alır? Skorunu yaz 👇", "Maç başlamadan skoru tahmin et 👇",
                     "Modeli geçebilir misin? Tahminini yaz 👇", "Yorumlarda buluşalım, tahminin ne? 👇"]),
    "es": dict(md_playlist="Pronósticos {c} Jornada {n}", team_playlist="Pronósticos {t}", playlist='Pronósticos {c}', comment='Escribe tu resultado exacto (ej. 2-1) 👇 Tras el partido real responderé aquí con el resultado, si el modelo acertó y quién lo adivinó 🏆', pred="Pronóstico", who="¿Quién gana?", sim="simulación", model="Modelo", draw="Empate", md="Jornada", lp="Fase liga", real="Partido real",
               simulated="simulado antes del partido",
               disc="Simulación basada en resultados reales y un modelo Elo. No es el resultado real.", subscribe="🔔 Suscríbete: cada gran partido pronosticado antes del inicio",
               days=["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"],
               months=["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
               ctas=["Deja tu pronóstico en los comentarios 👇", "¿Cuál es tu resultado? A ver quién acierta 👇",
                     "¿Crees que el modelo falla? Dinos tu resultado 👇", "Tu pronóstico contra la simulación: comenta 👇",
                     "¿Quién se lleva este partido? Escribe tu resultado 👇", "Adivina el resultado antes del partido 👇",
                     "¿Puedes ganarle al modelo? Comenta tu resultado 👇", "Nos vemos en los comentarios con tu pronóstico 👇"]),
    "it": dict(md_playlist="Pronostici {c} Giornata {n}", team_playlist="Pronostici {t}", playlist='Pronostici {c}', comment='Scrivi il risultato esatto (es. 2-1) 👇 Dopo la partita vera risponderò qui con il risultato, se il modello ci ha preso e chi ha indovinato 🏆', pred="Pronostico", who="Chi vince?", sim="simulazione", model="Modello", draw="Pareggio", md="Giornata", lp="Fase campionato", real="Partita reale",
               simulated="simulata prima del calcio d'inizio",
               disc="Simulazione basata su risultati reali e un modello Elo. Non è il risultato reale.", subscribe="🔔 Iscriviti: ogni big match pronosticato prima del calcio d'inizio",
               days=["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"],
               months=["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"],
               ctas=["Scrivi il tuo pronostico nei commenti 👇", "Qual è il tuo risultato? Vediamo chi indovina 👇",
                     "Il modello sbaglia? Dicci il tuo risultato 👇", "Il tuo pronostico contro la simulazione: commenta 👇",
                     "Chi vince questa? Scrivi il tuo risultato 👇", "Indovina il risultato prima del fischio 👇",
                     "Riesci a battere il modello? Commenta il tuo risultato 👇", "Ci vediamo nei commenti con il tuo pronostico 👇"]),
    "de": dict(md_playlist="{c} Spieltag {n} Prognosen", team_playlist="{t} Prognosen", playlist='{c} Prognosen', comment='Schreib dein genaues Ergebnis (z. B. 2-1) 👇 Nach dem echten Spiel schreibe ich hier das Ergebnis, ob das Modell richtig lag, und wer es getroffen hat 🏆', pred="Prognose", who="Wer gewinnt?", sim="Simulation", model="Modell", draw="Remis", md="Spieltag", lp="Ligaphase", real="Echtes Spiel",
               simulated="vor dem Anpfiff simuliert",
               disc="Simulation auf Basis echter Ergebnisse und eines Elo-Modells. Nicht das echte Ergebnis.", subscribe="🔔 Abonnieren: jedes Topspiel vor Anpfiff prognostiziert",
               days=["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
               months=["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"],
               ctas=["Schreib deinen Tipp in die Kommentare 👇", "Wie lautet dein Tipp? Mal sehen, wer richtig liegt 👇",
                     "Liegt das Modell falsch? Sag uns dein Ergebnis 👇", "Dein Tipp gegen die Simulation: kommentiere 👇",
                     "Wer holt sich dieses Spiel? Schreib dein Ergebnis 👇", "Tippe das Ergebnis vor dem Anpfiff 👇",
                     "Schlägst du das Modell? Kommentiere deinen Tipp 👇", "Wir sehen uns in den Kommentaren mit deinem Tipp 👇"]),
    "fr": dict(md_playlist="Pronostics {c} Journée {n}", team_playlist="Pronostics {t}", playlist='Pronostics {c}', comment='Donne ton score exact (ex. 2-1) 👇 Après le vrai match, je répondrai ici avec le score réel, si le modèle a eu raison et qui a trouvé 🏆', pred="Pronostic", who="Qui gagne ?", sim="simulation", model="Modèle", draw="Nul", md="Journée", lp="Phase de ligue", real="Vrai match",
               simulated="simulé avant le coup d'envoi",
               disc="Simulation basée sur des résultats réels et un modèle Elo. Ce n'est pas le vrai résultat.", subscribe="🔔 Abonne-toi : chaque grand match pronostiqué avant le coup d'envoi",
               days=["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"],
               months=["janv", "févr", "mars", "avr", "mai", "juin", "juil", "août", "sept", "oct", "nov", "déc"],
               ctas=["Donne ton pronostic en commentaire 👇", "Quel est ton score ? Voyons qui a raison 👇",
                     "Le modèle se trompe ? Donne-nous ton score 👇", "Ton prono contre la simulation : commente 👇",
                     "Qui remporte ce match ? Écris ton score 👇", "Devine le score avant le coup d'envoi 👇",
                     "Tu peux battre le modèle ? Commente ton score 👇", "Rendez-vous en commentaire avec ton prono 👇"]),
}
