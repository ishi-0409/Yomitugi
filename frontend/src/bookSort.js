// 検索結果の並び順（URL の ?sort= に入れる値）。関連度順は初期表示なので URL には入れない
export const SORT_RELEVANCE = 'relevance'
export const SORT_OLDEST = 'oldest'
export const SORT_NEWEST = 'newest'

// 並び順の選択肢（画面に出す順）
export const SORT_OPTIONS = [
  { value: SORT_RELEVANCE, label: '関連度順' },
  { value: SORT_OLDEST, label: '初出年の古い順' },
  { value: SORT_NEWEST, label: '初出年の新しい順' },
]

/**
 * URL の ?sort= の値を、使える並び順に直す。知らない値や空なら関連度順にする。
 * @param {string | null} raw URL の ?sort= の値
 * @returns {string} SORT_RELEVANCE・SORT_OLDEST・SORT_NEWEST のどれか
 */
export function parseSortOrder(raw) {
  return raw === SORT_OLDEST || raw === SORT_NEWEST ? raw : SORT_RELEVANCE
}

/**
 * 検索結果の本を、選んだ並び順に並べ直した新しい配列を返す（元の配列は変えない）。
 * API は関連度の高い順に返すので、関連度順ならそのまま返す。
 * 初出年順では、初出年の分からない本を最後に置き、同じ年の本どうしは関連度順を保つ
 * （REQUIREMENTS.md「推薦結果の並べ替え」）。
 * @param {Array<{ first_published_year?: number | null }>} books 関連度の高い順の本
 * @param {string} order 並び順
 * @returns {object[]} 並べ直した本
 */
export function sortBooks(books, order) {
  if (order !== SORT_OLDEST && order !== SORT_NEWEST) return books
  const direction = order === SORT_OLDEST ? 1 : -1
  // Array.prototype.sort は同じ値の順番を保つので、同じ年の本は関連度順のまま残る
  return [...books].sort((a, b) => {
    const yearA = a.first_published_year ?? null
    const yearB = b.first_published_year ?? null
    if (yearA === yearB) return 0
    if (yearA === null) return 1
    if (yearB === null) return -1
    return (yearA - yearB) * direction
  })
}
