import json
import os
from unidecode import unidecode
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(BASE_DIR, "..", "items.json")
THUMBNAIL_FOLDER = os.path.join(BASE_DIR, "thumbnail")

os.makedirs(THUMBNAIL_FOLDER, exist_ok=True)

print("▶ Đang đọc items.json ...")

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

count_new = 0
count_skip = 0

for category, items in data.items():
    for item in items:
        name = category + item["name"]
        name = unidecode(name)
        name = "".join(c for c in name if c.isalnum())
        filename = f"{name}.jpg"
        path = os.path.join(THUMBNAIL_FOLDER, filename)

        if os.path.exists(path):
            print(f"⏭ Bỏ qua (đã có): {filename}")
            count_skip += 1
            continue

        img = Image.new("RGB", (1280, 720), color=(100, 100, 100))
        img.save(path)

        print(f"📌 Tạo thumbnail: {filename}")
        count_new += 1

print("\n✅ HOÀN TẤT")
print(f"📊 Tạo mới: {count_new}")
print(f"📊 Bỏ qua: {count_skip}")
