# editions.csv の各版について、大学図書館の所蔵数を CiNii Books から調べ、「定番」を選ぶ参考の表を出す管理者用ツール
#
# 定番は自動では決めず、この表を見て編集者が editions.csv の「定番」「定番の根拠」の列に書き込む。
# 画面を表示するたびには CiNii へ問い合わせない（REQUIREMENTS.md の EDITION.is_standard を参照）。
#
# 使い方（.env か環境変数に CINII_APP_ID を入れておく）:
#   python backend/cinii_owner_count_survey.py > docs/standard_edition_survey.md

import os
import sys
import csv
import json
import time
import urllib.parse
import urllib.request
from datetime import date

from dotenv import load_dotenv

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
EDITIONS_CSV = os.path.join(BACKEND_DIR, "editions.csv")
BOOKS_CSV = os.path.join(BACKEND_DIR, "books.csv")

CINII_BOOKS_SEARCH_URL = "https://ci.nii.ac.jp/books/opensearch/search"

# CiNii に短い時間で大量に問い合わせないよう、1件ごとに空ける秒数
REQUEST_INTERVAL_SECONDS = 1.0


class CiniiError(Exception):
    """CiNii Books への問い合わせに失敗したことを表す例外。"""


def fetch_owner_counts(isbn: str, app_id: str) -> list[int]:
    """
    ISBN で CiNii Books を検索し、見つかった書誌ごとの所蔵館数を返す。

    同じ ISBN に複数の書誌が付いていることがあるため、リストで返す（見つからなければ空）。
    上下巻などの版は editions.csv に第1巻の ISBN が入っているので、第1巻の所蔵館数になる。

    Raises:
        CiniiError: 通信に失敗したとき、または返ってきた中身が読めないとき。
    """
    query = urllib.parse.urlencode({"isbn": isbn, "format": "json", "appid": app_id})
    try:
        with urllib.request.urlopen(f"{CINII_BOOKS_SEARCH_URL}?{query}", timeout=30) as res:
            data = json.load(res)
    except (OSError, ValueError) as e:
        raise CiniiError(str(e)) from e

    counts = []
    for graph in data.get("@graph", []):
        for item in graph.get("items", []):
            raw = str(item.get("cinii:ownerCount", "")).strip()
            if raw.isdigit():
                counts.append(int(raw))
    return counts


def read_csv_rows(path: str) -> list[dict]:
    """BOM 付きの UTF-8 の CSV を読み、1行ずつの辞書のリストにする。"""
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def format_counts(counts: list[int] | None) -> str:
    """表に入れる所蔵館数の文字を作る。失敗は「取得失敗」、0件は「見つからず」、書誌が複数なら全部を並べる。"""
    if counts is None:
        return "取得失敗"
    if not counts:
        return "見つからず"
    return " / ".join(f"{c}館" for c in counts)


def main() -> int:
    """
    editions.csv の全部の版の所蔵館数を調べ、作品ごとの Markdown の表にして標準出力へ出す。
    途中の進み具合と失敗は標準エラーへ出すので、表だけをファイルへ保存できる。
    戻り値は終了コード（0 は正常、1 は CINII_APP_ID が無いとき）。
    """
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    load_dotenv()
    app_id = os.getenv("CINII_APP_ID")
    if not app_id:
        print("❌ CINII_APP_ID が設定されていません。.env か環境変数に入れてください。", file=sys.stderr)
        return 1

    titles = {row["id"]: f"{row['タイトル']}（{row['著者']}）" for row in read_csv_rows(BOOKS_CSV)}
    editions = read_csv_rows(EDITIONS_CSV)

    counts_by_id = {}
    for index, edition in enumerate(editions, start=1):
        isbn = edition["ISBN"].strip()
        if not isbn:
            continue
        print(f"[{index}/{len(editions)}] {edition['id']} {isbn}", file=sys.stderr)
        try:
            counts_by_id[edition["id"]] = fetch_owner_counts(isbn, app_id)
        except CiniiError as e:
            print(f"  取得に失敗しました: {e}", file=sys.stderr)
            counts_by_id[edition["id"]] = None
        time.sleep(REQUEST_INTERVAL_SECONDS)

    print("# 定番の版を選ぶための所蔵館数")
    print()
    print(f"CiNii Books の大学図書館の所蔵館数（`cinii:ownerCount`）。{date.today():%Y年%m月%d日}に調べた。")
    print("上下巻などの版は第1巻の数。古い版や研究向けの版ほど数が大きく出やすいので、数だけで決めない。")

    work_ids = list(dict.fromkeys(edition["作品id"] for edition in editions))
    for work_id in work_ids:
        print()
        print(f"## {titles.get(work_id, work_id)} `{work_id}`")
        print()
        print("| id | 出版社 | 訳者 | 刊行年 | ISBN | 所蔵館数 |")
        print("|---|---|---|---|---|---|")
        for edition in editions:
            if edition["作品id"] != work_id:
                continue
            counts = counts_by_id.get(edition["id"]) if edition["ISBN"].strip() else []
            print(f"| {edition['id']} | {edition['出版社']} | {edition['訳者'] or '—'} | "
                  f"{edition['刊行年'] or '—'} | {edition['ISBN'] or '—'} | {format_counts(counts)} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
