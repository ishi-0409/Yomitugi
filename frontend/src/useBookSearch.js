import { useEffect, useState } from 'react'
import { fetchMatchingBooks } from './bookSearchApi'

// 検索に失敗したときに利用者へ見せる文言
const SEARCH_ERROR_MESSAGE = '検索に失敗しました。サーバーが起動しているか確認してください。'

/**
 * 検索文が変わるたびに本を検索し、結果・読み込み中・エラーの状態を返すフック。
 * 検索文が変わったら前の通信は中断するので、「戻る」を連打しても古い応答で結果が上書きされない。
 * @param {string} query 検索文。空文字なら検索せず、結果も空にする
 * @returns {{
 *   books: object[],
 *   loading: boolean,
 *   error: string | null,
 *   searched: boolean,
 *   reload: () => void,
 * }} books は表示する本（読み込み中は直前の結果を残す）、searched はこの検索文の結果が届いたか、reload は同じ検索文での再検索
 */
export function useBookSearch(query) {
  // 同じ検索文でもう一度検索したいときに増やす番号
  const [reloadCount, setReloadCount] = useState(0)
  // 最後に届いた検索結果。どの依頼に対する結果かを requestKey で持つ
  const [result, setResult] = useState(null)

  // 「どの検索文の何回目の依頼か」を表す識別子
  const requestKey = `${reloadCount}:${query}`

  useEffect(() => {
    if (!query) return undefined
    const controller = new AbortController()
    fetchMatchingBooks(query, controller.signal)
      .then((books) => setResult({ requestKey, books, error: null }))
      .catch(() => {
        if (controller.signal.aborted) return
        setResult({ requestKey, books: [], error: SEARCH_ERROR_MESSAGE })
      })
    return () => controller.abort()
  }, [query, requestKey])

  const active = Boolean(query)
  const done = active && result?.requestKey === requestKey

  /**
   * 検索文を変えずにもう一度検索する（同じ語で検索ボタンを押したときに使う）。
   */
  const reload = () => {
    setReloadCount((count) => count + 1)
  }

  return {
    books: active ? (result?.books ?? []) : [],
    loading: active && !done,
    error: done ? result.error : null,
    searched: done,
    reload,
  }
}
