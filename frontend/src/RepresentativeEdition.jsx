import { Link } from 'react-router'

/**
 * 検索結果のカードに、その作品の代表の版（定番の版、無ければ最初に登録した版）の
 * 出版社・訳者・冊数を1行で出し、ほかにも版があれば「他の版 N件」を添える。
 * どの版で読めばよいか一覧の段階で目安を示し、版を比べたい人は詳細ページの版の一覧へ移れるようにする。
 * 「他の版 N件」は詳細ページの版の一覧（#editions）へのリンクで、移った先で一覧が開いた状態になる。
 * @param {object} props
 * @param {string} props.bookId 作品の id（詳細ページへのリンクに使う）
 * @param {{
 *   publisher: string,
 *   translator: string,
 *   volume_count: number,
 *   is_standard: boolean,
 * }} props.edition 代表の版（API の representative_edition）
 * @param {number} props.editionCount その作品の版の数（代表の版も含む）
 */
function RepresentativeEdition({ bookId, edition, editionCount }) {
  // 「新潮社・工藤精一郎 訳・全2巻」のように、分かる項目だけを並べる
  const details = [
    edition.publisher,
    edition.translator && `${edition.translator} 訳`,
    edition.volume_count > 1 && `全${edition.volume_count}巻`,
  ].filter(Boolean)
  const otherCount = editionCount - 1

  return (
    <p className="representative-edition">
      {edition.is_standard && <span className="edition-standard-label">定番</span>}
      <span className="representative-edition-details">{details.join('・')}</span>
      {otherCount > 0 && bookId && (
        <Link to={`/books/${encodeURIComponent(bookId)}#editions`} className="other-editions-link">
          他の版 {otherCount}件
        </Link>
      )}
    </p>
  )
}

export default RepresentativeEdition
