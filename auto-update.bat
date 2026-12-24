@echo off
setlocal
set "DIR=%~dp0"
if "%DIR:~-1%"=="\" set "DIR=%DIR:~0,-1%"

schtasks /create /f /sc DAILY /st 00:00 /tn "yt-downloader Auto Update" /tr "wscript.exe \"%DIR%\update-silent.vbs\""
if %ERRORLEVEL% EQU 0 (
  echo Daily background update task enabled for 12:00 AM local time.
) else (
  echo Could not create the task. Try running this file as Administrator.
)
pause