@echo off
title My YouTube Downloader - 1-Click Installer
echo ====================================================
echo   Installing My YouTube Downloader Bridge...
echo ====================================================
echo.

if not exist "C:\yt-downloader" mkdir "C:\yt-downloader"
if not exist "C:\yt-downloader\temp" mkdir "C:\yt-downloader\temp"

echo [1/6] Copying host.py...
copy /Y "%~dp0host.py" "C:\yt-downloader\host.py" >nul

echo [2/6] Installing latest yt-dlp.exe...
winget install -e --id yt-dlp.yt-dlp --location "C:\yt-downloader" --accept-source-agreements --accept-package-agreements
"C:\yt-downloader\yt-dlp.exe" --update-to nightly >nul 2>&1

echo [3/6] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo Installing Python via winget...
    winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-reements
)

echo [4/6] Checking FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo Installing FFmpeg via winget...
    winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
)

echo [5/6] Checking Deno JS Runtime...
deno --version >nul 2>&1
if errorlevel 1 (
    echo Installing Deno via winget...
    winget install -e --id DenoLand.Deno --accept-source-agreements --accept-package-agreements
)

echo [6/6] Creating host.bat, yt_bridge.json, and Firefox Registry Key...
(
echo @echo off
echo python "C:\yt-downloader\host.py"
) > "C:\yt-downloader\host.bat"

(
echo {
echo   "name": "yt_bridge",
echo   "description": "Local yt-dlp bridge for Firefox",
echo   "path": "C:\\yt-downloader\\host.bat",
echo   "type": "stdio",
echo   "allowed_extensions": [
echo     "my-yt-downloader@local"
echo   ]
echo }
) > "C:\yt-downloader\yt_bridge.json"

reg add "HKCU\Software\Mozilla\NativeMessagingHosts\yt_bridge" /ve /t REG_SZ /d "C:\yt-downloader\yt_bridge.json" /f >nul

echo.
echo ====================================================
echo   Setup Complete! Restart Firefox and drag
echo   my-yt-downloader.xpi into Firefox to finish.
echo ====================================================
pause
