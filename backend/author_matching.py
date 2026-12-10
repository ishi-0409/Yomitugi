# 検索文に、本の著者名が書かれているかを判定する

import re
import unicodedata

# 名前の区切りとして無視する文字（姓名の間の「・」や空白など）
NAME_SEPARATORS = re.compile(r"[・･=＝\s]")

# 著者欄で、主な著者と訳者などを分けている区切り
CO_AUTHOR_SEPARATORS = re.compile(r"[,，、]")

# 検索文を語に分ける区切り（短い名前を1語として探すときに使う）
WORD_SEPARATORS = re.compile(r"[\s、。,，・!?！？「」『』()（）]+")

# これより短い名前は、ほかの語の一部（例: 「ミル」と「ミルク」）で誤って当たらないよう、1語として書かれたときだけ当てる
MIN_SUBSTRING_NAME_LENGTH = 3


def normalize_name(text: str) -> str:
    """名前を比べやすい形にする。

    全角・半角をそろえ（NFKC）、英字を小文字にし、「・」や空白を取り除く。
    「ミシェル・フーコー」と「ミシェルフーコー」を同じ名前として扱うため。

    Args:
        text: 著者名または検索文。

    Returns:
        比べるための文字列。
    """
    return NAME_SEPARATORS.sub("", unicodedata.normalize("NFKC", text).lower())


def author_search_names(author: str) -> list[str]:
    """著者欄の文字列から、検索で当てる名前の一覧を作る。

    - 「ケイト・ラワース, 黒輪篤嗣」のように訳者などが続く場合は、最初の著者だけを使う。
    - 「ブルデュー,P.(ピエール)」の括弧書きのような補足は使わない。
    - 外国の著者は姓だけでも当たるよう、最後の「・」の後ろ（例: フーコー）も加える。
      日本の著者（例: 太宰治）は姓と名の区切りが分からないので、全体だけを使う。

    Args:
        author: books.csv・DB の著者欄の文字列。

    Returns:
        正規化済みの名前のリスト（重複なし）。著者欄が空なら空のリスト。
    """
    main_author = CO_AUTHOR_SEPARATORS.split(author)[0]
    main_author = re.sub(r"[(（].*?[)）]", "", main_author).strip()
    if not main_author:
        return []
    names = [normalize_name(main_author)]
    parts = [p for p in re.split(r"[・･=＝\s]", main_author) if p]
    if len(parts) > 1:
        names.append(normalize_name(parts[-1]))
    return list(dict.fromkeys(n for n in names if n))


def mentions_author(user_input: str, author: str) -> bool:
    """検索文に、その本の著者名が書かれているかを判定する。

    3文字以上の名前は、検索文のどこかに含まれていれば当たりとする（「ドストエフスキーの孤独」でも当たる）。
    2文字以下の名前は、空白や句読点で区切られた1語として書かれたときだけ当たりとする。
    類語での言い換えはしない（名前には類語がないため）。

    Args:
        user_input: 利用者が入力した検索文（類語で広げる前のもの）。
        author: 本の著者欄の文字列。

    Returns:
        著者名が書かれていれば True。
    """
    names = author_search_names(author)
    if not names:
        return False
    normalized_input = normalize_name(user_input)
    words = {normalize_name(w) for w in WORD_SEPARATORS.split(user_input) if w}
    for name in names:
        if len(name) >= MIN_SUBSTRING_NAME_LENGTH:
            if name in normalized_input:
                return True
        elif name in words:
            return True
    return False
