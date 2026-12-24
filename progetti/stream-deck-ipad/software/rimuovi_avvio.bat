@echo off
rem Toglie l'avvio automatico del pannello.
del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\GDC Stream Deck.lnk" 2>nul
echo Avvio automatico rimosso.
pause
