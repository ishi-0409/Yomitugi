/**
 * 作品の初出年を、画面に出す文字にする。
 * 紀元1世紀の古典（セネカなど）は「49年」だけだと何の年か分かりにくいので、
 * 1000年より前の年には「紀元」を付ける。
 * @param {number | null | undefined} year 初出年（API の first_published_year）
 * @returns {string} 「1866年」「紀元49年」など。年が無ければ空文字
 */
export function formatFirstPublishedYear(year) {
  if (year === null || year === undefined) return ''
  return year < 1000 ? `紀元${year}年` : `${year}年`
}
