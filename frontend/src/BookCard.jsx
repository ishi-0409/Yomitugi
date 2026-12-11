import { Link } from 'react-router'
import BookCover from './BookCover'
import { formatFirstPublishedYear } from './firstPublishedYear'
import ExternalLinkIcon from './ExternalLinkIcon'
import RepresentativeEdition from './RepresentativeEdition'

/**
 * 検索結果の本1冊を、表紙・ジャンル・初出年・キーワード・操作ボタン付きのカードで表示する。
 * 関連度は並び順で示すので、カードごとには出さない（REQUIREMENTS.md）。
 * 出版版が登録されている作品では、代表の版（定番の版）の表紙・出版社・訳者を出し、「他の版 N件」を添える。
 * 代表の版に表紙が無いときは、書いてある出版社と食い違わないよう、作品の表紙で代用せず仮の表紙を出す。
 * 出版版の無い作品では、これまでどおり作品の表紙を出す。表紙の無い本では、書名と著者名を書いた仮の表紙を出す。
 * Google ブックスのページがある本には、そこへの外部リンクも添える（代表の版を出すときは、その版のページ）。
 * 「同じキーワードの本を探す」の結果では、元の本と共通のキーワードのタグの色を変え、どこが似ているのかを示す（#11）。
 * どの本に似た本かは結果の上の見出しで分かるので、カードには共通のタグの色だけを出す。
 * @param {object} props
 * @param {object} props.book 表示する本（API の検索結果1件）。id があれば「詳細を見る」から本の詳細ページへ移れる
 * @param {(book: object) => void} props.onSimilar 「同じキーワードの本を探す」を押したときに、その本を渡して呼ぶ関数
 * @param {string} [props.similarQuery] 似た本の表示中なら、検索に使った元の本のキーワードの文。普通の検索では空文字
 */
function BookCard({ book, onSimilar, similarQuery = '' }) {
  // 初出年の表示（「1866年」など。分からなければ空文字で、何も出さない）
  const yearLabel = formatFirstPublishedYear(book.first_published_year)
  // 元の本と共通のキーワード（似た本の表示中だけ）
  const sharedSet = new Set(similarQuery ? findSharedKeywords(book.ideology_keywords, similarQuery) : [])
  // 代表の版（出版版の無い作品では null）。表紙と Google ブックスのページは、出している版のものにそろえる
  const edition = book.representative_edition
  const coverUrl = edition ? edition.cover_image_url : book.cover_image_url
  const previewUrl = edition ? edition.preview_url : book.preview_url

  return (
    <div className="book-card">
      
      {/*本の表紙画像 */}
      <BookCover
        title={book.title}
        author={book.author}
        coverUrl={coverUrl}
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
          
          {/* 初出年 */}
          {yearLabel && <span className="first-published-year">{yearLabel}</span>}
        </div>

        <h2>{book.title}</h2>
        <p className="author">{book.author}</p>

        {/* 代表の版と、ほかの版の数 */}
        {edition && (
          <RepresentativeEdition bookId={book.id} edition={edition} editionCount={book.edition_count} />
        )}

        {/* 著者メッセージ */}
        {book.author_message && (
          <p className="author-message">{book.author_message}</p>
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
          {/* 同じキーワードの本（編集者が選ぶ詳細ページの「次に読む」と区別するため、キーワードで探すことを名前で示す） */}
          <button
            type="button"
            className="similar-btn"
            onClick={() => onSimilar(book)}
          >
            同じキーワードの本を探す
          </button>
          
          {/* このサイトの本の詳細ページへ */}
          {book.id && (
            <Link to={`/books/${encodeURIComponent(book.id)}`} className="preview-btn">
              詳細を見る
            </Link>
          )}

          {/* Google Books API の利用条件で、表示する本ごとに Google ブックスのページへのリンクが求められるため。
              主な操作より目立たないよう、ボタンではなく文字のリンクで右端に置く */}
          {previewUrl && (
            <a
              href={previewUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="google-books-link"
            >
              Google ブックスで見る<ExternalLinkIcon />
            </a>
          )}
        </div>
      </div>
    </div>
  )
}

/**
 * 本のキーワードのうち、元の本のキーワードと共通のものを、本での並び順のまま返す。
 * API のキーワードの当たり（backend/matching.py の keyword_matches）と同じきまりで判定する。
 * キーワードが元の文に含まれるとき（「孤独」と「孤独感」の文）も、元の語がキーワードに含まれるとき
 * （元の「孤独」と本の「孤独感」）も共通として扱う。類語による一致は含めない。
 * @param {string[]} keywords 結果の本のキーワード
 * @param {string} sourceQuery 元の本のキーワードを空白でつないだ文
 * @returns {string[]} 共通のキーワード（無ければ空の配列）
 */
function findSharedKeywords(keywords, sourceQuery) {
  const source = sourceQuery.toLowerCase()
  const sourceWords = source.split(/\s+/).filter((word) => word)
  return (keywords ?? []).filter((keyword) => {
    if (!keyword) return false
    const kw = keyword.toLowerCase()
    return source.includes(kw) || sourceWords.some((word) => kw.includes(word))
  })
}

export default BookCard
