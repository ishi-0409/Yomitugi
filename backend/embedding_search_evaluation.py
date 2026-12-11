# 埋め込みモデルで「質問と本の近さ」を測り、評価用の質問（search_evaluation.csv）で検索の成績を出す管理用ツール
#
# 使い方（backend フォルダで）:
#   python embedding_search_evaluation.py --model cohere.embed-multilingual-v3
# Amazon Bedrock の埋め込みモデルを使う（--model を省くと Titan Text Embeddings V2）。一度作ったベクトルは --cache のファイルに保存し、
# 同じ文章はもう一度問い合わせない（料金と時間の節約のため）。DB にもサイトにも書き込まない。

import argparse
import csv
import hashlib
import json
import math
import os

from bedrock_embedding import SUPPORTED_MODELS, TITAN_V2, embed_with_bedrock
from book_csv_reader import read_books_csv

TOP_K = 5


def build_search_document(book: dict) -> str:
    """
    本1冊を、ベクトルにする1つの文章にまとめる。

    書名・著者・キーワード・紹介文をつなげる。紹介文の無い本は、書名などだけになる。
    """
    keywords = "、".join(book.get("ideology_keywords") or [])
    parts = [
        f"書名：{book['title']}",
        f"著者：{book['author']}",
        f"キーワード：{keywords}",
        book.get("author_message", ""),
    ]
    return "\n".join(p for p in parts if p)


def read_evaluation_questions(path: str) -> list[dict]:
    """
    評価用の質問を読む。

    戻り値は {"id", "question", "expected"（当たってほしい本の id のリスト）, "aim"} のリスト。
    """
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [
            {
                "id": row["id"],
                "question": row["質問"],
                "expected": [x for x in row["当たってほしい本"].split(";") if x],
                "aim": row["ねらい"],
            }
            for row in csv.DictReader(f)
        ]


class CachedBedrockEmbedder:
    """
    Bedrock の埋め込みモデルで文章をベクトルにする。結果はキャッシュファイルに保存して使い回す。

    失敗条件：AWS の認証が無い・モデルを使えない場合は、boto3 の例外がそのまま上がる。
    """

    def __init__(self, model_id: str, cache_path: str, region: str):
        """キャッシュを読み込み、Bedrock のクライアントを作る。"""
        import boto3

        self.model_id = model_id
        self.cache_path = cache_path
        self.cache = {}
        if os.path.exists(cache_path):
            with open(cache_path, encoding="utf-8") as f:
                self.cache = json.load(f)
        self.client = boto3.client("bedrock-runtime", region_name=region)
        self.tokens_used = 0

    def embed(self, text: str, kind: str) -> list[float]:
        """
        文章のベクトルを返す。キャッシュにあれば問い合わせない。

        kind は "document"（本の文章）か "query"（質問）。Cohere はこの区別でベクトルの作り方を変える。
        Titan は区別しないので、前に作ったキャッシュがそのまま使えるよう、鍵に kind を入れない。
        """
        label = self.model_id if self.model_id == TITAN_V2 else f"{self.model_id}\n{kind}"
        key = hashlib.sha256(f"{label}\n{text}".encode("utf-8")).hexdigest()
        if key not in self.cache:
            vector, tokens = embed_with_bedrock(self.client, self.model_id, text, kind)
            self.tokens_used += tokens
            self.cache[key] = vector
        return self.cache[key]

    def save(self) -> None:
        """作ったベクトルをキャッシュファイルへ書き出す。"""
        with open(self.cache_path, "w", encoding="utf-8") as f:
            json.dump(self.cache, f)


def cosine(a: list[float], b: list[float]) -> float:
    """2つのベクトルのコサイン類似度を返す（1に近いほど意味が近い）。"""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def evaluate(books: list[dict], questions: list[dict], embed) -> list[dict]:
    """
    質問ごとに全冊との近さを測り、上位の本と、当たってほしい本の順位を返す。

    embed(text, kind) は文章のベクトルを返す関数（kind は "document" か "query"）。戻り値は質問ごとの
    {"id", "question", "top"（上位 TOP_K 件の (id, 書名, 近さ)）, "best_rank"（当たってほしい本の最上位の順位）}。
    """
    book_vectors = [(b, embed(build_search_document(b), "document")) for b in books]
    results = []
    for q in questions:
        qv = embed(q["question"], "query")
        ranked = sorted(((cosine(qv, v), b) for b, v in book_vectors), key=lambda x: -x[0])
        ranks = [i + 1 for i, (_, b) in enumerate(ranked) if b["id"] in q["expected"]]
        results.append({
            "id": q["id"],
            "question": q["question"],
            "top": [(b["id"], b["title"], round(s, 3)) for s, b in ranked[:TOP_K]],
            "best_rank": min(ranks) if ranks else None,
        })
    return results


def print_report(results: list[dict], books: list[dict]) -> None:
    """結果を Markdown の表で表示し、上位5件に当たってほしい本が入った問題の数を出す。"""
    titles = {b["id"]: b["title"] for b in books}
    hits = sum(1 for r in results if r["best_rank"] and r["best_rank"] <= TOP_K)
    print(f"上位{TOP_K}件に当たってほしい本が入った質問：{hits} / {len(results)}\n")
    print("| id | 質問 | 当たってほしい本の最上位 | 上位5件 |")
    print("|---|---|---|---|")
    for r in results:
        top = "、".join(t for _, t, _ in r["top"])
        print(f"| {r['id']} | {r['question']} | {r['best_rank']}位 | {top} |")


def main() -> None:
    """books.csv と search_evaluation.csv を読み、指定した埋め込みモデルで評価して結果を表示する。"""
    parser = argparse.ArgumentParser(description="埋め込みモデルで検索の成績を測る")
    parser.add_argument("--model", default=TITAN_V2, choices=SUPPORTED_MODELS)
    parser.add_argument("--books", default="books.csv")
    parser.add_argument("--questions", default="search_evaluation.csv")
    parser.add_argument("--cache", default="embedding_cache.json", help="ベクトルの保存先（リポジトリの外を推奨）")
    args = parser.parse_args()

    books = read_books_csv(args.books)
    questions = read_evaluation_questions(args.questions)
    embedder = CachedBedrockEmbedder(args.model, args.cache, os.getenv("AWS_REGION", "ap-northeast-1"))
    try:
        results = evaluate(books, questions, embedder.embed)
    finally:
        embedder.save()
    print(f"モデル：{args.model}\n")
    print_report(results, books)
    print(f"\n今回問い合わせたトークン数：{embedder.tokens_used}（Cohere は数えられないので 0）")


if __name__ == "__main__":
    main()
