/**
 * 検索ボタンに出す虫めがねのアイコン。
 * 文字の色（currentColor）で線を描くので、ライトモードでもダークモードでもボタンの文字色に合う。
 * 意味はボタン側の読み上げ用の名前（「検索」）で伝えるため、アイコン自体は読み上げない。
 */
function SearchIcon() {
  return (
    <svg
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.25"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <circle cx="11" cy="11" r="7" />
      <path d="M20 20l-4.2-4.2" />
    </svg>
  )
}

export default SearchIcon
