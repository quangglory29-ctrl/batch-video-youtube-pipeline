import subprocess
import os

# ==========================
# CẤU HÌNH
# ==========================
FFMPEG_DIR = r"C:\ffmpeg\bin"
OUTPUT_DIR = "music_download"
AUDIO_QUALITY = "192K"  # hoặc "0" = cao nhất

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==========================
# HÀM TẢI MP3
# ==========================
def download_mp3(youtube_url: str):
    cmd = [
        "python",
        "-m",
        "yt_dlp",
        "-x",
        "--no-playlist",
        "--audio-format", "mp3",
        "--audio-quality", AUDIO_QUALITY,
        "--ffmpeg-location", FFMPEG_DIR,
        "-o", f"{OUTPUT_DIR}/%(title)s.%(ext)s",
        youtube_url
    ]

    try:
        subprocess.run(cmd, check=True)
        print("✔ Tải xong")
    except subprocess.CalledProcessError:
        print(f"❌ Lỗi link: {youtube_url}")


if __name__ == "__main__":
    print("Dán NHIỀU link YouTube (mỗi dòng 1 link)")
    print("Nhấn ENTER 2 lần để bắt đầu tải\n")

    links = []

    while True:
        line = input()
        if not line.strip():
            break
        links.append(line.strip())

    print(f"\n▶ Bắt đầu tải {len(links)} link...\n")

    for link in links:
        download_mp3(link)

    print("\n🎵 Hoàn tất tải MP3!")
