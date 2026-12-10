/**
 * 著者欄の文字列から、著者名で検索するときの検索文を作る。
 * 「ケイト・ラワース, 黒輪篤嗣」のように訳者などが続く場合は最初の著者だけ、
 * 「ブルデュー,P.(ピエール)」の括弧書きは除く（API の著者名の判定 author_matching.py と同じきまり）。
 * @param {string | null | undefined} author 本の著者欄
 * @returns {string} 検索文（例: 「ケイト・ラワース」）。著者欄が空なら空文字
 */
export function authorSearchQuery(author) {
  const mainAuthor = (author ?? '').split(/[,，、]/)[0]
  return mainAuthor.replace(/[(（].*?[)）]/g, '').trim()
}

/**
 * 著者名での検索結果ページの URL を作る。
 * @param {string | null | undefined} author 本の著者欄
 * @returns {string} 「/?q=著者名」の URL。著者欄が空なら空文字（リンクを出さない）
 */
export function authorSearchUrl(author) {
  const query = authorSearchQuery(author)
  return query ? `/?${new URLSearchParams({ q: query })}` : ''
}
