import { Link, useLocation, useNavigate } from 'react-router'

/**
 * ページ上部に置く「戻る」の導線。本の詳細ページと「よみつぎについて」で同じ言葉・同じ見た目にするための共通部品。
 * サイトの中から移ってきたときは「← 戻る」で前の画面へ戻る（検索結果から来たなら、その検索結果へ）。
 * URL を直接開いたときは戻る先の画面がないので、「← 検索トップへ」で検索トップへ移る。
 */
function BackLink() {
  const location = useLocation()
  const navigate = useNavigate()
  // このサイトの中から移ってきたか（URL を直接開いたときは key が 'default' になる）
  const cameFromThisSite = location.key !== 'default'

  return (
    <nav className="detail-back">
      {cameFromThisSite ? (
        <button type="button" className="back-link" onClick={() => navigate(-1)}>
          ← 戻る
        </button>
      ) : (
        <Link to="/" className="back-link">← 検索トップへ</Link>
      )}
    </nav>
  )
}

export default BackLink
