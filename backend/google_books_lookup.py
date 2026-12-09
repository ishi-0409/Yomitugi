# Google Books から、本の表紙・紹介文・プレビューの URL を取ってくる

import requests

GOOGLE_BOOKS_URL = "https://www.googleapis.com/books/v1/volumes"


def fetch_google_book_info(title: str, author: str, api_key: str | None = None) -> dict:
    """
    書名と著者で Google Books を検索し、最初の1件から書誌の補足情報を取り出す。

    戻り値は cover_image_url, preview_url, author_message（紹介文の全文）の辞書。
    取れなかった項目は空文字にする。書名・著者は CSV の値を正とするため返さない。
    通信の失敗や該当なしでも例外は出さず、全部空の辞書を返す（呼び出し側が
    今の DB の値を残せるようにするため）。
    """
    empty = {"cover_image_url": "", "preview_url": "", "author_message": ""}
    params = {"q": f"intitle:{title} inauthor:{author}", "maxResults": 1}
    if api_key:
        params["key"] = api_key

    try:
        res = requests.get(GOOGLE_BOOKS_URL, params=params, timeout=10)
        res.raise_for_status()
        items = res.json().get("items", [])
    except (requests.RequestException, ValueError) as e:
        print(f"  ⚠️ Google Books の取得に失敗しました（{title}）: {e}")
        return empty

    if not items:
        return empty

    info = items[0].get("volumeInfo", {})
    return {
        "cover_image_url": info.get("imageLinks", {}).get("thumbnail", ""),
        "preview_url": info.get("previewLink", ""),
        "author_message": info.get("description", "").strip(),
    }
