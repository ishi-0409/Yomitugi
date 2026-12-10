# 本を id で1冊だけ DynamoDB から取り出す機能（本の詳細ページ用）

from matching import get_dynamodb_table, genre_color_of, first_published_year_of


def get_book(book_id: str) -> dict | None:
    """id を指定して本を1冊取り出し、API で返す形に整える。

    本の詳細ページで、URL の id から本の情報を表示するために使う。
    返す項目は検索結果（/match）と同じ名前にそろえ、点数だけは含めない。
    初出年（first_published_year）は、無ければ None を返す。

    Args:
        book_id: 本の id（例: "book_3"）。

    Returns:
        本の情報の辞書。該当する本がなければ None。
    """
    item = get_dynamodb_table().get_item(Key={"id": book_id}).get("Item")
    if not item:
        return None
    return {
        "id":                item.get("id", ""),
        "title":             item.get("title", ""),
        "author":            item.get("author", ""),
        "ideology_keywords": list(item.get("ideology_keywords", [])),
        "cover_image_url":   item.get("cover_image_url", ""),
        "author_message":    item.get("author_message", ""),
        "genre":             item.get("genre_name", ""),
        "genre_color":       genre_color_of(item),
        "preview_url":       item.get("preview_url", ""),
        "first_published_year": first_published_year_of(item),
    }
