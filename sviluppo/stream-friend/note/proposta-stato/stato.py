"""Stato riassunto per lo schermetto "stream friend" (endpoint /stato del server).

Alla scheda arriva SOLO una categoria, scelta da un elenco fisso: mai titoli di finestre,
nomi di sessioni, nomi di file o contenuti. Funzione pura: nessun accesso a rete o sistema.
"""

VERSIONE = 1
CLAUDE_VECCHIO_S = 30        # se l'estensione di Edge tace da piu' di cosi', i suoi dati non contano

# id della pagina del pannello (quella scelta da pick_profile) -> categoria mostrata sullo schermo
ATTIVITA = {"resolve": "montaggio", "bambu": "stampa3d"}


def calcola_stato(state, claude, adesso):
    """state = STATE del server, claude = CLAUDE del server, adesso = time.time().
    Ritorna {"v": 1, "stato": ..., "attivita": ...} con 'stato' in:
      tocca_a_te     Claude aspetta una risposta o un permesso   (priorita' 1)
      claude_lavora  Claude sta lavorando                        (priorita' 4)
      claude_finito  Claude ha finito e non l'hai ancora guardato
      attivita       programma al PC riconosciuto (campo 'attivita')
      nessuna        niente da segnalare -> la scheda mostra ora e frasi
    """
    stati = []
    ts = claude.get("ts") or 0
    if ts and adesso - ts <= CLAUDE_VECCHIO_S:
        stati = [t.get("status") for t in claude.get("tabs", [])]
    if "needs" in stati:
        return {"v": VERSIONE, "stato": "tocca_a_te", "attivita": ""}
    if "working" in stati:
        return {"v": VERSIONE, "stato": "claude_lavora", "attivita": ""}
    if "done" in stati:
        return {"v": VERSIONE, "stato": "claude_finito", "attivita": ""}
    att = ATTIVITA.get(state.get("profile", ""))
    if att:
        return {"v": VERSIONE, "stato": "attivita", "attivita": att}
    return {"v": VERSIONE, "stato": "nessuna", "attivita": ""}
