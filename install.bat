@echo off
title My YouTube Downloader - Installer
echo ============================================
echo   Installing My YouTube Downloader Bridge
echo ============================================
echo.

mkdir "C:\yt-downloader\temp" 2>nul
copy /Y "%~dp0host.py" "C:\yt-downloader\host.py" >nul

echo @echo off > "C:\yt-downloader\host.bat"
echo python -u "C:\yt-downloader\host.py" >> "C:\yt-downloader\host.bat"

(
echo {
echo   "name": "yt_bridge",
echo   "description": "Local yt-dlp bridge for Firefox",
echo   "path": "C:\\yt-downloader\\host.bat",
echo   "type": "stdio",
echo   "allowed_extensions": [ "my-yt-downloader@local" ]
echo }
) > "C:\yt-downloader\yt_bridge.json"

reg add "HKCU\Software\Mozilla\NativeMessagingHosts\yt_bridge" /ve /t REG_SZ /d "C:\yt-downloader\yt_bridge.json" /f >nul

echo [1/3] Downloading latest yt-dlp.exe...
curl -L -s "https://github.com" -o "C:\yt-downloader\yt-dlp.exe"

echo [2/3] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing Python 3.12...
    winget install -e --id Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements
)

echo [3/3] Checking FFmpeg installation...
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing FFmpeg...
    winget install -e --id Gyan.FFmpeg --silent --accept-package-agreements --accept-source-agreements
)

echo.
echo ============================================
echo   Setup Complete!
echo   Now drag and drop my-yt-downloader.xpi
echo   into any open Firefox window and click Add!
echo ============================================
pause
