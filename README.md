# よみつぎ

悩みや考えたいことを入力すると、それに近い古典文学や思想書を見つけられる Web サイトです。見つけた本から「次に読む本」へ、つながりの理由を確かめながら進めることを目指しています。

**サイト**：<https://d14a6msww7i0ux.cloudfront.net>

**検索結果**（「愛について」で検索）

![「愛について」で検索した結果。『復活』『日はまた昇る』などのカードが並ぶ](docs/screenshot-search.png)

**本の詳細ページ**（『復活』）

![『復活』の詳細ページ。紹介文の全文と、つながる本のカードが出ている](docs/screenshot-detail.png)

> [!IMPORTANT]
> 今動いているのは、**キーワードの一致で探す版**です。目標は、文章の意味で探すベクトル検索と、作品同士の関係グラフを使う版で、まだ作っていません。目標の仕様は [REQUIREMENTS.md](REQUIREMENTS.md) にあります。

## 目次

- [今のサイトでできること](#今のサイトでできること)
- [目指していること](#目指していること)
- [しくみ](#しくみ)
- [手元で動かす](#手元で動かす)
- [本のデータを更新する](#本のデータを更新する)
- [デプロイ](#デプロイ)
- [フォルダの中身](#フォルダの中身)
- [ライセンス](#ライセンス)

## 今のサイトでできること

**探す**

- 「自由とは何か知りたい」のように入力すると、本のキーワードと照らし合わせて、一致の多い順に本を並べます。
- 「寂しい」で「孤独」の本が見つかるように、言い換えの辞書（類語）を使います。
- 「愛」「死」「本」のような1字のキーワードは、熟語の一部では当てません（「資本主義」の「本」、「精神」の「神」、「必死」の「死」）。「死にたい」「本が好き」のように、かなが続く書き方なら当たります。「恋愛」「恋人」は言い換えの辞書で「愛」「恋」につなげています。
- 結果のカードには、ジャンル・一致の度合い・表紙・紹介文（2行まで）・キーワードを出します。
- 「同じキーワードの本を探す」を押すと、その本のキーワードで探し直します。

**本の詳細ページ**（`/books/{id}`）

- 紹介文の全文を出します。
- **日本語の版**：出版社・訳者・刊行年・表紙を表で比べられます。最初は閉じていて、見出しを押すと開きます。今は10作品・45版が入っています。
- **この本とつながる本**：「次に読む」「共通テーマ」「対照」などのつながりを、理由・共通点・相違点と一緒にカードで出します。

**表紙について**

- 表紙は、登録した版を ISBN で Google Books から引いたものだけを出します。版が登録されていない作品や、Google Books に表紙が無い版は、書名と著者名の仮の表紙になります。
- Google Books の表紙を出している画面にだけ、Google の帰属表示を出します。版ごとに Google ブックスへのリンクも出します。
- 表紙の削除依頼などは [GitHub Issues](https://github.com/ishi-0409/Yomitugi/issues) で受け付けます（ページの下に案内があります）。

## 目指していること

古典文学に興味があっても、作品が多すぎて最初の一冊を選べず、読んだ後も次に何を読めばいいか分からない。そんな大学生・若手社会人を主な対象にしています。

| 項目 | 今 | 目標 |
|---|---|---|
| 探し方 | キーワードと類語の一致 | 入力した文章の意味が近い作品を探す（ベクトル検索） |
| 作品のつながり | 手で確かめたつながりを JSON で持つ | 根拠つきの関係グラフを DB で持つ |
| 出版版 | 出版社・訳者・刊行年・表紙 | 加えて、ページ数・翻訳の特徴・注釈の有無・読み進めるヒント |
| データの管理 | CSV と取り込みツール | ログインして使う管理画面 |
| テスト | 自動テストはまだ無い | 受け入れ条件と、検索の評価用データで確かめる |

目標の詳しい仕様、画面の流れ、データの形（ER 図）、まだ決まっていないこと（未決要件）は [REQUIREMENTS.md](REQUIREMENTS.md) にまとめています。

## しくみ

```text
ブラウザ
├── CloudFront → S3（React / Vite の画面）
└── API Gateway → Lambda（FastAPI / Mangum） → DynamoDB
```

| 部分 | 使っているもの |
|---|---|
| 画面 | React 19 / Vite / React Router |
| API | Python 3.12 / FastAPI / Mangum（FastAPI を Lambda で動かす） |
| DB | DynamoDB：本の表 `library-books`、版の表 `library-editions` |
| インフラ | AWS（Lambda / API Gateway / S3 / CloudFront）、Terraform で定義 |
| デプロイ | GitHub Actions（`main` に push すると動く） |

**API**

| 道 | 返すもの |
|---|---|
| `GET /match?input=検索文` | キーワードが1つ以上一致した本を、一致の多い順に |
| `GET /books/{id}` | 本1冊と、その本の日本語の版の一覧（`editions`） |

作品同士のつながりは、今は DB ではなく画面側の `frontend/src/workRelations.json` に持っています。

## 手元で動かす

### 画面だけ動かす

```bash
cd frontend
npm ci
npm run dev
```

`http://localhost:5173` で開きます。ただし、本番の API は本番のサイトからの通信しか受け付けません（CORS）。そのため、手元の画面から本番の API を呼ぶと失敗します。本を表示するには、次の「API も手元で動かす」が必要です。

### API も手元で動かす

AWS の認証情報（DynamoDB を読める権限）が必要です。手元の API も、本番と同じ DynamoDB を読みます。

```bash
pip install -r backend/requirements.txt uvicorn
cd backend
uvicorn main:app --reload --port 8000
```

画面からこの API を使うには、`frontend/.env.local` を作って次の1行を書き、`npm run dev` をやり直します。

```text
VITE_API_URL=http://127.0.0.1:8000
```

### 確かめる

```bash
pip install -r backend/requirements-dev.txt
python -m pytest backend       # backend のテスト（backend/tests/）

cd frontend
npm test                       # 画面のテスト（src/ の *.test.js）
npm run lint
npm run build
```

- コードは、先にテストを書いて失敗を確かめてから実装します（`AGENTS.md` の「Test-first development」）。
- PR を開くと、GitHub Actions（`.github/workflows/test.yml`）が両方のテストを動かします。

## 本のデータを更新する

本と版のデータは CSV が元で、取り込みツールで DynamoDB に入れます。どちらのツールも、**何も付けずに動かすと差分を表示するだけ**で、DB には書き込みません。

| データ | 元のファイル | 取り込みツール |
|---|---|---|
| 本（作品） | `backend/books.csv` | `backend/import_books_csv.py` |
| 日本語の版 | `backend/editions.csv` | `backend/import_editions_csv.py` |
| 作品のつながり | `frontend/src/workRelations.json` | なし（画面と一緒にデプロイされる） |

```bash
pip install boto3 requests python-dotenv
python backend/import_editions_csv.py            # 差分を見るだけ
python backend/import_editions_csv.py --apply    # 差分を見てから、yes と打つと書き込む
python backend/import_editions_csv.py --no-google  # Google Books に問い合わせずに比べる
```

- 版の表紙と Google ブックスのリンクは、ISBN で Google Books から補います。ISBN が一致した版の表紙だけを使います。すでに入っている表紙は上書きしません。確かめた値が、Google の都合で入れ替わるのを防ぐためです。
- 本（作品）の取り込みでは Google Books を使いません。紹介文は `books.csv` の「紹介文」列に管理者が書いたものだけを使い、Google Books の説明文は保存しません（REQUIREMENTS.md U-20）。
- Google Books の API キーは、リポジトリ直下の `.env` に `GOOGLE_BOOKS_API_KEY` として書きます。`.env` は Git に入りません。
- 版の ISBN は、10桁でも13桁でも、ハイフンがあっても書けます。取り込むときに13桁にそろえ、チェックディジットも確かめます。
- 上下巻のように何冊かに分かれた版は、1件の版として登録し、ISBN と表紙には第1巻のものを使います。

## デプロイ

- **画面と API のコード**：`main` に push すると、GitHub Actions（`.github/workflows/deploy.yml`）がテストを動かし、通ったら画面を S3 に上げ、Lambda のコードを入れ替えます。テストが1つでも失敗したら、デプロイしません。
- **AWS の設定（表・権限・CORS など）**：`terraform/` を変えたら、手で `terraform plan` を見てから `terraform apply` します。Lambda のコードは Actions が入れるので、Terraform では扱いません。
- Lambda に新しい Python ファイルを足したときは、`deploy.yml` の `cp` の行にも足します。足し忘れると、本番の API が起動しなくなります。

## フォルダの中身

```text
library/
├── README.md          # このファイル
├── REQUIREMENTS.md    # 目標の仕様・未決要件（仕様の正本）
├── AGENTS.md          # AI に作業を頼むときの決まり（1ファイル1責務、日本語コメントなど）
├── LICENSE            # ライセンス（MIT）
├── backend/           # API（main.py）、検索、本・版の CSV と取り込みツール
├── frontend/          # 画面（React / Vite）
├── terraform/         # AWS の設定
├── docs/              # 本・つながり・版を選んだときの下書き、README の画面写真
└── .github/workflows/ # デプロイの手順
```

`docs/` の下書きには、本やつながりや版を、どんな理由で選んだかが残っています。

- [docs/books_expansion_draft.md](docs/books_expansion_draft.md)：本の追加候補
- [docs/relations_draft.md](docs/relations_draft.md)：作品同士のつながり
- [docs/editions_first_batch_draft.md](docs/editions_first_batch_draft.md)：最初の10作品の版

作業のしかたの決まりは [AGENTS.md](AGENTS.md) にあります。仕様で迷ったら [REQUIREMENTS.md](REQUIREMENTS.md) を正とし、「未決要件」に載っていることは、決まるまで実装しません。

## ライセンス

[MIT License](LICENSE) です。著作権表示とライセンス文を残せば、商用・非商用を問わず、使う・改変する・配布することができます。
