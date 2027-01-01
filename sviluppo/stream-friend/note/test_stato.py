# Prova: python3 test_stato.py  (prova le funzioni /stato contenute in server.py, in modalita' demo)
import os, sys
os.environ["PANEL_DEMO"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "progetti", "stream-deck-ipad", "software"))
import server as stato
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
extra = []
for nome, st, cl, s, a in casi:
    r = stato.calcola_stato(st, cl, T)
    if (r["stato"], r["attivita"]) != (s, a) or "SEGRETO" in str(r):
        print("ERRORE", nome, r); err += 1
def ev(sid, st, ts=T): stato.registra_evento({"sid": sid, "status": st}, ts)
nessuna = {"ts": 0, "tabs": []}
def chk(nome, atteso, adesso=T, st={"profile": "default"}, cl=nessuna):
    global err
    r = stato.calcola_stato(st, cl, adesso)["stato"]
    if r != atteso: print("ERRORE", nome, r, "atteso", atteso); err += 1
    extra.append(nome)
ev("aaaaaa01", "working"); chk("hook: working", "claude_lavora")
ev("bbbbbb02", "needs"); chk("hook: needs vince", "tocca_a_te")
ev("bbbbbb02", "working"); chk("hook: risposto, torna working", "claude_lavora")
ev("aaaaaa01", "done"); ev("bbbbbb02", "end"); chk("hook: done", "claude_finito")
chk("hook: done scade dopo 2 minuti", "nessuna", adesso=T + 121)
ev("cccccc03", "working"); chk("hook: working scade dopo 15 minuti", "nessuna", adesso=T + 901)
ev("dddddd04", "needs"); chk("hook + Edge insieme", "tocca_a_te", cl=c("working"))
ev("dddddd04", "end"); chk("hook: end", "nessuna")
for brutto in ({"sid": "../x", "status": "needs"}, {"sid": "abcdef12", "status": "boh"}, {}):
    try: stato.registra_evento(brutto, T); print("ERRORE: accettato", brutto); err += 1
    except ValueError: pass
print("FALLITO" if err else "OK: %d casi" % (len(casi) + len(extra)))
raise SystemExit(err)
