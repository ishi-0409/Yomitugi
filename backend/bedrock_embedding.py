# Amazon Bedrock の埋め込みモデルに文章を送り、ベクトルを受け取る
#
# モデルごとに、送る形と返ってくる形が違うので、その違いをここで吸収する。

import json

TITAN_V2 = "amazon.titan-embed-text-v2:0"
COHERE_MULTILINGUAL_V3 = "cohere.embed-multilingual-v3"
COHERE_V4 = "cohere.embed-v4:0"
SUPPORTED_MODELS = [TITAN_V2, COHERE_MULTILINGUAL_V3, COHERE_V4]

# Cohere は「検索される側の文章」と「検索する質問」で、ベクトルの作り方を変える
COHERE_INPUT_TYPES = {"document": "search_document", "query": "search_query"}


def build_request_body(model_id: str, text: str, kind: str) -> dict:
    """
    モデルに送る内容を作る。

    kind は "document"（本の文章）か "query"（利用者の質問）。Titan は区別しないので使わない。
    対応していないモデルなら ValueError。
    """
    if model_id == TITAN_V2:
        return {"inputText": text, "dimensions": 1024, "normalize": True}
    if model_id in (COHERE_MULTILINGUAL_V3, COHERE_V4):
        return {"texts": [text], "input_type": COHERE_INPUT_TYPES[kind], "embedding_types": ["float"]}
    raise ValueError(f"対応していないモデルです: {model_id}")


def parse_response(model_id: str, body: dict) -> tuple[list[float], int]:
    """
    モデルの返事から、ベクトルと、数えられたトークン数を取り出す。

    Cohere はトークン数を返さないことがあるので、そのときは 0 にする。
    """
    if model_id == TITAN_V2:
        return body["embedding"], body.get("inputTextTokenCount", 0)
    embeddings = body["embeddings"]
    # embedding_types を指定すると {"float": [[...]]} の形で返る
    vectors = embeddings["float"] if isinstance(embeddings, dict) else embeddings
    return vectors[0], 0


def embed_with_bedrock(client, model_id: str, text: str, kind: str) -> tuple[list[float], int]:
    """
    Bedrock で文章を1つベクトルにし、(ベクトル, トークン数) を返す。

    client は boto3 の bedrock-runtime クライアント。権限が無い・モデルを使えない場合は、
    boto3 の例外がそのまま上がる。
    """
    res = client.invoke_model(modelId=model_id, body=json.dumps(build_request_body(model_id, text, kind)))
    return parse_response(model_id, json.loads(res["body"].read()))
