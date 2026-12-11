# 出版版の一覧の正本（editions.csv）を読み込み、取り込める形に整えて検証する

import csv

from isbn_normalizer import normalize_isbn, IsbnError

REQUIRED_COLUMNS = ["id", "作品id", "ISBN", "書名", "出版社", "訳者", "刊行年", "巻数", "定番", "定番の根拠"]

# 「定番」の列で、定番の版を表す印（変換で出やすい2種類の丸を受け付ける）
STANDARD_MARKS = {"○", "◯"}

# CSV の列名 → DB の項目名。空欄の列は DB に書かない（その項目を持たない版にする）
TEXT_COLUMNS = {
    "書名": "japanese_title",
    "出版社": "publisher",
    "訳者": "translator",
}


class EditionCsvError(Exception):
    """CSV の中身に、取り込みを止めるべき誤りがあることを表す例外。"""


def read_standard_columns(row: dict, line_no: int, edition: dict, standard_line_by_work: dict) -> list[str]:
    """
    1行の「定番」「定番の根拠」の列を読み、定番の版なら edition に is_standard と standard_reason を足す。

    Args:
        row: CSV の1行。
        line_no: 誤りを知らせるための行番号。
        edition: その行から作っている版の辞書（定番なら書き足す）。
        standard_line_by_work: 作品 id → 定番の印が付いた最初の行番号。1作品に定番が
            2件以上あるのを見つけるため、この関数の中で書き足していく。

    Returns:
        見つかった誤りの文のリスト（誤りが無ければ空）。印が丸（○・◯）以外、定番なのに根拠が空、
        定番でないのに根拠がある、同じ作品に2件目の定番がある、のいずれかで誤りにする。
    """
    mark = row["定番"].strip()
    reason = row["定番の根拠"].strip()
    if not mark:
        return [f"{line_no}行目: 定番でない版に「定番の根拠」が書かれています"] if reason else []
    if mark not in STANDARD_MARKS:
        return [f"{line_no}行目: 定番の印「{mark}」は「○」で書いてください"]

    errors = []
    if not reason:
        errors.append(f"{line_no}行目: 定番の版には「定番の根拠」を書いてください")
    work_id = edition["work_id"]
    if work_id in standard_line_by_work:
        errors.append(f"{line_no}行目: 作品「{work_id}」の定番は {standard_line_by_work[work_id]}行目にもあります（1作品に1件まで）")
    standard_line_by_work.setdefault(work_id, line_no)
    edition["is_standard"] = True
    if reason:
        edition["standard_reason"] = reason
    return errors


def read_editions_csv(csv_path: str, work_ids: set[str]) -> list[dict]:
    """
    editions.csv を読み、1版ずつの辞書のリストを返す。

    Args:
        csv_path: editions.csv のパス。
        work_ids: books.csv にある作品 id の集合。どの作品の版かを指す「作品id」が
            実在するかを確かめるために使う。

    Returns:
        各辞書は id と work_id を必ず持ち、書いてある列だけ isbn（13桁にそろえたもの）、
        japanese_title, publisher, translator, publication_year（整数）、
        volume_count（何冊に分かれているか。整数）を持つ。編集者が定番に選んだ版は、
        is_standard（True）と standard_reason（選んだ根拠）も持つ。
        ISBN が無い古い版もあるため、id・作品id 以外の列は空欄を許す。巻数の空欄は1冊の版とみなす。

    Raises:
        EditionCsvError: 誤りが1つでもあるとき。DB を中途半端に書き換えないよう、
            全部の誤り（列の不足、id・作品id の空欄、id や ISBN の重複、存在しない作品id、
            ISBN の打ち間違い、刊行年・巻数の誤り、定番の印の誤り、根拠の無い定番、
            1作品に2件以上の定番）をまとめて知らせる。
    """
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise EditionCsvError(f"列が足りません: {', '.join(missing)}")
        rows = list(reader)

    editions, errors = [], []
    seen_ids, seen_isbns = set(), {}
    standard_line_by_work = {}
    for line_no, row in enumerate(rows, start=2):
        edition_id = row["id"].strip()
        work_id = row["作品id"].strip()

        if not edition_id:
            errors.append(f"{line_no}行目: id が空です")
        elif edition_id in seen_ids:
            errors.append(f"{line_no}行目: id「{edition_id}」が重複しています")
        seen_ids.add(edition_id)

        if not work_id:
            errors.append(f"{line_no}行目: 作品id が空です")
        elif work_id not in work_ids:
            errors.append(f"{line_no}行目: 作品id「{work_id}」は books.csv にありません")

        edition = {"id": edition_id, "work_id": work_id}

        raw_isbn = row["ISBN"].strip()
        if raw_isbn:
            try:
                isbn = normalize_isbn(raw_isbn)
            except IsbnError as e:
                errors.append(f"{line_no}行目: {e}")
            else:
                if isbn in seen_isbns:
                    errors.append(f"{line_no}行目: ISBN「{raw_isbn}」は {seen_isbns[isbn]}行目と同じです")
                seen_isbns.setdefault(isbn, line_no)
                edition["isbn"] = isbn

        for column, field in TEXT_COLUMNS.items():
            value = row[column].strip()
            if value:
                edition[field] = value

        raw_year = row["刊行年"].strip()
        if raw_year:
            if raw_year.isdigit() and len(raw_year) == 4:
                edition["publication_year"] = int(raw_year)
            else:
                errors.append(f"{line_no}行目: 刊行年「{raw_year}」は西暦4桁の数字で書いてください")

        raw_volumes = row["巻数"].strip()
        if raw_volumes:
            if raw_volumes.isdigit() and int(raw_volumes) >= 1:
                edition["volume_count"] = int(raw_volumes)
            else:
                errors.append(f"{line_no}行目: 巻数「{raw_volumes}」は1以上の整数で書いてください")

        errors.extend(read_standard_columns(row, line_no, edition, standard_line_by_work))

        editions.append(edition)

    if errors:
        raise EditionCsvError("\n".join(errors))
    return editions
