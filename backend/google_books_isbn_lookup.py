# ISBN で Google Books を引き、その出版版そのものの表紙と Google ブックスのページの URL を取ってくる

import requests

GOOGLE_BOOKS_URL = "https://www.googleapis.com/books/v1/volumes"

# 表紙をどこから取ったかを DB に残すときの名前（帰属表示を取得元ごとに出し分けるため）
COVER_SOURCE = "google_books"


def has_isbn(volume_info: dict, isbn13: str) -> bool:
    """
    Google Books の1件が、指定した ISBN-13 の版かどうかを返す。

    Google は ISBN-10 だけを返すこともあるので、ISBN-13 の 978 を除いた
    9桁（チェックディジットの前まで）が一致すれば同じ版とみなす。
    """
    for identifier in volume_info.get("industryIdentifiers", []):
        value = identifier.get("identifier", "")
        if value == isbn13:
            return True
        if len(value) == 10 and isbn13.startswith("978") and value[:9] == isbn13[3:12]:
            return True
    return False


def to_https(url: str) -> str:
    """Google が返す http の URL を https にそろえる（https のサイトで画像を読み込めるようにするため）。"""
    return "https://" + url[len("http://"):] if url.startswith("http://") else url


def fetch_cover_by_isbn(isbn13: str, api_key: str | None = None) -> dict:
    """
    ISBN で Google Books を検索し、その ISBN の版の表紙と Google ブックスのページの URL を返す。

    書名で検索した1件目は別の版のことがあるため、ISBN が一致した版の情報だけを使う。

    Args:
        isbn13: ハイフンなし13桁の ISBN。
        api_key: Google Books API のキー（無いと共有の回数制限にかかりやすい）。

    Returns:
        cover_image_url, preview_url, cover_source の辞書。ISBN の一致する版が無いとき、
        またはその版に表紙が無いときは cover_image_url と cover_source を空文字にする。
        通信の失敗でも例外は出さず、全部空の辞書を返す（呼び出し側が今の DB の値を残せるようにするため）。
    """
    empty = {"cover_image_url": "", "preview_url": "", "cover_source": ""}
    params = {"q": f"isbn:{isbn13}", "country": "JP"}
    if api_key:
        params["key"] = api_key

    try:
        res = requests.get(GOOGLE_BOOKS_URL, params=params, timeout=10)
        res.raise_for_status()
        items = res.json().get("items", [])
    except (requests.RequestException, ValueError) as e:
        print(f"  ⚠️ Google Books の取得に失敗しました（ISBN {isbn13}）: {e}")
        return empty

    for item in items:
        info = item.get("volumeInfo", {})
        if not has_isbn(info, isbn13):
            continue
        cover = to_https(info.get("imageLinks", {}).get("thumbnail", ""))
        return {
            "cover_image_url": cover,
            "preview_url": to_https(info.get("previewLink", "")),
            "cover_source": COVER_SOURCE if cover else "",
        }
    return empty
