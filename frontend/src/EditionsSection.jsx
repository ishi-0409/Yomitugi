import { useEffect, useRef } from 'react'
import { useLocation } from 'react-router'
import EditionComparisonTable from './EditionComparisonTable'

// 検索結果の「他の版 N件」から移ってきたときに付いている、この欄を指す URL の # の部分
const EDITIONS_HASH = '#editions'

// 閉じているときの見出しに並べる出版社の数（これを超えたら「ほか」を付ける）
const MAX_PUBLISHERS_IN_SUMMARY = 3

/**
 * 閉じた見出しに出す「新潮社・角川書店・集英社 ほか」の文字を作る。
 * 開かなくても、どの出版社の版があるかの見当が付くようにするためのもの。
 * 同じ出版社の版が複数あっても1回だけ数え、出てきた順に並べる。
 * @param {Array<{publisher: string}>} editions 出版版の一覧
 * @returns {string} 出版社名を「・」でつないだ文字。出版社の分かる版が無ければ空文字
 */
function summarizePublishers(editions) {
  const publishers = [...new Set(editions.map((edition) => edition.publisher).filter(Boolean))]
  const shown = publishers.slice(0, MAX_PUBLISHERS_IN_SUMMARY).join('・')
  return publishers.length > MAX_PUBLISHERS_IN_SUMMARY ? `${shown} ほか` : shown
}

/**
 * 本の詳細ページの「日本語の版」の欄。最初は閉じておき、見出しを押すと版の比較表が開く。
 * 版を選び分けたい人だけが開けばよいので、閉じておいて「この本とつながる本」を上に見せる。
 * 閉じていても、見出しで件数と出版社名は分かるようにしている。
 * 検索結果の「他の版 N件」から移ってきたとき（URL の末尾が #editions）は、開いた状態でこの欄まで送る。
 * @param {object} props
 * @param {Array<object>} props.editions 出版版の一覧（1件以上。API の editions をそのまま渡す）
 */
function EditionsSection({ editions }) {
  const publishers = summarizePublishers(editions)
  const detailsRef = useRef(null)
  const { hash } = useLocation()

  // 「他の版 N件」から来たら、版を比べに来た人なので、開いてこの欄を見せる
  useEffect(() => {
    if (hash !== EDITIONS_HASH || !detailsRef.current) return
    detailsRef.current.open = true
    detailsRef.current.scrollIntoView({ block: 'start' })
  }, [hash])

  return (
    <section className="editions-section" id="editions">
      <details className="editions-details" ref={detailsRef}>
        <summary>
          <h2>
            日本語の版（{editions.length}件）
            {publishers && <span className="editions-publishers">{publishers}</span>}
          </h2>
        </summary>
        <p className="editions-note">出版社や訳者の違う版を比べられます。</p>
        <EditionComparisonTable editions={editions} />
      </details>
    </section>
  )
}

export default EditionsSection
