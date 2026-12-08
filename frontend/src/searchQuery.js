// 検索文の最大文字数（REQUIREMENTS.md「検索入力」の異常系に準拠）
export const MAX_QUERY_LENGTH = 200

/**
 * 検索文の文字数が上限以内かを確認する。
 * 検索欄からの送信と、URL の ?q= を直接開いたときの両方で同じ基準を使うために共通化している。
 * 空欄は呼び出し側で別に扱う（検索欄では揺れ、URL では検索トップ）ため、ここでは問題なしとして扱う。
 * @param {string} text 検索文（前後の空白は内部で除いて数える）
 * @returns {string} 上限を超えていればエラー文言、なければ空文字
 */
export function getQueryLengthError(text) {
  const length = text.trim().length
  if (length > MAX_QUERY_LENGTH) {
    return `${MAX_QUERY_LENGTH}文字以内で入力してください（現在 ${length} 文字）`
  }
  return ''
}
