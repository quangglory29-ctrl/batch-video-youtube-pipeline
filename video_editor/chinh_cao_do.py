import os

# FIX PATH FFMPEG
os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\bin"

from pydub import AudioSegment


def nightcore_mp3_folder(
    input_folder="musics",
    output_folder="music_filter",
    speed=1.25
):
    os.makedirs(output_folder, exist_ok=True)

    for filename in os.listdir(input_folder):
        if not filename.lower().endswith(".mp3"):
            continue

        input_path = os.path.join(input_folder, filename)
        output_path = os.path.join(output_folder, filename)

        if os.path.exists(output_path):
            print(f"⏭ Bỏ qua (đã có): {filename}")
            continue

        try:
            sound = AudioSegment.from_file(input_path)

            nightcore = sound._spawn(
                sound.raw_data,
                overrides={
                    "frame_rate": int(sound.frame_rate * speed)
                }
            ).set_frame_rate(44100)

            nightcore.export(output_path, format="mp3", bitrate="192k")
            print(f"✔ Đã xử lý: {filename}")

        except Exception as e:
            print(f"❌ Lỗi {filename}: {e}")

    print("🎵 HOÀN TẤT!")


if __name__ == "__main__":
    nightcore_mp3_folder()
