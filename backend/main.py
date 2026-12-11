from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum
from matching import match_books
from book_lookup import get_book
from edition_lookup import get_editions_for_work, get_representative_editions

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

@app.get("/match")
def match(input: str):
    """検索文に合う本を、点数の高い順に返す。

    キーワードが1つも一致せず、著者名も一致しなかった本は返さない。
    著者名が一致した本は先頭にまとめて返す（並びは match_books のとおり）。
    本の詳細ページへ移れるよう、各本の id も含める。
    画面で初出年順に並べ替えられるよう、初出年（無ければ null）も含める。
    一覧に代表の版の表紙と「他の版 N件」を出せるよう、representative_edition（代表の版。
    版の無い作品は null）と edition_count（版の数。版の無い作品は 0）も含める。

    Args:
        input: 利用者が入力した検索文。

    Returns:
        本の情報の辞書のリスト。
    """
    results = match_books(input)
    representatives = get_representative_editions()
    return [
        {
            "id":                row[9],
            "title":             row[0],
            "author":            row[1],
            "ideology_keywords": row[2],
            "cover_image_url":   row[3],
            "author_message":    row[4],
            "genre":             row[5],
            "genre_color":       row[6],
            "score":             row[7],
            "preview_url":       row[8],
            "first_published_year": row[10],
            "representative_edition": representatives.get(row[9], {}).get("edition"),
            "edition_count":     representatives.get(row[9], {}).get("count", 0),
        }
        for row in results
        if row[7] > 0 or row[11]
    ]

@app.get("/books/{book_id}")
def book(book_id: str):
    """id を指定して本を1冊返す（本の詳細ページ用）。

    詳細ページで版を比べられるよう、その作品の日本語の出版版の一覧も editions に入れて返す。

    Args:
        book_id: 本の id。

    Returns:
        本の情報の辞書。editions は出版版の辞書のリスト（版が無い作品は空のリスト）。

    Raises:
        HTTPException: 該当する本がないとき（404）。
    """
    found = get_book(book_id)
    if found is None:
        raise HTTPException(status_code=404, detail="book not found")
    return {**found, "editions": get_editions_for_work(book_id)}

handler = Mangum(app)
