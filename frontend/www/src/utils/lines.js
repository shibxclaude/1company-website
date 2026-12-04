// 线路：每个解决方案按接口返回的排序分得一条线路色与编号（L1、L2…）。
// 颜色与 styles/tokens.css 的 --line-1…--line-8 一致；超过 8 个方案时循环使用。
export const LINE_COLORS = ['#0057b8', '#d7261e', '#e39b00', '#008155', '#7a3e9d', '#007c8e', '#9b5b2e', '#c2307a']
// 这些线路色较浅，徽标上用墨黑字
const LIGHT = new Set([2])

export function lineOf(index) {
  const i = ((index % LINE_COLORS.length) + LINE_COLORS.length) % LINE_COLORS.length
  return { no: `L${index + 1}`, color: LINE_COLORS[i], light: LIGHT.has(i) }
}

/** 按 slug 查方案的线路；不在列表里时返回墨黑 */
export function lineBySlug(solutions, slug) {
  const i = solutions.findIndex((s) => s.slug === slug)
  return i < 0 ? { no: '', color: '#15171c', light: false } : lineOf(i)
}
