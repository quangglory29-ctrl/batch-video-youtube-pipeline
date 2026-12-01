import random
import os
from moviepy import (
    VideoFileClip,
    AudioFileClip,
    ImageClip,
    CompositeVideoClip,
    concatenate_videoclips,
    concatenate_audioclips
)

# ===== CONFIG =====
SOURCE_FOLDER = "sources"       # Thư mục chứa các folder clip nguồn
MUSIC_FOLDER = "music_main"     # Thư mục chứa nhạc mp3/wav
INTRO_FILE = "intro.mp4"        # File intro có sẵn
OUTRO_FILE = "outro.mp4"        # File outro có sẵn
LOGO_FILE = "logo.png"          # Logo PNG nền trong suốt
OUTPUT_FOLDER = "outputs"       # Thư mục xuất video
FINAL_SIZE = (1920, 1080)       # Chuẩn 16:9 FullHD cho YouTube
MAX_DURATION = 1400             # Giới hạn thời lượng tối đa (giây)

# Tạo thư mục xuất nếu chưa có
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def resize_to_16x9(clip, final_size=(1920, 1080)):
    """Đưa video về chuẩn 16:9 bằng cách fit và thêm viền đen (MoviePy v2)."""
    clip = clip.resized(height=final_size[1])
    clip = clip.with_background_color(
        size=final_size,
        color=(0, 0, 0),
        pos=("center", "center")
    )
    return clip


def auto_edit(folder_name: str):
    print(f"📂 Đang xử lý folder: {folder_name}")
    folder_path = os.path.join(SOURCE_FOLDER, folder_name)
    if not os.path.exists(folder_path):
        raise FileNotFoundError(f"❌ Không tìm thấy thư mục: {folder_path}")

    video_files = [f for f in os.listdir(folder_path) if f.lower().endswith(".mp4")]
    if not video_files:
        raise FileNotFoundError(f"❌ Không tìm thấy video nào trong {folder_path}")

    # Chọn kiểu sắp xếp
    order_choice = input("👉 Bạn muốn lấy video từ cuối lên? (y/n) hay ngẫu nhiên (r)? ").strip().lower()
    if order_choice == "y":
        video_files.sort(reverse=True)
        print("✅ Đang lấy video theo thứ tự ngược (từ cuối lên).")
    elif order_choice == "r":
        random.shuffle(video_files)
        print("✅ Đang lấy video ngẫu nhiên.")
    else:
        video_files.sort()
        print("✅ Đang lấy video theo thứ tự bình thường (từ đầu xuống).")

    print(f"🔎 Tìm thấy {len(video_files)} video")

    # Load intro
    if not os.path.exists(INTRO_FILE):
        raise FileNotFoundError(f"❌ Không tìm thấy file intro: {INTRO_FILE}")
    intro = VideoFileClip(INTRO_FILE)
    intro = resize_to_16x9(intro, FINAL_SIZE)
    intro_duration = intro.duration
    print(f"⏱️ Intro dài {round(intro_duration, 2)} giây")

    # Load outro
    if not os.path.exists(OUTRO_FILE):
        raise FileNotFoundError(f"❌ Không tìm thấy file outro: {OUTRO_FILE}")
    outro = VideoFileClip(OUTRO_FILE)
    outro = resize_to_16x9(outro, FINAL_SIZE)
    outro_duration = outro.duration
    print(f"⏱️ Outro dài {round(outro_duration, 2)} giây")

    # Load các video (tắt tiếng + resize)
    clips = []
    total_duration = 0
    for v in video_files:
        video_path = os.path.join(folder_path, v)
        clip = VideoFileClip(video_path).without_audio()
        clip = resize_to_16x9(clip, FINAL_SIZE)
        clips.append((clip, v))
        total_duration += clip.duration
        print(f"✅ Thêm video: {v} ({round(clip.duration, 2)}s)")

    print(f"⏱️ Tổng thời gian video: {round(total_duration, 2)}s")

    # Giới hạn thời gian (nếu quá MAX_DURATION - intro - outro)
    while total_duration + intro_duration + outro_duration > MAX_DURATION and clips:
        removed_clip, removed_name = clips.pop()
        total_duration -= removed_clip.duration
        print(f"⚠️ Bỏ video: {removed_name} ({round(removed_clip.duration, 2)}s) vì quá giới hạn {MAX_DURATION}s")

    if not clips:
        raise ValueError("❌ Không còn video nào hợp lệ sau khi cắt bớt!")

    # Ghép nối video chính
    main_video = concatenate_videoclips([c for c, _ in clips])
    print(f"🎬 Thời lượng video chính sau khi ghép: {round(main_video.duration, 2)}s")

    # Tìm nhạc trong thư mục
    music_files = [f for f in os.listdir(MUSIC_FOLDER) if f.lower().endswith((".mp3", ".wav"))]
    if not music_files:
        raise FileNotFoundError(f"❌ Không tìm thấy file nhạc trong thư mục {MUSIC_FOLDER}/")

    # Load nhạc và ghép nối cho đủ độ dài video
    total_music = 0
    music_clips = []
    while total_music < main_video.duration:
        music_choice = random.choice(music_files)
        music_path = os.path.join(MUSIC_FOLDER, music_choice)
        clip = AudioFileClip(music_path)
        remain = main_video.duration - total_music
        if clip.duration > remain:
            clip = clip.subclipped(0, remain)
        music_clips.append(clip)
        total_music += clip.duration
        print(f"🎵 Đã thêm nhạc: {music_choice} ({round(clip.duration, 2)}s)")

    final_music = concatenate_audioclips(music_clips)
    video_with_music = main_video.with_audio(final_music)

    # Ghép intro + video chính + outro
    final_video = concatenate_videoclips([intro, video_with_music, outro])
    print(f"🎬 Tổng thời lượng sau khi thêm intro & outro: {round(final_video.duration, 2)}s")

    # Chèn logo ở góc dưới bên trái, hiển thị từ sau intro đến hết video
    if os.path.exists(LOGO_FILE):
        logo_clip = ImageClip(LOGO_FILE).resized(1 / 6)
        logo_clip = (
            logo_clip
            .with_start(intro_duration)
            .with_duration(final_video.duration - intro_duration)
            .with_position(lambda t: (15, FINAL_SIZE[1] - logo_clip.h - 15))
        )
        final_video = CompositeVideoClip([final_video, logo_clip], size=FINAL_SIZE)
    else:
        logo_clip = None
        print(f"ℹ️ Không tìm thấy {LOGO_FILE}, bỏ qua chèn logo.")

    # Xuất video
    output_name = folder_name.replace(" ", "_")
    output_path = os.path.join(OUTPUT_FOLDER, f"{output_name}.mp4")
    print("🚀 Bắt đầu render...")
    final_video.write_videofile(
        output_path,
        codec="h264_nvenc",
        audio_codec="aac",
        fps=30,
        bitrate="3M",
        ffmpeg_params=["-preset", "fast"]
    )
    print(f"✅ Xuất thành công: {output_path}")

    # Đóng tất cả clip để tránh warning
    final_video.close()
    main_video.close()
    intro.close()
    outro.close()
    for c, _ in clips:
        c.close()
    for m in music_clips:
        m.close()
    if logo_clip is not None:
        logo_clip.close()


if __name__ == "__main__":
    folder_name = input(f"👉 Nhập tên folder trong {SOURCE_FOLDER}/: ").strip()
    if folder_name:
        auto_edit(folder_name)
    else:
        print("❌ Bạn chưa nhập folder nào!")
