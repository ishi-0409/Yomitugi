import { Link } from 'react-router'
import BookCover from './BookCover'

/**
 * 検索結果の本1冊を、表紙・ジャンル・マッチ度・キーワード・操作ボタン付きのカードで表示する。
 * 表紙の無い本では、書名と著者名を書いた仮の表紙を出す。
 * Google ブックスのページがある本には、そこへの外部リンクも添える。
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

export default BookCard
