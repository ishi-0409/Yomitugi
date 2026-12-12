import { describe, expect, it } from 'vitest'
import { formatFirstPublishedYear } from './firstPublishedYear'

// firstPublishedYear.js のテスト：初出年を、読み手に分かる文字にできるか
describe('formatFirstPublishedYear', () => {
  it('1000年以降の年は「〇〇年」と出す', () => {
    expect(formatFirstPublishedYear(1866)).toBe('1866年')
  })

  it('1000年より前の年には「紀元」を付ける', () => {
    expect(formatFirstPublishedYear(49)).toBe('紀元49年')
  })

  it('年が分からないときは空文字にして何も出さない', () => {
    expect(formatFirstPublishedYear(null)).toBe('')
    expect(formatFirstPublishedYear(undefined)).toBe('')
  })
})
