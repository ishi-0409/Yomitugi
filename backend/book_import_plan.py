# CSV の本と今の DB の本を突き合わせ、何をどう書き換えるかの計画を作る

from matching import GENRE_COLORS

DEFAULT_COLOR = "#7C3AED"

# CSV にだけある、空欄でもよい項目。CSV で空欄にしたら DB からも消す（CSV を正とするため）
CSV_OPTIONAL_FIELDS = ["first_published_year"]

# 差分を表示するときに比べる項目（表示の順番もこの順）
COMPARED_FIELDS = [
    "title", "author", "genre_name", "color_code", "work_type", "first_published_year",
    "ideology_keywords", "author_message", "cover_image_url", "preview_url",
]


def merge_book(csv_book: dict, existing: dict | None) -> dict:
    """
    1冊分の、DB に書き込む最終的な内容を作る。

    - 書名・著者・ジャンル・作品種別・キーワード・初出年・紹介文は CSV の値を正とする。
      初出年は CSV で空欄なら、DB にあっても消す。
    - 紹介文は管理者が CSV に書いたものだけを使う。CSV で空欄なら今の DB の値を残し、
      それも無ければ仮の一文を入れる。外部APIの説明文（Google Books の description など）は
      出版社などの著作物なので、保存しない（REQUIREMENTS.md U-20）。
    - 表紙・プレビューなど CSV に無い項目が DB にあれば、そのまま残す。
      作品そのものの表紙は画面に出さず、表紙は ISBN で引いた版のものだけを使う（#34）。
    """
    item = dict(existing or {})
    for field in CSV_OPTIONAL_FIELDS:
        if field not in csv_book:
            item.pop(field, None)
    item.update(csv_book)
    item["color_code"] = GENRE_COLORS.get(csv_book["genre_name"], DEFAULT_COLOR)
    if not item.get("author_message"):
        item["author_message"] = f"『{csv_book['title']}』の古典名著。"
    return item


def changed_fields(before: dict, after: dict) -> list[str]:
    """書き込み前後で値が変わる項目の名前を、COMPARED_FIELDS の順で返す。"""
    return [f for f in COMPARED_FIELDS if before.get(f) != after.get(f)]


def build_import_plan(csv_books: list[dict], existing_items: list[dict]) -> dict:
    """
    取り込みの計画を作る。DB には書き込まない。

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
        merged = merge_book(csv_book, existing)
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
