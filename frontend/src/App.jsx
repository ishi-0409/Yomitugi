import { useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import AppHeader from './AppHeader'
import SearchForm from './SearchForm'
import BookCard from './BookCard'
import SimilarHeading from './SimilarHeading'
import SortSelect from './SortSelect'
import GoogleBooksAttribution from './GoogleBooksAttribution'
import SiteFooter from './SiteFooter'
import { getQueryLengthError } from './searchQuery'
import { useBookSearch } from './useBookSearch'
import { parseSortOrder, sortBooks, SORT_RELEVANCE } from './bookSort'
import './App.css'

/**
 * 検索トップと検索結果を表示するページ全体。
 * 検索語は URL の ?q= を正本とし、検索するたびに URL を変えてブラウザ履歴に積む。
 * これにより「戻る」「進む」・URL の直接表示・再読み込みでも同じ検索結果を表示できる。
 * 結果の並び順（関連度順・初出年順）も URL の ?sort= に持ち、再読み込みしても同じ順で出す。
 * 検索する前（?q= がないとき）は、検索欄の下に「よみつぎについて」への入口を出す。
 */
function App() {
  const [searchParams, setSearchParams] = useSearchParams()
  // URL に入っている検索語（前後の空白は除く）
  const query = (searchParams.get('q') ?? '').trim()
  // URL の検索語が長すぎるときのエラー文言（問題なければ空文字）
  const queryLengthError = getQueryLengthError(query)
  // 「同じキーワードの本を探す」で検索したときの元の本の書名（普通の検索なら空文字）
  const similarTitle = (searchParams.get('similar') ?? '').trim()
  // 結果の並び順（?sort= が無い・知らない値なら関連度順）
  const sortOrder = parseSortOrder(searchParams.get('sort'))
  // 似た本の見出しを出すか（元の書名と、文字数超過でない検索語がそろったときだけ）
  const showSimilarHeading = Boolean(similarTitle && query && !queryLengthError)
  // URL に合わせて検索欄へ入れる文。似た本の表示中は、打っていない言葉が入らないよう空にする
  const inputFromUrl = showSimilarHeading ? '' : query
  // 検索欄を URL に合わせ直すかの判定に使う、URL の検索語と元の書名の組
  const urlKey = JSON.stringify([query, similarTitle])

  // 検索欄に入力中の文（URL とは別に、打っている途中の文を持つ）
  const [searchInput, setSearchInput] = useState(inputFromUrl)
  // 検索欄の下に表示する入力エラー
  const [inputError, setInputError] = useState(queryLengthError)
  // 検索欄を最後に合わせた URL の検索語と元の書名の組
  const [syncedUrlKey, setSyncedUrlKey] = useState(urlKey)

  // 「戻る」「進む」などで URL の検索語か元の書名が変わったら、検索欄とエラー表示をそれに合わせる
  if (urlKey !== syncedUrlKey) {
    setSyncedUrlKey(urlKey)
    setSearchInput(inputFromUrl)
    setInputError(queryLengthError)
  }

  // 長すぎる検索語は API に送らない
  const { books, loading, error, searched, reload } = useBookSearch(queryLengthError ? '' : query)
  // 画面に出す本。似た本の表示中は、元の本が自分のキーワードに全部一致して必ず上位に来るため、
  // API が本の ID を返さないので書名で判定して取り除く
  const matchedBooks = showSimilarHeading
    ? books.filter((book) => (book.title ?? '').trim() !== similarTitle)
    : books
  // 選んだ並び順に並べ直した本（関連度順なら API の順のまま）
  const visibleBooks = sortBooks(matchedBooks, sortOrder)
  // 似た本の表示中に、各カードへ渡す元の本のキーワードの文（共通のタグの色を変えるのに使う）
  const similarQuery = showSimilarHeading ? query : ''

  /**
   * 検索語を URL の ?q= に入れて検索する（ブラウザ履歴に1件積む）。
   * 似た本の検索なら元の書名も ?similar= に入れ、結果の上に見出しを出せるようにする。
   * 今の URL と検索語・元の書名がどちらも同じなら、履歴を増やさずに検索だけやり直す。
   * 新しい検索では並び順を関連度順に戻す（?sort= を外す）。
   * @param {string} input 検索語（空や空白だけなら何もしない）
   * @param {string} [sourceTitle] 似た本の元の書名。普通の検索では省略し、?similar= を外す
   */
  const handleSearch = (input, sourceTitle = '') => {
    const nextQuery = input.trim()
    if (!nextQuery) return
    const nextSimilar = sourceTitle.trim()
    if (nextQuery === query && nextSimilar === similarTitle) {
      reload()
      return
    }
    setSearchParams(nextSimilar ? { q: nextQuery, similar: nextSimilar } : { q: nextQuery })
  }

  /**
   * 並び順を選び直したときに、URL の ?sort= を書き換える。
   * 検索し直さず、届いている結果を並べ直すだけ。並び順の切り替えで「戻る」が埋まらないよう、履歴は積まずに置き換える。
   * @param {string} order 選んだ並び順（関連度順なら ?sort= を外す）
   */
  const handleSortChange = (order) => {
    const next = new URLSearchParams(searchParams)
    if (order === SORT_RELEVANCE) next.delete('sort')
    else next.set('sort', order)
    setSearchParams(next, { replace: true })
  }

  /**
   * 「同じキーワードの本を探す」で、その本のキーワードを並べた文で検索し、結果の先頭が見えるよう上へ戻す。
   * 元の書名も URL に残し、どの本に似た本を探しているのかを見出しで示す。
   * @param {{ title: string, ideology_keywords: string[] }} book 「同じキーワードの本を探す」を押した本
   */
  const handleSimilar = (book) => {
    handleSearch(book.ideology_keywords.join(' '), book.title)
    window.scrollTo(0, 0)
  }

  /**
   * タイトルを押したときに、検索欄とエラー表示を空にする。
   * 移動自体は Link が行う。すでにトップにいて URL が変わらない場合も、入力中の文を消すために必要。
   */
  const handleTitleClick = () => {
    setSearchInput('')
    setInputError('')
  }

  return (
    <div className="container">
      <AppHeader onTitleClick={handleTitleClick} />

      <SearchForm
        onSearch={handleSearch}
        value={searchInput}
        onChange={setSearchInput}
        error={inputError}
        onErrorChange={setInputError}
      />

      {/* 検索する前の検索トップでだけ、初めての人向けに説明ページへの入口を出す（検索結果の邪魔をしないため） */}
      {!query && (
        <p className="about-link">
          <Link to="/about">よみつぎについて</Link>
        </p>
      )}

      {showSimilarHeading && (
        <SimilarHeading title={similarTitle} query={query} />
      )}

      {loading && <p className="loading">検索中...</p>}

      {!loading && error && <p className="error">{error}</p>}

      {!loading && !error && searched && visibleBooks.length === 0 && (
        <p className="no-results">
          {/* 似た本では利用者がキーワードを打っていないので、「別のキーワードで」ではなく検索窓へ誘う */}
          {showSimilarHeading
            ? `『${similarTitle}』と同じキーワードの本は見つかりませんでした。検索窓に気になることを入れて探してみてください。`
            : 'マッチする本が見つかりませんでした。別のキーワードで試してみてください。'}
        </p>
      )}

      {/* 検索結果を出しているときだけ、結果のすぐ上に Google ブックスの帰属表示を出す */}
      {!loading && !error && visibleBooks.length > 0 && <GoogleBooksAttribution />}

      {/* 結果が2冊以上あるときだけ、並び順を選べるようにする */}
      {!loading && !error && visibleBooks.length > 1 && (
        <SortSelect value={sortOrder} onChange={handleSortChange} />
      )}

      <div className="book-list">
        {visibleBooks.map((book, i) => (
          <BookCard key={book.id ?? i} book={book} onSimilar={handleSimilar} similarQuery={similarQuery} />
        ))}
      </div>

      <SiteFooter />
    </div>
  )
}

export default App
