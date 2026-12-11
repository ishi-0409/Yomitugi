import { Link } from 'react-router'

// 関係の種別ごとの表示名（REQUIREMENTS.md の5種類）
const RELATION_TYPE_LABELS = {
  influence: '影響',
  shared_theme: '共通テーマ',
  contrast: '対照',
  historical_context: '同時代・時代背景',
  next_read: '次に読む',
}

// 作品種別ごとの表示名（REQUIREMENTS.md の作品種別）
const WORK_TYPE_LABELS = {
  literature: '文学作品',
  philosophy: '哲学',
  thought: '思想',
  social_science: '社会科学',
  essay: '随筆',
}

/**
 * 向きのある関係（影響・次に読む）について、どちらからどちらへの関係かを文で表す。
 * 色や矢印だけに頼らず、向きを文章でも伝えるために使う。
 * カードの見出しはつながる先の本なので、「この本」と書くとどちらの本か分かりにくい。そのため両方とも書名で書く。
 * @param {string} relationType 関係の種別
 * @param {'outgoing' | 'incoming'} direction 開いているページの本が関係の起点なら outgoing
 * @param {string} currentTitle 開いているページの本の書名
 * @param {string} otherTitle つながる先の本の書名
 * @returns {string} 向きを説明する文。向きのない関係なら空文字
 */
function describeDirection(relationType, direction, currentTitle, otherTitle) {
  const [from, to] = direction === 'outgoing' ? [currentTitle, otherTitle] : [otherTitle, currentTitle]
  if (relationType === 'next_read') {
    return `『${from}』を読んだら、次に『${to}』`
  }
  if (relationType === 'influence') {
    return `『${from}』が『${to}』に影響を与えた`
  }
  return ''
}

/**
 * 「影響」のつながりの出典を表示する。該当箇所の説明文と、資料へのリンクのうち登録されているものを出す。
 * 出典を出すのは「影響」だけ（他の種別は編集者の解釈なので出典を表示しない。REQUIREMENTS.md）。
 * @param {object} props
 * @param {string} props.sourceNote 作品の該当箇所や書誌情報の説明
 * @param {string} props.sourceUrl 資料のURL
 */
function RelationSource({ sourceNote, sourceUrl }) {
  return (
    <>
      <dt>出典</dt>
      <dd>
        {sourceNote}
        {sourceUrl && (
          <>
            {sourceNote && ' '}
            <a href={sourceUrl} target="_blank" rel="noopener noreferrer" className="relation-source-link">
              資料を開く
            </a>
          </>
        )}
      </dd>
    </>
  )
}

/**
 * 本の詳細ページで、その本とつながる本をカードの一覧で表示する。
 * 各カードには関係の種別・向き・根拠・共通点・相違点（「影響」では出典も）を出し、書名からつながる先の本の詳細ページへ移れる。
 * @param {object} props
 * @param {ReturnType<typeof import('./workRelationLookup').getRelationsForWork>} props.relations 表示するつながり
 * @param {string} props.currentTitle 開いているページの本の書名（向きの文で使う）
 */
function RelationCardList({ relations, currentTitle }) {
  return (
    <ul className="relation-list">
      {relations.map((relation) => {
        const directionText = describeDirection(
          relation.relationType,
          relation.direction,
          currentTitle,
          relation.otherWork.title,
        )
        return (
          <li key={relation.id} className="relation-card">
            <div className="relation-card-header">
              <span className={`relation-type relation-type-${relation.relationType}`}>
                {RELATION_TYPE_LABELS[relation.relationType]}
              </span>
              <span className="work-type-label">
                {WORK_TYPE_LABELS[relation.otherWork.work_type]}
              </span>
            </div>
            <h3>
              <Link to={`/books/${encodeURIComponent(relation.otherWorkId)}`}>
                『{relation.otherWork.title}』
              </Link>
              <span className="relation-author">{relation.otherWork.author}</span>
            </h3>
            {directionText && <p className="relation-direction">{directionText}</p>}
            <dl className="relation-details">
              <dt>つながりの根拠</dt>
              <dd>{relation.rationale}</dd>
              <dt>共通点</dt>
              <dd>{relation.commonPoints}</dd>
              <dt>相違点</dt>
              <dd>{relation.differences}</dd>
              {relation.relationType === 'influence' && (
                <RelationSource sourceNote={relation.sourceNote} sourceUrl={relation.sourceUrl} />
              )}
            </dl>
          </li>
        )
      })}
    </ul>
  )
}

export default RelationCardList
