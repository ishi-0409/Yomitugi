import { SORT_OPTIONS } from './bookSort'

/**
 * 検索結果の並び順（関連度順・初出年の古い順・新しい順）を選ぶ欄。
 * 関連度は作品ごとの点ではなく並び順で示すので（REQUIREMENTS.md）、今どの順で並んでいるかもここで分かる。
 * @param {object} props
 * @param {string} props.value 今の並び順（bookSort.js の SORT_ の値）
 * @param {(order: string) => void} props.onChange 並び順を選び直したときに、その値を渡して呼ぶ関数
 */
function SortSelect({ value, onChange }) {
  return (
    <div className="sort-select">
      <label htmlFor="sort-order">並び順</label>
      <select id="sort-order" value={value} onChange={(e) => onChange(e.target.value)}>
        {SORT_OPTIONS.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </div>
  )
}

export default SortSelect
