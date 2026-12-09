import { Link } from 'react-router'

/**
 * 検索結果の本1冊を、表紙・ジャンル・マッチ度・キーワード・操作ボタン付きのカードで表示する。
 * @param {object} props
 * @param {object} props.book 表示する本（API の検索結果1件）。id があれば「詳細を見る」から本の詳細ページへ移れる
 * @param {(book: object) => void} props.onSimilar 「似た本を見る」を押したときに、その本を渡して呼ぶ関数
 */
function BookCard({ book, onSimilar }) {
  
  const maxScore = 5
  const score = book.score

  return (
    <div className="book-card">
      
      {/*本の表紙画像 */}
      {book.cover_image_url ? (
        <img src={book.cover_image_url} alt={book.title} className="cover-image" />
      ) : (
        <div className="cover-placeholder" />
      )}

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

        {/* キーワードタグ*/}
        <div className="keywords">
          {book.ideology_keywords.map((keyword, i) => (
            <span key={i} className="tag">{keyword}</span>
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
          
          {/* このサイトの本の詳細ページへ（Google Books へのリンクは詳細ページに置く） */}
          {book.id && (
            <Link to={`/books/${encodeURIComponent(book.id)}`} className="preview-btn">
              詳細を見る
            </Link>
          )}
        </div>
      </div>
    </div>
  )
}

export default BookCard
