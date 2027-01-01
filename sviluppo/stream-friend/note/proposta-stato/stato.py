"""Stato riassunto per lo schermetto "stream friend" (endpoint /stato del server).

Alla scheda arriva SOLO una categoria, scelta da un elenco fisso: mai titoli di finestre,
nomi di sessioni, nomi di file o contenuti. Funzione pura: nessun accesso a rete o sistema.
"""

import re

VERSIONE = 1
CLAUDE_VECCHIO_S = 30        # se l'estensione di Edge tace da piu' di cosi', i suoi dati non contano

# id della pagina del pannello (quella scelta da pick_profile) -> categoria mostrata sullo schermo
ATTIVITA = {"resolve": "montaggio", "bambu": "stampa3d"}


# Sessioni di Claude Code (terminale, app desktop, VS Code) che avvisano tramite gli hook.
# sid anonimo -> {"status": working|needs|done, "ts": ...}. Solo in memoria.
CODE = {}
SCADENZA_S = {"working": 900, "needs": 7200, "done": 120}   # oltre, si dimentica (es. Claude Code chiuso di colpo)
_SID = re.compile(r"^[0-9a-f]{6,24}$")


def registra_evento(body, adesso):
    """Evento dagli hook di Claude Code: {"sid": "<hex anonimo>", "status": "working|needs|done|end"}."""
    sid, st = str(body.get("sid", "")), body.get("status")
    if not _SID.match(sid):
        raise ValueError("sid non valido")
    if st == "end":
        CODE.pop(sid, None)
    elif st in SCADENZA_S:
        CODE[sid] = {"status": st, "ts": adesso}
        if len(CODE) > 50:                                  # limite: si tengono le 50 piu' recenti
            for k in sorted(CODE, key=lambda k: CODE[k]["ts"])[:-50]:
                del CODE[k]
    else:
        raise ValueError("stato non valido")


def _stati_code(adesso):
    for k in [k for k, v in CODE.items() if adesso - v["ts"] > SCADENZA_S[v["status"]]]:
        del CODE[k]
    return [v["status"] for v in CODE.values()]


def calcola_stato(state, claude, adesso):
    """state = STATE del server, claude = CLAUDE del server, adesso = time.time().
    Unisce le schede di Edge (estensione) e le sessioni di Claude Code (hook).
    Ritorna {"v": 1, "stato": ..., "attivita": ...} con 'stato' in:
      tocca_a_te     Claude aspetta una risposta o un permesso   (priorita' 1)
      claude_lavora  Claude sta lavorando                        (priorita' 4)
      claude_finito  Claude ha finito e non l'hai ancora guardato
      attivita       programma al PC riconosciuto (campo 'attivita')
      nessuna        niente da segnalare -> la scheda mostra ora e frasi
    """
    stati = _stati_code(adesso)
    ts = claude.get("ts") or 0
    if ts and adesso - ts <= CLAUDE_VECCHIO_S:
        stati += [t.get("status") for t in claude.get("tabs", [])]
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
