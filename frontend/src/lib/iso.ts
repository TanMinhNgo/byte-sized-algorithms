// Toán chiếu isometric và key cho từng khối, tách khỏi component để test được.

const COS30 = Math.cos(Math.PI / 6)

export type Vec3 = [number, number, number]

export const proj = (x: number, y: number, z: number): [number, number] => [(x - y) * COS30, (x + y) * 0.5 - z]

export const points = (list: Vec3[]) => list.map(q => proj(...q).map(v => v.toFixed(1)).join(',')).join(' ')

// Key ổn định cho mỗi phần tử: cùng giá trị thì phân biệt theo thứ tự xuất hiện từ trái sang.
// Nhờ vậy khi hai phần tử đổi chỗ, React giữ nguyên khối và Motion cho nó trượt sang vị trí mới.
export function cellKeys(a: number[]) {
  const seen = new Map<number, number>()
  return a.map(v => {
    const k = (seen.get(v) ?? 0) + 1
    seen.set(v, k)
    return `${v}#${k}`
  })
}

export function bounds() {
  const b = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity }
  const add = (x: number, y: number) => {
    b.x0 = Math.min(b.x0, x); b.x1 = Math.max(b.x1, x)
    b.y0 = Math.min(b.y0, y); b.y1 = Math.max(b.y1, y)
  }
  const addBox = (x: number, y: number, z: number, w: number, d: number, h: number) => {
    for (const i of [0, w]) for (const j of [0, d]) for (const k of [0, h]) add(...proj(x + i, y + j, z + k))
  }
  const viewBox = (pad = 28) => `${b.x0 - pad} ${b.y0 - pad} ${b.x1 - b.x0 + pad * 2} ${b.y1 - b.y0 + pad * 2}`
  return { b, add, addBox, viewBox }
}
