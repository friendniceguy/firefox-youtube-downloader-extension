# My YouTube Downloader for Firefox (v2.3)

Download YouTube videos up to **4K (2160p) MP4 + Audio** or **MP3 Audio Only** directly from a native **Download as: ▼** button next to Subscribe on YouTube watch pages, complete with estimated file sizes, a live progress bar, and automatic temp-file cleanup.

---

## Features

* **Full Quality Options:** Download **4K (2160p)**, **2K (1440p)**, **1080p**, **720p**, **480p**, **360p** (MP4 + AAC Audio), or **MP3 Audio Only**.
* **Estimated File Sizes in Menu:** Opening the **Download as: ▼** dropdown automatically reads the video's stream metadata on the page (with a `yt-dlp` fallback) to show the estimated size next to every resolution and audio option before you start downloading.
* **Live Progress & Merging Status:** Displays real-time download progress, switches to **Merging...** while `ffmpeg` muxes video and audio streams, and shows **Done! ✓** once sent to Firefox's built-in Downloads manager.
* **Auto-Cleanup:** Temporary files stored in `C:\yt-downloader\temp` are automatically removed 15 seconds after delivery (and any leftover files older than 60 seconds are cleared on startup).

---

## What Needs to Be Done for It to Work (Windows + Firefox)

Because Firefox extensions cannot directly run command-line tools on your PC, this extension uses a lightweight local Python bridge (`yt_bridge`) paired with `yt-dlp`, `ffmpeg`, and `deno`.

> **Important:** Keep all downloaded repository files (`install.bat`, `host.py`, and `my-yt-downloader.xpi`) in the **same extracted folder** before running the installer.

### Step 1: Download & Extract the Repository
1. At the top of this GitHub page, click the green **Code** button and select **Download ZIP**.
2. Open your **Downloads** folder, right-click the ZIP file, and click **Extract All...** > **Extract**.

### Step 2: Run the 1-Click Installer (`install.bat`)
1. Open the extracted folder and double-click **`install.bat`**.
2. Wait for the installer to complete all 6 steps automatically:
   * Creates `C:\yt-downloader` and `C:\yt-downloader\temp`.
   * Copies **`host.py`** into `C:\yt-downloader\host.py`.
   * Installs or updates **`yt-dlp`** (nightly build), **`Python 3.12`**, **`FFmpeg`**, and **`Deno`** (JavaScript runtime required by `yt-dlp` for YouTube extraction) via `winget`.
   * Generates `C:\yt-downloader\host.bat` and `C:\yt-downloader\yt_bridge.json`.
   * Registers the native messaging host key in the Windows Registry (`HKCU\Software\Mozilla\NativeMessagingHosts\yt_bridge`).
3. When prompted with **Setup Complete!**, press any key to close the window.

### Step 3: Install the Extension in Firefox (`v2.3`)
1. **Restart Firefox** so it loads the new native messaging registry entry.
2. Open **`about:addons`** in Firefox (or press `Ctrl + Shift + A`).
3. Click the gear icon (**⚙**) at the top right and choose **Install Add-on From File...**
4. Select **`my-yt-downloader.xpi`** from your extracted folder and click **Add** (you can also drag and drop `my-yt-downloader.xpi` directly onto a Firefox window).

---

## How to Use

1. Open any YouTube video (`/watch?v=...`).
2. Click the **Download as: ▼** button next to the channel's Subscribe button.
3. Wait a moment if `(...)` appears—estimated file sizes will fill in next to each quality option.
4. Click your desired format/resolution. The progress bar will track the download and merge, then save the final file directly into your default Firefox Downloads folder.

---

## Troubleshooting

* **Stuck on `(...)` or `Error!` immediately:** Make sure you ran `install.bat` from the same folder as `host.py`, restarted Firefox afterward, and that `Python`, `FFmpeg`, and `Deno` finished installing without errors.
* **Updating from an older version:** Replace `C:\yt-downloader\host.py` with the latest `host.py` (or re-run `install.bat`) and install the new `my-yt-downloader.xpi` in `about:addons`.
