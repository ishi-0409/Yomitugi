# isbn_normalizer.py のテスト：ISBN の書き方の揺れをそろえ、打ち間違いを見つけられるか

import pytest

from isbn_normalizer import IsbnError, normalize_isbn


def test_ハイフン付きの13桁はハイフンを取り除いてそのまま返す():
    """同じ版がハイフンの有無で別物にならないことを確かめる。"""
    assert normalize_isbn("978-4-10-100605-5") == "9784101006055"


def test_10桁は13桁に直す():
    """古い10桁の ISBN でも、13桁の ISBN と同じ版として扱えることを確かめる。"""
    assert normalize_isbn("4-10-100605-9") == "9784101006055"


def test_10桁の最後のXはチェックディジット10として扱う():
    """ISBN-10 の末尾の X（小文字でも）を数字の10として計算できることを確かめる。"""
    assert normalize_isbn("4-00-310904-x") == "9784003109045"


@pytest.mark.parametrize(
    "raw",
    [
        "9784101006056",  # 13桁のチェックディジット違い
        "4101006051",     # 10桁のチェックディジット違い
        "97841010060",    # 桁数が足りない
        "9774101006055",  # 978・979 以外で始まる
        "97841010060A5",  # 数字以外が混じる
    ],
)
def test_正しくないISBNはIsbnErrorにする(raw):
    """打ち間違いの ISBN を、黙って保存せずに知らせられることを確かめる。"""
    with pytest.raises(IsbnError):
        normalize_isbn(raw)
