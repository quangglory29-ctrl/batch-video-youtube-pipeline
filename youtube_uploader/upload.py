import json
import re
import os
import datetime
import time
import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.http import MediaFileUpload
from unidecode import unidecode

# -----------------------------
# SETTINGS
# -----------------------------
SCOPES = ["https://www.googleapis.com/auth/youtube"]

VIDEO_FOLDER = os.getenv("VIDEO_FOLDER", "../video_editor/outputs")
THUMBNAIL_FOLDER = os.getenv("THUMBNAIL_FOLDER", "./thumbnails")
FALLBACK_VIDEO_FOLDER = os.getenv("FALLBACK_VIDEO_FOLDER", "./fallback_videos")

DATE = datetime.date.today().strftime("%d/%m")
UPDATE_VER = os.getenv("UPDATE_VER", "v1.0")
CHANNEL_NAME = os.getenv("CHANNEL_NAME", "Your Channel Name")
PRIVACY = "private"

TOKEN_FILE = "token.json"
CLIENT_SECRET = "client_secret.json"
ITEMS_FILE = "items.json"
UPLOADED_FILE = "uploaded.json"

LIMIT_PER_RUN = 15


# -----------------------------
# AUTH
# -----------------------------
def get_credentials():
    creds = None
    if os.path.exists(TOKEN_FILE):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        except Exception:
            print("⚠️ Token file hỏng, xin cấp quyền lại...")
            os.remove(TOKEN_FILE)
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRET, SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    return creds


# -----------------------------
# UPLOAD
# -----------------------------
def upload_video(file_path, title, description, tags, chunk_size_mb=8, max_retries=5):
    creds = get_credentials()
    youtube = googleapiclient.discovery.build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
        },
        "status": {
            "privacyStatus": PRIVACY,
        },
    }

    chunk_size = chunk_size_mb * 1024 * 1024
    media = MediaFileUpload(file_path, chunksize=chunk_size, resumable=True)

    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    retry = 0

    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                percent = int(status.progress() * 100)
                print(f"📤 Uploading {percent}% - {os.path.basename(file_path)}")
        except Exception as e:
            retry += 1
            if retry > max_retries:
                raise
            wait_seconds = 2 ** retry
            print(f"⚠️ Chunk upload error: {repr(e)} — retry {retry}/{max_retries}, wait {wait_seconds}s")
            time.sleep(wait_seconds)
            continue

    vid = response.get("id", "UNKNOWN")
    print("\n✔️ UPLOAD OK:", title)
    print("➡️ Video ID:", vid)
    return vid, youtube


def normalize_name(text):
    text = unidecode(text)
    text = text.lower()
    text = re.sub(r"[^a-z0-9]", "", text)
    return text


def find_video_main_branch(category, folder):
    """Tìm video trong thư mục xuất chính theo tên category."""
    if not os.path.exists(folder):
        return None
    category_key = normalize_name(category)

    for f in os.listdir(folder):
        if not f.lower().endswith(".mp4"):
            continue
        fname_key = normalize_name(os.path.splitext(f)[0])
        if category_key == fname_key:
            return os.path.join(folder, f)

    return None


def find_video_fallback(category, item_name, folder):
    """Tìm video dự phòng khớp cả category và item_name."""
    if not os.path.exists(folder):
        return None
    category_key = normalize_name(category)
    item_key = normalize_name(item_name)

    for f in os.listdir(folder):
        if not f.lower().endswith(".mp4"):
            continue
        fname_key = normalize_name(os.path.splitext(f)[0])
        if category_key in fname_key and item_key in fname_key:
            return os.path.join(folder, f)

    return None


# -----------------------------
# THUMBNAIL
# -----------------------------
def get_thumbnail_path(category, item_name, folder=THUMBNAIL_FOLDER):
    if not os.path.exists(folder):
        return None
    key = unidecode(f"{category}{item_name}")
    key = re.sub(r"\s+|[^\w]", "", key.lower())

    for f in os.listdir(folder):
        fname, ext = os.path.splitext(f)
        if ext.lower() in [".png", ".jpg", ".jpeg"] and unidecode(fname).lower() == key:
            return os.path.join(folder, f)

    return None


# -----------------------------
# TEXT TEMPLATES
# -----------------------------
def generate_title(category, item_name):
    return f"[{DATE}] {category.title()} - {item_name} ({UPDATE_VER}) | {CHANNEL_NAME}"


def generate_description(category, item_name, date_str, channel_name):
    return f"""[{date_str}] {category.title()} - {item_name} | {channel_name}

Mô tả video:
- Chủ đề: {category.title()}
- Nội dung: {item_name}

Nếu có góp ý hoặc câu hỏi, hãy để lại bình luận bên dưới.
"""


# -----------------------------
# SAVE STATE
# -----------------------------
def load_uploaded():
    if not os.path.exists(UPLOADED_FILE):
        return set()
    try:
        with open(UPLOADED_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return set(data)
    except Exception:
        return set()


def save_uploaded(uploaded_set):
    tmp = UPLOADED_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sorted(list(uploaded_set)), f, ensure_ascii=False, indent=2)
    os.replace(tmp, UPLOADED_FILE)


def make_key(category, item_name, prio):
    return f"{category}||{item_name}||{prio}"


# -----------------------------
# THUMBNAIL UPLOAD
# -----------------------------
def upload_thumbnail(youtube, vid, category, item_name):
    """Upload thumbnail cho video đã upload."""
    thumb_path = get_thumbnail_path(category, item_name)
    if thumb_path:
        try:
            media = MediaFileUpload(thumb_path)
            request = youtube.thumbnails().set(
                videoId=vid,
                media_body=media,
            )
            request.execute()
            print(f"✔️ Thumbnail OK: {os.path.basename(thumb_path)}")
        except Exception as e:
            print(f"❌ Thumbnail lỗi: {repr(e)}")
    else:
        print(f"⚠️ Không tìm thấy thumbnail cho: {category} {item_name}")


# -----------------------------
# SCHEDULE
# -----------------------------
def schedule_video(youtube, video_id, scheduled_time):
    """Đặt lịch publish cho video đã upload thành công."""
    try:
        request = youtube.videos().update(
            part="status",
            body={
                "id": video_id,
                "status": {
                    "privacyStatus": PRIVACY,
                    "publishAt": scheduled_time.isoformat(),
                },
            },
        )
        request.execute()
        print(f"📅 ĐÃ ĐẶT LỊCH: {scheduled_time.strftime('%d/%m %H:%M')}")
    except Exception as e:
        print(f"❌ Lỗi đặt lịch cho video {video_id}: {repr(e)}")


# -----------------------------
# MAIN
# -----------------------------
def main():
    schedule_choice = input("🕒 Có bật tính năng LÊN LỊCH đăng giờ tròn không? (y/n, mặc định n): ").strip().lower()
    use_schedule = schedule_choice == "y"
    schedule_time = None

    if use_schedule:
        now = datetime.datetime.now().astimezone()
        tzinfo = now.tzinfo

        raw = input("⏰ Bạn muốn lên lịch video BẮT ĐẦU từ mấy giờ? (vd: 15 hoặc '+1 15' để ngày mai 15h): ").strip()
        day_offset = 0
        hour = None

        if raw.startswith("+"):
            try:
                parts = raw.split()
                day_offset = int(parts[0].lstrip("+"))
                hour = int(parts[1])
            except Exception:
                pass
        else:
            try:
                hour = int(raw)
            except Exception:
                pass

        if hour is None or hour < 0 or hour > 23:
            hour = (now.hour + 1) % 24

        if hour < 7:
            hour = 7
        if hour > 22:
            hour = 22

        start_date = (now + datetime.timedelta(days=day_offset)).date()
        schedule_time = datetime.datetime(
            year=start_date.year,
            month=start_date.month,
            day=start_date.day,
            hour=hour,
            minute=0,
            second=0,
            microsecond=0,
            tzinfo=tzinfo,
        )

        if schedule_time <= now:
            schedule_time = schedule_time + datetime.timedelta(days=1)

        global DATE
        DATE = schedule_time.date().strftime("%d/%m")
        print(f"📅 Video đầu tiên sẽ được ĐẶT LỊCH khoảng từ: {schedule_time.strftime('%d/%m %H:00')}")

    try:
        start_prio = int(input("👉 Nhập priority bắt đầu (vd: 1): ").strip())
    except Exception:
        start_prio = 1

    with open(ITEMS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_items = []
    for category, items in data.items():
        for item in items:
            all_items.append({
                "category": category,
                "name": item["name"],
                "prio": int(item["prio"]),
            })

    all_items.sort(key=lambda x: x["prio"])
    uploaded = load_uploaded()
    pending = [i for i in all_items if make_key(i["category"], i["name"], i["prio"]) not in uploaded]

    if not pending:
        print("🎉 Không còn video nào để upload!")
        return

    selected = []
    current_prio = start_prio
    max_prio = max(i["prio"] for i in pending)
    while len(selected) < LIMIT_PER_RUN and current_prio <= max_prio:
        group = [i for i in pending if i["prio"] == current_prio]
        for item in group:
            if len(selected) >= LIMIT_PER_RUN:
                break
            selected.append(item)
        current_prio += 1

    print(f"\n📌 Chọn {len(selected)} video từ priority {start_prio} trở lên để upload:")

    for item in selected:
        category = item["category"]
        item_name = item["name"]
        prio = item["prio"]

        file_path = find_video_main_branch(category, VIDEO_FOLDER)
        if file_path:
            print(f"🎬 Dùng video NHÁNH CHÍNH: {os.path.basename(file_path)}")
        else:
            file_path = find_video_fallback(category, item_name, FALLBACK_VIDEO_FOLDER)
            if file_path:
                print(f"🎬 Dùng video NHÁNH PHỤ: {os.path.basename(file_path)}")
            else:
                print(f"⚠️ BỎ QUA: Không tìm được video cho {category} | {item_name}")
                continue

        title = generate_title(category, item_name)
        description = generate_description(category, item_name, DATE, CHANNEL_NAME)
        tags = [category, item_name]

        try:
            vid, youtube = upload_video(file_path, title, description, tags)
            upload_thumbnail(youtube, vid, category, item_name)
        except Exception as e:
            print("❌ Upload lỗi:", repr(e))
            continue

        key = make_key(category, item_name, prio)
        uploaded.add(key)
        save_uploaded(uploaded)

        if use_schedule:
            now = datetime.datetime.now().astimezone()
            while schedule_time is not None and schedule_time <= now:
                schedule_time = schedule_time + datetime.timedelta(hours=1)
                if schedule_time.hour > 22:
                    schedule_time = (schedule_time + datetime.timedelta(days=1)).replace(hour=7)

            print(f"🕒 Đặt lịch video này đăng lúc: {schedule_time.strftime('%d/%m %H:%M')}")
            schedule_video(youtube, vid, schedule_time)

            schedule_time = schedule_time + datetime.timedelta(hours=1)
            if schedule_time.hour > 22:
                schedule_time = (schedule_time + datetime.timedelta(days=1)).replace(hour=7)

    print("\n🎯 DONE!")
    print(f"🔢 Tổng đã upload: {len(uploaded)}")


if __name__ == "__main__":
    main()
