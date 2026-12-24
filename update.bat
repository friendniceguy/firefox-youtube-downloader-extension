@echo off
title Update yt-dlp, FFmpeg, and Deno

echo [1/3] Checking yt-dlp...
python -m pip install -U "yt-dlp[default]"

echo.
echo [2/3] Checking FFmpeg...
winget upgrade --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
if %ERRORLEVEL% NEQ 0 echo FFmpeg is already up to date or skipped.

echo.
echo [3/3] Checking Deno...
winget upgrade --id DenoLand.Deno -e --accept-source-agreements --accept-package-agreements
if %ERRORLEVEL% NEQ 0 echo Deno is already up to date or skipped.

echo.
echo Done.
if /i "%~1"=="--silent" exit /b 0
pause