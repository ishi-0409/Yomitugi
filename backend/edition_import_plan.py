# CSV の出版版と今の DB の出版版を突き合わせ、何をどう書き換えるかの計画を作る

# 差分を表示するときに比べる項目（表示の順番もこの順）
COMPARED_FIELDS = [
    "work_id", "isbn", "japanese_title", "publisher", "translator", "publication_year",
]


def merge_edition(csv_edition: dict, existing: dict | None) -> dict:
    """
    1版分の、DB に書き込む最終的な内容を作る。

    CSV にある項目は CSV の値を正とする。CSV で空欄にした項目は DB からも消す
    （書き間違えた訳者などを CSV で消せるようにするため）。
    COMPARED_FIELDS 以外で DB にだけある項目（後で API から取る表紙など）はそのまま残す。
    """
    item = {k: v for k, v in (existing or {}).items() if k not in COMPARED_FIELDS}
    item.update(csv_edition)
    return item


def changed_fields(before: dict, after: dict) -> list[str]:
    """書き込み前後で値が変わる項目の名前を、COMPARED_FIELDS の順で返す。"""
    return [f for f in COMPARED_FIELDS if before.get(f) != after.get(f)]


def build_edition_import_plan(csv_editions: list[dict], existing_items: list[dict]) -> dict:
    """
    出版版の取り込み計画を作る。DB には書き込まない。

    戻り値の辞書：
      - "new":       新しく足す版 [(書き込む内容)]
      - "updated":   内容が変わる版 [(今の内容, 書き込む内容, 変わる項目名のリスト)]
      - "unchanged": 変わらない版の id のリスト
      - "db_only":   DB にあって CSV に無い版（消さずに残す）のリスト
    """
    existing_by_id = {item["id"]: item for item in existing_items}
    csv_ids = {e["id"] for e in csv_editions}
    plan = {"new": [], "updated": [], "unchanged": [], "db_only": []}

    for csv_edition in csv_editions:
        existing = existing_by_id.get(csv_edition["id"])
        merged = merge_edition(csv_edition, existing)
        if existing is None:
            plan["new"].append(merged)
            continue
        changes = changed_fields(existing, merged)
        if changes:
            plan["updated"].append((existing, merged, changes))
        else:
            plan["unchanged"].append(csv_edition["id"])

    plan["db_only"] = [item for item in existing_items if item["id"] not in csv_ids]
    return plan
