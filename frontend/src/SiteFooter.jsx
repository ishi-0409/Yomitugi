import { Link } from 'react-router'

// 削除依頼・問い合わせを受け付ける場所（公開リポジトリの GitHub Issues）
const CONTACT_URL = 'https://github.com/ishi-0409/Yomitugi/issues'

/**
 * どのページにも出すフッター。
 * どのページからでもサイトの説明を読めるよう「よみつぎについて」へのリンクを置く。
 * あわせて、表紙画像や紹介文の権利者が削除を依頼できる問い合わせ先を示す
 * （Google Books API の利用条件で、権利者が連絡できる先を示すことが求められているため）。
 */
function SiteFooter() {
  return (
    <footer className="site-footer">
      <p>
        <Link to="/about">よみつぎについて</Link>
      </p>
      <p>
        表紙画像・紹介文などの削除依頼やお問い合わせは、
        <a href={CONTACT_URL} target="_blank" rel="noopener noreferrer">GitHub Issues</a>
        からお願いします。
      </p>
    </footer>
  )
}

export default SiteFooter
