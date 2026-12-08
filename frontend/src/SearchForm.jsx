import { useState } from 'react'

// 例文チップ
const EXAMPLES = [
  '自由とは',
  '死や存在について考える',
  '生きる意味',
]

// 検索文の最大文字数（REQUIREMENTS.md「検索入力」の異常系に準拠）
const MAX_LENGTH = 200

/**
 * 悩みやテーマを入力して検索を実行する検索窓。
 * 入力値は親が持ち、空欄で送信されたら入力欄を揺らし、文字数超過なら入力欄の下にエラーを表示する。
 * @param {object} props
 * @param {(text: string) => void} props.onSearch 検索を実行する関数（前後の空白を除いた文を渡す）
 * @param {string} props.value 現在の入力文
 * @param {(text: string) => void} props.onChange 入力文を更新する関数
 */
function SearchForm({ onSearch, value, onChange }) {
  // 入力チェックで見つかった問題を利用者へ伝える文言（問題がなければ空文字）
  const [error, setError] = useState('')
  // 空欄で送信されたときに入力欄を揺らしている最中かどうか
  const [shaking, setShaking] = useState(false)

  /**
   * 検索文の文字数が上限以内かを確認する。
   * 空欄はメッセージではなく揺れで知らせるため、ここでは扱わない。
   * @param {string} text 利用者の入力文
   * @returns {string} 上限を超えていればエラー文言、なければ空文字
   */
  const validate = (text) => {
    const trimmed = text.trim()
    if (trimmed.length > MAX_LENGTH) {
      return `${MAX_LENGTH}文字以内で入力してください（現在 ${trimmed.length} 文字）`
    }
    return ''
  }

  /**
   * 検索ボタンや Enter での送信時に、入力を確認してから検索を実行する。
   * 空欄（空白のみを含む）なら API を呼ばず、入力を空に戻してプレースホルダーを見せ、入力欄を揺らす。
   * 文字数超過なら API を呼ばずにエラー文言を表示する。
   * @param {React.FormEvent} e フォーム送信イベント（ページ再読み込みを止めるために使う）
   */
  const handleSubmit = (e) => {
    e.preventDefault()
    if (!value.trim()) {
      setError('')
      onChange('')
      setShaking(true)
      return
    }
    const message = validate(value)
    setError(message)
    if (message) return
    onSearch(value.trim())
  }

  /**
   * 入力欄の変更を親へ伝え、打ち直した時点で前回の入力エラーを消す。
   * @param {string} text 新しい入力文
   */
  const handleInputChange = (text) => {
    onChange(text)
    if (error) setError('')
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
        <input
          type="text"
          value={value}
          onChange={(e) => handleInputChange(e.target.value)}
          placeholder="知りたいことや考えを入力してください"
          autoFocus
          className={shaking ? 'shake' : undefined}
          onAnimationEnd={handleShakeEnd}
          aria-invalid={Boolean(error) || shaking}
          aria-describedby={error ? 'search-error' : undefined}
        />
        {value && <button type="button" onClick={() => handleInputChange('')}>×</button>}
        <button type="submit">検索</button>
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
