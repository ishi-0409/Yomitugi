import useTheme from './useTheme'

// アイコンの共通の見た目（線で描き、文字の色に合わせる）
const ICON_PROPS = {
  width: 20,
  height: 20,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 2,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
  'aria-hidden': true,
}

/** ライトモードのときに出す月のアイコン（押すとダークモードになる） */
function MoonIcon() {
  return (
    <svg {...ICON_PROPS}>
      <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" />
    </svg>
  )
}

/** ダークモードのときに出す太陽のアイコン（押すとライトモードになる） */
function SunIcon() {
  return (
    <svg {...ICON_PROPS}>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
    </svg>
  )
}

/**
 * ページの右上に置く、ライトモードとダークモードの切り替えボタン。
 * 押すと反対のモードに切り替わる。アイコンは押したあとのモード（今が明るければ月、暗ければ太陽）を示し、
 * 読み上げ用の名前でも「ダークモードにする」のように何が起きるかを伝える。
 */
function ThemeToggle() {
  const { theme, toggleTheme } = useTheme()
  const isDark = theme === 'dark'
  const label = isDark ? 'ライトモードにする' : 'ダークモードにする'

  return (
    <button type="button" className="theme-toggle" onClick={toggleTheme} aria-label={label} title={label}>
      {isDark ? <SunIcon /> : <MoonIcon />}
    </button>
  )
}

export default ThemeToggle
