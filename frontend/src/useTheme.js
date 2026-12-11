import { useEffect, useState } from 'react'
import { flushSync } from 'react-dom'

// ボタンで選んだモードを覚えておくキー（index.html の先頭のスクリプトと同じ名前にする）
const STORAGE_KEY = 'yomitsugi-theme'
const DARK_QUERY = '(prefers-color-scheme: dark)'
const REDUCED_MOTION_QUERY = '(prefers-reduced-motion: reduce)'

/**
 * 端末に覚えてある、ボタンで選んだモードを読む。
 * 保存できない環境（プライベートブラウズなど）や、まだ選んでいないときは null を返す。
 * @returns {'light' | 'dark' | null}
 */
function readSavedTheme() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    return saved === 'light' || saved === 'dark' ? saved : null
  } catch {
    return null
  }
}

/**
 * 今のモードを <html data-theme> から読む。index.html の先頭のスクリプトが描画前に付けている。
 * @returns {'light' | 'dark'}
 */
function readCurrentTheme() {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'
}

/**
 * <html data-theme> を書きかえて、画面全体の配色（theme.css）を切り替える。
 * ボタンなどには、マウスを乗せたときに色をなめらかに変える設定（transition）が付いている。
 * そのままだとモードの切り替えにも反応して、そこだけ灰色を通ってゆっくり色が変わり、おかしく見える。
 * そこで切り替える瞬間だけ theme-switching を付けて色の動きを止め、新しい色を確定させてから外す。
 * @param {'light' | 'dark'} theme 切り替え先のモード
 */
function setThemeAttribute(theme) {
  const root = document.documentElement
  if (root.dataset.theme === theme) return
  root.classList.add('theme-switching')
  root.dataset.theme = theme
  // 色の動きを止めたまま、新しい色をここで計算させて確定させる
  window.getComputedStyle(root).color
  requestAnimationFrame(() => root.classList.remove('theme-switching'))
}

/**
 * ライトモード・ダークモードを扱うフック。
 * 最初は index.html で決めたモード（選んだモード、なければ端末の設定）から始める。
 * ボタンで選ぶまでは、端末の設定が変わればそれに合わせる。
 * 切り替えると <html data-theme> を書きかえ、選んだモードを端末に覚えておく（保存できなければ覚えずに切り替えだけする）。
 * ボタンで切り替えるときは、画面全体が一瞬で反転してちかちかしないよう、前の画面から新しい画面へ一度にふわっと入れ替える
 * （View Transitions に対応したブラウザだけ。動きを減らす設定の人と、対応していないブラウザではすぐ切り替える）。
 * @returns {{ theme: 'light' | 'dark', toggleTheme: () => void }} 今のモードと、反対のモードへ切り替える関数
 */
function useTheme() {
  const [theme, setTheme] = useState(readCurrentTheme)

  // モードが変わったら、画面全体の配色（theme.css）に反映する
  useEffect(() => {
    setThemeAttribute(theme)
  }, [theme])

  // まだボタンで選んでいない間は、端末の明暗の設定が変わったらそれに合わせる
  useEffect(() => {
    const media = window.matchMedia(DARK_QUERY)
    const followSystem = (event) => {
      if (readSavedTheme() === null) setTheme(event.matches ? 'dark' : 'light')
    }
    media.addEventListener('change', followSystem)
    return () => media.removeEventListener('change', followSystem)
  }, [])

  const toggleTheme = () => {
    const next = theme === 'dark' ? 'light' : 'dark'
    try {
      localStorage.setItem(STORAGE_KEY, next)
    } catch {
      // 保存できない環境では、このページを開いている間だけ切り替える
    }

    // 新しい色を画面全体へ一度に当てる（アイコンも同じ瞬間に変わるよう、React の描きかえもここで済ませる）
    const applyTheme = () => {
      flushSync(() => setTheme(next))
      setThemeAttribute(next)
    }
    const reduceMotion = window.matchMedia(REDUCED_MOTION_QUERY).matches
    if (document.startViewTransition && !reduceMotion) {
      document.startViewTransition(applyTheme)
    } else {
      applyTheme()
    }
  }

  return { theme, toggleTheme }
}

export default useTheme
