# CSV の出版版と今の DB の出版版を突き合わせ、何をどう書き換えるかの計画を作る

# CSV の値を正とする項目
CSV_FIELDS = [
    "work_id", "isbn", "japanese_title", "publisher", "translator", "publication_year",
    "volume_count", "is_standard", "standard_reason",
]

# CSV には無く、ISBN から外部の API で補う項目（表紙・Google ブックスのページ・表紙の取得元）
SUPPLEMENT_FIELDS = ["cover_image_url", "preview_url", "cover_source"]

# 差分を表示するときに比べる項目（表示の順番もこの順）
COMPARED_FIELDS = CSV_FIELDS + SUPPLEMENT_FIELDS


def needs_supplement(csv_edition: dict, existing: dict | None) -> bool:
    """
    この版の表紙などを、外部の API から取り直す必要があるかを返す。

    ISBN が無い版は引きようがないので取らない。DB にすでに表紙があり ISBN も
    変わっていなければ取らない（確かめた表紙が、API の都合で入れ替わるのを防ぐため）。
    表紙がまだ無い版と、ISBN が変わった版（前の表紙は別の版のもの）は取る。
    """
    if not csv_edition.get("isbn"):
        return False
    if existing is None or existing.get("isbn") != csv_edition["isbn"]:
        return True
    return not existing.get("cover_image_url")


def merge_edition(csv_edition: dict, existing: dict | None, supplement: dict | None) -> dict:
    """
    1版分の、DB に書き込む最終的な内容を作る。

    Args:
        csv_edition: CSV から読んだ1版。CSV にある項目は CSV の値を正とし、CSV で空欄に
            した項目は DB からも消す（書き間違えた訳者などを CSV で消せるようにするため）。
        existing: 今の DB にある同じ id の版（無ければ None）。
        supplement: 外部の API から取った SUPPLEMENT_FIELDS の辞書。取り直さなかったときは None で、
            そのときは今の DB の表紙などをそのまま残す。

    Returns:
        DB に書き込む辞書。表紙などは、取り直したときは supplement の値（取れなければ空文字）、
        取り直さなかったときは今の DB の値になる。ISBN が無くなった版は表紙なども空にする。
    """
    item = {k: v for k, v in (existing or {}).items() if k not in CSV_FIELDS}
    item.update(csv_edition)
    if supplement is not None:
        for field in SUPPLEMENT_FIELDS:
            item[field] = supplement.get(field, "")
    elif not csv_edition.get("isbn"):
        for field in SUPPLEMENT_FIELDS:
            item[field] = ""
    return item


def changed_fields(before: dict, after: dict) -> list[str]:
    """書き込み前後で値が変わる項目の名前を、COMPARED_FIELDS の順で返す（無い項目と空文字は同じとみなす）。"""
    return [f for f in COMPARED_FIELDS if (before.get(f) or "") != (after.get(f) or "")]


def build_edition_import_plan(csv_editions: list[dict], existing_items: list[dict], fetch_supplement) -> dict:
    """
    出版版の取り込み計画を作る。DB には書き込まない。

    fetch_supplement(csv_edition) は、その版の SUPPLEMENT_FIELDS の辞書を返す関数。
    needs_supplement が True の版でだけ呼ぶ（外部の API への問い合わせを減らすため）。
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
        supplement = fetch_supplement(csv_edition) if needs_supplement(csv_edition, existing) else None
        merged = merge_edition(csv_edition, existing, supplement)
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
