import { API_BASE_URL } from './apiBaseUrl'

/**
 * 検索文に合う本の一覧を API から取得する。
 * @param {string} input 検索文（前後の空白を除いたもの）
 * @param {AbortSignal} signal 不要になった通信を途中で止めるためのシグナル
 * @returns {Promise<object[]>} マッチした本の一覧
 * @throws {Error} サーバーが失敗を返したとき、通信に失敗したとき、signal で中断されたとき
 */
export async function fetchMatchingBooks(input, signal) {
  const res = await fetch(`${API_BASE_URL}/match?input=${encodeURIComponent(input)}`, { signal })
  if (!res.ok) throw new Error(`サーバーエラー (${res.status})`)
  return res.json()
}
