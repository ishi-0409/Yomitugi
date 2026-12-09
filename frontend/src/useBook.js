import { useEffect, useState } from 'react'
import { fetchBook } from './bookDetailApi'

// 本の取得に失敗したときに利用者へ見せる文言
const BOOK_ERROR_MESSAGE = '本の情報を読み込めませんでした。通信状況を確かめて、もう一度お試しください。'

/**
 * 本の id が変わるたびに本を1冊取得し、本・読み込み中・見つからない・エラーの状態を返すフック。
 * id が変わったら前の通信は中断するので、つながりの先へ続けて移っても古い本で上書きされない。
 * @param {string} bookId 本の id
 * @returns {{
 *   book: object | null,
 *   loading: boolean,
 *   notFound: boolean,
 *   error: string | null,
 *   reload: () => void,
 * }} notFound はその id の本がないとき true、reload は同じ id での再取得
 */
export function useBook(bookId) {
  // 同じ id でもう一度取得したいときに増やす番号
  const [reloadCount, setReloadCount] = useState(0)
  // 最後に届いた結果。どの依頼に対する結果かを requestKey で持つ
  const [result, setResult] = useState(null)

  // 「どの id の何回目の依頼か」を表す識別子
  const requestKey = `${reloadCount}:${bookId}`

  useEffect(() => {
    const controller = new AbortController()
    fetchBook(bookId, controller.signal)
      .then((book) => setResult({ requestKey, book, error: null }))
      .catch(() => {
        if (controller.signal.aborted) return
        setResult({ requestKey, book: null, error: BOOK_ERROR_MESSAGE })
      })
    return () => controller.abort()
  }, [bookId, requestKey])

  const done = result?.requestKey === requestKey

  /**
   * 取得に失敗したときに、同じ id でもう一度取得する。
   */
  const reload = () => {
    setReloadCount((count) => count + 1)
  }

  return {
    book: done ? result.book : null,
    loading: !done,
    notFound: done && !result.error && !result.book,
    error: done ? result.error : null,
    reload,
  }
}
