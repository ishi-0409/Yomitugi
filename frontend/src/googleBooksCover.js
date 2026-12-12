// 表紙の取得元が Google Books であることを表す値（API の cover_source。backend/google_books_isbn_lookup.py と同じ）
const GOOGLE_BOOKS_SOURCE = 'google_books'

/**
 * 版の表紙が Google Books から取ったものかどうかを返す。
 * Google ブックスの帰属表示を、Google の表紙を実際に出している画面にだけ出すために使う（REQUIREMENTS.md U-20）。
 * @param {{ cover_image_url?: string, cover_source?: string } | null | undefined} edition 版（無ければ false）
 * @returns {boolean} 表紙の URL があり、取得元が Google Books なら true
 */
export function isGoogleBooksCover(edition) {
  return Boolean(edition?.cover_image_url) && edition.cover_source === GOOGLE_BOOKS_SOURCE
}

/**
 * 版の一覧に、Google Books の表紙が1つでもあるかを返す。
 * @param {Array<object | null | undefined>} editions 版の一覧（null・undefined が混じってもよい）
 * @returns {boolean} 1つでもあれば true
 */
export function hasGoogleBooksCover(editions) {
  return (editions ?? []).some(isGoogleBooksCover)
}
