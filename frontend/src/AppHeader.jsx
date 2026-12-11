import { Link } from 'react-router'

/**
 * どのページにも出すサイトのタイトル。押すと検索欄が空の検索トップへ移る。
 * 文言はアプリ名（よみつぎ）ではなく、古典を探す場所だと素直に伝える一言にする。アプリ名はブラウザのタブに出す（REQUIREMENTS.md「確定済み前提」）。
 * @param {object} props
 * @param {() => void} [props.onTitleClick] タイトルを押したときに追加でしたい処理（検索ページで入力欄を空にするなど）
 */
function AppHeader({ onTitleClick }) {
  return (
    <header className="app-header">
      <h1>
        <Link to="/" className="title-link" onClick={onTitleClick}>
          読みたい古典を探そう
        </Link>
      </h1>
    </header>
  )
}

export default AppHeader
