import ExternalLinkIcon from './ExternalLinkIcon'

/**
 * 同じ作品の日本語の出版版を、表紙・書名と出版社・訳者・刊行年の表で並べて比べられるようにする。
 * 詳しい人が訳者や出版社で版を選び分けられるよう、一覧ではなく詳細ページで全部の版を見せる。
 * 訳者がどの版にも無い作品（日本語で書かれた作品など）では、訳者の列を出さない。
 * Google ブックスのページがある版には、Google Books API の利用条件どおり、そこへのリンクを添える。
 * 上下巻など2冊以上に分かれた版は、書名に「全N巻」を添え、読み始める前に長さの見当が付くようにする。
 * 編集者が「定番」に選んだ版には、ラベルと選んだ根拠を添え、どの版を選べばよいか迷う人の目安にする。
 * @param {object} props
 * @param {Array<{
 *   id: string,
 *   japanese_title: string,
 *   publisher: string,
 *   translator: string,
 *   publication_year: number | null,
 *   volume_count: number,
 *   is_standard: boolean,
 *   standard_reason: string,
 *   cover_image_url: string,
 *   preview_url: string,
 * }>} props.editions 並べる出版版（API の editions。定番の版が先頭に来ている。並び順はそのまま使う）
 */
function EditionComparisonTable({ editions }) {
  // 訳者の列を出すか（1つでも訳者の分かる版があれば出す）
  const showTranslator = editions.some((edition) => edition.translator)

  return (
    <div className="edition-table-wrapper">
      <table className="edition-table">
        <thead>
          <tr>
            <th scope="col">表紙</th>
            <th scope="col">書名・出版社</th>
            {showTranslator && <th scope="col">訳者</th>}
            <th scope="col">刊行年</th>
          </tr>
        </thead>
        <tbody>
          {editions.map((edition) => (
            <tr key={edition.id}>
              <td>
                {edition.cover_image_url ? (
                  <img
                    src={edition.cover_image_url}
                    alt={`${edition.japanese_title}（${edition.publisher}）の表紙`}
                    className="edition-cover"
                    loading="lazy"
                  />
                ) : (
                  <div className="edition-cover edition-cover-placeholder">表紙なし</div>
                )}
              </td>
              <th scope="row">
                {edition.is_standard && <span className="edition-standard-label">定番</span>}
                <span className="edition-title">
                  {edition.japanese_title}
                  {edition.volume_count > 1 && (
                    <span className="edition-volumes">全{edition.volume_count}巻</span>
                  )}
                </span>
                <span className="edition-publisher">{edition.publisher}</span>
                {edition.is_standard && edition.standard_reason && (
                  <span className="edition-standard-reason">{edition.standard_reason}</span>
                )}
                {edition.preview_url && (
                  <a
                    href={edition.preview_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="google-books-link"
                  >
                    Google ブックスで見る<ExternalLinkIcon />
                  </a>
                )}
              </th>
              {showTranslator && <td>{edition.translator || '—'}</td>}
              <td>{edition.publication_year ?? '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default EditionComparisonTable
