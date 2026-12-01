# Batch Video Production & YouTube Upload

Hai công cụ Python xử lý hai khâu trong pipeline sản xuất và phát hành video:

1. **Video Editor (`video_editor/`)**: Chuẩn hóa các clip nguồn về độ phân giải `1920 × 1080` (16:9 Full HD), ghép nhạc nền ngẫu nhiên, chèn `intro.mp4` / `outro.mp4` và watermark logo bằng **MoviePy v2**.
2. **YouTube Uploader (`youtube_uploader/`)**: Tải video lên theo từng phần (resumable chunked upload) qua **YouTube Data API v3**, tự động gắn thumbnail, đặt lịch publish theo giờ tròn và lưu trạng thái vào `uploaded.json` để bỏ qua các video đã tải khi chạy lại.

## Cấu trúc thư mục

```text
batch-video-youtube-pipeline/
├── video_editor/
│   ├── tool_video.py       # Dựng video 1080p, ghép intro/outro/nhạc/logo
│   ├── chinh_cao_do.py     # Xử lý tốc độ/cao độ nhạc nền hàng loạt
│   ├── cut_outro.py        # Cắt đoạn cuối file âm thanh hàng loạt
│   └── download_mp3.py     # Tải audio MP3 từ danh sách URL
├── youtube_uploader/
│   ├── upload.py           # Upload resumable, gắn thumbnail, hẹn giờ, lưu state
│   ├── items.example.json  # Mẫu danh sách item theo priority
│   ├── client_secret.example.json
│   └── parse/
│       ├── parse_items.py  # Chuyển danh sách text sang JSON
│       └── thumbtitle.py   # Tạo placeholder thumbnail 1280x720
├── requirements.txt
└── .gitignore
```

## Cài đặt

```bash
pip install -r requirements.txt
```

Yêu cầu hệ thống:
- Python 3.10+
- `ffmpeg` có sẵn trong `PATH` (hoặc cấu hình trong script)

## Sử dụng

### 1. Dựng video 1080p

Chuẩn bị trong `video_editor/`:
- `sources/<folder_name>/*.mp4`: các clip nguồn
- `music_main/*.mp3` (hoặc `.wav`): nhạc nền
- `intro.mp4`, `outro.mp4`, `logo.png` (tùy chọn)

Chạy:
```bash
cd video_editor
python tool_video.py
```
Video thành phẩm được xuất ra `video_editor/outputs/`.

### 2. Tải lên YouTube

Chuẩn bị trong `youtube_uploader/`:
- File cấu hình OAuth `client_secret.json` (xem mẫu `client_secret.example.json`)
- File danh sách `items.json` (xem mẫu `items.example.json`)
- Thư mục `thumbnails/` chứa ảnh `.jpg`/`.png` đặt tên theo `<category><item_name>`

Chạy:
```bash
cd youtube_uploader
python upload.py
```

Các biến môi trường tùy chọn:
- `VIDEO_FOLDER`: thư mục chứa video đầu vào (mặc định `../video_editor/outputs`)
- `THUMBNAIL_FOLDER`: thư mục chứa thumbnail (mặc định `./thumbnails`)
- `FALLBACK_VIDEO_FOLDER`: thư mục video dự phòng (mặc định `./fallback_videos`)
- `CHANNEL_NAME`: tên kênh dùng trong tiêu đề/mô tả
- `UPDATE_VER`: nhãn phiên bản
