# 作品 id から、その作品の日本語の出版版を DynamoDB の版の表から取り出す機能（本の詳細ページの版の比較表用）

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
