// Google Books API のブランドガイドラインが求める公式ロゴ画像（Google が配布している URL をそのまま使う）
const POWERED_BY_GOOGLE_LOGO = 'https://books.google.com/googlebooks/images/poweredby.png'

/**
 * 表紙などを Google ブックスから取得していることを示す帰属表示。
 * Google Books API の利用条件では、取得したデータを出す場所のすぐ近くに
 * 「powered by Google」のロゴを置くことが求められるため、検索結果と本の詳細の近くに置く。
 * ロゴは改変せず、ページの中で目立ちすぎない大きさで表示する。
 */
function GoogleBooksAttribution() {
  return (
    <p className="google-attribution">
      <span>表紙と書誌情報の一部は Google ブックスから表示しています</span>
      <a href="https://www.google.com/" target="_blank" rel="noopener noreferrer">
        <img src={POWERED_BY_GOOGLE_LOGO} alt="Powered by Google" />
      </a>
    </p>
  )
}

export default GoogleBooksAttribution
