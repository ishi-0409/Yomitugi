# 本の一覧の正本（books.csv）を読み込み、取り込める形に整えて検証する

import csv
from datetime import date

WORK_TYPES = {"literature", "philosophy", "thought", "social_science", "essay"}

REQUIRED_COLUMNS = ["id", "タイトル", "著者", "ジャンル", "作品種別", "キーワード"]

# 無くてもよい列。書いてあれば、Google Books の紹介文より優先して使う
DESCRIPTION_COLUMN = "紹介文"

# 無くてもよい列。作品が原語で最初に発表された年（連載は連載開始の年）。紀元前は扱わない
FIRST_PUBLISHED_YEAR_COLUMN = "初出年"


class BookCsvError(Exception):
    """CSV の中身に、取り込みを止めるべき誤りがあることを表す例外。"""


def split_keywords(raw: str) -> list[str]:
    """
    キーワード欄の文字列を、1語ずつのリストに分ける。

    「,」と「、」のどちらで区切っても受け付け、前後の空白と空の語は捨てる。
    """
    return [k.strip() for k in raw.replace("、", ",").split(",") if k.strip()]


def parse_first_published_year(raw: str) -> int | None:
    """
    初出年の欄の文字列を、西暦の年の整数にする。

    古典は紀元1世紀の作品もあるので桁数は決めず、1〜今年までの半角数字だけを受け付ける。
    数字でないもの・全角数字・0以下・未来の年は誤りとして None を返す。
    """
    if not (raw.isascii() and raw.isdigit()):
        return None
    year = int(raw)
    return year if 1 <= year <= date.today().year else None


def read_books_csv(csv_path: str) -> list[dict]:
    """
    books.csv を読み、1冊ずつの辞書のリストを返す。

    戻り値の各辞書は id, title, author, genre_name, work_type, ideology_keywords を持つ。
    「紹介文」列に文が書いてある本だけ、author_message も持つ（手で書いた紹介文として
    Google Books の値より優先するため。列そのものが無い CSV も受け付ける）。
    「初出年」列に年が書いてある本だけ、first_published_year（整数）も持つ。
    誤りが1つでもあれば、DB を中途半端に書き換えないよう、全部の誤りをまとめて
    BookCsvError で知らせる（列の不足、id・書名の空欄、id の重複、作品種別の誤り、
    初出年の誤り）。
    """
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise BookCsvError(f"列が足りません: {', '.join(missing)}")
        rows = list(reader)

    books, errors, seen_ids = [], [], set()
    for line_no, row in enumerate(rows, start=2):
        book_id = row["id"].strip()
        title = row["タイトル"].strip()
        work_type = row["作品種別"].strip()

        if not book_id:
            errors.append(f"{line_no}行目: id が空です")
        elif book_id in seen_ids:
            errors.append(f"{line_no}行目: id「{book_id}」が重複しています")
        if not title:
            errors.append(f"{line_no}行目: タイトルが空です")
        if work_type not in WORK_TYPES:
            errors.append(f"{line_no}行目: 作品種別「{work_type}」は使えません")
        seen_ids.add(book_id)

        book = {
            "id": book_id,
            "title": title,
            "author": row["著者"].strip(),
            "genre_name": row["ジャンル"].strip(),
            "work_type": work_type,
            "ideology_keywords": split_keywords(row["キーワード"]),
        }
        description = (row.get(DESCRIPTION_COLUMN) or "").strip()
        if description:
            book["author_message"] = description

        raw_year = (row.get(FIRST_PUBLISHED_YEAR_COLUMN) or "").strip()
        if raw_year:
            year = parse_first_published_year(raw_year)
            if year is None:
                errors.append(f"{line_no}行目: 初出年「{raw_year}」は西暦の年を数字で書いてください（例: 1866）")
            else:
                book["first_published_year"] = year
        books.append(book)

    if errors:
        raise BookCsvError("\n".join(errors))
    return books
