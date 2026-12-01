import sys
import json
import struct
import subprocess
import os
import re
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
        encoded_content = json.dumps(message_content).encode('utf-8')
        encoded_length = struct.pack('@I', len(encoded_content))
        sys.stdout.buffer.write(encoded_length)
        sys.stdout.buffer.write(encoded_content)
        sys.stdout.buffer.flush()

temp_dir = r"C:\yt-downloader\temp"
os.makedirs(temp_dir, exist_ok=True)
yt_dlp_exe = r"C:\yt-downloader\yt-dlp.exe"

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

handler = functools.partial(QuietHandler, directory=temp_dir)
httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
local_host, local_port = httpd.server_address
threading.Thread(target=httpd.serve_forever, daemon=True).start()

def run_download(url, quality, job_id):
    send_message({"type": "progress", "jobId": job_id, "num": 5, "text": "Starting yt-dlp..."})
    out_tmpl = os.path.join(temp_dir, "%(title)s.%(ext)s")
    base_flags = [yt_dlp_exe, "--newline", "--no-playlist", "--no-part"]

    if quality == "audio":
        cmd = base_flags + ["-x", "--audio-format", "mp3", "-o", out_tmpl, "--print", "after_move:filepath", url]
    else:
        fmt = "bestvideo[height<=" + str(quality) + "][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=" + str(quality) + "]+bestaudio/best[height<=" + str(quality) + "]/best"
        cmd = base_flags + ["-f", fmt, "--merge-output-format", "mp4", "-o", out_tmpl, "--print", "after_move:filepath", url]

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
    final_path = ""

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
            elif line.startswith(temp_dir) and os.path.exists(line):
                final_path = line

    proc.wait()
    if final_path and os.path.exists(final_path):
        filename = os.path.basename(final_path)
        local_url = f"http://127.0.0.1:{local_port}/{urllib.parse.quote(filename)}"
        send_message({"type": "done", "jobId": job_id, "url": local_url, "filename": filename})
    else:
        send_message({"type": "error", "jobId": job_id})

while True:
    data = get_message()
    url = data.get("url")
    quality = data.get("quality", "1080")
    job_id = data.get("jobId", "0")
    if url:
        threading.Thread(target=run_download, args=(url, quality, job_id), daemon=True).start()
