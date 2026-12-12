import { useEffect } from 'react'
import { Link, useParams } from 'react-router'
import AppHeader from './AppHeader'
import BackLink from './BackLink'
import BookCover from './BookCover'
import RelationCardList from './RelationCardList'
import EditionsSection from './EditionsSection'
import GoogleBooksAttribution from './GoogleBooksAttribution'
import { hasGoogleBooksCover } from './googleBooksCover'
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
 * 上部の表紙と「Google ブックスで見る」は、検索結果のカードと同じ代表の版（定番の版、無ければ最初の版）のものにする。
 * 一覧と詳細で表紙が変わると別の本に見えるため。代表の版に表紙が無ければ、別の版の表紙で代用せず仮の表紙を出す。
 * 版の無い作品も、書名で検索した作品の表紙は別の版のことがあるため出さず、仮の表紙にする（#34）。
 * Google ブックスの帰属表示は、このページ（上部の表紙と版の比較表）に Google の表紙が1つでもあるときだけ出す（U-20）。
 * 本が見つからないとき・読み込みに失敗したときは、本の情報を出さずに案内と戻る導線を出す。
 * ページ上部の「戻る」は、「よみつぎについて」と同じ見た目・動きにするため共通部品（BackLink）を使う。
 */
function BookDetailPage() {
  const { bookId } = useParams()
  const { book, loading, notFound, error, reload } = useBook(bookId)
  const relations = getRelationsForWork(bookId)
  // 作品の初出年の表示（分からなければ空文字で、何も出さない）
  const yearLabel = formatFirstPublishedYear(book?.first_published_year)
  // 著者名での検索結果の URL（著者欄が空なら空文字で、リンクにしない）
  const authorUrl = authorSearchUrl(book?.author)
  // 代表の版。API は定番の版を先頭にして版を返すので、先頭の版が検索結果のカードと同じ版になる（版の無い作品は undefined）
  const edition = book?.editions?.[0]
  const coverUrl = edition?.cover_image_url ?? ''
  const previewUrl = edition?.preview_url ?? ''
  // 上部の表紙も版の比較表の表紙も、どれも book.editions の版のものなので、その中に Google の表紙があるかで決める
  const showGoogleAttribution = hasGoogleBooksCover(book?.editions)

  // つながる先の本へ移ったとき、前の本のスクロール位置のままにならないよう先頭へ戻す
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [bookId])

  return (
    <div className="container">
      <AppHeader />

      <BackLink />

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
              coverUrl={coverUrl}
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
              {previewUrl && (
                <a
                  href={previewUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="external-link"
                >
                  Google ブックスで見る<ExternalLinkIcon />
                </a>
              )}
              {showGoogleAttribution && <GoogleBooksAttribution />}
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
