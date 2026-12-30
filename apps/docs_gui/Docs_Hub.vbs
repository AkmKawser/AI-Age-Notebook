' Launch Architecture & Rules Hub GUI with zero black console window
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
guiPath = scriptDir & "\docs_hub_gui.py"
shell.Run """C:\Users\USER\AppData\Local\Programs\Python\Python314\pythonw.exe"" """ & guiPath & """", 1, False
