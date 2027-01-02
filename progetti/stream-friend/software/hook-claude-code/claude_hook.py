#!/usr/bin/env python3
"""Hook di Claude Code per lo schermetto "stream friend" (terminale, app desktop, VS Code).

Uso (dalla configurazione degli hook): claude_hook.py working|needs|done|end
Manda al server del pannello SOLO un identificativo anonimo di sessione e lo stato.
Mai il testo dei prompt, nomi di file, cartelle o risposte. Non blocca mai Claude Code:
timeout breve, errori ignorati, esce sempre con 0.

Impostazioni (la prima trovata): variabili d'ambiente GDC_PANEL_URL e GDC_PANEL_TOKEN,
oppure il file ~/.gdc-panel.json  {"url": "http://localhost:8080", "token": ""}
"""
import hashlib
import json
import os
import sys
import urllib.request

STATI = ("working", "needs", "done", "end")


def impostazioni():
    url = os.environ.get("GDC_PANEL_URL")
    token = os.environ.get("GDC_PANEL_TOKEN", "")
    if not url:
        try:
            with open(os.path.join(os.path.expanduser("~"), ".gdc-panel.json"), encoding="utf-8") as f:
                cfg = json.load(f)
            url, token = cfg.get("url"), cfg.get("token", "")
        except (OSError, ValueError):
            pass
    return (url or "http://localhost:8080").rstrip("/"), token or ""


def main():
    stato = sys.argv[1] if len(sys.argv) > 1 else ""
    if stato not in STATI:
        return
    try:
        dati = json.load(sys.stdin)
    except ValueError:
        dati = {}
    if not isinstance(dati, dict):
        dati = {}
    if dati.get("notification_type") == "idle_prompt":
        return                    # "sto aspettando" dopo aver finito: non e' una richiesta urgente
    sid = hashlib.sha1(str(dati.get("session_id", "")).encode()).hexdigest()[:16]
    url, token = impostazioni()
    richiesta = urllib.request.Request(
        url + "/api/claude-code/state" + ("?t=" + token if token else ""),
        data=json.dumps({"sid": sid, "status": stato}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    urllib.request.urlopen(richiesta, timeout=1.5).read()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
