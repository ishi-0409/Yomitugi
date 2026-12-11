# 日本語の出版版を DynamoDB の版の表から取り出し、API で返す形に整える機能
# （本の詳細ページの版の比較表と、検索結果の一覧に出す代表の版で使う）

import os
import boto3
from boto3.dynamodb.conditions import Key

AWS_REGION = os.getenv("AWS_REGION", "ap-northeast-1")
EDITIONS_TABLE_NAME = os.getenv("EDITIONS_TABLE_NAME", "library-editions")

# 作品 id で版を引くための索引の名前（terraform/dynamodb.tf と同じ）
WORK_ID_INDEX = "work_id-index"


def get_editions_table():
    """版の表（library-editions）を返す。"""
    return boto3.resource("dynamodb", region_name=AWS_REGION).Table(EDITIONS_TABLE_NAME)


def edition_sort_key(item: dict) -> tuple[bool, int]:
    """
    版を並べるときの順番を返す。

    編集者が「定番」に選んだ版を先頭にし、詳しくない人がまず目にするようにする。
    それ以外は editions.csv の id（ed_1, ed_2, …）の番号順で、編集者が CSV に書いた順に並ぶ。
    """
    number = item.get("id", "").removeprefix("ed_")
    return (not item.get("is_standard", False), int(number) if number.isdigit() else 0)


def to_public_edition(item: dict) -> dict:
    """
    DB の版1件を、API で返す形に整える。

    刊行年は DynamoDB から Decimal で返るので整数にし、無い版は None にする。
    巻数（何冊に分かれているか）も整数にし、無い版は1冊の版として 1 にする。
    定番かどうかは、定番に選ばれていない版では False にする。
    文字の項目は、無ければ空文字にそろえる。
    """
    year = item.get("publication_year")
    volumes = item.get("volume_count")
    return {
        "id":               item.get("id", ""),
        "isbn":             item.get("isbn", ""),
        "japanese_title":   item.get("japanese_title", ""),
        "publisher":        item.get("publisher", ""),
        "translator":       item.get("translator", ""),
        "publication_year": int(year) if year is not None else None,
        "volume_count":     int(volumes) if volumes is not None else 1,
        "is_standard":      bool(item.get("is_standard", False)),
        "standard_reason":  item.get("standard_reason", ""),
        "cover_image_url":  item.get("cover_image_url", ""),
        "preview_url":      item.get("preview_url", ""),
        "cover_source":     item.get("cover_source", ""),
    }


def get_editions_for_work(work_id: str) -> list[dict]:
    """
    作品 id を指定して、その作品の出版版を API で返す形のリストにして返す。

    Args:
        work_id: 作品（本）の id（例: "book_3"）。

    Returns:
        出版版の辞書のリスト（editions.csv に書いた順）。版が登録されていない作品は空のリスト。
        DB の読み取りに失敗したときも、作品の詳細は出せるよう例外にせず空のリストを返す。
    """
    try:
        table = get_editions_table()
        items, kwargs = [], {"IndexName": WORK_ID_INDEX, "KeyConditionExpression": Key("work_id").eq(work_id)}
        while True:
            res = table.query(**kwargs)
            items.extend(res.get("Items", []))
            if "LastEvaluatedKey" not in res:
                break
            kwargs["ExclusiveStartKey"] = res["LastEvaluatedKey"]
    except Exception as e:  # 版の表が読めなくても、本の詳細ページは表示させたい
        print(f"出版版の取得に失敗しました（{work_id}）: {e}")
        return []
    return [to_public_edition(item) for item in sorted(items, key=edition_sort_key)]


def get_representative_editions() -> dict[str, dict]:
    """
    検索結果の一覧に出すため、作品ごとの代表の版と版の数を、版の表を1回読むだけでまとめて返す。

    代表の版は edition_sort_key で並べた先頭の版で、定番の版があればそれ、無ければ
    editions.csv で最初に書いた版になる。検索のたびに作品ごとに問い合わせると遅くなるので、
    表全体を1回で読む（版は作品より少なく、全部読んでも軽い）。

    Returns:
        作品 id → {"edition": 代表の版（API で返す形）, "count": その作品の版の数} の辞書。
        版の無い作品は含まない。DB の読み取りに失敗したときは、検索結果は出せるよう
        例外にせず空の辞書を返す（そのときは一覧に作品の表紙を出す）。
    """
    try:
        table = get_editions_table()
        items, kwargs = [], {}
        while True:
            res = table.scan(**kwargs)
            items.extend(res.get("Items", []))
            if "LastEvaluatedKey" not in res:
                break
            kwargs["ExclusiveStartKey"] = res["LastEvaluatedKey"]
    except Exception as e:  # 版の表が読めなくても、検索結果は表示させたい
        print(f"代表の版の取得に失敗しました: {e}")
        return {}

    by_work: dict[str, list[dict]] = {}
    for item in items:
        by_work.setdefault(item.get("work_id", ""), []).append(item)
    return {
        work_id: {"edition": to_public_edition(min(work_items, key=edition_sort_key)), "count": len(work_items)}
        for work_id, work_items in by_work.items()
        if work_id
    }
