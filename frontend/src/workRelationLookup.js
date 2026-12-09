import workRelationData from './workRelations.json'

/**
 * 指定した本とつながる本を、表示に使う形にして返す。
 * つながりは「A から B」の1件として保存しているので、B の詳細ページでも同じつながりを逆向きに見せる。
 * 並びは関連度の高い順で、同じ関連度なら保存した順にする。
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
 * }>} direction は、この本が関係の起点なら outgoing、終点なら incoming
 */
export function getRelationsForWork(workId) {
  return workRelationData.relations
    .filter((relation) => relation.source_work_id === workId || relation.target_work_id === workId)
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
      }
    })
    // sort は安定ソートなので、同じ関連度なら保存した順のまま残る
    .sort((a, b) => b.relevanceScore - a.relevanceScore)
}
