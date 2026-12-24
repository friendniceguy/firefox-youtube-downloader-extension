# Firefox YouTube Downloader Extension

A Firefox extension (`my-yt-downloader.xpi`) paired with a local Python native messaging host (`host.py`) for downloading YouTube video and audio streams with file-size estimation across resolutions.

## What You Need to Do
1. **Download & extract:** Grab the latest release from **Releases** (or **Code > Download ZIP**) and extract all files into a folder (for example, `C:\yt-downloader`).
2. **Install the extension & host:** Run `install.bat` to register the native messaging host and set up the Firefox add-on.
3. **Turn on daily auto-updates:** Double-click `auto-update.bat` once.
   - Schedules a silent daily check at **12:00 AM (local time)** via Windows Task Scheduler (`yt-downloader Auto Update`).
   - Runs `update-silent.vbs` -> `update.bat --silent` and logs output to `update.log`.
   - If Task Scheduler blocks it, right-click `auto-update.bat` and choose **Run as administrator**.

## Manual Updates
Run `update.bat` anytime to update:
- `yt-dlp` (via `pip`)
- `FFmpeg` (via `winget`)
- `Deno` (via `winget`)

## Notes
- Keep `update.bat`, `update-silent.vbs`, and `auto-update.bat` together in the same folder.
- If a PC is asleep or off at midnight, Windows won't run the task until it's awake unless missed-task execution is enabled in Task Scheduler.
