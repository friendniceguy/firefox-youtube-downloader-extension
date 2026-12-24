Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
cmd = "cmd.exe /c """ & dir & "\update.bat"" --silent >> """ & dir & "\update.log"" 2>&1"
shell.Run cmd, 0, False