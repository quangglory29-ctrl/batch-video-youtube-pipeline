import re
import json


def parse_items(file_path):
    categories = {}
    current_category = None

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            category_match = re.match(r"\((.*?)\)", line)
            if category_match:
                current_category = category_match.group(1).title()
                categories[current_category] = []
                continue

            if current_category is not None:
                parts = line.split(maxsplit=2)
                item_name = parts[2] if len(parts) >= 3 else line
                categories[current_category].append(item_name)

    return categories


def convert_to_priority_format(data):
    formatted = {}
    for category, items in data.items():
        formatted[category] = [{"name": item, "prio": 1} for item in items]
    return formatted


if __name__ == "__main__":
    data = parse_items("items.txt")
    formatted_data = convert_to_priority_format(data)
    print(json.dumps(formatted_data, ensure_ascii=False, indent=4))

    with open("items.json", "w", encoding="utf-8") as f:
        json.dump(formatted_data, f, ensure_ascii=False, indent=4)

    print("\n✔️ Đã ghi dữ liệu vào items.json")
