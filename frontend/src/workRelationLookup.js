import workRelationData from './workRelations.json'

/**
 * つながりを公開してよいかを判定する。
 * 「影響」は事実の主張なので、出典（source_url か source_note）が無いものは公開しない（REQUIREMENTS.md のデータ制約）。
 * それ以外の種別は、出典が無くても公開する。
 * @param {object} relation workRelations.json に保存したつながり1件
 * @returns {boolean} 表示してよければ true
 */
function isPublishable(relation) {
  if (relation.relation_type !== 'influence') {
    return true
  }
  return Boolean(relation.source_url || relation.source_note)
}

/**
 * 指定した本とつながる本を、表示に使う形にして返す。
 * つながりは「A から B」の1件として保存しているので、B の詳細ページでも同じつながりを逆向きに見せる。
 * 出典の無い「影響」は表示しない。並びは関連度の高い順で、同じ関連度なら保存した順にする。
 * @param {string} workId 本の id
 * @returns {Array<{
 *   id: string,
 *   relationType: string,
 *   direction: 'outgoing' | 'incoming',
 *   otherWorkId: string,
 *   otherWork: { title: string, author: string, work_type: string },
 *   relevanceScore: number,
 *   rationale: string,
 *   commonPoints: string,
 *   differences: string,
 *   sourceUrl: string,
 *   sourceNote: string,
 * }>} direction は、この本が関係の起点なら outgoing、終点なら incoming
 */
export function getRelationsForWork(workId) {
  return workRelationData.relations
    .filter((relation) => relation.source_work_id === workId || relation.target_work_id === workId)
    .filter(isPublishable)
    .map((relation) => {
      const outgoing = relation.source_work_id === workId
      const otherWorkId = outgoing ? relation.target_work_id : relation.source_work_id
      return {
        id: relation.id,
        relationType: relation.relation_type,
        direction: outgoing ? 'outgoing' : 'incoming',
        otherWorkId,
        otherWork: workRelationData.works[otherWorkId],
        relevanceScore: relation.relevance_score,
        rationale: relation.rationale,
        commonPoints: relation.common_points,
        differences: relation.differences,
        sourceUrl: relation.source_url ?? '',
        sourceNote: relation.source_note ?? '',
      }
    })
    // sort は安定ソートなので、同じ関連度なら保存した順のまま残る
    .sort((a, b) => b.relevanceScore - a.relevanceScore)
}
