# ユーザーの入力した単語に対してDBに登録されている本それぞれの単語とマッチさせる機能 (DynamoDB対応)

import os
import re
import boto3
from author_matching import mentions_author
from keyword_readings import is_kana, keywords_read_as, reading_of, to_hiragana

TABLE_NAME = os.getenv("TABLE_NAME", "library-books")
AWS_REGION = os.getenv("AWS_REGION", "ap-northeast-1")

GENRE_COLORS = {
    '哲学':     '#7C3AED',
    '文学':     '#DC2626',
    'ビジネス': '#2563EB',
    '心理学':   '#059669',
    '歴史':     '#D97706',
    '社会学':   '#0891B2',
    '経済学':   '#65A30D',
    '政治':     '#B91C1C',
    '宗教':     '#92400E',
    '随筆':     '#DB2777'
}

# 類語辞典 key=DBにある単語 value=想定されるユーザーの入力
SYNONYMS = {
    "孤独":       ["孤立", "一人ぼっち", "寂しい", "ひとり", "孤独感", "孤立感", "誰もいない", "ひとりぼっち"],
    "疎外感":     ["疎外", "のけ者", "浮いている", "馴染めない", "居場所がない", "除け者"],
    "自己嫌悪":   ["自分が嫌い", "自己否定", "自分を責める", "ダメな自分", "自分が情けない"],
    "人間不信":   ["人が信じられない", "人間不信", "他人が怖い", "人間が嫌い", "誰も信用できない"],
    "死":         ["死亡", "生死", "逝く", "亡くなる", "死にたい", "消えたい", "命を絶つ"],
    "不安":       ["怖い", "恐怖", "おびえる", "心配", "びくびく", "ドキドキ", "焦り", "恐れ"],
    "絶望":       ["希望がない", "もう終わり", "諦め", "先が見えない", "どうにもならない"],
    "虚無主義":   ["虚無感", "虚しい", "空虚", "意味がない", "むなしい", "虚無", "ニヒリズム"],
    "不条理":     ["理不尽", "納得できない", "意味がわからない", "理由がない", "理不尽さ"],
    "愛":         ["恋愛", "愛情", "恋", "好き", "片思い", "両思い", "恋心", "愛する"],
    # 「恋」は1字なので「恋愛」「恋人」の一部では当たらない。これらの言葉でも「恋」の本が出るよう足す
    "恋":         ["恋愛", "恋人", "恋心", "初恋", "片思い", "失恋"],
    "失恋":       ["失恋", "振られた", "別れ", "フラれた", "恋が終わった", "片思い終わり"],
    "自由":       ["解放", "束縛", "縛られている", "自立", "自分らしく", "型にはまらない"],
    "苦しみ":     ["苦しい", "つらい", "辛さ", "痛み", "悲しい", "悲しみ", "しんどい", "きつい"],
    "喪失":       ["失う", "なくす", "失った", "消えた", "失われた", "奪われた"],
    "成長":       ["大人になる", "成熟", "変わる", "自己発見", "気づき", "自分探し"],
    "青春":       ["若い頃", "学生時代", "思春期", "若さ", "10代", "高校生", "大学生"],
    "狂気":       ["狂う", "正気でない", "正気を失う", "おかしくなる", "精神的に追い詰められる"],
    "権力":       ["支配", "権威", "強者", "支配者", "コントロール", "操る"],
    "正義":       ["公正", "公平", "善悪", "倫理", "道徳"],
    "革命":       ["変革", "改革", "体制打破", "反乱", "抵抗", "蜂起"],
    "全体主義":   ["独裁", "管理社会", "監視社会", "自由のない社会", "支配体制"],
    "戦争":       ["争い", "戦い", "紛争", "暴力", "殺し合い", "武力"],
    "家族":       ["兄弟", "子供", "母親", "父親", "家庭", "親子", "肉親"],
    "人生の意味": ["生きる意味", "なぜ生きるのか", "生きがい", "目的", "意義", "なんのために"],
    "信仰":       ["宗教", "信じる", "神様", "祈り", "救い", "神への信仰"],
    "記憶":       ["思い出", "過去", "忘れない", "忘れられない", "懐かしい", "回想"],
    "時間":       ["時の流れ", "老い", "年をとる", "過去", "未来", "永遠"],
    "社会批判":   ["社会への不満", "世の中への怒り", "社会の矛盾", "不公平な社会"],
    "幸福":       ["幸せ", "しあわせ", "喜び", "充実", "満足", "豊か"],
    "平等":       ["差別", "不平等", "格差", "公平", "同じ権利"],
    "自己破壊":   ["自滅", "自分を傷つける", "破滅", "自己崩壊", "墜落"],
    "挫折":       ["失敗", "うまくいかない", "夢が叶わない", "敗北", "くじける"],
    "官僚制":           ["お役所仕事", "縦割り行政", "マニュアル社会", "トップダウン組織"],
    "合理的支配":       ["法律主義", "ルール社会", "実力主義組織", "公的な権限"],
    "ハビトゥス":       ["育ちの良さ", "無意識の習慣", "身に染みついた癖", "階層による好み"],
    "文化資本":         ["家庭の教養", "親の学歴の影響", "実家の読書習慣", "隠れた格差"],
    "社会的連帯":       ["地域のつながり", "コミュニティの絆", "相互扶助", "社会の結束"],
    "アノミー":         ["無連帯", "価値観の崩壊", "社会的孤立", "道徳の空白"],
    "物象化":           ["人間関係の損得勘定", "拝金主義", "人間疎外", "効率第一主義"],
    "疎外":             ["組織の歯車", "やりがいの搾取", "社会的な孤立感", "労働の虚しさ"],
    "ヘゲモニー":       ["世間の空気", "主導権争い", "文化的な支配", "常識の押し付け"],
    "規律権力":         ["同調圧力", "校則縛り", "自己管理社会", "見えない監視"],
    "生政治":           ["国家の人口管理", "健康強制社会", "感染症規制", "国民のデータ化"],
    "ナショナリズム":   ["愛国心", "自国第一主義", "民族意識", "地元愛"],
    "グローバリゼーション": ["世界の一体化", "国際化", "世界標準", "ボーダレス社会"],
    "消費主義":         ["大量消費", "買い物依存", "ブランド", "物質主義"],
    "リスク社会":       ["現代の不条理", "想定外の災害", "科学技術の副作用", "予測不能な未来"],
    "ジェンダー":       ["男らしさ女らしさ", "男女格差", "男女", "性別"],
}

def expand_input(user_input: str) -> str:
    """検索文に類語が書かれていれば、対応するキーワード（類語辞典の key）を末尾に足す。

    例: 「寂しい」→「寂しい 孤独」。足したキーワードは空白で区切るので、1字のキーワードでも当たる。
    key がすでに当たる形で書かれていれば足さない。「恋愛」の中の「愛」は熟語の一部で当たらないため、
    「恋愛 愛」と足す（足さないと「愛」の本が出なくなる）。

    Args:
        user_input: 利用者が入力した検索文。

    Returns:
        類語辞典の key を足した検索文。
    """
    expanded = user_input
    for canonical, synonyms in SYNONYMS.items():
        for synonym in synonyms:
            if synonym in user_input and not contains_keyword(expanded.lower(), canonical.lower()):
                expanded += " " + canonical
    return expanded

# 検索文を語に分ける区切り（空白・句読点など）
INPUT_WORD_SEPARATORS = re.compile(r"[\s、。,，・!?！？「」『』()（）]+")

# 1文字でも語として扱う文字（漢字）。「罪」「愛」のような1字の言葉で探せるようにする
SINGLE_CHAR_WORD = re.compile(r"[\u4e00-\u9fff々]")


def input_words(user_input: str) -> list[str]:
    """検索文を、キーワードの一部として探す語に分ける。

    空白や句読点で区切り、2文字以上の語と1字の漢字だけを残す。
    「と」「の」のような1字のかなは、多くのキーワードに含まれて誤って当たるので使わない。
    区切りの無い長い文（「孤独で生きる意味がない」）は1語のまま残る。

    Args:
        user_input: 利用者が入力した検索文（類語で広げる前のもの）。

    Returns:
        小文字にした語のリスト。
    """
    words = [w.lower() for w in INPUT_WORD_SEPARATORS.split(user_input) if w]
    return [w for w in words if len(w) >= 2 or SINGLE_CHAR_WORD.fullmatch(w)]


def contains_keyword(expanded_lower: str, keyword_lower: str) -> bool:
    """類語で広げた検索文の中に、キーワードが書かれているかを判定する。

    2文字以上のキーワードは、検索文のどこかに含まれていれば当たりとする。
    1字のキーワード（「本」「死」「神」など）は、前後の文字が漢字でないときだけ当たりとする。
    そうしないと「資本主義」の「本」、「精神」の「神」、「必死」の「死」のように、
    別の熟語の一部に誤って当たるため。「死にたい」「本が好き」のように、かなが続く書き方では当たる。

    Args:
        expanded_lower: 類語で広げて小文字にした検索文。
        keyword_lower: 小文字にした本のキーワード。

    Returns:
        書かれていれば True。
    """
    if len(keyword_lower) >= 2:
        return keyword_lower in expanded_lower
    # 前後に漢字が続かない位置にだけ当てる（文の先頭・末尾は漢字が無いものとして扱う）
    pattern = rf"(?<![\u4e00-\u9fff々]){re.escape(keyword_lower)}(?![\u4e00-\u9fff々])"
    return re.search(pattern, expanded_lower) is not None


# 読みと検索文のどちらかがもう一方の一部に含まれるときに当てる、最短の文字数。
# 「あい」のような2文字は「しあい」「ぐあい」「あいこくしん」の中にも現れて別の言葉に当たるため、まるごと同じときだけ当てる
MIN_KANA_LENGTH_FOR_PARTIAL = 3


def kana_input_words(user_input: str) -> list[str]:
    """検索文のうち、ひらがな・カタカナだけでできた2文字以上の語を、ひらがなにして返す。

    キーワードの読みとまるごと比べるために使う（「あい」「アイ」→「あい」）。
    1文字のかな（「と」「の」など）は助詞などと区別できないので使わない。

    Args:
        user_input: 利用者が入力した検索文。

    Returns:
        ひらがなにした語のリスト。
    """
    return [to_hiragana(w) for w in INPUT_WORD_SEPARATORS.split(user_input) if len(w) >= 2 and is_kana(w)]


def reading_matches(keyword: str, kana_words: list[str], hiragana_input: str) -> bool:
    """キーワードの読みが、ひらがな・カタカナで書かれた検索文に当たるかを判定する（#15）。

    漢字のキーワードは、かなで入力されると文字では比べられないため、読みで比べる。
    - かなだけの語が、読みとまるごと同じなら当てる（「あい」と「愛」、「こどく」と「孤独」）。
    - 検索文の中に読みが含まれていても当てる。ただし読みが3文字以上のときだけ
      （「こどくでさびしい」と「孤独」は当てるが、「しあい」の中の「あい」では「愛」に当てない）。
    - かなだけの語が読みの一部に含まれていても当てる。ただし語が3文字以上のときだけ
      （「しほんしゅぎ」と「資本主義の精神」。漢字で「資本主義」と入れたときと同じ当たり方にそろえる）。
    読みの無いキーワードは当てない。

    Args:
        keyword: 本のキーワード。
        kana_words: kana_input_words で取り出した、かなだけの語（ひらがな）。
        hiragana_input: カタカナをひらがなに直した検索文。

    Returns:
        当たれば True。
    """
    reading = reading_of(keyword)
    if not reading:
        return False
    if reading in kana_words:
        return True
    if len(reading) >= MIN_KANA_LENGTH_FOR_PARTIAL and reading in hiragana_input:
        return True
    return any(len(w) >= MIN_KANA_LENGTH_FOR_PARTIAL and w in reading for w in kana_words)


def keyword_matches(keyword: str, expanded_lower: str, words: list[str],
                    kana_words: list[str], hiragana_input: str) -> bool:
    """本のキーワード1つが、検索文に当たるかを判定する。

    次のどれかなら当たりとする。
    - キーワードが、類語で広げた検索文に含まれる（「孤独で眠れない」と「孤独」）。
      ただし1字のキーワードは、熟語の一部では当てない（contains_keyword を参照）。
    - 検索文の語が、キーワードに含まれる（「罪」と「罪悪感」「贖罪」。#16）。
      これが無いと、入力がキーワードより短いときに当たらない。
    - ひらがな・カタカナの入力が、キーワードの読みに当たる（「あい」と「愛」。reading_matches を参照、#15）。

    Args:
        keyword: 本のキーワード。
        expanded_lower: 類語で広げて小文字にした検索文。
        words: input_words で分けた検索文の語。
        kana_words: kana_input_words で取り出した、かなだけの語（ひらがな）。
        hiragana_input: カタカナをひらがなに直した検索文。

    Returns:
        当たれば True。
    """
    kw = keyword.lower()
    return (contains_keyword(expanded_lower, kw)
            or any(w in kw for w in words)
            or reading_matches(keyword, kana_words, hiragana_input))


def get_dynamodb_table():
    dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
    return dynamodb.Table(TABLE_NAME)


def genre_color_of(item: dict) -> str:
    """本のジャンルバッジに使う色を決める。

    DB に色が登録されていればそれを使い、なければジャンル名から既定の色を選ぶ。
    検索結果と本1冊の取得の両方で同じ色にするために共通化している。

    Args:
        item: DynamoDB から読み出した本1冊分のデータ。

    Returns:
        色コード（例: "#7C3AED"）。
    """
    return item.get("color_code") or GENRE_COLORS.get(item.get("genre_name", ""), '#7C3AED')


def first_published_year_of(item: dict) -> int | None:
    """本の初出年を、API で返す整数にする。

    DynamoDB は数を Decimal で返し、そのままでは JSON にできないので整数に直す。
    検索結果と本1冊の取得の両方で同じ形にするために共通化している。

    Args:
        item: DynamoDB から読み出した本1冊分のデータ。

    Returns:
        初出年（例: 1866）。登録されていなければ None。
    """
    year = item.get("first_published_year")
    return int(year) if year is not None else None


# データベースにある本とマッチングさせる機能 (DynamoDB)
def match_books(user_input: str):
    """入力文に含まれるキーワードの数と著者名で、DB の全ての本に点数を付けて並べる。

    入力文を類語で広げたうえで、本ごとに「入力文に当たったキーワードの数」を点数とする。
    当たりの判定は keyword_matches のとおりで、入力の語がキーワードの一部でも当たる（「罪」と「罪悪感」）。
    ひらがな・カタカナで入力しても、キーワードの読みに当たる（「あい」と「愛」）。
    かなの語が読みとまるごと同じキーワードは、漢字にして検索文に足してから比べるので、
    類語の広げ方も含めて漢字で入れたときと同じように当たる（「こい」→「恋」→「愛」の本も出る）。
    入力文に著者名が書かれている本（著者名の一致）は、点数にかかわらず先頭にまとめ、
    その中を点数の高い順に並べる（REQUIREMENTS.md「著者名での検索」）。
    著者名は類語で広げる前の入力文と比べる。
    点数が0で著者名も一致しない本も含めて返すので、絞り込みは呼び出し側で行う。

    Args:
        user_input: 利用者が入力した検索文。

    Returns:
        本ごとのタプルのリスト（著者名の一致を先に、その中は点数の高い順）。並びは
        (書名, 著者, キーワード, 表紙URL, 紹介文, ジャンル名, ジャンル色, 点数, Google BooksのURL, id, 初出年,
        著者名の一致)。
    """
    # かなの語を、読みが同じ漢字のキーワードに置きかえて足す（「こい」→「こい 恋」）
    kana_words = kana_input_words(user_input)
    query = " ".join([user_input, *keywords_read_as(kana_words)])
    expanded = expand_input(query)
    table = get_dynamodb_table()

    response = table.scan()
    items = response.get("Items", [])

    while "LastEvaluatedKey" in response:
        response = table.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
        items.extend(response.get("Items", []))

    expanded_lower = expanded.lower()
    words = input_words(query)
    hiragana_input = to_hiragana(user_input)

    results = []
    for item in items:
        keywords = item.get("ideology_keywords", [])
        score = sum(1 for kw in keywords
                    if keyword_matches(kw, expanded_lower, words, kana_words, hiragana_input))

        genre_name = item.get("genre_name", "")
        genre_color = genre_color_of(item)

        results.append((
            item.get("title", ""),
            item.get("author", ""),
            keywords,
            item.get("cover_image_url", ""),
            item.get("author_message", ""),
            genre_name,
            genre_color,
            score,
            item.get("preview_url", ""),
            item.get("id", ""),
            first_published_year_of(item),
            mentions_author(user_input, item.get("author", "")),
        ))

    # sort は同じ値の順番を保つので、著者名の一致と点数が同じ本は DB から読んだ順のまま
    results.sort(key=lambda x: (x[11], x[7]), reverse=True)
    return results

if __name__ == "__main__":
    test_inputs = [
        "孤独や虚無感を感じている",
        "一人ぼっちで寂しい",
    ]
    for text in test_inputs:
        expanded = expand_input(text)
        print(f"入力: {text} -> 展開: {expanded}")
