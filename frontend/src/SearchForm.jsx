import { useRef, useState } from 'react'
import { getQueryLengthError } from './searchQuery'
import SearchIcon from './SearchIcon'

// 例文チップ。悩みではなく興味のあるテーマの言い方にし、押したときに本が数冊以上出るものを選ぶ（REQUIREMENTS.md）。
// 生き死にの言葉は「重くて身構える」「病んでいる人向けに見える」と言われたため使わない
const EXAMPLES = [
  '恋愛',
  '自由とは',
  '監視社会',
]

/**
 * 悩みやテーマを入力して検索を実行する検索窓。
 * 入力値とエラー文言は親が持つ（URL の検索語に合わせて親が書き換えるため）。
 * 空欄で送信されたら入力欄を揺らし、文字数超過なら入力欄の下にエラーを表示する。
 * 検索ボタンは「検索」の文字ではなく虫めがねのアイコンにし、塗りの四角いボタンにはせず入力欄の右端に置く（読み上げ用の名前で「検索」と伝える）。
 * @param {object} props
 * @param {(text: string) => void} props.onSearch 検索を実行する関数（前後の空白を除いた文を渡す）
 * @param {string} props.value 現在の入力文
 * @param {(text: string) => void} props.onChange 入力文を更新する関数
 * @param {string} props.error 入力欄の下に表示するエラー文言（なければ空文字）
 * @param {(message: string) => void} props.onErrorChange エラー文言を更新する関数
 */
function SearchForm({ onSearch, value, onChange, error, onErrorChange }) {
  // 空欄で送信されたときに入力欄を揺らしている最中かどうか
  const [shaking, setShaking] = useState(false)
  // ×で消した後にカーソルを戻すための入力欄への参照
  const inputRef = useRef(null)

  /**
   * 検索ボタンや Enter での送信時に、入力を確認してから検索を実行する。
   * 空欄（空白のみを含む）なら API を呼ばず、入力を空に戻してプレースホルダーを見せ、入力欄を揺らす。
   * 文字数超過なら API を呼ばずにエラー文言を表示する。
   * @param {React.FormEvent} e フォーム送信イベント（ページ再読み込みを止めるために使う）
   */
  const handleSubmit = (e) => {
    e.preventDefault()
    if (!value.trim()) {
      onErrorChange('')
      onChange('')
      setShaking(true)
      return
    }
    const message = getQueryLengthError(value)
    onErrorChange(message)
    if (message) return
    onSearch(value.trim())
  }

  /**
   * 入力欄の変更を親へ伝え、打ち直した時点で前回の入力エラーを消す。
   * @param {string} text 新しい入力文
   */
  const handleInputChange = (text) => {
    onChange(text)
    if (error) onErrorChange('')
  }

  /**
   * ×ボタンで入力を消し、カーソルを入力欄へ戻す。
   * ×を押すと×自体が消えてフォーカスの行き先がなくなるため、
   * 入力欄へ戻して、クリックし直さなくてもすぐ打ち直せるようにする。
   */
  const handleClear = () => {
    handleInputChange('')
    inputRef.current?.focus()
  }

  /**
   * 揺れのアニメーションが1回終わったら揺れ状態を戻し、次の空欄送信で再び揺らせるようにする。
   */
  const handleShakeEnd = () => {
    setShaking(false)
  }

  /**
   * 例文チップを押したときに、その文を入力欄へ入れて即座に検索する。
   * 例文は固定の有効な文なので入力チェックは行わず、表示中のエラーだけ消す。
   * @param {string} text 例文
   */
  const handleExample = (text) => {
    handleInputChange(text)
    onSearch(text)
  }

  return (
    <div className="search-wrapper">
      <form onSubmit={handleSubmit}>
        {/* ×ボタンと検索ボタン（虫めがね）を入力欄の右端に重ねるための囲み */}
        <div className="search-field">
          <input
            ref={inputRef}
            type="text"
            value={value}
            onChange={(e) => handleInputChange(e.target.value)}
            placeholder="気になることは？"
            autoFocus
            className={shaking ? 'shake' : undefined}
            onAnimationEnd={handleShakeEnd}
            aria-invalid={Boolean(error) || shaking}
            aria-describedby={error ? 'search-error' : undefined}
          />
          {value && (
            <button
              type="button"
              className="search-clear"
              onClick={handleClear}
              aria-label="入力を消す"
            >
              ×
            </button>
          )}
          <button type="submit" className="search-submit" aria-label="検索" title="検索">
            <SearchIcon />
          </button>
        </div>
      </form>
      {error && (
        <p id="search-error" className="input-error" role="alert">
          {error}
        </p>
      )}

      <div className="examples">
        <span className="examples-label">例：</span>
        {EXAMPLES.map((text, i) => (
          <button
            key={i}
            type="button"
            className="example-chip"
            onClick={() => handleExample(text)}
          >
            {text}
          </button>
        ))}
      </div>
    </div>
  )
}

export default SearchForm
