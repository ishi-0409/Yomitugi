import { useState } from 'react'

/**
 * 本の表紙を出す。表紙の画像が無い本や、画像を読み込めなかった本では、
 * 書名と著者名を本の形の枠に書いた「仮の表紙」を代わりに出す。
 * 灰色の四角だけだと一覧で目に留まりにくく、どの本か分からないため（#13）。
 * 大きさは置き場所の CSS（.cover-image / .cover-placeholder）で決まる。
 * @param {object} props
 * @param {string} props.title 書名（画像の代替テキストと仮の表紙に使う）
 * @param {string} [props.author] 著者名（仮の表紙に小さく出す）
 * @param {string} [props.coverUrl] 表紙の画像の URL。空なら仮の表紙を出す
 * @param {string} [props.accentColor] 仮の表紙の背の色（ジャンルの色）
 */
function BookCover({ title, author, coverUrl, accentColor }) {
  // 読み込みに失敗した画像の URL。本が変わって URL が変われば、改めて画像を試す
  const [failedUrl, setFailedUrl] = useState(null)

  if (coverUrl && coverUrl !== failedUrl) {
    return (
      <img
        src={coverUrl}
        alt={title}
        className="cover-image"
        onError={() => setFailedUrl(coverUrl)}
      />
    )
  }

  // 書名はすぐ横の見出しにもあるので、読み上げでは繰り返さない
  return (
    <div
      className="cover-placeholder"
      style={{ borderLeftColor: accentColor || '#9ca3af' }}
      aria-hidden="true"
    >
      <span className="cover-placeholder-title">{title}</span>
      {author && <span className="cover-placeholder-author">{author}</span>}
    </div>
  )
}

export default BookCover
