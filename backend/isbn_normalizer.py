# ISBN の書き方の揺れ（ハイフン・10桁/13桁）をそろえ、チェックディジットで打ち間違いを見つける


class IsbnError(ValueError):
    """ISBN として正しくない文字列が渡されたことを表す例外。"""


def isbn13_check_digit(first12: str) -> str:
    """
    ISBN-13 の先頭12桁から、最後の1桁（チェックディジット）を計算して返す。

    奇数桁に1、偶数桁に3を掛けて足し、10 から引いた余りが答えになる。
    """
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(first12))
    return str((10 - total % 10) % 10)


def isbn10_is_valid(isbn10: str) -> bool:
    """
    ISBN-10 のチェックディジットが合っているかを返す。

    先頭から10, 9, …, 1 を掛けた合計が11で割り切れれば正しい。最後の桁の X は10を表す。
    """
    total = 0
    for i, ch in enumerate(isbn10):
        value = 10 if (i == 9 and ch == "X") else int(ch)
        total += value * (10 - i)
    return total % 11 == 0


def normalize_isbn(raw: str) -> str:
    """
    ISBN を、ハイフンなしの13桁の数字にそろえて返す。

    同じ版が「978-4-10-…」「4101…（10桁）」のように別の書き方で入っても、
    同じ ISBN として重複を見つけられるようにするため。
    ハイフン・空白は取り除き、10桁なら先頭に 978 を付けて13桁へ直す。

    Raises:
        IsbnError: 桁数・使える文字・チェックディジットのどれかが正しくないとき。
    """
    s = raw.replace("-", "").replace(" ", "").upper()
    if len(s) == 10:
        if not (s[:9].isdigit() and (s[9].isdigit() or s[9] == "X")):
            raise IsbnError(f"ISBN「{raw}」に数字以外の文字があります")
        if not isbn10_is_valid(s):
            raise IsbnError(f"ISBN「{raw}」のチェックディジットが合いません（打ち間違いの可能性があります）")
        first12 = "978" + s[:9]
        return first12 + isbn13_check_digit(first12)
    if len(s) == 13:
        if not s.isdigit():
            raise IsbnError(f"ISBN「{raw}」に数字以外の文字があります")
        if not s.startswith(("978", "979")):
            raise IsbnError(f"ISBN「{raw}」は 978 か 979 で始まる必要があります")
        if isbn13_check_digit(s[:12]) != s[12]:
            raise IsbnError(f"ISBN「{raw}」のチェックディジットが合いません（打ち間違いの可能性があります）")
        return s
    raise IsbnError(f"ISBN「{raw}」は10桁か13桁で書いてください")
