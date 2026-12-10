# CSV の本と今の DB の本を突き合わせ、何をどう書き換えるかの計画を作る

from matching import GENRE_COLORS

DEFAULT_COLOR = "#7C3AED"

# Google Books から取る補足情報。CSV には無いので、取れなかったら今の DB の値を残す
SUPPLEMENT_FIELDS = ["cover_image_url", "preview_url", "author_message"]

# CSV にだけある、空欄でもよい項目。CSV で空欄にしたら DB からも消す（CSV を正とするため）
CSV_OPTIONAL_FIELDS = ["first_published_year"]

# 差分を表示するときに比べる項目（表示の順番もこの順）
COMPARED_FIELDS = [
    "title", "author", "genre_name", "color_code", "work_type", "first_published_year",
    "ideology_keywords", "author_message", "cover_image_url", "preview_url",
]


def merge_book(csv_book: dict, existing: dict | None, supplement: dict) -> dict:
    """
    1冊分の、DB に書き込む最終的な内容を作る。

    - 書名・著者・ジャンル・作品種別・キーワード・初出年は CSV の値を正とする。
      初出年は CSV で空欄なら、DB にあっても消す。
    - 表紙・プレビュー・紹介文は、今の DB に値があればそれを残し、空のときだけ
      Google Books の値で埋める。Google は検索のたびに別の版を返すことがあり、
      確かめた表紙が知らない版に入れ替わるのを防ぐため。
    - ただし紹介文は、旧ツールが途中で切ったもの（末尾が「...」）と仮の一文なら、
      Google の全文に置き換える。どこにも無ければ仮の一文を入れる。
    - CSV の「紹介文」列に文が書いてあれば、上のルールより優先してそれを使う
      （Google が販売用の文章や別の本の紹介を返す場合に、手で直せるようにするため）。
    - CSV にも Google にも無い項目が DB にあれば、そのまま残す。
    """
    item = dict(existing or {})
    for field in CSV_OPTIONAL_FIELDS:
        if field not in csv_book:
            item.pop(field, None)
    item.update(csv_book)
    item["color_code"] = GENRE_COLORS.get(csv_book["genre_name"], DEFAULT_COLOR)

    placeholder = f"『{csv_book['title']}』の古典名著。"
    for field in SUPPLEMENT_FIELDS:
        if field in csv_book:
            continue
        current = item.get(field) or ""
        if field == "author_message" and is_replaceable_message(current, placeholder):
            current = ""
        item[field] = current or supplement.get(field) or ""
    if not item["author_message"]:
        item["author_message"] = existing_message_or(existing, placeholder)
    return item


def is_replaceable_message(message: str, placeholder: str) -> bool:
    """紹介文が、置き換えてよいもの（旧ツールが100字で切ったもの・仮の一文）かを判定する。"""
    return message.endswith("...") or message == placeholder


def existing_message_or(existing: dict | None, placeholder: str) -> str:
    """
    Google から全文が取れなかったときの紹介文を決める。

    今の DB に切れた紹介文でもあればそれを残し（何もないよりよいため）、
    無ければ仮の一文を返す。
    """
    return (existing or {}).get("author_message") or placeholder


def changed_fields(before: dict, after: dict) -> list[str]:
    """書き込み前後で値が変わる項目の名前を、COMPARED_FIELDS の順で返す。"""
    return [f for f in COMPARED_FIELDS if before.get(f) != after.get(f)]


def build_import_plan(csv_books: list[dict], existing_items: list[dict], fetch_supplement) -> dict:
    """
    取り込みの計画を作る。DB には書き込まない。

    fetch_supplement(csv_book) は、その本の補足情報（SUPPLEMENT_FIELDS の辞書）を返す関数。
    戻り値の辞書：
      - "new":       新しく足す本 [(書き込む内容)]
      - "updated":   内容が変わる本 [(今の内容, 書き込む内容, 変わる項目名のリスト)]
      - "unchanged": 変わらない本の id のリスト
      - "db_only":   DB にあって CSV に無い本（消さずに残す）のリスト
    """
    existing_by_id = {item["id"]: item for item in existing_items}
    csv_ids = {b["id"] for b in csv_books}
    plan = {"new": [], "updated": [], "unchanged": [], "db_only": []}

    for csv_book in csv_books:
        existing = existing_by_id.get(csv_book["id"])
        merged = merge_book(csv_book, existing, fetch_supplement(csv_book))
        if existing is None:
            plan["new"].append(merged)
            continue
        changes = changed_fields(existing, merged)
        if changes:
            plan["updated"].append((existing, merged, changes))
        else:
            plan["unchanged"].append(csv_book["id"])

    plan["db_only"] = [item for item in existing_items if item["id"] not in csv_ids]
    return plan
