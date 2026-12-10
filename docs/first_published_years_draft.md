# 作品の初出年（下書き）

`backend/books.csv` に「初出年」の列を足すための下書き。管理者が確かめてから CSV に入れる。

## 基準（REQUIREMENTS.md のデータ制約）

- その作品が**原語で最初に発表された年**とする。
- 雑誌・新聞などへの連載は**連載開始の年**、単行本で初めて出た作品は単行本の刊行年とする。
- 翻訳や日本語の出版版の刊行年は使わない。分からない場合は空にする。

## 調べ方

- 候補の年は、作品の発表の経緯（連載か単行本か）から Claude が立てた。
- それぞれ Wikipedia の記事を読み込み、候補の年がその記事に書かれているかを照らし合わせた。「照合」の列がその結果。
- Wikipedia は二次資料なので、気になる作品は記事の出典や NDL の書誌で確かめる。

## 判断した作品（管理者が決定）

| 作品 | 決定 | 事情 |
|---|---|---|
| われら（ザミャーチン） | **1927** | 1920〜21年に書かれたが、ソ連では発表できなかった。1924年に英訳がニューヨークで先に出版。日本語版 Wikipedia は「1927年 チェコで出版」と書く（プラハの亡命者向け雑誌に、ロシア語で抜粋が載った）。ロシア語の全文は1952年（ニューヨーク）。「原語で最初に発表」なら **1927**、全文の初出にこだわるなら 1952。基準どおり、原語で最初に発表された 1927 とした。 |
| 生の短さについて（セネカ） | **49**（推定） | 日本語版 Wikipedia は「紀元49年」とするが、書かれた年は推定。基準どおり「分からない」として空にするか、推定の 49 を入れるか。49 を入れると、初出年順では一番古い作品になる。推定の 49 を入れることにした。 |

## 一覧（books.csv の順）

| id | 書名 | 著者 | 初出年（候補） | 根拠 | 照合 | 出典 |
|---|---|---|---|---|---|---|
| book_1 | 人間失格 | 太宰治 | 1948 | 雑誌『展望』に1948年6月号から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E4%BA%BA%E9%96%93%E5%A4%B1%E6%A0%BC) |
| book_2 | 善の研究 | 西田幾多郎 | 1911 | 1911年に単行本で刊行（一部の章は先に雑誌に発表） | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%96%84%E3%81%AE%E7%A0%94%E7%A9%B6) |
| book_3 | 罪と罰 | ドストエフスキー | 1866 | 『ロシア報知』に1866年1月号から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E7%BD%AA%E3%81%A8%E7%BD%B0) |
| book_4 | 戦争と平和 | トルストイ | 1865 | 『ロシア報知』に1865年から連載（当初の題は『1805年』） | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%88%A6%E4%BA%89%E3%81%A8%E5%B9%B3%E5%92%8C) |
| book_5 | アンナ・カレーニナ | トルストイ | 1875 | 『ロシア報知』に1875年から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%82%A2%E3%83%B3%E3%83%8A%E3%83%BB%E3%82%AB%E3%83%AC%E3%83%BC%E3%83%8B%E3%83%8A) |
| book_6 | イワン・イリイチの死 | トルストイ | 1886 | 1886年に発表 | 一致（英語版） | [Wikipedia](https://en.wikipedia.org/wiki/The_Death_of_Ivan_Ilyich) |
| book_7 | カラマーゾフの兄弟 | ドストエフスキー | 1879 | 『ロシア報知』に1879年から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%82%AB%E3%83%A9%E3%83%9E%E3%83%BC%E3%82%BE%E3%83%95%E3%81%AE%E5%85%84%E5%BC%9F) |
| book_8 | 白痴 | ドストエフスキー | 1868 | 『ロシア報知』に1868年から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E7%99%BD%E7%97%B4_(%E3%83%89%E3%82%B9%E3%83%88%E3%82%A8%E3%83%95%E3%82%B9%E3%82%AD%E3%83%BC)) |
| book_9 | 悪霊 | ドストエフスキー | 1871 | 『ロシア報知』に1871年から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%82%AA%E9%9C%8A_(%E3%83%89%E3%82%B9%E3%83%88%E3%82%A8%E3%83%95%E3%82%B9%E3%82%AD%E3%83%BC)) |
| book_10 | 地下室の手記 | ドストエフスキー | 1864 | 雑誌『世紀』に1864年に発表 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%9C%B0%E4%B8%8B%E5%AE%A4%E3%81%AE%E6%89%8B%E8%A8%98) |
| book_11 | 桜の園 | チェーホフ | 1904 | 1904年1月に初演、同年刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%A1%9C%E3%81%AE%E5%9C%92) |
| book_12 | 老人と海 | ヘミングウェイ | 1952 | 雑誌『ライフ』1952年9月号に掲載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E8%80%81%E4%BA%BA%E3%81%A8%E6%B5%B7) |
| book_13 | 武器よさらば | ヘミングウェイ | 1929 | 『スクリブナーズ・マガジン』に1929年から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%AD%A6%E5%99%A8%E3%82%88%E3%81%95%E3%82%89%E3%81%B0) |
| book_14 | グレート・ギャツビー | フィッツジェラルド | 1925 | 1925年に単行本で刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%82%B0%E3%83%AC%E3%83%BC%E3%83%88%E3%83%BB%E3%82%AE%E3%83%A3%E3%83%84%E3%83%93%E3%83%BC) |
| book_15 | ペスト | カミュ | 1947 | 1947年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%83%9A%E3%82%B9%E3%83%88_%28%E3%82%AB%E3%83%9F%E3%83%A5%29) |
| book_16 | シーシュポスの神話 | カミュ | 1942 | 1942年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%82%B7%E3%83%BC%E3%82%B7%E3%83%A5%E3%83%9D%E3%82%B9%E3%81%AE%E7%A5%9E%E8%A9%B1) |
| book_17 | 異邦人 | カミュ | 1942 | 1942年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E7%95%B0%E9%82%A6%E4%BA%BA_%28%E3%82%AB%E3%83%9F%E3%83%A5%29) |
| book_18 | 変身 | カフカ | 1915 | 雑誌『ディ・ヴァイセン・ブレッター』1915年10月号に掲載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%A4%89%E8%BA%AB_%28%E3%82%AB%E3%83%95%E3%82%AB%29) |
| book_19 | 1984年 | オーウェル | 1949 | 1949年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/1984%E5%B9%B4_(%E5%B0%8F%E8%AA%AC)) |
| book_20 | 動物農場 | オーウェル | 1945 | 1945年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%8B%95%E7%89%A9%E8%BE%B2%E5%A0%B4) |
| book_21 | 国富論 | アダム・スミス | 1776 | 1776年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%9B%BD%E5%AF%8C%E8%AB%96) |
| book_22 | 資本論 | マルクス | 1867 | 第1巻が1867年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E8%B3%87%E6%9C%AC%E8%AB%96) |
| book_23 | 自由論 | ミル | 1859 | 1859年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E8%87%AA%E7%94%B1%E8%AB%96_%28%E3%83%9F%E3%83%AB%29) |
| book_24 | 正義論 | ロールズ | 1971 | 原著初版が1971年（日本語訳は1999年の改訂版から） | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%AD%A3%E7%BE%A9%E8%AB%96_%28%E3%83%AD%E3%83%BC%E3%83%AB%E3%82%BA%29) |
| book_25 | ツァラトゥストラはこう語った | ニーチェ | 1883 | 第1部が1883年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%83%84%E3%82%A1%E3%83%A9%E3%83%88%E3%82%A5%E3%82%B9%E3%83%88%E3%83%A9%E3%81%AF%E3%81%8B%E3%81%8F%E8%AA%9E%E3%82%8A%E3%81%8D) |
| book_26 | プロテスタンティズムの倫理と資本主義の精神 | マックス・ヴェーバー | 1904 | 雑誌『社会科学・社会政策雑誌』に1904年から掲載（1920年に改訂版） | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%83%97%E3%83%AD%E3%83%86%E3%82%B9%E3%82%BF%E3%83%B3%E3%83%86%E3%82%A3%E3%82%BA%E3%83%A0%E3%81%AE%E5%80%AB%E7%90%86%E3%81%A8%E8%B3%87%E6%9C%AC%E4%B8%BB%E7%BE%A9%E3%81%AE%E7%B2%BE%E7%A5%9E) |
| isbn_9784003229118 | 灯台へ | ヴァージニア・ウルフ | 1927 | 1927年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E7%81%AF%E5%8F%B0%E3%81%B8) |
| isbn_9784105067090 | 監獄の誕生 | ミシェル・フーコー | 1975 | 1975年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E7%9B%A3%E7%8D%84%E3%81%AE%E8%AA%95%E7%94%9F) |
| isbn_9784764218062 | パンセ | パスカル | 1670 | パスカルの没後、1670年に初版 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%83%91%E3%83%B3%E3%82%BB) |
| isbn_9784938661052 | ディスタンクシオン I | ブルデュー,P.(ピエール) | 1979 | 1979年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%83%87%E3%82%A3%E3%82%B9%E3%82%BF%E3%83%B3%E3%82%AF%E3%82%B7%E3%82%AA%E3%83%B3) |
| isbn_ドーナツ経済学 | ドーナツ経済学が世界を救う | ケイト・ラワース, 黒輪篤嗣 | 2017 | 原著が2017年に刊行 | 一致（著者の記事） | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%82%B1%E3%82%A4%E3%83%88%E3%83%BB%E3%83%A9%E3%83%AF%E3%83%BC%E3%82%B9) |
| isbn_方法序説 | 方法序説 | デカルト | 1637 | 1637年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%96%B9%E6%B3%95%E5%BA%8F%E8%AA%AC) |
| book_101 | われら | ザミャーチン | 1927 | プラハの亡命者向け雑誌に、ロシア語で1927年に掲載（英訳は1924年、ロシア語の全文は1952年） | 一致・管理者が決定 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%82%8F%E3%82%8C%E3%82%89) |
| book_102 | すばらしい新世界 | ハクスリー | 1932 | 1932年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%81%99%E3%81%B0%E3%82%89%E3%81%97%E3%81%84%E6%96%B0%E4%B8%96%E7%95%8C) |
| book_103 | 華氏451度 | ブラッドベリ | 1953 | 1953年に刊行（前身の中編『ファイアマン』は1951年） | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E8%8F%AF%E6%B0%8F451%E5%BA%A6) |
| book_104 | 全体主義の起源 | アーレント | 1951 | 英語版が1951年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%85%A8%E4%BD%93%E4%B8%BB%E7%BE%A9%E3%81%AE%E8%B5%B7%E6%BA%90) |
| book_105 | 斜陽 | 太宰治 | 1947 | 雑誌『新潮』に1947年7月号から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%96%9C%E9%99%BD) |
| book_106 | 歯車 | 芥川龍之介 | 1927 | 1927年に第1章を発表、没後に全編を発表 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%AD%AF%E8%BB%8A_(%E5%B0%8F%E8%AA%AC)) |
| book_107 | こころ | 夏目漱石 | 1914 | 『朝日新聞』に1914年4月から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%81%93%E3%82%9D%E3%82%8D) |
| book_108 | 死に至る病 | キルケゴール | 1849 | 1849年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%AD%BB%E3%81%AB%E8%87%B3%E3%82%8B%E7%97%85) |
| book_109 | 嘔吐 | サルトル | 1938 | 1938年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%98%94%E5%90%90_(%E5%B0%8F%E8%AA%AC)) |
| book_110 | 転落 | カミュ | 1956 | 1956年に刊行 | 一致（曖昧さ回避の記事） | [Wikipedia](https://ja.wikipedia.org/wiki/%E8%BB%A2%E8%90%BD) |
| book_111 | 反抗的人間 | カミュ | 1951 | 1951年に刊行 | 一致（著者の記事） | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%82%A2%E3%83%AB%E3%83%99%E3%83%BC%E3%83%AB%E3%83%BB%E3%82%AB%E3%83%9F%E3%83%A5) |
| book_112 | 審判 | カフカ | 1925 | カフカの没後、1925年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%AF%A9%E5%88%A4_(%E5%B0%8F%E8%AA%AC)) |
| book_113 | 外套 | ゴーゴリ | 1842 | 1842年に発表 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%A4%96%E5%A5%97_(%E5%B0%8F%E8%AA%AC)) |
| book_114 | 復活 | トルストイ | 1899 | 雑誌『ニーヴァ』に1899年から連載 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E5%BE%A9%E6%B4%BB_%28%E5%B0%8F%E8%AA%AC%29) |
| book_115 | かもめ | チェーホフ | 1896 | 1896年に初演、同年に雑誌に発表 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%81%8B%E3%82%82%E3%82%81_%28%E3%83%81%E3%82%A7%E3%83%BC%E3%83%9B%E3%83%95%29) |
| book_116 | 三人姉妹 | チェーホフ | 1901 | 1901年に初演、同年に雑誌に発表 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E4%B8%89%E4%BA%BA%E5%A7%89%E5%A6%B9) |
| book_117 | 日はまた昇る | ヘミングウェイ | 1926 | 1926年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E6%97%A5%E3%81%AF%E3%81%BE%E3%81%9F%E6%98%87%E3%82%8B) |
| book_118 | 白鯨 | メルヴィル | 1851 | 1851年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E7%99%BD%E9%AF%A8) |
| book_119 | 夜と霧 | フランクル | 1946 | 原著が1946年に刊行 | 一致（英語版） | [Wikipedia](https://en.wikipedia.org/wiki/Man%27s_Search_for_Meaning) |
| book_120 | 生の短さについて | セネカ | 49 | 紀元49年ごろとされる（推定） | 一致・管理者が決定 | [Wikipedia](https://ja.wikipedia.org/wiki/%E4%BA%BA%E7%94%9F%E3%81%AE%E7%9F%AD%E3%81%95%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6) |
| book_121 | エセー | モンテーニュ | 1580 | 第1・2巻が1580年に刊行 | 一致 | [Wikipedia](https://ja.wikipedia.org/wiki/%E3%82%A8%E3%82%BB%E3%83%BC) |

## メモ

- 夜と霧（フランクル）：原著（ドイツ語）は1946年。日本語版の記事が読めなかったので、英語版の記事（Man's Search for Meaning）で照らし合わせた。
- 正義論（ロールズ）：日本語訳は1999年の改訂版からだが、基準どおり原著初版の1971年とした。
- プロテスタンティズムの倫理と資本主義の精神（ヴェーバー）：雑誌に1904〜05年に掲載され、1920年に改訂版が出た。連載開始の1904年とした。
- 華氏451度（ブラッドベリ）：前身の中編『ファイアマン』（1951年）は別の作品として扱い、長編の1953年とした。
- 善の研究（西田幾多郎）：いくつかの章は先に雑誌に載ったが、一冊の作品として最初に出た1911年とした。
