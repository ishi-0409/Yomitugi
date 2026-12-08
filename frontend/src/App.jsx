import { useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import SearchForm from './SearchForm'
import BookCard from './BookCard'
import { getQueryLengthError } from './searchQuery'
import { useBookSearch } from './useBookSearch'
import './App.css'

/**
 * 検索トップと検索結果を表示するページ全体。
 * 検索語は URL の ?q= を正本とし、検索するたびに URL を変えてブラウザ履歴に積む。
 * これにより「戻る」「進む」・URL の直接表示・再読み込みでも同じ検索結果を表示できる。
 */
function App() {
  const [searchParams, setSearchParams] = useSearchParams()
  // URL に入っている検索語（前後の空白は除く）
  const query = (searchParams.get('q') ?? '').trim()
  // URL の検索語が長すぎるときのエラー文言（問題なければ空文字）
  const queryLengthError = getQueryLengthError(query)

  // 検索欄に入力中の文（URL とは別に、打っている途中の文を持つ）
  const [searchInput, setSearchInput] = useState(query)
  // 検索欄の下に表示する入力エラー
  const [inputError, setInputError] = useState(queryLengthError)
  // 検索欄を最後に合わせた URL の検索語
  const [syncedQuery, setSyncedQuery] = useState(query)

  // 「戻る」「進む」などで URL の検索語が変わったら、検索欄とエラー表示をそれに合わせる
  if (query !== syncedQuery) {
    setSyncedQuery(query)
    setSearchInput(query)
    setInputError(queryLengthError)
  }

  // 長すぎる検索語は API に送らない
  const { books, loading, error, searched, reload } = useBookSearch(queryLengthError ? '' : query)

  /**
   * 検索語を URL の ?q= に入れて検索する（ブラウザ履歴に1件積む）。
   * 今の URL と同じ検索語なら、履歴を増やさずに検索だけやり直す。
   * @param {string} input 検索語（空や空白だけなら何もしない）
   */
  const handleSearch = (input) => {
    const nextQuery = input.trim()
    if (!nextQuery) return
    if (nextQuery === query) {
      reload()
      return
    }
    setSearchParams({ q: nextQuery })
  }

  /**
   * 「似た本を見る」で、その本のキーワードを並べた文で検索し、結果の先頭が見えるよう上へ戻す。
   * @param {string[]} keywords 本の思想キーワード
   */
  const handleSimilar = (keywords) => {
    handleSearch(keywords.join(' '))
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
      <header className="app-header">
        <h1>
          <Link to="/" className="title-link" onClick={handleTitleClick}>
            思想で本を探そう
          </Link>
        </h1>
      </header>

      <SearchForm
        onSearch={handleSearch}
        value={searchInput}
        onChange={setSearchInput}
        error={inputError}
        onErrorChange={setInputError}
      />

      {loading && <p className="loading">検索中...</p>}

      {!loading && error && <p className="error">{error}</p>}

      {!loading && !error && searched && books.length === 0 && (
        <p className="no-results">マッチする本が見つかりませんでした。別のキーワードで試してみてください。</p>
      )}

      <div className="book-list">
        {books.map((book, i) => (
          <BookCard key={i} book={book} onSimilar={handleSimilar} />
        ))}
      </div>

    </div>
  )
}

export default App
