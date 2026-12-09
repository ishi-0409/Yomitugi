import { API_BASE_URL } from './apiBaseUrl'

/**
 * 本の詳細ページに出すため、id を指定して本を1冊 API から取得する。
 * @param {string} bookId 本の id（URL の /books/:bookId の部分）
 * @param {AbortSignal} signal 不要になった通信を途中で止めるためのシグナル
 * @returns {Promise<object | null>} 本の情報。その id の本がなければ null
 * @throws {Error} 404 以外の失敗をサーバーが返したとき、通信に失敗したとき、signal で中断されたとき
 */
export async function fetchBook(bookId, signal) {
  const res = await fetch(`${API_BASE_URL}/books/${encodeURIComponent(bookId)}`, { signal })
  if (res.status === 404) return null
  if (!res.ok) throw new Error(`サーバーエラー (${res.status})`)
  return res.json()
}
