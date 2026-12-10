# editions.csv の出版版を DynamoDB に取り込む管理者用ツール（既定では書き込まずに差分だけ表示する）
#
# 使い方:
#   python backend/import_editions_csv.py             # 何がどう変わるかを表示するだけ
#   python backend/import_editions_csv.py --apply     # 表示のあと、確認して書き込む
#   python backend/import_editions_csv.py --no-google # Google Books を使わずに比べる

import os
import sys
import argparse
import boto3
from dotenv import load_dotenv

from book_csv_reader import read_books_csv, BookCsvError
from edition_csv_reader import read_editions_csv, EditionCsvError
from edition_import_plan import build_edition_import_plan
from google_books_isbn_lookup import fetch_cover_by_isbn
from import_books_csv import scan_all_items

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(BACKEND_DIR, "editions.csv")
BOOKS_CSV = os.path.join(BACKEND_DIR, "books.csv")


def describe_edition(edition: dict) -> str:
    """一覧表示用に、1版を「出版社 / 訳者 / 刊行年 / ISBN / 表紙の有無」の1行にする。"""
    parts = [
        edition.get("publisher", "出版社なし"),
        edition.get("translator", "訳者なし"),
        str(edition.get("publication_year", "刊行年なし")),
        edition.get("isbn", "ISBNなし"),
        "表紙あり" if edition.get("cover_image_url") else "表紙なし",
    ]
    return " / ".join(parts)


def describe_value(field: str, value) -> str:
    """差分の表示用に、値を短い文字列にする。URL は長いので、あるかないかだけにする。"""
    if field in ("cover_image_url", "preview_url"):
        return "あり" if value else "（空）"
    return str(value or "（空）")


def print_plan(plan: dict) -> None:
    """取り込みの計画（新規・更新・変更なし・CSVに無い版）を人が読める形で表示する。"""
    print(f"\n■ 新しく足す版: {len(plan['new'])}件")
    for item in plan["new"]:
        print(f"  + {item['id']}（作品 {item['work_id']}） {describe_edition(item)}")

    print(f"\n■ 内容が変わる版: {len(plan['updated'])}件")
    for before, after, changes in plan["updated"]:
        print(f"  ~ {after['id']}（作品 {after['work_id']}）")
        for field in changes:
            print(f"      {field}: {describe_value(field, before.get(field))} → {describe_value(field, after.get(field))}")

    print(f"\n■ 変わらない版: {len(plan['unchanged'])}件")

    print(f"\n■ DB にあって CSV に無い版（消さずに残します）: {len(plan['db_only'])}件")
    for item in plan["db_only"]:
        print(f"  ? {item['id']}（作品 {item.get('work_id', '')}）")


def write_plan(table, plan: dict) -> int:
    """計画のうち、新規と更新の版だけを DB に書き込み、書き込んだ件数を返す。"""
    items = plan["new"] + [after for _, after, _ in plan["updated"]]
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    return len(items)


def main() -> int:
    """
    books.csv で作品 id を確かめながら editions.csv を読み、表紙の無い版は ISBN で
    Google Books から表紙を補って、今の DB と比べた計画を表示する。--apply のときだけ、「yes」と入力されたら書き込む。CSV に誤りがあれば何もせずに終わる。
    戻り値は終了コード（0 は正常）。
    """
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    load_dotenv()

    parser = argparse.ArgumentParser(description="editions.csv の出版版を DynamoDB に取り込む")
    parser.add_argument("csv_file", nargs="?", default=DEFAULT_CSV, help="CSV のパス（既定: backend/editions.csv）")
    parser.add_argument("--apply", action="store_true", help="差分を表示したあと、確認して DB に書き込む")
    parser.add_argument("--no-google", action="store_true", help="Google Books を使わず、表紙は今の DB の値のままにする")
    args = parser.parse_args()

    try:
        work_ids = {book["id"] for book in read_books_csv(BOOKS_CSV)}
        csv_editions = read_editions_csv(args.csv_file, work_ids)
    except (OSError, BookCsvError, EditionCsvError) as e:
        print(f"❌ CSV を読めませんでした。DB には何もしていません。\n{e}")
        return 1

    table = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION", "ap-northeast-1")).Table(
        os.getenv("EDITIONS_TABLE_NAME", "library-editions"))
    existing_items = scan_all_items(table)
    print(f"CSV: {len(csv_editions)}件 / 今の DB: {len(existing_items)}件")

    api_key = os.getenv("GOOGLE_BOOKS_API_KEY")
    if args.no_google:
        fetch = lambda edition: None
    else:
        print("表紙の無い版を、ISBN で Google Books から探しています...")
        fetch = lambda edition: fetch_cover_by_isbn(edition["isbn"], api_key)

    plan = build_edition_import_plan(csv_editions, existing_items, fetch)
    print_plan(plan)

    if not args.apply:
        print("\n（確認だけです。DB には書き込んでいません。書き込むには --apply を付けてください）")
        return 0
    if not plan["new"] and not plan["updated"]:
        print("\n書き込む変更はありません。")
        return 0

    answer = input(f"\n{len(plan['new'])}件を追加し、{len(plan['updated'])}件を更新します。よければ yes と入力してください: ")
    if answer.strip() != "yes":
        print("書き込みをやめました。")
        return 0
    count = write_plan(table, plan)
    print(f"🎉 {count}件を書き込みました。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
