import os
import imageio_ffmpeg as ffmpeg
from pydub import AudioSegment

# Tự động thêm ffmpeg của imageio vào PATH
os.environ["PATH"] += os.pathsep + os.path.dirname(ffmpeg.get_ffmpeg_exe())

input_folder = "musics"
output_folder = "result"

os.makedirs(output_folder, exist_ok=True)

# Mặc định cắt 14 giây cuối
seconds_to_cut = 14

for filename in os.listdir(input_folder):
    if not os.path.isfile(os.path.join(input_folder, filename)):
        continue

    input_path = os.path.join(input_folder, filename)

    try:
        audio = AudioSegment.from_file(input_path)
        duration = len(audio)

        if seconds_to_cut * 1000 >= duration:
            print(f"⚠️ {filename}: File quá ngắn, bỏ qua.")
            continue

        cut_audio = audio[:duration - seconds_to_cut * 1000]

        output_path = os.path.join(output_folder, filename)
        cut_audio.export(output_path, format=filename.split(".")[-1])

        print(f"✅ Đã xử lý: {filename}")

    except Exception as e:
        print(f"❌ Lỗi khi xử lý {filename}: {e}")

print("\n🎵 Hoàn tất! Các file đã được lưu trong thư mục 'result'.")
