# books.csv の本を DynamoDB に取り込む管理者用ツール（既定では書き込まずに差分だけ表示する）
#
# 使い方:
#   python backend/import_books_csv.py                 # 何がどう変わるかを表示するだけ
#   python backend/import_books_csv.py --apply         # 表示のあと、確認して書き込む
#   python backend/import_books_csv.py --no-google     # Google Books を使わずに比べる

import os
import sys
import argparse
import boto3
from dotenv import load_dotenv

from book_csv_reader import read_books_csv, BookCsvError
from book_import_plan import build_import_plan
from google_books_lookup import fetch_google_book_info
from keyword_readings import keywords_missing_reading

DEFAULT_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "books.csv")


def scan_all_items(table) -> list[dict]:
    """テーブルの全件を、ページを追って読み出す（読み取りだけ）。"""
    items, kwargs = [], {}
    while True:
        res = table.scan(**kwargs)
        items.extend(res.get("Items", []))
        if "LastEvaluatedKey" not in res:
            return items
        kwargs["ExclusiveStartKey"] = res["LastEvaluatedKey"]


def describe_value(field: str, value) -> str:
    """差分の表示用に、値を短い文字列にする。紹介文は長いので文字数だけにする。"""
    if field == "author_message":
        return f"{len(value or '')}字"
    if isinstance(value, list):
        return ",".join(value)
    return str(value or "（空）")


def print_plan(plan: dict) -> None:
    """取り込みの計画（新規・更新・変更なし・CSVに無い本）を人が読める形で表示する。"""
    print(f"\n■ 新しく足す本: {len(plan['new'])}冊")
    for item in plan["new"]:
        cover = "表紙あり" if item["cover_image_url"] else "表紙なし"
        print(f"  + {item['id']} 『{item['title']}』 {item['work_type']} / {cover} / 紹介文 {len(item['author_message'])}字")

    print(f"\n■ 内容が変わる本: {len(plan['updated'])}冊")
    for before, after, changes in plan["updated"]:
        print(f"  ~ {after['id']} 『{after['title']}』")
        for field in changes:
            print(f"      {field}: {describe_value(field, before.get(field))} → {describe_value(field, after.get(field))}")

    print(f"\n■ 変わらない本: {len(plan['unchanged'])}冊")

    print(f"\n■ DB にあって CSV に無い本（消さずに残します）: {len(plan['db_only'])}冊")
    for item in plan["db_only"]:
        print(f"  ? {item['id']} 『{item.get('title', '')}』")


def write_plan(table, plan: dict) -> int:
    """計画のうち、新規と更新の本だけを DB に書き込み、書き込んだ冊数を返す。"""
    items = plan["new"] + [after for _, after, _ in plan["updated"]]
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    return len(items)


def main() -> int:
    """
    CSV を読み、今の DB と比べた計画を表示する。--apply のときだけ、
    「yes」と入力されたら書き込む。CSV に誤りがあれば何もせずに終わる。
    キーワードに読み（keyword_readings.py）の無いものがあれば、書き込みは止めずに知らせる。
    戻り値は終了コード（0 は正常）。
    """
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    load_dotenv()

    parser = argparse.ArgumentParser(description="books.csv の本を DynamoDB に取り込む")
    parser.add_argument("csv_file", nargs="?", default=DEFAULT_CSV, help="CSV のパス（既定: backend/books.csv）")
    parser.add_argument("--apply", action="store_true", help="差分を表示したあと、確認して DB に書き込む")
    parser.add_argument("--no-google", action="store_true", help="Google Books を使わず、表紙・紹介文は今の DB の値のままにする")
    args = parser.parse_args()

    try:
        csv_books = read_books_csv(args.csv_file)
    except (OSError, BookCsvError) as e:
        print(f"❌ CSV を読めませんでした。DB には何もしていません。\n{e}")
        return 1

    table = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION", "ap-northeast-1")).Table(
        os.getenv("TABLE_NAME", "library-books"))
    existing_items = scan_all_items(table)
    print(f"CSV: {len(csv_books)}冊 / 今の DB: {len(existing_items)}冊")

    # ひらがなで検索しても当たるよう、キーワードの読みを keyword_readings.py に足し忘れていないか知らせる（#15）
    missing = keywords_missing_reading(kw for book in csv_books for kw in book["ideology_keywords"])
    if missing:
        print(f"⚠️ 読みが無いキーワードがあります（ひらがなで検索しても当たりません）。keyword_readings.py に足してください: {'、'.join(missing)}")

    api_key = os.getenv("GOOGLE_BOOKS_API_KEY")
    if args.no_google:
        fetch = lambda book: {}
    else:
        print("Google Books から表紙と紹介文を取得しています...")
        fetch = lambda book: fetch_google_book_info(book["title"], book["author"], api_key)

    plan = build_import_plan(csv_books, existing_items, fetch)
    print_plan(plan)

    if not args.apply:
        print("\n（確認だけです。DB には書き込んでいません。書き込むには --apply を付けてください）")
        return 0
    if not plan["new"] and not plan["updated"]:
        print("\n書き込む変更はありません。")
        return 0

    answer = input(f"\n{len(plan['new'])}冊を追加し、{len(plan['updated'])}冊を更新します。よければ yes と入力してください: ")
    if answer.strip() != "yes":
        print("書き込みをやめました。")
        return 0
    count = write_plan(table, plan)
    print(f"🎉 {count}冊を書き込みました。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
