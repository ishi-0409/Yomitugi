// アイコンの見た目。文字より少し小さく薄くして、リンクの文字の後ろに控えめに添える
const ICON_STYLE = {
  width: '0.8em',
  height: '0.8em',
  marginLeft: '0.25em',
  verticalAlign: '-0.05em',
  opacity: 0.7,
}

/**
 * 外部サイトを新しいタブで開くリンクに添える、小さなアイコン（四角から矢印が出る形）。
 * 「↗」の文字だと本文と同じ大きさで浮いて見えるため、控えめなアイコンにしている。
 * 画面読み上げでは「新しいタブで開きます」と読まれるので、見えない人にも新しいタブで開くことが伝わる。
 * 色はリンクの文字色に合わせる（currentColor）。
 */
function ExternalLinkIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      role="img"
      aria-label="新しいタブで開きます"
      style={ICON_STYLE}
    >
      <path d="M14 4h6v6" />
      <path d="M20 4l-9 9" />
      <path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" />
    </svg>
  )
}

export default ExternalLinkIcon
