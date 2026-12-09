import { Link } from 'react-router'

/**
 * どのページにも出すサイトのタイトル。押すと検索欄が空の検索トップへ移る。
 * @param {object} props
 * @param {() => void} [props.onTitleClick] タイトルを押したときに追加でしたい処理（検索ページで入力欄を空にするなど）
 */
function AppHeader({ onTitleClick }) {
  return (
    <header className="app-header">
      <h1>
        <Link to="/" className="title-link" onClick={onTitleClick}>
          思想で本を探そう
        </Link>
      </h1>
    </header>
  )
}

export default AppHeader
