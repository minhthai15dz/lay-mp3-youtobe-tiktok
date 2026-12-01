"""Tool tải MP3 từ YouTube / TikTok.

Cài đặt (1 lần):
    pip install -U "yt-dlp[default]" static-ffmpeg deno
Chạy:
    python tai_mp3.py
"""
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, scrolledtext

import static_ffmpeg
import yt_dlp


def download(url, folder, log):
    def hook(d):
        if d["status"] == "finished":
            log("  Đã tải xong, đang chuyển sang MP3...")

    options = {
        "format": "bestaudio/best",
        "outtmpl": str(Path(folder) / "%(title).80s [%(id)s].%(ext)s"),
        "noplaylist": True,
        "windowsfilenames": True,
        "quiet": True,
        "noprogress": True,
        "progress_hooks": [hook],
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])


def main():
    root = tk.Tk()
    root.title("Tải MP3 - YouTube / TikTok")
    folder = tk.StringVar(value=str(Path.home() / "Downloads"))

    tk.Label(root, text="Dán link (mỗi dòng 1 link):").pack(anchor="w", padx=10, pady=(10, 0))
    links = scrolledtext.ScrolledText(root, width=70, height=7)
    links.pack(padx=10, pady=5)

    row = tk.Frame(root)
    row.pack(fill="x", padx=10)
    tk.Entry(row, textvariable=folder).pack(side="left", fill="x", expand=True)
    tk.Button(
        row, text="Chọn thư mục",
        command=lambda: folder.set(filedialog.askdirectory() or folder.get()),
    ).pack(side="left", padx=(5, 0))

    button = tk.Button(root, text="Tải MP3")
    button.pack(pady=8)
    output = scrolledtext.ScrolledText(root, width=70, height=10, state="disabled")
    output.pack(padx=10, pady=(0, 10))

    def write(text):
        output.config(state="normal")
        output.insert("end", text + "\n")
        output.see("end")
        output.config(state="disabled")

    def log(text):  # gọi an toàn từ luồng phụ
        root.after(0, write, text)

    def work(urls, target):
        try:
            log("Đang chuẩn bị ffmpeg (lần đầu hơi lâu)...")
            static_ffmpeg.add_paths()
            ok = 0
            for i, url in enumerate(urls, 1):
                log(f"[{i}/{len(urls)}] {url}")
                try:
                    download(url, target, log)
                    ok += 1
                    log("  Xong.")
                except Exception as e:
                    log(f"  Lỗi: {e}")
            log(f"Hoàn tất: {ok}/{len(urls)} file, lưu tại {target}")
        except Exception as e:
            log(f"Lỗi: {e}")
        finally:
            root.after(0, lambda: button.config(state="normal"))

    def start():
        urls = [u.strip() for u in links.get("1.0", "end").splitlines() if u.strip()]
        if not urls:
            write("Bạn chưa dán link.")
            return
        button.config(state="disabled")
        threading.Thread(target=work, args=(urls, folder.get()), daemon=True).start()

    button.config(command=start)
    root.mainloop()


if __name__ == "__main__":
    main()
