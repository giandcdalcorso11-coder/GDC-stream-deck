' Avvia il server senza finestra (e' quello che usa l'avvio automatico con Windows).
' Se il server si aggiorna da solo (codice 75) viene rilanciato. Il registro e' nel file server.log.
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
Do
  rc = 0
  On Error Resume Next
  rc = sh.Run("pyw -3 server.py", 0, True)
  If Err.Number <> 0 Then
    Err.Clear
    rc = sh.Run("pythonw server.py", 0, True)
  End If
  On Error GoTo 0
Loop While rc = 75
