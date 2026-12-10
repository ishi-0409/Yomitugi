import { Link } from 'react-router'
import BookCover from './BookCover'

/**
 * 検索結果の本1冊を、表紙・ジャンル・マッチ度・キーワード・操作ボタン付きのカードで表示する。
 * 表紙の無い本では、書名と著者名を書いた仮の表紙を出す。
 * Google ブックスのページがある本には、そこへの外部リンクも添える。
 * 「似た本を見る」の結果では、元の本と共通のキーワードを目立たせ、「『元の本』と共通：…」と添えて、
 * どこが似ているのかを示す（#11）。
 * @param {object} props
 * @param {object} props.book 表示する本（API の検索結果1件）。id があれば「詳細を見る」から本の詳細ページへ移れる
 * @param {(book: object) => void} props.onSimilar 「似た本を見る」を押したときに、その本を渡して呼ぶ関数
 * @param {{ title: string, query: string } | null} [props.similarSource] 似た本の表示中なら、元の本の書名と、
 *   検索に使った元の本のキーワードの文。普通の検索では null
 */
function BookCard({ book, onSimilar, similarSource = null }) {
  
  const maxScore = 5
  const score = book.score
  // 元の本と共通のキーワード（似た本の表示中だけ）
  const sharedKeywords = similarSource
    ? findSharedKeywords(book.ideology_keywords, similarSource.query)
    : []
  const sharedSet = new Set(sharedKeywords)

  return (
    <div className="book-card">
      
      {/*本の表紙画像 */}
      <BookCover
        title={book.title}
        author={book.author}
        coverUrl={book.cover_image_url}
        accentColor={book.genre_color}
      />

      {/*本の情報 */}
      <div className="book-info">

        {/*本のバッジ */}
        <div className="book-header">
          {book.genre && (
            <span
              className="genre-badge"
              style={{ backgroundColor: book.genre_color || '#999' }}
            >
              {book.genre}
            </span>
          )}
          
          {/*マッチ度*/}
          <div className="score-dots">
            <span>マッチ度</span>
            {Array.from({ length: maxScore }, (_, i) => (
              <span key={i} className={`dot ${i < score ? 'filled' : ''}`} />
            ))}
          </div>
        </div>

        <h2>{book.title}</h2>
        <p className="author">{book.author}</p>

        {/* 著者メッセージ */}
        {book.author_message && (
          <p className="author-message">{book.author_message}</p>
        )}

        {/* 似た本の表示中は、元の本と共通のキーワードを文でも示す（色だけに頼らないため） */}
        {sharedKeywords.length > 0 && (
          <p className="shared-keywords">
            『{similarSource.title}』と共通：{sharedKeywords.join('・')}
          </p>
        )}

        {/* キーワードタグ（元の本と共通のものは色を変える）*/}
        <div className="keywords">
          {book.ideology_keywords.map((keyword, i) => (
            <span key={i} className={sharedSet.has(keyword) ? 'tag tag-shared' : 'tag'}>
              {keyword}
            </span>
          ))}
        </div>

        {/* アクションボタン */}
        <div className="book-actions">
          {/*似ている本 */}
          <button
            type="button"
            className="similar-btn"
            onClick={() => onSimilar(book)}
          >
            似た本を見る
          </button>
          
          {/* このサイトの本の詳細ページへ */}
          {book.id && (
            <Link to={`/books/${encodeURIComponent(book.id)}`} className="preview-btn">
              詳細を見る
            </Link>
          )}

          {/* Google Books API の利用条件で、表示する本ごとに Google ブックスのページへのリンクが求められるため。
              主な操作より目立たないよう、ボタンではなく文字のリンクで右端に置く */}
          {book.preview_url && (
            <a
              href={book.preview_url}
              target="_blank"
              rel="noopener noreferrer"
              className="google-books-link"
            >
              Google ブックスで見る ↗
            </a>
          )}
        </div>
      </div>
    </div>
  )
}

/**
 * 本のキーワードのうち、元の本のキーワードの文に含まれるものを、本での並び順のまま返す。
 * API の点数（本のキーワードが検索文に含まれる数）と同じ考え方で数えるので、
 * 「孤独」と「孤独感」のような部分一致も共通として扱う。類語による一致は含めない。
 * @param {string[]} keywords 結果の本のキーワード
 * @param {string} sourceQuery 元の本のキーワードを空白でつないだ文
 * @returns {string[]} 共通のキーワード（無ければ空の配列）
 */
function findSharedKeywords(keywords, sourceQuery) {
  const source = sourceQuery.toLowerCase()
  return (keywords ?? []).filter((keyword) => keyword && source.includes(keyword.toLowerCase()))
}

export default BookCard
