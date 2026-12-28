' Launch Watcher Control Panel GUI with zero black console window
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
guiPath = scriptDir & "\watcher_control_gui.py"
shell.Run "pythonw """ & guiPath & """", 0, False
