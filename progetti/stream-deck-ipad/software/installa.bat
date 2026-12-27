@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Installazione GDC Stream Deck
echo.
echo  GDC Stream Deck - installazione guidata
echo  =======================================
echo  Servono pochi minuti. Alla fine si apre una pagina con il codice QR per l'iPad.
echo.

rem ---- 1) Python ----
set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY (
  python -c "import sys" >nul 2>nul && set "PY=python"
)
if defined PY goto :haspy
echo  [1/4] Python 3 non e' installato.
where winget >nul 2>nul
if errorlevel 1 (
  echo        Apro la pagina di download: installa Python spuntando "Add python.exe to PATH",
  echo        poi rilancia questo file.
  start "" https://www.python.org/downloads/windows/
  goto :end
)
choice /c SN /m "        Vuoi che lo installi io (winget, circa 1 minuto)"
if errorlevel 2 goto :end
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
echo.
echo  Python installato. Chiudi questa finestra e rilancia installa.bat per continuare.
goto :end

:haspy
echo  [1/4] Python trovato.

rem ---- 2) componenti per l'icona vicino all'orologio (facoltativi) ----
echo  [2/4] Installo i componenti per l'icona vicino all'orologio...
%PY% -m pip install --user --quiet pystray Pillow >nul 2>nul
if errorlevel 1 (echo        Non riuscito: il pannello funzionera' lo stesso, senza icona.) else (echo        Fatto.)

rem ---- 3) firewall: porta del pannello solo sulle reti private ----
netsh advfirewall firewall show rule name=GDC-StreamDeck >nul 2>nul
if not errorlevel 1 (
  echo  [3/4] Firewall gia' a posto.
  goto :startup
)
echo  [3/4] Per far arrivare l'iPad al PC Windows deve aprire la porta 8080 sulle reti private.
choice /c SN /m "        Procedo (chiede conferma come amministratore)"
if errorlevel 2 (
  echo        Saltato: alla prima apertura Windows potrebbe chiedere di consentire l'accesso. Rispondi "reti private".
  goto :startup
)
powershell -NoProfile -Command "Start-Process cmd -Verb RunAs -Wait -ArgumentList '/c netsh advfirewall firewall add rule name=GDC-StreamDeck dir=in action=allow protocol=TCP localport=8080 profile=private'"
netsh advfirewall firewall show rule name=GDC-StreamDeck >nul 2>nul
if errorlevel 1 (echo        Non riuscito: potrai farlo piu' tardi.) else (echo        Fatto.)

:startup
rem ---- 4) avvio con Windows e partenza ----
echo  [4/4] Avvio automatico con Windows e prima partenza...
set "LNK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\GDC Stream Deck.lnk"
set "DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK); $s.TargetPath=(Join-Path $env:DIR 'start_hidden.vbs'); $s.WorkingDirectory=$env:DIR; $s.Save()"
start "" wscript.exe "%~dp0start_hidden.vbs"
echo.
echo  Fatto! Fra pochi secondi si apre la guida nel browser, con il codice QR da inquadrare con l'iPad.
echo  Per togliere l'avvio automatico: rimuovi_avvio.bat.

:end
echo.
pause
endlocal
