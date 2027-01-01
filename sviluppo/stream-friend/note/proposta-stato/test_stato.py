# Prova: python3 test_stato.py
import stato
T = 1000.0
def c(*s, ts=T): return {"ts": ts, "tabs": [{"status": x, "title": "SEGRETO"} for x in s]}
casi = [
    ("niente", {"profile": "default"}, c("idle"), "nessuna", ""),
    ("needs vince su working", {"profile": "resolve"}, c("working", "needs"), "tocca_a_te", ""),
    ("working", {"profile": "default"}, c("idle", "working"), "claude_lavora", ""),
    ("done", {"profile": "default"}, c("done"), "claude_finito", ""),
    ("montaggio", {"profile": "resolve"}, c("idle"), "attivita", "montaggio"),
    ("stampa", {"profile": "bambu"}, c(), "attivita", "stampa3d"),
    ("estensione muta da 60 s", {"profile": "default"}, c("needs", ts=T - 60), "nessuna", ""),
    ("estensione mai collegata", {"profile": "default"}, {"ts": 0, "tabs": [], "usage": None}, "nessuna", ""),
    ("pagina sconosciuta", {"profile": "mia-pagina"}, c(), "nessuna", ""),
]
err = 0
for nome, st, cl, s, a in casi:
    r = stato.calcola_stato(st, cl, T)
    if (r["stato"], r["attivita"]) != (s, a) or "SEGRETO" in str(r):
        print("ERRORE", nome, r); err += 1
print("FALLITO" if err else "OK: %d casi" % len(casi))
raise SystemExit(err)
