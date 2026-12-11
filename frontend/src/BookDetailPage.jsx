import { useEffect } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router'
import AppHeader from './AppHeader'
import BookCover from './BookCover'
import RelationCardList from './RelationCardList'
import EditionsSection from './EditionsSection'
import GoogleBooksAttribution from './GoogleBooksAttribution'
import SiteFooter from './SiteFooter'
import { useBook } from './useBook'
import { getRelationsForWork } from './workRelationLookup'
import { formatFirstPublishedYear } from './firstPublishedYear'
import { authorSearchQuery, authorSearchUrl } from './authorSearch'
import ExternalLinkIcon from './ExternalLinkIcon'
import './App.css'

/**
 * 本の詳細ページ（URL は /books/:bookId）。
 * 本の情報（作品の初出年を含む）、日本語の版の比較表（版が登録されている作品だけ。最初は閉じておく）、その本とつながる本のカード一覧（理由を添えて選んだ本であることの一言説明付き）を表示し、
 * つながる先の本の詳細ページへ移れるようにする。
 * 著者名を押すと、その著者名での検索結果へ移り、同じ著者のほかの作品を探せる。
 * 本が見つからないとき・読み込みに失敗したときは、本の情報を出さずに案内と戻る導線を出す。
 */
function BookDetailPage() {
  const { bookId } = useParams()
  const location = useLocation()
  const navigate = useNavigate()
  const { book, loading, notFound, error, reload } = useBook(bookId)
  const relations = getRelationsForWork(bookId)
  // 作品の初出年の表示（分からなければ空文字で、何も出さない）
  const yearLabel = formatFirstPublishedYear(book?.first_published_year)
  // 著者名での検索結果の URL（著者欄が空なら空文字で、リンクにしない）
  const authorUrl = authorSearchUrl(book?.author)
  // このサイトの中から移ってきたか（URL を直接開いたときは key が 'default' になる）
  const cameFromThisSite = location.key !== 'default'

  // つながる先の本へ移ったとき、前の本のスクロール位置のままにならないよう先頭へ戻す
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [bookId])

  return (
    <div className="container">
      <AppHeader />

      <nav className="detail-back">
        {cameFromThisSite ? (
          <button type="button" className="back-link" onClick={() => navigate(-1)}>
            ← 前のページに戻る
          </button>
        ) : (
          <Link to="/" className="back-link">← 検索トップへ</Link>
        )}
      </nav>

      {loading && <p className="loading">読み込み中...</p>}

      {!loading && error && (
        <div className="error">
          <p>{error}</p>
          <button type="button" onClick={reload}>もう一度読み込む</button>
        </div>
      )}

      {!loading && notFound && (
        <div className="no-results">
          <p>この本は見つかりませんでした。削除されたか、URL が間違っている可能性があります。</p>
          <Link to="/">検索トップへ</Link>
        </div>
      )}

      {!loading && book && (
        <>
          <article className="book-detail">
            <BookCover
              title={book.title}
              author={book.author}
              coverUrl={book.cover_image_url}
              accentColor={book.genre_color}
            />
            <div className="book-detail-info">
              {book.genre && (
                <span
                  className="genre-badge"
                  style={{ backgroundColor: book.genre_color || '#999' }}
                >
                  {book.genre}
                </span>
              )}
              <h2>{book.title}</h2>
              <p className="author">
                {authorUrl ? (
                  <Link
                    to={authorUrl}
                    className="author-link"
                    title={`${authorSearchQuery(book.author)}の作品を探す`}
                  >
                    {book.author}
                  </Link>
                ) : (
                  book.author
                )}
              </p>
              {yearLabel && <p className="book-detail-year">初出 {yearLabel}</p>}
              {book.author_message && (
                <p className="book-detail-message">{book.author_message}</p>
              )}
              <div className="keywords">
                {book.ideology_keywords.map((keyword) => (
                  <span key={keyword} className="tag">{keyword}</span>
                ))}
              </div>
              {book.preview_url && (
                <a
                  href={book.preview_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="external-link"
                >
                  Google ブックスで見る<ExternalLinkIcon />
                </a>
              )}
              <GoogleBooksAttribution />
            </div>
          </article>

          {book.editions?.length > 0 && (
            <EditionsSection editions={book.editions} />
          )}

          <section className="relations-section" aria-labelledby="relations-heading">
            <h2 id="relations-heading">この本とつながる本</h2>
            {relations.length > 0 ? (
              <>
                {/* 検索結果の「同じキーワードの本を探す」（自動で集める）と違い、理由を添えて選んだ本だと示す。
                    「次に読む」の順番は各カードの文が書名で示すので、ここでは説明しない */}
                <p className="relations-lead">
                  この本とつながる本を、つながる理由を添えて紹介しています。
                </p>
                <RelationCardList relations={relations} currentTitle={book.title} />
              </>
            ) : (
              <p className="no-relations">
                この本のつながりは、まだ登録されていません。
                <Link to="/">検索に戻る</Link>
              </p>
            )}
          </section>
        </>
      )}

      <SiteFooter />
    </div>
  )
}

export default BookDetailPage
