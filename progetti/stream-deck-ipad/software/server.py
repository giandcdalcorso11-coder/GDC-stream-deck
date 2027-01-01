#!/usr/bin/env python3
"""Pannello per iPad: server per Windows (solo libreria standard di Python).

Serve la pagina web in web/ e offre alla pagina:
  - stato di Spotify (brano/artista, letto dal titolo della finestra dell'app desktop)
  - uso di CPU e RAM del PC
  - volume di sistema e delle singole app (API audio di Windows, via ctypes)
  - programma in primo piano, per cambiare pagina da solo
  - pulsanti personalizzabili (buttons.json) in stile Stream Deck
Su Windows invia tasti e comandi; su altri sistemi li simula (utile per provare).
"""
import io
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

BASE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(BASE, "web")
CONFIG = os.path.join(BASE, "buttons.json")
IS_WIN = os.name == "nt"
DEMO = os.environ.get("PANEL_DEMO") == "1"

DEFAULT_CFG = {"settings": {"port": 8080, "token": "", "theme": "windows"},
               "volumeApps": [], "desktop": [], "pages": []}


def log(*a):
    try:
        print(*a, flush=True)
    except Exception:
        pass


# ---------------------------------------------------------------- configurazione
_cfg = {"mtime": None, "data": DEFAULT_CFG}


USER_CONFIG = os.path.join(BASE, "buttons.user.json")


def _mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0


def _legacy_logo(pages):
    """Vecchie copie di buttons.json avevano il percorso del logo scritto nel pulsante: lo si recupera."""
    for pg in pages:
        for bt in pg.get("buttons", []):
            for st in (bt.get("action") or {}).get("steps", []):
                if isinstance(st.get("text"), str) and st["text"].lower().endswith(".svg") and "\\" in st["text"]:
                    return st["text"]
    return ""


def _write_user_from(old):
    """Primo avvio con la separazione dei file: le impostazioni che stavano in buttons.json passano in buttons.user.json."""
    if os.path.exists(USER_CONFIG):
        return
    st = dict(old.get("settings", {}))
    if not st.get("logoPath"):
        lp = _legacy_logo(old.get("pages", []))
        if lp:
            st["logoPath"] = lp
    if os.path.exists(CONFIG + ".bak") or os.path.exists(os.path.join(BASE, "server.log")):
        st.setdefault("setupDone", True)                    # installazione gia' in uso: niente guida di primo avvio
    try:
        with open(USER_CONFIG, "w", encoding="utf-8") as f:
            json.dump({"settings": st}, f, ensure_ascii=False, indent=2)
    except OSError as e:
        log("impossibile creare buttons.user.json:", e)


def merge_config(base, user):
    """buttons.json = pagine di fabbrica (si aggiornano); buttons.user.json = impostazioni e modifiche dell'utente (non si toccano mai).
    L'utente puo': cambiare le impostazioni, sostituire 'desktop' o 'volumeApps', sostituire una pagina (stesso id), aggiungerne,
    nasconderne ('hidePages': [id...])."""
    data = dict(base)
    data["settings"] = dict(base.get("settings", {}))
    data["settings"].update(user.get("settings", {}))
    for k in ("desktop", "volumeApps"):
        if isinstance(user.get(k), list):
            data[k] = user[k]
    pages = list(base.get("pages", []))
    for up in user.get("pages", []):
        for i, p in enumerate(pages):
            if p.get("id") == up.get("id"):
                pages[i] = up
                break
        else:
            pages.append(up)
    hide = set(user.get("hidePages", []))
    data["pages"] = [p for p in pages if p.get("id") not in hide]
    return data


def load_config():
    m = max(_mtime(CONFIG), _mtime(USER_CONFIG))
    if m != _cfg["mtime"]:
        try:
            with open(CONFIG, encoding="utf-8") as f:
                data = json.load(f)
            data.setdefault("settings", {})
            for k in ("volumeApps", "desktop", "pages"):
                data.setdefault(k, [])
            if not os.path.exists(USER_CONFIG):
                _write_user_from(data)
            user = {}
            try:
                with open(USER_CONFIG, encoding="utf-8") as f:
                    user = json.load(f)
            except OSError:
                pass
            _cfg["data"] = merge_config(data, user)
        except Exception as e:
            log("buttons.json o buttons.user.json non valido, tengo la versione precedente:", e)
        _cfg["mtime"] = m
    return _cfg["data"], _cfg["mtime"]


# ---------------------------------------------------------------- aggiornamento automatico
# Controlla su GitHub (repository pubblico) se c'e' una versione piu' nuova, scarica i file, li sostituisce e si riavvia.
UPDATE = {"repo": "giandcdalcorso11-coder/GDC-stream-deck", "branch": "claude/affectionate-edison-tjv18y",
          "subdir": "progetti/stream-deck-ipad/software"}   # nel repository i file del pannello stanno in questa cartella
UPDATE_PATHS = ("server.py", "qr.py", "start.bat", "start_hidden.vbs", "installa.bat", "installa_avvio.bat", "rimuovi_avvio.bat", "README.md", "VERSION", "buttons.json", "web/", "edge-extension/")
RESTART_CODE = 75           # start.bat e start_hidden.vbs rilanciano il server quando esce con questo codice
UPD = {"status": "mai controllato", "checked": 0}
SRV = [None]
RESTART = [False]


def local_version():
    try:
        with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return "0"


def _http_get(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "gdc-panel-updater"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.URLError as e:
        # certificato non verificabile da Python (antivirus, certificati mancanti): su Windows si riprova con curl.exe,
        # che usa i certificati di Windows e continua a verificare la connessione
        if not (IS_WIN and url.startswith("https") and "CERTIFICATE" in str(e).upper()):
            raise
        import subprocess
        r = subprocess.run(["curl.exe", "-fsSL", "--ssl-no-revoke", "--max-time", str(timeout), "-A", "gdc-panel-updater", url],
                           capture_output=True, creationflags=0x08000000)
        if r.returncode != 0:
            raise OSError("curl.exe errore %d: %s" % (r.returncode, r.stderr.decode("utf-8", "replace").strip()[:120]))
        return r.stdout


def check_update():
    """Ritorna 'aggiornato', 'installato' oppure un messaggio d'errore/disattivazione."""
    settings = load_config()[0]["settings"]
    if settings.get("autoUpdate") is False:
        return "aggiornamento automatico disattivato"
    repo, branch = UPDATE["repo"], settings.get("updateBranch", UPDATE["branch"])
    subdir = settings.get("updateSubdir", UPDATE["subdir"]).strip("/")
    sub = subdir + "/" if subdir else ""
    raw = os.environ.get("PANEL_UPDATE_RAW") or "https://raw.githubusercontent.com/%s/%s/%sVERSION" % (repo, branch, sub)
    zurl = os.environ.get("PANEL_UPDATE_ZIP") or "https://codeload.github.com/%s/zip/refs/heads/%s" % (repo, branch)
    remote = _http_get(raw).decode("utf-8", "replace").strip()
    if not remote or len(remote) > 40:
        raise ValueError("VERSION remoto non valido")
    try:
        newer = int(remote) > int(local_version())      # la copia in cache di GitHub puo' essere vecchia: mai tornare indietro
    except ValueError:
        newer = remote != local_version()
    if not newer:
        return "aggiornato"
    z = zipfile.ZipFile(io.BytesIO(_http_get(zurl, 90)))
    names = z.namelist()
    prefix = names[0].split("/")[0] + "/" + sub
    files = {}
    for n in names:
        rel = n[len(prefix):] if n.startswith(prefix) else ""
        if not rel or n.endswith("/") or ".." in rel.split("/"):
            continue
        if any(rel == p or (p.endswith("/") and rel.startswith(p)) for p in UPDATE_PATHS):
            files[rel] = z.read(n)
    if "server.py" not in files or "web/index.html" not in files or "VERSION" not in files:
        raise ValueError("pacchetto incompleto")
    compile(files["server.py"], "server.py", "exec")           # sintassi valida prima di sostituire
    if "buttons.json" in files:                                 # pagine di fabbrica: si sostituiscono; impostazioni e modifiche stanno in buttons.user.json
        try:
            with open(CONFIG, encoding="utf-8") as f:
                old = json.load(f)
            _write_user_from(old)                               # se serve, prima di sovrascrivere si salvano le impostazioni
            with open(CONFIG + ".bak", "w", encoding="utf-8") as f:
                json.dump(old, f, ensure_ascii=False, indent=2)
        except (OSError, ValueError):
            pass
    order = [r for r in files if r != "VERSION"] + ["VERSION"]   # VERSION per ultimo: se qualcosa si interrompe, riprova
    for rel in order:
        path = os.path.join(BASE, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if rel != "VERSION" and os.path.exists(path):          # i file identici non si toccano (Edge non deve vedere l'estensione cambiare per niente)
            try:
                with open(path, "rb") as f:
                    if f.read() == files[rel]:
                        continue
            except OSError:
                pass
        if rel == "server.py" and os.path.exists(path):
            with open(path, "rb") as f, open(path + ".bak", "wb") as g:
                g.write(f.read())
        tmp = path + ".new"
        with open(tmp, "wb") as f:
            f.write(files[rel])
        os.replace(tmp, path)
    return "installato"


def update_once():
    try:
        UPD["status"] = check_update()
    except Exception as e:
        UPD["status"] = "errore: %s" % e
    UPD["checked"] = time.time()
    return UPD["status"] == "installato"


def updater():
    while True:
        time.sleep(300)
        if update_once():
            log("Aggiornamento installato (versione %s): riavvio." % local_version())
            RESTART[0] = True
            if SRV[0]:
                SRV[0].shutdown()
            return


def ext_version():
    try:
        with open(os.path.join(BASE, "edge-extension", "manifest.json"), encoding="utf-8") as f:
            return json.load(f).get("version", "")
    except (OSError, ValueError):
        return ""


def all_buttons(cfg):
    for b in cfg["desktop"]:
        yield b
    for p in cfg["pages"]:
        for b in p.get("buttons", []):
            yield b
            for m in b.get("menu", []):         # voci del menu a tendina di un pulsante
                yield m


# ---------------------------------------------------------------- Windows API
if IS_WIN:
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    ole32 = ctypes.windll.ole32
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetDesktopWindow.restype = wintypes.HWND
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    ENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

    def _ft(ft):
        return (ft.dwHighDateTime << 32) | ft.dwLowDateTime

    _pid_exe = {}
    _exe_path = {}
    _prod_cache = {}

    def product_name(exe):
        """Nome del prodotto scritto nel file .exe (es. 'Rocket League'); None se non si legge."""
        if exe in _prod_cache:
            return _prod_cache[exe]
        name = None
        try:
            path = _exe_path.get(exe)
            ver = ctypes.windll.version
            ver.GetFileVersionInfoSizeW.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(wintypes.DWORD)]
            ver.GetFileVersionInfoW.argtypes = [ctypes.c_wchar_p, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
            ver.VerQueryValueW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(wintypes.UINT)]
            if path:
                size = ver.GetFileVersionInfoSizeW(path, None)
                if size:
                    data = ctypes.create_string_buffer(size)
                    if ver.GetFileVersionInfoW(path, 0, size, data):
                        p, n = ctypes.c_void_p(), wintypes.UINT()
                        if ver.VerQueryValueW(data, "\\VarFileInfo\\Translation", ctypes.byref(p), ctypes.byref(n)) and n.value >= 4:
                            lang, cp = ctypes.cast(p, ctypes.POINTER(ctypes.c_ushort))[0], ctypes.cast(p, ctypes.POINTER(ctypes.c_ushort))[1]
                            for key in ("ProductName", "FileDescription"):
                                q, m = ctypes.c_void_p(), wintypes.UINT()
                                if ver.VerQueryValueW(data, "\\StringFileInfo\\%04x%04x\\%s" % (lang, cp, key), ctypes.byref(q), ctypes.byref(m)) and m.value:
                                    v = ctypes.wstring_at(q.value).strip()
                                    if v:
                                        name = v
                                        break
        except Exception:
            name = None
        _prod_cache[exe] = name
        return name

    def _exe_of(pid):
        if pid in _pid_exe:
            return _pid_exe[pid]
        exe = ""
        h = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if h:
            buf = ctypes.create_unicode_buffer(1024)
            size = wintypes.DWORD(1024)
            if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size)):
                exe = os.path.basename(buf.value).lower()
                _exe_path[exe] = buf.value
            kernel32.CloseHandle(h)
        if len(_pid_exe) > 500:
            _pid_exe.clear()
        _pid_exe[pid] = exe
        return exe

    def foreground_info():
        """(programma, titolo finestra) di quello in primo piano."""
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return "", ""
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        n = user32.GetWindowTextLengthW(hwnd)
        title = ""
        if n > 0:
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            title = buf.value
        return _exe_of(pid.value), title

    def spotify_titles():
        """Titoli delle finestre di Spotify.exe (None se Spotify non e' aperto)."""
        titles, found = [], [False]

        def cb(hwnd, _):
            cls = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, cls, 256)
            if not cls.value.startswith("Chrome_WidgetWin"):
                return True
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if _exe_of(pid.value) != "spotify.exe":
                return True
            found[0] = True
            n = user32.GetWindowTextLengthW(hwnd)
            if n > 0:
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                titles.append(buf.value)
            return True

        user32.EnumWindows(ENUMPROC(cb), 0)
        return titles if found[0] else None

    _cpu_prev = [None]

    def cpu_percent():
        idle, kern, usr = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
        if not kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(usr)):
            return 0
        cur = (_ft(idle), _ft(kern) + _ft(usr))
        prev, _cpu_prev[0] = _cpu_prev[0], cur
        if not prev or cur[1] == prev[1]:
            return 0
        return max(0, min(100, round(100 * (1 - (cur[0] - prev[0]) / (cur[1] - prev[1])))))

    def ram_percent():
        m = MEMORYSTATUSEX()
        m.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return int(m.dwMemoryLoad)

    # ---- audio (Core Audio via COM, solo ctypes). Va usato sempre dallo stesso thread.
    class GUID(ctypes.Structure):
        _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD),
                    ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8)]

    ole32.CLSIDFromString.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(GUID)]
    ole32.CoCreateInstance.argtypes = [ctypes.POINTER(GUID), ctypes.c_void_p, wintypes.DWORD,
                                       ctypes.POINTER(GUID), ctypes.POINTER(ctypes.c_void_p)]
    ole32.CoCreateInstance.restype = ctypes.c_long
    ole32.CoInitializeEx.argtypes = [ctypes.c_void_p, wintypes.DWORD]

    def _guid(s):
        g = GUID()
        ole32.CLSIDFromString("{" + s + "}", ctypes.byref(g))
        return g

    CLSID_ENUM = _guid("BCDE0395-E52F-467C-8E3D-C4579291692E")
    IID_ENUM = _guid("A95664D2-9614-4F35-A746-DE8DB63617E6")
    IID_EPV = _guid("5CDF2C82-841E-4546-9722-0CF74078229A")    # IAudioEndpointVolume
    IID_ASM2 = _guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F")   # IAudioSessionManager2
    IID_ASC2 = _guid("BFB7FF88-7239-4FC9-8FA2-07C950BE9C6D")   # IAudioSessionControl2
    IID_SAV = _guid("87CE5498-68D6-44E5-9215-6DA47EF883D8")    # ISimpleAudioVolume
    VP = ctypes.c_void_p

    def com(p, idx, argtypes, *args):
        """Chiama il metodo numero idx dell'interfaccia COM p (indirizzo intero)."""
        vtbl = ctypes.cast(p, ctypes.POINTER(ctypes.POINTER(VP)))[0]
        fn = ctypes.WINFUNCTYPE(ctypes.c_long, VP, *argtypes)(vtbl[idx])
        return fn(p, *args)

    def _release(p):
        if p:
            com(p, 2, [])

    def _check(hr):
        if hr < 0:
            raise OSError("COM errore 0x%08X" % (hr & 0xFFFFFFFF))

    def _default_device():
        enum = VP()
        _check(ole32.CoCreateInstance(ctypes.byref(CLSID_ENUM), None, 23, ctypes.byref(IID_ENUM), ctypes.byref(enum)))
        dev = VP()
        try:
            _check(com(enum.value, 4, [ctypes.c_int, ctypes.c_int, ctypes.POINTER(VP)], 0, 1, ctypes.byref(dev)))
        finally:
            _release(enum.value)
        return dev.value

    def _activate(dev, iid):
        out = VP()
        _check(com(dev, 3, [ctypes.POINTER(GUID), wintypes.DWORD, VP, ctypes.POINTER(VP)],
                   ctypes.byref(iid), 23, None, ctypes.byref(out)))
        return out.value

    def audio_init():
        ole32.CoInitializeEx(None, 0)

    def master_get():
        dev = _default_device()
        try:
            epv = _activate(dev, IID_EPV)
            try:
                v = ctypes.c_float()
                _check(com(epv, 9, [ctypes.POINTER(ctypes.c_float)], ctypes.byref(v)))
                return int(round(v.value * 100))
            finally:
                _release(epv)
        finally:
            _release(dev)

    def master_set(pct):
        dev = _default_device()
        try:
            epv = _activate(dev, IID_EPV)
            try:
                _check(com(epv, 7, [ctypes.c_float, VP], ctypes.c_float(pct / 100.0), None))
            finally:
                _release(epv)
        finally:
            _release(dev)

    def _sessions():
        """[(exe, puntatore ISimpleAudioVolume)]: chi chiama rilascia i puntatori."""
        out = []
        dev = _default_device()
        try:
            mgr = _activate(dev, IID_ASM2)
        finally:
            _release(dev)
        try:
            senum = VP()
            _check(com(mgr, 5, [ctypes.POINTER(VP)], ctypes.byref(senum)))
            try:
                cnt = ctypes.c_int()
                _check(com(senum.value, 3, [ctypes.POINTER(ctypes.c_int)], ctypes.byref(cnt)))
                for i in range(cnt.value):
                    ctl = VP()
                    if com(senum.value, 4, [ctypes.c_int, ctypes.POINTER(VP)], i, ctypes.byref(ctl)) < 0:
                        continue
                    try:
                        c2, sav = VP(), VP()
                        if com(ctl.value, 0, [ctypes.POINTER(GUID), ctypes.POINTER(VP)],
                               ctypes.byref(IID_ASC2), ctypes.byref(c2)) < 0:
                            continue
                        pid = wintypes.DWORD()
                        com(c2.value, 14, [ctypes.POINTER(wintypes.DWORD)], ctypes.byref(pid))
                        _release(c2.value)
                        if com(ctl.value, 0, [ctypes.POINTER(GUID), ctypes.POINTER(VP)],
                               ctypes.byref(IID_SAV), ctypes.byref(sav)) >= 0:
                            out.append((_exe_of(pid.value), sav.value))
                    finally:
                        _release(ctl.value)
            finally:
                _release(senum.value)
        finally:
            _release(mgr)
        return out

    def apps_get(exes):
        """{exe: volume 0-100; assente se l'app non sta usando l'audio}."""
        res = {}
        sess = _sessions()
        try:
            for exe, sav in sess:
                if exe and (exes is None or exe in exes):
                    v = ctypes.c_float()
                    if com(sav, 4, [ctypes.POINTER(ctypes.c_float)], ctypes.byref(v)) >= 0:
                        res[exe] = max(res.get(exe, 0), int(round(v.value * 100)))
        finally:
            for _, sav in sess:
                _release(sav)
        return res

    def apps_all():
        """{exe: volume 0-100} di tutte le app che hanno una sessione audio aperta."""
        return apps_get(None)

    def app_set(exe, pct):
        sess = _sessions()
        try:
            for e, sav in sess:
                if e == exe:
                    com(sav, 3, [ctypes.c_float, VP], ctypes.c_float(pct / 100.0), None)
        finally:
            for _, sav in sess:
                _release(sav)

    # ---- desktop virtuale di una finestra (IVirtualDesktopManager); il numero e' la posizione nell'elenco dei desktop
    CLSID_VDM = _guid("AA509086-5CA9-4C25-8F95-589D3C07B48A")
    IID_VDM = _guid("A5CD92FF-29BE-454C-8D04-D82879FB3F1B")

    def foreground_hwnd():
        return user32.GetForegroundWindow() or 0

    def edge_windows():
        """[(finestra, titolo)] delle finestre principali di Edge (anche su altri desktop)."""
        out = []

        def cb(hwnd, _):
            cls = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, cls, 256)
            if cls.value != "Chrome_WidgetWin_1" or not user32.IsWindowVisible(hwnd):
                return True
            n = user32.GetWindowTextLengthW(hwnd)
            if n <= 0:
                return True
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if _exe_of(pid.value) != "msedge.exe":
                return True
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            out.append((hwnd, buf.value))
            return True

        user32.EnumWindows(ENUMPROC(cb), 0)
        return out

    def window_desktop(hwnd):
        """Numero del desktop (1, 2, ...) su cui sta la finestra, None se non si riesce a saperlo."""
        try:
            import winreg
            if not hwnd or not user32.IsWindow(hwnd):
                return None
            ole32.CoInitializeEx(None, 0)
            vdm = VP()
            _check(ole32.CoCreateInstance(ctypes.byref(CLSID_VDM), None, 23, ctypes.byref(IID_VDM), ctypes.byref(vdm)))
            try:
                g = GUID()
                _check(com(vdm.value, 4, [wintypes.HWND, ctypes.POINTER(GUID)], hwnd, ctypes.byref(g)))
            finally:
                _release(vdm.value)
            me = ctypes.string_at(ctypes.byref(g), 16)
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\VirtualDesktops") as k:
                raw = bytes(winreg.QueryValueEx(k, "VirtualDesktopIDs")[0])
            ids = [raw[i:i + 16] for i in range(0, len(raw) - 15, 16)]
            return ids.index(me) + 1 if me in ids else None
        except Exception:
            return None

    # ---- automazione: scrive testo, clicca nei menu a comparsa di Windows (usata dalle "sequenze")
    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                    ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

    class _INPUT_U(ctypes.Union):
        _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("u", _INPUT_U)]

    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.SendMessageW.restype = ctypes.c_ssize_t
    user32.GetMenuItemCount.argtypes = [ctypes.c_void_p]
    user32.GetMenuItemRect.argtypes = [wintypes.HWND, ctypes.c_void_p, wintypes.UINT, ctypes.POINTER(wintypes.RECT)]
    user32.GetMenuStringW.argtypes = [ctypes.c_void_p, wintypes.UINT, wintypes.LPWSTR, ctypes.c_int, wintypes.UINT]
    user32.GetMenuState.argtypes = [ctypes.c_void_p, wintypes.UINT, wintypes.UINT]
    user32.GetMenuState.restype = wintypes.UINT
    user32.IsWindowVisible.argtypes = [wintypes.HWND]

    def type_text(s):
        for k in range(0, len(s), 8):
            arr = []
            for ch in s[k:k + 8]:
                for up in (0, 2):
                    i = INPUT()
                    i.type = 1
                    i.u.ki = KEYBDINPUT(0, ord(ch), 4 | up, 0, 0)       # KEYEVENTF_UNICODE
                    arr.append(i)
            user32.SendInput(len(arr), (INPUT * len(arr))(*arr), ctypes.sizeof(INPUT))
            time.sleep(0.03)

    def _visible_windows(cls_name=None, title_part=None):
        out = []

        def cb(hwnd, _):
            if not user32.IsWindowVisible(hwnd):
                return True
            if cls_name:
                cls = ctypes.create_unicode_buffer(256)
                user32.GetClassNameW(hwnd, cls, 256)
                if cls.value != cls_name:
                    return True
            if title_part:
                n = user32.GetWindowTextLengthW(hwnd)
                if n <= 0:
                    return True
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                if title_part.lower() not in buf.value.lower():
                    return True
            out.append(hwnd)
            return True

        user32.EnumWindows(ENUMPROC(cb), 0)
        return out

    def menu_windows():
        return _visible_windows("#32768")

    def menu_items(hwnd):
        hmenu = user32.SendMessageW(hwnd, 0x01E1, 0, 0)        # MN_GETHMENU
        if not hmenu:
            return []
        items = []
        for i in range(max(0, user32.GetMenuItemCount(hmenu))):
            r = wintypes.RECT()
            ok = user32.GetMenuItemRect(hwnd, hmenu, i, ctypes.byref(r))
            buf = ctypes.create_unicode_buffer(256)
            user32.GetMenuStringW(hmenu, i, buf, 256, 0x400)   # MF_BYPOSITION
            st = user32.GetMenuState(hmenu, i, 0x400) & 0xFFFFFFFF
            items.append({"i": i, "text": buf.value, "state": st,
                          "rect": (r.left, r.top, r.right, r.bottom) if ok else None})
        return items

    def click_at(x, y, button="left"):
        user32.SetCursorPos(int(x), int(y))
        time.sleep(0.06)
        d, u = (0x0002, 0x0004) if button == "left" else (0x0008, 0x0010)
        user32.mouse_event(d, 0, 0, 0, 0)
        time.sleep(0.04)
        user32.mouse_event(u, 0, 0, 0, 0)

    def wait_window(part, timeout):
        end = time.time() + timeout
        while time.time() < end:
            if _visible_windows(None, part):
                return True
            time.sleep(0.1)
        return False

    def screensaver():
        # WM_SYSCOMMAND / SC_SCREENSAVE: funziona se in Windows e' impostato uno screen saver
        user32.PostMessageW(user32.GetDesktopWindow(), 0x0112, 0xF140, 0)
else:
    _cpu_prev = [None]
    _sim = {"master": 42}

    def product_name(exe):
        return None

    def spotify_titles():
        return None

    def foreground_info():
        return os.environ.get("PANEL_DEMO_FG", ""), os.environ.get("PANEL_DEMO_TITLE", "")

    def foreground_hwnd():
        return 0

    def type_text(s):
        log("[simulato] scrivo:", s)

    def menu_windows():
        return []

    def menu_items(hwnd):
        return []

    def click_at(x, y, button="left"):
        log("[simulato] clic", button, x, y)

    def wait_window(part, timeout):
        log("[simulato] attendo finestra:", part)
        return True

    def edge_windows():
        return []

    def window_desktop(hwnd):
        return None

    def cpu_percent():
        try:
            with open("/proc/stat") as f:
                v = [int(x) for x in f.readline().split()[1:]]
            cur = (v[3] + v[4], sum(v))
            prev, _cpu_prev[0] = _cpu_prev[0], cur
            if not prev or cur[1] == prev[1]:
                return 0
            return round(100 * (1 - (cur[0] - prev[0]) / (cur[1] - prev[1])))
        except Exception:
            return 0

    def ram_percent():
        try:
            d = {}
            with open("/proc/meminfo") as f:
                for line in f:
                    k, v = line.split(":")
                    d[k] = int(v.split()[0])
            return round(100 * (1 - d["MemAvailable"] / d["MemTotal"]))
        except Exception:
            return 0

    def audio_init():
        pass

    def master_get():
        return _sim["master"]

    def master_set(pct):
        _sim["master"] = pct

    def apps_get(exes):
        return dict((e, _sim.get(e, 50)) for e in exes)

    def apps_all():
        d = dict((e, _sim.get(e, 50)) for e in ("spotify.exe", "msedge.exe", "discord.exe"))
        if os.environ.get("PANEL_DEMO_AUDIO"):
            for e in os.environ["PANEL_DEMO_AUDIO"].split(","):
                d[e] = _sim.get(e, 70)
        return d

    def app_set(exe, pct):
        _sim[exe] = pct

    def screensaver():
        log("[simulato] screen saver")


# ---------------------------------------------------------------- tasti
VK = {"ctrl": 0x11, "control": 0x11, "shift": 0x10, "alt": 0x12, "win": 0x5B, "enter": 0x0D, "esc": 0x1B,
      "escape": 0x1B, "space": 0x20, "tab": 0x09, "backspace": 0x08, "delete": 0x2E, "del": 0x2E,
      "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27, "home": 0x24, "end": 0x23,
      "pageup": 0x21, "pagedown": 0x22, "printscreen": 0x2C, "insert": 0x2D, "backslash": 0xDC,
      "equal": 0xBB, "minus": 0xBD, "playpause": 0xB3, "next": 0xB0, "prev": 0xB1, "stop": 0xB2,
      "mute": 0xAD, "voldown": 0xAE, "volup": 0xAF}
EXTENDED = {0xB0, 0xB1, 0xB2, 0xB3, 0xAD, 0xAE, 0xAF, 0x26, 0x28, 0x25, 0x27, 0x24, 0x23, 0x21, 0x22, 0x2E, 0x2D}
MEDIA = {"playpause", "next", "prev", "stop", "mute", "voldown", "volup"}


def vk_for(name):
    n = name.strip().lower()
    if n in VK:
        return VK[n]
    if len(n) == 1 and n.isalnum():
        return ord(n.upper())
    if n.startswith("f") and n[1:].isdigit() and 1 <= int(n[1:]) <= 24:
        return 0x70 + int(n[1:]) - 1
    raise ValueError("tasto sconosciuto: " + name)


def send_keys(combo):
    codes = [vk_for(p) for p in combo.split("+")]
    if not IS_WIN:
        log("[simulato] tasti:", combo)
        return
    for c in codes:
        user32.keybd_event(c, 0, 1 if c in EXTENDED else 0, 0)
        time.sleep(0.01)
    for c in reversed(codes):
        user32.keybd_event(c, 0, (1 if c in EXTENDED else 0) | 2, 0)


JOG_KEYS = {"left", "right", "shift+left", "shift+right", "ctrl+equal", "ctrl+minus", "up", "down"}
JOG_LOCK = threading.Lock()


def jog_keys(key, n):
    """Ripete un tasto n volte (ghiere di DaVinci): solo combinazioni della lista JOG_KEYS."""
    if key not in JOG_KEYS:
        raise ValueError("tasto non consentito")
    n = max(1, min(40, int(n)))
    with JOG_LOCK:
        for _ in range(n):
            send_keys(key)
            time.sleep(0.004)


def jog_wheel(mod, notches):
    """Rotella del mouse con Ctrl o Alt premuto (ghiere di DaVinci): notches positivo = rotella in su."""
    if mod not in ("ctrl", "alt"):
        raise ValueError("modificatore non consentito")
    notches = max(-40, min(40, int(notches)))
    if not notches:
        return
    with JOG_LOCK:
        if not IS_WIN:
            log("[simulato] rotella", mod, notches)
            return
        code = VK[mod]
        user32.keybd_event(code, 0, 0, 0)
        time.sleep(0.01)
        for _ in range(abs(notches)):
            mouse_event(0x0800, 0, 0, 120 if notches > 0 else -120)
            time.sleep(0.004)
        time.sleep(0.01)
        user32.keybd_event(code, 0, 2, 0)


SEQ_LOCK = threading.Lock()


def _dump_menus():
    for hw in menu_windows():
        for it in menu_items(hw):
            log("  menu %s voce %d: %r stato=%s rettangolo=%s" % (hw, it["i"], it["text"], it["state"], it["rect"]))


def _menu_step(spec, seen):
    """Clicca una voce di un menu a comparsa gia' aperto: per testo (se Windows lo rivela) oppure per posizione."""
    text = spec.get("text") if isinstance(spec, dict) else spec
    index = spec.get("index") if isinstance(spec, dict) else None
    count = spec.get("count") if isinstance(spec, dict) else None
    end, items, hw = time.time() + 3, [], None
    while time.time() < end and not items:
        fresh = [w for w in menu_windows() if w not in seen]
        if fresh:
            hw = fresh[0]
            items = menu_items(hw)
        time.sleep(0.05)
    if not items:
        raise RuntimeError("il menu non e' comparso (il mouse deve stare sopra il pezzo selezionato)")
    seen.append(hw)
    pick = None
    if text:
        for it in items:
            if it["text"].split("\t")[0].replace("&", "").strip().lower() == str(text).lower():
                pick = it
                break
    if pick is None:
        readable = any(it["text"] for it in items)
        if readable and text:
            _dump_menus()
            raise RuntimeError("voce di menu non trovata: %s" % text)
        if count is not None and len(items) != count:
            _dump_menus()
            raise RuntimeError("il menu ha %d voci invece di %d: non clicco per sicurezza" % (len(items), count))
        if index is None:
            raise RuntimeError("voce di menu non identificabile: %s" % text)
        idx = index if index >= 0 else len(items) + index
        if not 0 <= idx < len(items):
            raise RuntimeError("posizione fuori dal menu")
        pick = items[idx]
    if not pick["rect"]:
        raise RuntimeError("posizione della voce non disponibile")
    l, t, r, b = pick["rect"]
    click_at((l + r) // 2, (t + b) // 2)


def run_sequence(steps):
    """Esegue in ordine una serie di passi: click, menu, attesa, finestra, tasti, testo."""
    if not SEQ_LOCK.acquire(False):
        log("sequenza gia' in corso")
        return
    try:
        seen = []
        for s in steps:
            if "click" in s:
                if IS_WIN:
                    user32.mouse_event(0x0008 if s["click"] == "right" else 0x0002, 0, 0, 0, 0)
                    time.sleep(0.04)
                    user32.mouse_event(0x0010 if s["click"] == "right" else 0x0004, 0, 0, 0, 0)
                else:
                    log("[simulato] clic", s["click"])
            elif "menu" in s:
                if not IS_WIN:
                    log("[simulato] voce di menu:", s["menu"])
                else:
                    spec = dict(s["menu"]) if isinstance(s["menu"], dict) else {"text": s["menu"]}
                    for k in ("index", "count"):
                        if k in s:
                            spec[k] = s[k]
                    _menu_step(spec, seen)
            elif "wait" in s:
                time.sleep(min(10000, int(s["wait"])) / 1000.0)
            elif "window" in s:
                if not wait_window(s["window"], int(s.get("timeout", 5000)) / 1000.0):
                    raise RuntimeError("finestra non comparsa: %s" % s["window"])
            elif "key" in s:
                send_keys(s["key"])
            elif "text" in s:
                type_text(str(s["text"]).replace("{logoPath}", str(load_config()[0]["settings"].get("logoPath", ""))))
            elif s.get("dump"):
                _dump_menus()
            time.sleep(float(s.get("after", 150)) / 1000.0)
    except Exception as e:
        log("sequenza interrotta:", e)
        try:
            send_keys("esc")
            send_keys("esc")
        except Exception:
            pass
    finally:
        SEQ_LOCK.release()


def run_action(a):
    t = a.get("type")
    if t == "sequence":
        threading.Thread(target=run_sequence, args=(a.get("steps", []),), daemon=True).start()
        return
    if t == "hotkey":
        send_keys(a["keys"])
    elif t == "media":
        if a.get("cmd") not in MEDIA:
            raise ValueError("comando media non valido")
        send_keys(a["cmd"])
    elif t == "url":
        url = a["url"]
        if not (url.startswith("http://") or url.startswith("https://")):
            raise ValueError("solo http/https")
        if IS_WIN:
            os.startfile(url)
        else:
            log("[simulato] apri", url)
    elif t == "run":
        cmd = [a["path"]] + [str(x) for x in a.get("args", [])]
        if IS_WIN:
            subprocess.Popen(cmd, close_fds=True)
        else:
            log("[simulato] avvia", cmd)
    elif t == "saver":
        screensaver()
    elif t == "lock":
        if IS_WIN:
            subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
        else:
            log("[simulato] blocca PC")
    else:
        raise ValueError("azione sconosciuta: %s" % t)


# ---------------------------------------------------------------- stato (aggiornato ogni secondo)
IDLE_TITLES = ("", "spotify", "spotify free", "spotify premium", "advertisement")
STATE = {"spotify": {"running": False, "playing": False, "title": "", "artist": ""},
         "stats": {"cpu": 0, "ram": 0}, "profile": "default", "fg": ""}
DYN = []                # app con audio non elencate in buttons.json: [{id, label}], max 2
VOLS = {}                 # id -> 0-100, oppure None se non disponibile
CLAUDE = {"ts": 0, "tabs": [], "usage": None}   # inviato dall'estensione di Edge
CMDS = []                 # comandi per l'estensione (es. porta in primo piano una scheda), con id progressivo
CCOND = threading.Condition()
CMD_SEQ = [0]
EPOCH = str(int(time.time()))   # cambia a ogni avvio del server: l'estensione riparte da zero
PENDING = {}              # id -> valore da applicare (lo applica il thread audio)
PLOCK = threading.Lock()


def read_spotify():
    if DEMO:
        return {"running": True, "playing": True, "title": "Instant Crush", "artist": "Daft Punk"}
    titles = spotify_titles()
    if titles is None:
        return {"running": False, "playing": False, "title": "", "artist": ""}
    for t in titles:
        if t.strip().lower() not in IDLE_TITLES:
            artist, sep, title = t.partition(" - ")
            if not sep:
                artist, title = "", t
            return {"running": True, "playing": True, "title": title.strip(), "artist": artist.strip()}
    return {"running": True, "playing": False, "title": "", "artist": ""}


def pick_profile(cfg, fg, title=""):
    """Prima pagina che corrisponde: 'match' = programmi, 'matchTitle' = testo nel titolo della finestra."""
    for p in cfg["pages"]:
        progs = [m.lower() for m in p.get("match", [])]
        texts = [t.lower() for t in p.get("matchTitle", [])]
        if not progs and not texts:
            continue
        if progs and fg not in progs:
            continue
        if texts and not any(t in title.lower() for t in texts):
            continue
        return p.get("id", "default")
    return "default"


def sampler():
    while True:
        try:
            cfg = load_config()[0]
            fg, title = foreground_info()
            STATE["spotify"] = read_spotify()
            STATE["stats"] = {"cpu": cpu_percent(), "ram": ram_percent()}
            STATE["fg"] = fg
            STATE["profile"] = pick_profile(cfg, fg, title)
        except Exception as e:
            log("errore lettura stato:", e)
        time.sleep(1)


def audio_worker():
    """Unico thread che tocca l'audio di Windows: applica i comandi e rilegge i volumi."""
    try:
        audio_init()
    except Exception as e:
        log("audio non inizializzato:", e)
    last = 0
    while True:
        try:
            cfg = load_config()[0]
            apps = dict((a["id"], a.get("exe", "").lower()) for a in cfg["volumeApps"])
            with PLOCK:
                items = list(PENDING.items())
                PENDING.clear()
            for target, val in items:
                try:
                    if target == "master":
                        master_set(val)
                    elif target in apps:
                        app_set(apps[target], val)
                    elif target.startswith("x:") and target in [d["id"] for d in DYN]:
                        app_set(target[2:], val)
                    VOLS[target] = val
                except Exception as e:
                    log("errore volume %s: %s" % (target, e))
            if time.time() - last >= 1:
                last = time.time()
                try:
                    VOLS["master"] = master_get()
                except Exception as e:
                    VOLS["master"] = None
                    log("lettura volume master:", e)
                try:
                    got = apps_all()
                    for aid, exe in apps.items():
                        VOLS[aid] = got.get(exe)
                    extra = sorted(e for e in got if e not in apps.values() and e not in HIDDEN_EXES)[:2]
                    DYN[:] = [{"id": "x:" + e, "label": friendly_name(e)} for e in extra]
                    for k in [k for k in VOLS if k.startswith("x:")]:
                        if k not in [d["id"] for d in DYN]:
                            del VOLS[k]
                    for e in extra:
                        VOLS["x:" + e] = got[e]
                except Exception as e:
                    for aid in apps:
                        VOLS[aid] = None
                    log("lettura volume app:", e)
        except Exception as e:
            log("errore audio:", e)
        time.sleep(0.05)


# ---------------------------------------------------------------- HTTP
TYPES = {".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".png": "image/png", ".ico": "image/x-icon"}


def _s(v, n=120):
    return str(v if v is not None else "")[:n]


HIDDEN_EXES = ("python.exe", "pythonw.exe", "audiodg.exe", "systemsounds")


def friendly_name(exe):
    n = exe[:-4] if exe.endswith(".exe") else exe
    try:
        pn = product_name(exe)
    except Exception:
        pn = None
    if pn and n.lower() not in ("msedge", "chrome"):
        return re.sub(r"\s*\(.*$", "", pn)[:22]
    known = {"msedge": "Edge", "chrome": "Chrome", "firefox": "Firefox", "vlc": "VLC", "obs64": "OBS", "steam": "Steam"}
    if n.lower() in known:
        return known[n.lower()]
    n = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", n).replace("_", " ").replace("-", " ")
    return (n[:1].upper() + n[1:])[:22]


def clean_claude(body):
    """Dati ricevuti dal browser: non sono fidati, si tengono solo tipi semplici e lunghezze limitate."""
    tabs = []
    for t in (body.get("tabs") or [])[:60]:
        if not isinstance(t, dict):
            continue
        ctx = t.get("context")
        tabs.append({"id": int(t.get("id", 0)), "windowId": int(t.get("windowId", 0)),
                     "kind": _s(t.get("kind"), 12), "name": _s(t.get("name")), "group": _s(t.get("group"), 60), "projName": _s(t.get("projName"), 60), "project": _s(t.get("project"), 60),
                     "title": _s(t.get("title")), "current": bool(t.get("current")), "active": bool(t.get("active")),
                     "status": t.get("status") if t.get("status") in ("idle", "working", "done", "needs") else "idle",
                     "context": int(ctx) if isinstance(ctx, (int, float)) else None})
    u = body.get("usage")
    usage = None
    if isinstance(u, dict):
        def lim(x):
            if not isinstance(x, dict):
                return None
            try:
                return {"pct": round(float(x.get("pct")), 1), "resetsAt": _s(x.get("resetsAt"), 40), "label": _s(x.get("label"), 40)}
            except (TypeError, ValueError):
                return None
        usage = {"fiveHour": lim(u.get("fiveHour")), "week": lim(u.get("week")),
                 "error": _s(u.get("error"), 160), "source": _s(u.get("source"), 12)}
    return {"ts": time.time(), "tabs": tabs, "usage": usage}


DESK = {}          # id finestra di Edge -> finestra di Windows (si impara quando quella finestra e' in primo piano)


def _title_match(win_title, tab_title):
    return bool(tab_title) and win_title.startswith(tab_title) and win_title[len(tab_title):len(tab_title) + 1] in ("", " ")


def annotate_desktops(parsed, focused, wins=None):
    """Aggiunge a ogni scheda il numero del desktop della sua finestra, se noto.
    Prima si riconosce la finestra dal titolo (se e' unico), poi da quella in primo piano."""
    try:
        wins = wins if isinstance(wins, dict) else {}
        ed = edge_windows()
        titles = {}
        for k, v in wins.items():
            try:
                titles.setdefault(_s(v, 120), []).append(int(k))
            except (TypeError, ValueError):
                pass
        for tt, ids in titles.items():
            hs = [h for h, wt in ed if _title_match(wt, tt)]
            if len(ids) == 1 and len(hs) == 1:
                DESK[ids[0]] = hs[0]
        if isinstance(focused, int) and focused not in DESK and foreground_info()[0] == "msedge.exe":
            h = foreground_hwnd()
            if h and h not in DESK.values():
                DESK[focused] = h
        demo = os.environ.get("PANEL_DEMO_DESKTOPS")
        cache = {}
        for t in parsed["tabs"]:
            w = t["windowId"]
            if w not in cache:
                cache[w] = (w % 3 + 1) if demo else window_desktop(DESK.get(w))
            t["desktop"] = cache[w]
    except Exception as e:
        log("desktop:", e)
    return parsed


# ---- trackpad dell'iPad: muovono il mouse tenendo premuto il tasto sinistro o destro; rotella per lo zoom
PAD = {"btn": None, "last": 0.0}
PADLOCK = threading.Lock()
MOUSE_BTN = {"left": (0x0002, 0x0004), "right": (0x0008, 0x0010)}


def mouse_event(flags, dx=0, dy=0, data=0):
    if IS_WIN:
        user32.mouse_event(flags, dx & 0xFFFFFFFF, dy & 0xFFFFFFFF, data & 0xFFFFFFFF, 0)
    elif flags != 0x0001:
        log("[simulato] mouse 0x%04X dx=%d dy=%d data=%d" % (flags, dx, dy, data))


def _pad_release():
    if PAD["btn"]:
        mouse_event(MOUSE_BTN[PAD["btn"]][1])
        PAD["btn"] = None


def pad_action(body):
    phase, pad = body.get("phase"), body.get("pad")
    with PADLOCK:
        PAD["last"] = time.time()
        if phase == "down" and pad in MOUSE_BTN:
            _pad_release()
            PAD["btn"] = pad
            mouse_event(MOUSE_BTN[pad][0])
        elif phase == "move" and PAD["btn"]:           # si muove solo mentre un tasto e' premuto
            dx = max(-300, min(300, int(body.get("dx", 0))))
            dy = max(-300, min(300, int(body.get("dy", 0))))
            if dx or dy:
                mouse_event(0x0001, dx, dy)
        elif phase == "up":
            _pad_release()


def wheel_action(body):
    d = max(-1200, min(1200, int(body.get("delta", 0))))
    if d:
        mouse_event(0x0800, 0, 0, d)


def pad_watchdog():
    # se l'iPad si disconnette mentre un tasto e' premuto, dopo 2 secondi senza notizie lo rilascia
    while True:
        time.sleep(0.5)
        with PADLOCK:
            if PAD["btn"] and time.time() - PAD["last"] > 2:
                _pad_release()


def public_button(b):
    return {"id": b.get("id"), "label": b.get("label", ""), "icon": b.get("icon", ""),
            "cat": b.get("cat", "sys"), "span": b.get("span", 1), "small": bool(b.get("small")),
            "pos": b.get("pos", ""), "menu": [public_button(m) for m in b.get("menu", [])], "flex": b.get("flex", 1), "appOrder": b.get("appOrder", 0), "appSpan": b.get("appSpan", 2)}


# ---------------------------------------------------------------- impostazione guidata (pagina /setup.html)
STARTUP_LNK = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "Startup", "GDC Stream Deck.lnk")


def save_user_settings(changes):
    try:
        with open(USER_CONFIG, encoding="utf-8") as f:
            u = json.load(f)
    except (OSError, ValueError):
        u = {}
    u.setdefault("settings", {}).update(changes)
    with open(USER_CONFIG, "w", encoding="utf-8") as f:
        json.dump(u, f, ensure_ascii=False, indent=2)


def autostart_on():
    return IS_WIN and os.path.exists(STARTUP_LNK)


def set_autostart(on):
    if not IS_WIN:
        log("[simulato] avvio con Windows:", on)
        return
    if on:
        ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:GDC_LNK); $s.TargetPath=$env:GDC_TARGET; "
              "$s.WorkingDirectory=$env:GDC_DIR; $s.Save()")
        env = dict(os.environ, GDC_LNK=STARTUP_LNK, GDC_TARGET=os.path.join(BASE, "start_hidden.vbs"), GDC_DIR=BASE)
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], env=env,
                       creationflags=0x08000000, timeout=30)
    elif os.path.exists(STARTUP_LNK):
        os.remove(STARTUP_LNK)


def setup_info(port):
    import qr
    tok = load_config()[0]["settings"].get("token", "")
    suffix = ("?t=" + tok) if tok else ""
    url_ip = "http://%s:%d/%s" % (local_ip(), port, suffix)
    return {"urlIp": url_ip, "urlName": name_url(port, tok), "qr": qr.qr_svg(url_ip), "autostart": autostart_on(),
            "extPath": os.path.join(BASE, "edge-extension"), "version": local_version(), "windows": IS_WIN,
            "done": bool(load_config()[0]["settings"].get("setupDone"))}


def open_page(port, page):
    if not IS_WIN or DEMO:
        return
    tok = load_config()[0]["settings"].get("token", "")
    try:
        os.startfile("http://localhost:%d/%s%s" % (port, page, ("?t=" + tok) if tok else ""))
    except OSError as e:
        log("impossibile aprire la pagina:", e)


def open_setup(port):
    open_page(port, "setup.html")


# ---------------------------------------------------------------- editor dei pulsanti (pagina /editor.html)
_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
SIMPLE_ACTIONS = ("hotkey", "media", "url", "run", "lock", "saver")


def _factory_config():
    with open(CONFIG, encoding="utf-8") as f:
        return json.load(f)


def _user_config():
    try:
        with open(USER_CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def editor_icons():
    """Le icone disponibili: i <symbol id="ic-nome"> di web/index.html (nome -> contenuto SVG)."""
    try:
        with open(os.path.join(WEB, "index.html"), encoding="utf-8") as f:
            html = f.read()
    except OSError:
        return {}
    return {m.group(1): m.group(2) for m in re.finditer(r'<symbol id="ic-([a-z0-9]+)"[^>]*>(.*?)</symbol>', html, re.S)}


def editor_data():
    factory = _factory_config()
    user = _user_config()
    return {"factory": factory.get("pages", []), "user": {"pages": user.get("pages", []), "hidePages": user.get("hidePages", [])},
            "merged": load_config()[0]["pages"], "icons": editor_icons(), "media": sorted(MEDIA)}


def _check_action(a, known):
    if not isinstance(a, dict) or a.get("type") not in SIMPLE_ACTIONS + ("sequence",):
        raise ValueError("azione non valida")
    t = a["type"]
    if t == "sequence":
        if a not in known:                              # le sequenze (menu, mouse, finestre) non si creano da qui: solo si conservano
            raise ValueError("le sequenze non si possono creare dall'editor")
    elif t == "hotkey":
        keys = str(a.get("keys", ""))
        if not keys:
            raise ValueError("scorciatoia vuota")
        for part in keys.split("+"):
            vk_for(part)
    elif t == "media":
        if a.get("cmd") not in MEDIA:
            raise ValueError("comando multimediale non valido")
    elif t == "url":
        if not str(a.get("url", "")).startswith(("http://", "https://")):
            raise ValueError("l'indirizzo deve iniziare con http:// o https://")
    elif t == "run":
        if not str(a.get("path", "")).strip() or not isinstance(a.get("args", []), list):
            raise ValueError("programma non valido")
    return a


def _check_button(b, known):
    if not isinstance(b, dict) or not _ID_RE.match(str(b.get("id", ""))):
        raise ValueError("identificativo del pulsante non valido")
    if len(str(b.get("label", ""))) > 60:
        raise ValueError("nome troppo lungo")
    b["action"] = _check_action(b.get("action"), known)
    for m in b.get("menu", []) or []:
        _check_button(m, known)
    return b


def editor_save(body):
    pages = body.get("pages", [])
    hide = body.get("hidePages", [])
    if not isinstance(pages, list) or not isinstance(hide, list) or len(pages) > 40:
        raise ValueError("dati non validi")
    known = [b.get("action") for p in _factory_config().get("pages", []) + _user_config().get("pages", []) for b in p.get("buttons", [])]
    seen = set()
    for p in pages:
        if not isinstance(p, dict) or not _ID_RE.match(str(p.get("id", ""))) or p["id"] in seen:
            raise ValueError("identificativo della pagina non valido o doppio")
        seen.add(p["id"])
        if len(str(p.get("name", ""))) > 40 or not isinstance(p.get("match", []), list):
            raise ValueError("pagina non valida")
        ids = set()
        for b in p.get("buttons", []):
            _check_button(b, known)
            if b["id"] in ids:
                raise ValueError("pulsante doppio nella pagina '%s': %s" % (p["id"], b["id"]))
            ids.add(b["id"])
    u = _user_config()
    u["pages"] = pages
    u["hidePages"] = [str(h) for h in hide if _ID_RE.match(str(h))]
    if os.path.exists(USER_CONFIG):
        try:
            with open(USER_CONFIG, encoding="utf-8") as f, open(USER_CONFIG + ".bak", "w", encoding="utf-8") as g:
                g.write(f.read())
        except OSError:
            pass
    tmp = USER_CONFIG + ".new"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(u, f, ensure_ascii=False, indent=2)
    os.replace(tmp, USER_CONFIG)


# ---------------------------------------------------------------- schermetto "stream friend" (/stato)
# Alla scheda arriva SOLO una categoria, scelta da un elenco fisso: mai titoli di finestre,
# nomi di sessioni, nomi di file o contenuti. calcola_stato e' una funzione pura (provata in
# sviluppo/stream-friend/note/test_stato.py). Gli stati di Claude arrivano dall'estensione di Edge
# (CLAUDE) e dagli hook di Claude Code (POST /api/claude-code/state).
STATO_VERSIONE = 1
STATO_CLAUDE_VECCHIO_S = 30        # se l'estensione di Edge tace da piu' di cosi', i suoi dati non contano

# id della pagina del pannello (quella scelta da pick_profile) -> categoria mostrata sullo schermo
STATO_ATTIVITA = {"resolve": "montaggio", "bambu": "stampa3d"}


# Sessioni di Claude Code (terminale, app desktop, VS Code) che avvisano tramite gli hook.
# sid anonimo -> {"status": working|needs|done, "ts": ...}. Solo in memoria.
STATO_CODE = {}
STATO_SCADENZA_S = {"working": 900, "needs": 7200, "done": 120}   # oltre, si dimentica (es. Claude Code chiuso di colpo)
_STATO_SID = re.compile(r"^[0-9a-f]{6,24}$")


def registra_evento(body, adesso):
    """Evento dagli hook di Claude Code: {"sid": "<hex anonimo>", "status": "working|needs|done|end"}."""
    sid, st = str(body.get("sid", "")), body.get("status")
    if not _STATO_SID.match(sid):
        raise ValueError("sid non valido")
    if st == "end":
        STATO_CODE.pop(sid, None)
    elif st in STATO_SCADENZA_S:
        STATO_CODE[sid] = {"status": st, "ts": adesso}
        if len(STATO_CODE) > 50:                                  # limite: si tengono le 50 piu' recenti
            for k in sorted(STATO_CODE, key=lambda k: STATO_CODE[k]["ts"])[:-50]:
                del STATO_CODE[k]
    else:
        raise ValueError("stato non valido")


def _stati_code(adesso):
    for k in [k for k, v in STATO_CODE.items() if adesso - v["ts"] > STATO_SCADENZA_S[v["status"]]]:
        del STATO_CODE[k]
    return [v["status"] for v in STATO_CODE.values()]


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
    if ts and adesso - ts <= STATO_CLAUDE_VECCHIO_S:
        stati += [t.get("status") for t in claude.get("tabs", [])]
    if "needs" in stati:
        return {"v": STATO_VERSIONE, "stato": "tocca_a_te", "attivita": ""}
    if "working" in stati:
        return {"v": STATO_VERSIONE, "stato": "claude_lavora", "attivita": ""}
    if "done" in stati:
        return {"v": STATO_VERSIONE, "stato": "claude_finito", "attivita": ""}
    att = STATO_ATTIVITA.get(state.get("profile", ""))
    if att:
        return {"v": STATO_VERSIONE, "stato": "attivita", "attivita": att}
    return {"v": STATO_VERSIONE, "stato": "nessuna", "attivita": ""}


class Server(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        pass          # l'iPad chiude spesso le connessioni: non e' un errore da mostrare


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")     # niente connessioni "tenute aperte": dopo uno spegnimento l'iPad non riusa un collegamento morto
        self.close_connection = True
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self, query):
        token = load_config()[0]["settings"].get("token", "")
        return not token or query.get("t", [""])[0] == token

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/stato":          # schermetto "stream friend": solo una categoria, mai contenuti
            if not self._authorized(q):
                return self._send(401, {"error": "token"})
            return self._send(200, calcola_stato(STATE, CLAUDE, time.time()))
        if u.path.startswith("/api/"):
            if not self._authorized(q):
                return self._send(401, {"error": "token"})
            data, ver = load_config()
            if u.path == "/api/config":
                return self._send(200, {
                    "version": ver,
                    "theme": data["settings"].get("theme", "windows"),
                    "padSpeed": data["settings"].get("padSpeed", 2),
                    "volumeApps": [{"id": a["id"], "label": a.get("label", a["id"])} for a in data["volumeApps"]],
                    "desktop": [public_button(b) for b in data["desktop"]],
                    "pages": [{"id": p.get("id"), "name": p.get("name", ""), "view": p.get("view", ""), "icon": p.get("icon", ""),
                               "dials": p.get("dials", []),
                               "buttons": [public_button(b) for b in p.get("buttons", [])]} for p in data["pages"]]})
            if u.path == "/api/editor/data":
                return self._send(200, editor_data())
            if u.path == "/api/setup/info":
                return self._send(200, setup_info(self.server.server_address[1]))
            if u.path == "/api/state":
                cl = dict(CLAUDE)
                cl["age"] = round(time.time() - cl["ts"], 1) if cl["ts"] else None
                return self._send(200, dict(STATE, version=ver, volume=dict(VOLS), audioApps=list(DYN), claude=cl,
                                            panel={"version": local_version(), "update": UPD["status"]}))
            if u.path == "/api/ext/poll":
                # richiesta "lunga": l'estensione resta in attesa fino a 20 s di un comando dall'iPad
                # I comandi restano in coda finche' l'estensione non li conferma (ack = ultimo id eseguito):
                # cosi' una richiesta rimasta appesa e ormai morta non li fa perdere.
                try:
                    ack = int(q.get("ack", ["0"])[0])
                except ValueError:
                    ack = 0
                end = time.time() + 20
                with CCOND:
                    CMDS[:] = [c for c in CMDS if c["id"] > ack and time.time() - c["ts"] < 15]
                    while not CMDS and time.time() < end:
                        CCOND.wait(timeout=max(0.1, end - time.time()))
                        CMDS[:] = [c for c in CMDS if c["id"] > ack and time.time() - c["ts"] < 15]
                    cmds = [dict(c) for c in CMDS]
                return self._send(200, {"epoch": EPOCH, "commands": cmds, "extVersion": ext_version()})
            return self._send(404, {"error": "not found"})
        name = "index.html" if u.path == "/" else u.path.lstrip("/")
        full = os.path.realpath(os.path.join(WEB, name))
        if not full.startswith(os.path.realpath(WEB) + os.sep) or not os.path.isfile(full):
            return self._send(404, b"not found", "text/plain")
        with open(full, "rb") as f:
            data = f.read()
        if name == "index.html":
            # aggiunge la versione ai file collegati: dopo un aggiornamento l'iPad non riusa quelli vecchi
            try:
                ver = str(int(max(os.path.getmtime(os.path.join(WEB, n)) for n in os.listdir(WEB))))
                data = data.replace(b'style.css"', b'style.css?v=' + ver.encode() + b'"')
                data = data.replace(b'app.js"', b'app.js?v=' + ver.encode() + b'"')
            except OSError:
                pass
        self._send(200, data, TYPES.get(os.path.splitext(full)[1], "application/octet-stream"))

    def do_POST(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if not self._authorized(q):
            return self._send(401, {"error": "token"})
        # Solo application/json: una pagina web esterna non puo' inviarlo senza una richiesta
        # preliminare (CORS) che questo server non accetta -> protezione dai comandi da altri siti.
        if not self.headers.get("Content-Type", "").lower().startswith("application/json"):
            return self._send(415, {"error": "serve application/json"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n < 0 or n > (262144 if u.path == "/api/editor/save" else 65536 if u.path == "/api/ext/state" else 4096):
                return self._send(413, {"error": "richiesta troppo grande"})
            body = json.loads(self.rfile.read(n) or b"{}")
            cfg = load_config()[0]
            if u.path == "/api/media":
                run_action({"type": "media", "cmd": body.get("cmd")})
            elif u.path == "/api/press":
                btn = next((b for b in all_buttons(cfg) if b.get("id") == body.get("id")), None)
                if not btn:
                    return self._send(404, {"error": "pulsante sconosciuto"})
                run_action(btn.get("action", {}))
            elif u.path == "/api/update":
                threading.Thread(target=_manual_update, daemon=True).start()
            elif u.path == "/api/claude-code/state":     # hook di Claude Code (terminale, app desktop, VS Code)
                registra_evento(body, time.time())
            elif u.path == "/api/ext/state":
                CLAUDE.update(annotate_desktops(clean_claude(body), body.get("focusedWindow"), body.get("wins")))
            elif u.path == "/api/claude/focus":
                with CCOND:
                    CMD_SEQ[0] += 1
                    CMDS[:] = [{"id": CMD_SEQ[0], "ts": time.time(), "type": "focus",   # conta solo l'ultimo tocco
                                "tabId": int(body.get("tabId")), "windowId": int(body.get("windowId"))}]
                    CCOND.notify_all()
            elif u.path == "/api/keys":
                if body.get("mod"):
                    jog_wheel(str(body.get("mod")), body.get("n", 0))
                else:
                    jog_keys(str(body.get("key", "")), body.get("n", 1))
            elif u.path == "/api/pad":
                pad_action(body)
            elif u.path == "/api/wheel":
                wheel_action(body)
            elif u.path == "/api/editor/save":
                if self.client_address[0] not in ("127.0.0.1", "::1"):        # l'editor puo' creare pulsanti che avviano programmi: solo da questo PC
                    return self._send(403, {"error": "solo dal PC"})
                try:
                    editor_save(body)
                except ValueError as e:
                    return self._send(400, {"error": str(e)})
            elif u.path.startswith("/api/setup/"):
                if self.client_address[0] not in ("127.0.0.1", "::1"):        # queste azioni cambiano il PC: solo da questo PC
                    return self._send(403, {"error": "solo dal PC"})
                act = u.path[len("/api/setup/"):]
                if act == "autostart":
                    set_autostart(bool(body.get("on")))
                elif act == "done":
                    save_user_settings({"setupDone": True})
                elif act == "copy":
                    _copy_text(setup_info(self.server.server_address[1])["urlIp" if body.get("what") == "url" else "extPath"])
                elif act == "folder":
                    if IS_WIN:
                        os.startfile(BASE)
                else:
                    return self._send(404, {"error": "not found"})
            elif u.path == "/api/volume":
                target = body.get("target")
                if target != "master" and target not in [a["id"] for a in cfg["volumeApps"]] + [d["id"] for d in DYN]:
                    return self._send(404, {"error": "controllo sconosciuto"})
                val = max(0, min(100, int(round(float(body.get("value", 0))))))
                with PLOCK:
                    PENDING[target] = val
            else:
                return self._send(404, {"error": "not found"})
            self._send(200, {"ok": True})
        except Exception as e:
            log("errore azione:", e)
            self._send(400, {"error": str(e)})


def _manual_update():
    if update_once():
        RESTART[0] = True
        if SRV[0]:
            SRV[0].shutdown()


def name_url(port, tok=""):
    try:
        host = socket.gethostname()
    except Exception:
        host = "NOME-PC"
    return "http://%s.local:%d/%s" % (host, port, ("?t=" + tok) if tok else "")


def local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "IP-DEL-PC"


def _copy_text(text):
    try:
        subprocess.run(["clip"], input=text.encode("utf-8"), creationflags=0x08000000, timeout=5)
    except Exception as e:
        log("copia negli appunti non riuscita:", e)


def _stop_server(restart):
    RESTART[0] = restart
    if SRV[0]:
        threading.Thread(target=SRV[0].shutdown, daemon=True).start()


def start_tray(url, url2=None, port=8080):
    """Icona vicino all'orologio (solo Windows, serve pystray + Pillow: se mancano il server parte lo stesso, senza icona)."""
    if not IS_WIN or os.environ.get("PANEL_DEMO"):
        return
    try:
        import pystray
        from PIL import Image, ImageDraw
    except Exception as e:
        marker = os.path.join(BASE, ".tray_pip_tried")
        if os.path.exists(marker):
            log("icona nell'area di notifica non attiva (manca pystray/Pillow):", e)
            return
        # primo avvio senza i componenti: li installa da solo (una volta sola) e riprova
        try:
            open(marker, "w").close()
            log("installo pystray e Pillow per l'icona nell'area di notifica...")
            exe = sys.executable
            if exe.lower().endswith("pythonw.exe") and os.path.exists(exe[:-5] + ".exe"):
                exe = exe[:-5] + ".exe"
            r = subprocess.run([exe, "-m", "pip", "install", "--user", "--quiet", "pystray", "Pillow"],
                               capture_output=True, creationflags=0x08000000, timeout=240)
            if r.returncode != 0:
                log("installazione non riuscita:", (r.stderr or b"").decode("utf-8", "replace")[-300:])
                return
            import importlib
            importlib.invalidate_caches()
            import pystray
            from PIL import Image, ImageDraw
        except Exception as e2:
            log("icona nell'area di notifica non attiva:", e2)
            return

    def image():
        im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, 61, 61), radius=14, fill=(0, 120, 212, 255))
        for gx in (14, 34):
            for gy in (14, 34):
                d.rounded_rectangle((gx, gy, gx + 16, gy + 16), radius=4, fill=(255, 255, 255, 235))
        return im

    def open_panel(icon=None, item=None):
        os.startfile(url.replace("0.0.0.0", "localhost"))

    def copy_url(icon=None, item=None):
        _copy_text(url)
        try:
            icon.notify("Indirizzo copiato:\n" + url, "GDC Stream Deck")
        except Exception:
            pass

    def copy_url2(icon=None, item=None):
        _copy_text(url2)
        try:
            icon.notify("Indirizzo copiato:\n" + url2, "GDC Stream Deck")
        except Exception:
            pass

    def show_log(icon=None, item=None):
        lp = os.path.join(BASE, "server.log")
        if os.path.exists(lp):
            os.startfile(lp)

    def restart(icon=None, item=None):          # all'avvio il server controlla gli aggiornamenti: un riavvio li installa se ce ne sono
        icon.stop()
        _stop_server(True)

    def quit_(icon=None, item=None):
        icon.stop()
        _stop_server(False)

    menu = pystray.Menu(
        pystray.MenuItem("Apri il pannello", open_panel, default=True),
        pystray.MenuItem("Impostazione guidata (QR per l'iPad)", lambda icon=None, item=None: open_setup(port)),
        pystray.MenuItem("Editor dei pulsanti", lambda icon=None, item=None: open_page(port, "editor.html")),
        pystray.MenuItem("Copia indirizzo: " + url, copy_url),
        pystray.MenuItem("Copia indirizzo con il nome del PC: " + url2, copy_url2, visible=bool(url2)),
        pystray.MenuItem("Mostra il registro", show_log),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Riavvia (installa gli aggiornamenti)", restart),
        pystray.MenuItem("Esci", quit_))
    icon = pystray.Icon("gdc-stream-deck", image(), "GDC Stream Deck", menu)
    threading.Thread(target=icon.run, daemon=True).start()
    log("Icona nell'area di notifica attiva.")


def main():
    if sys.stdout is None or sys.stderr is None:          # avviato senza finestra (pythonw): il registro va in un file
        try:
            lp = os.path.join(BASE, "server.log")
            if os.path.exists(lp) and os.path.getsize(lp) > 500000:
                os.replace(lp, lp + ".old")
            f = open(lp, "a", encoding="utf-8", buffering=1)
            sys.stdout = f
            sys.stderr = f
        except OSError:
            pass
    cfg = load_config()[0]
    port = int(os.environ.get("PANEL_PORT") or (sys.argv[1] if len(sys.argv) > 1 else cfg["settings"].get("port", 8080)))
    log("Pannello versione %s" % local_version())
    if update_once():                      # all'avvio: se c'e' una versione nuova la installa e riparte
        log("Aggiornamento installato (versione %s): riavvio." % local_version())
        sys.exit(RESTART_CODE)
    log("Aggiornamento: %s" % UPD["status"])
    threading.Thread(target=sampler, daemon=True).start()
    threading.Thread(target=audio_worker, daemon=True).start()
    threading.Thread(target=updater, daemon=True).start()
    threading.Thread(target=pad_watchdog, daemon=True).start()
    try:
        srv = Server(("0.0.0.0", port), Handler)
    except OSError as e:
        log("Impossibile usare la porta %d: %s" % (port, e))
        sys.exit(1)
    srv.daemon_threads = True
    SRV[0] = srv
    tok = cfg["settings"].get("token", "")
    panel_url = "http://%s:%d/%s" % (local_ip(), port, ("?t=" + tok) if tok else "")
    log("Pannello attivo. Sull'iPad apri:  " + panel_url)
    log("Indirizzo con il nome del PC (non cambia se il router assegna un altro IP):  " + name_url(port, tok))
    if not cfg["settings"].get("setupDone"):
        threading.Timer(3, open_setup, args=(port,)).start()       # primo avvio: si apre la guida sul PC
    threading.Thread(target=start_tray, args=(panel_url, name_url(port, tok), port), daemon=True).start()   # in secondo piano: l'eventuale installazione non deve far attendere il pannello
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    if RESTART[0]:
        srv.server_close()
        sys.exit(RESTART_CODE)


if __name__ == "__main__":
    main()
