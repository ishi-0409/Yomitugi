/**
 * 「同じキーワードの本を探す」で検索したときに、検索結果の上へ出す見出し。
 * 検索欄に単語が入るだけだと何が起きたのか分からないため、
 * どの本と同じキーワードの本を、どのキーワードで探しているのかを示す。
 * @param {object} props
 * @param {string} props.title 「同じキーワードの本を探す」を押した元の本の書名
 * @param {string} props.query 検索に使っているキーワードを空白でつないだ文
 */
function SimilarHeading({ title, query }) {
  // 空白区切りのキーワードを「・」でつないで読みやすくする
  const keywords = query.split(/\s+/).filter(Boolean).join('・')

  return (
    <div className="similar-heading">
      <h2>『{title}』と同じキーワードの本</h2>
      <p>キーワード「{keywords}」で探しています</p>
    </div>
  )
}

export default SimilarHeading
