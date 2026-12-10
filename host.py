import sys
import json
import struct
import subprocess
import os
import re
import time
import threading
import http.server
import socketserver
import urllib.parse
import functools

def get_message():
    raw_length = sys.stdin.buffer.read(4)
    if not raw_length:
        sys.exit(0)
    (message_length,) = struct.unpack('@I', raw_length)
    message = sys.stdin.buffer.read(message_length).decode('utf-8')
    return json.loads(message)

write_lock = threading.Lock()
def send_message(message_content):
    with write_lock:
        try:
            encoded_content = json.dumps(message_content).encode('utf-8')
            encoded_length = struct.pack('@I', len(encoded_content))
            sys.stdout.buffer.write(encoded_length)
            sys.stdout.buffer.write(encoded_content)
            sys.stdout.buffer.flush()
        except (BrokenPipeError, OSError):
            pass

base_dir = r"C:\yt-downloader"
temp_dir = os.path.join(base_dir, "temp")
os.makedirs(temp_dir, exist_ok=True)

# Fast lookup for real ffmpeg.exe and deno.exe inside WinGet\Packages
ffmpeg_exe_path = ""
extra_paths = []
winget_pkgs = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages")
if os.path.isdir(winget_pkgs):
    for pkg_dir in os.listdir(winget_pkgs):
        if "FFmpeg" in pkg_dir or "Deno" in pkg_dir:
            full_pkg = os.path.join(winget_pkgs, pkg_dir)
            for root, dirs, files in os.walk(full_pkg):
                if "ffmpeg.exe" in files:
                    ffmpeg_exe_path = os.path.join(root, "ffmpeg.exe")
                    extra_paths.append(root)
                if "deno.exe" in files:
                    extra_paths.append(root)
if extra_paths:
    os.environ["PATH"] = os.pathsep.join(extra_paths) + os.pathsep + os.environ.get("PATH", "")

now = time.time()
for f in os.listdir(temp_dir):
    fp = os.path.join(temp_dir, f)
    if os.path.isfile(fp) and now - os.path.getmtime(fp) > 60:
        try:
            os.remove(fp)
        except OSError:
            pass

def schedule_delete(filepath, delay=15):
    def _delete():
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
        except OSError:
            pass
    t = threading.Timer(delay, _delete)
    t.daemon = True
    t.start()

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

handler = functools.partial(QuietHandler, directory=temp_dir)
httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
local_host, local_port = httpd.server_address
threading.Thread(target=httpd.serve_forever, daemon=True).start()

def format_size(num_bytes):
    if not num_bytes or num_bytes <= 0:
        return None
    gb = num_bytes / (1024 ** 3)
    if gb >= 1:
        return f"{gb:.2f} GB"
    mb = num_bytes / (1024 ** 2)
    return f"{mb:.1f} MB"

def stream_bytes(fmt, duration=0):
    if not fmt:
        return 0
    direct = fmt.get("filesize") or fmt.get("filesize_approx")
    if direct and direct > 0:
        return direct
    tbr = fmt.get("tbr") or fmt.get("vbr") or fmt.get("abr") or 0
    if tbr and duration and duration > 0:
        return int((tbr * 1000 / 8) * duration)
    return 0

def calc_quality_sizes(url):
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-J",
        "--no-playlist",
        url
    ]
    if ffmpeg_exe_path:
        cmd += ["--ffmpeg-location", ffmpeg_exe_path]

    proc = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    if proc.returncode != 0 or not proc.stdout:
        return {}

    info = json.loads(proc.stdout)
    duration = info.get("duration") or 0
    formats = info.get("formats") or []

    audio_only = [
        f for f in formats
        if f.get("vcodec") == "none" and f.get("acodec") != "none"
    ]
    en_audio = [f for f in audio_only if str(f.get("language") or "").lower().startswith("en")]
    best_audio = max(en_audio or audio_only, key=lambda f: stream_bytes(f, duration), default=None)
    audio_bytes = stream_bytes(best_audio, duration) if best_audio else 0

    sizes = {"audio": format_size(audio_bytes)}

    for q in ["2160", "1440", "1080", "720", "480", "360"]:
        max_h = int(q)
        avc_vids = [
            f for f in formats
            if f.get("vcodec") != "none"
            and str(f.get("vcodec") or "").startswith("avc")
            and (f.get("height") or 0) <= max_h
        ]
        any_vids = [
            f for f in formats
            if f.get("vcodec") != "none"
            and (f.get("height") or 0) <= max_h
        ]

        if avc_vids:
            best_v = max(avc_vids, key=lambda f: ((f.get("height") or 0), stream_bytes(f, duration)))
            total = stream_bytes(best_v, duration) + (0 if best_v.get("acodec") != "none" else audio_bytes)
        elif any_vids:
            best_v = max(any_vids, key=lambda f: ((f.get("height") or 0), stream_bytes(f, duration)))
            total = stream_bytes(best_v, duration) + (0 if best_v.get("acodec") != "none" else audio_bytes)
        else:
            total = 0

        sizes[q] = format_size(total)

    return sizes

def run_download(url, quality, job_id):
    send_message({"type": "progress", "jobId": job_id, "num": 5, "text": "Starting yt-dlp..."})
    before_files = set(os.listdir(temp_dir))
    out_tmpl = os.path.join(temp_dir, "%(title)s.%(ext)s")
    base_flags = [
        sys.executable, "-m", "yt_dlp",
        "--newline",
        "--no-playlist",
        "--no-part",
        "--concurrent-fragments", "8"
    ]
    if ffmpeg_exe_path:
        base_flags += ["--ffmpeg-location", ffmpeg_exe_path]

    if quality == "audio":
        cmd = base_flags + ["-x", "--audio-format", "mp3", "-o", out_tmpl, url]
    else:
        fmt = (
            f"bestvideo[height<={quality}][vcodec^=avc]+bestaudio[language^=en]/"
            f"bestvideo[height<={quality}][vcodec^=avc]+bestaudio/"
            f"bestvideo[height<={quality}]+bestaudio/"
            f"best[height<={quality}]/best"
        )
        cmd = base_flags + [
            "-f", fmt,
            "--merge-output-format", "mp4",
            "--postprocessor-args", "Merger+ffmpeg:-c:v copy -c:a aac -b:a 192k",
            "-o", out_tmpl,
            url
        ]

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        encoding="utf-8",
        errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    for line in proc.stdout:
        line = line.strip()
        if "[youtube]" in line:
            send_message({"type": "progress", "jobId": job_id, "num": 12, "text": "Fetching info..."})
        elif "[info]" in line:
            send_message({"type": "progress", "jobId": job_id, "num": 18, "text": "Downloading..."})
        else:
            match = re.search(r'(\d+(?:\.\d+)?)%', line)
            if match:
                pct = float(match.group(1))
                scaled = 18 + (pct * 0.78)
                send_message({"type": "progress", "jobId": job_id, "num": scaled, "text": f"{pct:.1f}%"})
            elif "[Merger]" in line or "[ExtractAudio]" in line:
                send_message({"type": "progress", "jobId": job_id, "num": 97, "text": "Merging..."})

    proc.wait()

    after_files = set(os.listdir(temp_dir)) - before_files
    final_path = ""
    if after_files:
        candidates = [os.path.join(temp_dir, f) for f in after_files if os.path.isfile(os.path.join(temp_dir, f))]
        if quality != "audio":
            mp4_files = [f for f in candidates if f.lower().endswith(".mp4")]
            if mp4_files:
                candidates = mp4_files
        if candidates:
            final_path = max(candidates, key=os.path.getmtime)

    if final_path and os.path.exists(final_path):
        filename = os.path.basename(final_path)
        local_url = f"http://127.0.0.1:{local_port}/{urllib.parse.quote(filename)}"
        send_message({"type": "done", "jobId": job_id, "url": local_url, "filename": filename})
        schedule_delete(final_path, delay=15)
    else:
        send_message({"type": "error", "jobId": job_id})

while True:
    data = get_message()
    action = data.get("action", "download")
    job_id = data.get("jobId", "0")
    url = data.get("url")

    if action == "getSizes" and url:
        def _fetch_sizes(u=url, jid=job_id):
            try:
                sizes = calc_quality_sizes(u)
                send_message({"type": "sizes", "jobId": jid, "sizes": sizes})
            except Exception:
                send_message({"type": "sizes", "jobId": jid, "sizes": {}})
        threading.Thread(target=_fetch_sizes, daemon=True).start()
        continue

    quality = data.get("quality", "1080")
    if url:
        threading.Thread(target=run_download, args=(url, quality, job_id), daemon=True).start()
