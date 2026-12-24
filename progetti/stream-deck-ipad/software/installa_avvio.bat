@echo off
rem Fa partire il pannello da solo ad ogni accesso a Windows (senza finestra).
cd /d "%~dp0"
set "LNK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\GDC Stream Deck.lnk"
set "DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK); $s.TargetPath=(Join-Path $env:DIR 'start_hidden.vbs'); $s.WorkingDirectory=$env:DIR; $s.Save()"
if exist "%LNK%" (
  echo Fatto: il pannello partira da solo quando accedi a Windows.
  echo Per avviarlo subito senza finestra: doppio clic su start_hidden.vbs
) else (
  echo Non sono riuscito a creare il collegamento di avvio.
)
pause
