// Minh hoạ dạng khối isometric bằng SVG, chuyển động bằng Motion.
// Mỗi khối là một "actor" có key cố định: đổi chỗ thì trượt, khối mới rơi xuống, khối mất đi thì bay lên và mờ dần.
import { useEffect, useRef, type ReactNode } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import type { BarsView, BigOView, GraphView, GridView, View } from '../contracts'
import { bounds, cellKeys, points, proj, type Vec3 } from '../lib/iso'
import { cn } from '../lib/cn'

function Box({ w, d, h, z = 0 }: { w: number; d: number; h: number; z?: number }) {
  return (
    <>
      <polygon className="f-left" points={points([[0, d, z], [w, d, z], [w, d, z + h], [0, d, z + h]])} />
      <polygon className="f-right" points={points([[w, 0, z], [w, d, z], [w, d, z + h], [w, 0, z + h]])} />
      <polygon className="f-top" points={points([[0, 0, z + h], [w, 0, z + h], [w, d, z + h], [0, d, z + h]])} />
    </>
  )
}

function Label({ at, className, children }: { at: Vec3; className: string; children: ReactNode }) {
  const [x, y] = proj(...at)
  return <text x={x} y={y} className={className}>{children}</text>
}

// Nhãn viên thuốc nối với điểm `at` bằng một dây; (dx, dy) là độ lệch từ điểm tới tâm viên thuốc trên màn hình.
const tagWidth = (s: string) => s.length * 8 + 22
// Trên điện thoại cả hình bị thu nhỏ nên CSS phóng nhãn to tới TAG_MAX lần quanh điểm neo; khung hình chừa sẵn chỗ cho cỡ đó.
const TAG_MAX = 1.6

function Tag({ at, dx = 0, dy = -40, hot, children }: { at: Vec3; dx?: number; dy?: number; hot?: boolean; children: string }) {
  const [x, y] = proj(...at)
  const w = tagWidth(children), cx = x + dx, cy = y + dy
  return (
    <g className={cn('tag', hot && 'hot')} style={{ transformOrigin: `${x}px ${y}px` }}>
      <line x1={x} y1={y} x2={cx} y2={cy} />
      <circle cx={x} cy={y} r="3.5" />
      <rect x={cx - w / 2} y={cy - 14} width={w} height="28" rx="7" />
      <text x={cx} y={cy + 5}>{children}</text>
    </g>
  )
}

function addTag(bb: ReturnType<typeof bounds>, at: Vec3, dx: number, dy: number, label: string) {
  const [x, y] = proj(...at), w = tagWidth(label), s = TAG_MAX
  bb.add(x + s * (dx - w / 2), y + s * (dy - 14))
  bb.add(x + s * (dx + w / 2), y + s * (dy + 14))
}

type Actor = { key: string; at: [number, number]; className: string; body: ReactNode }
type Scene = { floor: ReactNode; actors: Actor[]; viewBox: string; overlay?: ReactNode } // overlay vẽ sau các khối

const W = 46, GAP = 12, D = 46

function barsScene({ a, marks, pointers = {} }: BarsView): Scene {
  const bb = bounds()
  const max = Math.max(...a, 1) // mảng toàn 0 (dp[0]) không chia cho 0
  const len = (a.length || 4) * (W + GAP) - GAP // mảng rỗng (stack/queue) vẫn có sàn vừa phải
  bb.addBox(-16, -16, -20, len + 32, D + 32, 20)
  const keys = cellKeys(a)
  const actors = a.map((v, i): Actor => {
    const x = i * (W + GAP), h = 18 + (v / max) * 110
    bb.addBox(x, 0, 0, W, D, h)
    return {
      key: keys[i],
      at: proj(x, 0, 0),
      className: cn('cell', marks[i]),
      body: (
        <>
          <Box w={W} d={D} h={h} />
          <Label at={[W / 2, D, h / 2 - 5]} className="val">{v}</Label>
        </>
      ),
    }
  })
  const floor = (
    <g className="slab">
      <g transform={`translate(${proj(-16, -16, 0).join(' ')})`}><Box w={len + 32} d={D + 32} h={20} z={-20} /></g>
      {a.map((_, i) => <Label key={i} at={[i * (W + GAP) + W / 2, D + 16, -14]} className="idx">{i}</Label>)}
      {Object.entries(pointers).map(([i, label]) => {
        const at: Vec3 = [+i * (W + GAP) + W / 2, D + 32, -20] // mép dưới, chính giữa ô
        addTag(bb, at, 0, 46, label)
        return <Tag key={`p${i}`} at={at} dy={46} hot>{label}</Tag>
      })}
    </g>
  )
  return { floor, actors, viewBox: bb.viewBox() }
}

const BIGO = ['O(1)', 'O(log n)', 'O(n)', 'O(n²)']
const CUBE = 20, BG = 7, PH = 44

// Mỗi bước là một khối nhỏ trên bệ: O(n²) với n = 8 là lưới 8 × 8 = 64 khối.
// Bệ (mặt trước tối ghi tên, mặt phải sọc) xếp bậc thang lùi về sau; bệ xa vẽ trước,
// khối trên bệ vẽ từ sau ra trước để khối gần che khối xa.
function bigoScene({ n, focus, counts }: BigOView): Scene {
  const bb = bounds()
  const actors: Actor[] = []
  const slot = CUBE + BG
  // Tối thiểu 3 ô để tên "O(log n)" nằm gọn trên mặt trước.
  const shape = counts.map((c, i) => (i === 3 ? [n, n] : [Math.max(c, 3), 1]))
  const fronts = [0] // fronts[i] = mép trước (y) của bệ i, mỗi bệ lùi sau bệ trước nó
  for (let i = 1; i < 4; i++) fronts.push(fronts[i - 1] - (shape[i - 1][1] * slot + BG) - 40) // đủ xa để khối bệ trước không che tên bệ sau
  let nAnchor: Vec3 = [0, 0, 0]
  for (let i = 3; i >= 0; i--) {
    const [cols, rows] = shape[i]
    const w = cols * slot + BG, d = rows * slot + BG, y = fronts[i] - d
    const dim = focus != null && focus !== i
    const label = `${counts[i]} bước`
    const tagAt: Vec3 = [w, d / 2, PH / 2]
    bb.addBox(0, y, 0, w, d, PH)
    addTag(bb, [w, y + d / 2, PH / 2], 26 + tagWidth(label) / 2, 0, label)
    if (i === 3) nAnchor = [w / 2, y + d / 2, PH]
    actors.push({
      key: `p${i}`,
      at: proj(0, y, 0),
      className: cn('cell pedestal', dim && 'dim'), // bệ giữ màu; chỉ khối và nhãn đổi màu khi được chọn
      body: (
        <>
          <Box w={w} d={d} h={PH} />
          <Label at={[6, d, 9]} className="name">{BIGO[i]}</Label>
          <Tag at={tagAt} dx={26 + tagWidth(label) / 2} dy={0} hot={focus === i}>{label}</Tag>
        </>
      ),
    })
    const cubes = Array.from({ length: counts[i] }, (_, k) => [k % cols, Math.floor(k / cols), k])
    cubes.sort((p, q) => p[0] + p[1] - (q[0] + q[1]))
    for (const [c, r, k] of cubes) {
      const cx = BG + c * slot, cy = y + BG + r * slot
      bb.addBox(cx, cy, PH, CUBE, CUBE, CUBE)
      actors.push({ key: `c${i}-${k}`, at: proj(cx, cy, PH), className: cn('cell cube', dim && 'dim', focus === i && 'cur'), body: <Box w={CUBE} d={CUBE} h={CUBE} /> })
    }
  }
  // Nhãn n nối dây xuống giữa mặt trên bệ O(n²), nằm trên mọi khối.
  addTag(bb, nAnchor, 0, -110, `n = ${n}`)
  const overlay = <Tag key={`n${n}`} at={nAnchor} dy={-110} hot>{`n = ${n}`}</Tag>
  return { floor: null, actors, viewBox: bb.viewBox(), overlay }
}

// Đồ thị: mỗi đỉnh là một khối thấp đặt trên sàn theo toạ độ lưới, cạnh là đường kẻ trên sàn.
const SP = 120, NW = 44, NH = 30

function graphScene({ nodes, edges, marks, pointers = {}, directed, weights, edgeMarks }: GraphView): Scene {
  const bb = bounds()
  const pos = nodes.map(n => [n.x * SP, n.y * SP] as const)
  const xs = pos.map(p => p[0]), ys = pos.map(p => p[1])
  const x0 = Math.min(...xs) - 30, y0 = Math.min(...ys) - 30
  const w = Math.max(...xs) + NW + 30 - x0, d = Math.max(...ys) + NW + 30 - y0
  bb.addBox(x0, y0, -20, w, d, 20)
  const c = (i: number): Vec3 => [pos[i][0] + NW / 2, pos[i][1] + NW / 2, 0]
  const floor = (
    <g className="slab">
      <g transform={`translate(${proj(x0, y0, 0).join(' ')})`}><Box w={w} d={d} h={20} z={-20} /></g>
      {edges.map(([u, v], k) => {
        const [x1, y1] = proj(...c(u)), [x2, y2] = proj(...c(v))
        // Có edgeMarks thì backend tự chọn màu từng cạnh; không thì sáng khi đã đi qua một đầu.
        const em = edgeMarks?.[k]
        const on = edgeMarks ? em !== undefined && em !== 'dim'
          : marks[u] === 'sorted' && marks[v] !== undefined || marks[v] === 'sorted' && marks[u] !== undefined
        // Cạnh có hướng: lùi điểm cuối ra khỏi khối đích để mũi tên không bị khối che.
        const len = Math.hypot(x2 - x1, y2 - y1) || 1, back = directed ? 40 / len : 0
        const ex = x2 - (x2 - x1) * back, ey = y2 - (y2 - y1) * back
        return (
          <g key={`${u}-${v}`}>
            <line x1={x1} y1={y1} x2={ex} y2={ey} className={cn('edge', on && 'on', em === 'dim' && 'dim', em === 'cur' && 'cur')}
              markerEnd={directed ? `url(#${on ? 'arrow-on' : 'arrow'})` : undefined} />
            {weights?.[k] != null && (
              <g className="weight">
                <rect x={(x1 + x2) / 2 - 13} y={(y1 + y2) / 2 - 10} width="26" height="20" rx="6" />
                <text x={(x1 + x2) / 2} y={(y1 + y2) / 2 + 4.5}>{weights[k]}</text>
              </g>
            )}
          </g>
        )
      })}
    </g>
  )
  const actors = nodes.map((n, i): Actor => {
    bb.addBox(pos[i][0], pos[i][1], 0, NW, NW, NH)
    return {
      key: `n${i}`,
      at: proj(pos[i][0], pos[i][1], 0),
      className: cn('cell', marks[i]),
      body: (
        <>
          <Box w={NW} d={NW} h={NH} />
          <Label at={[NW / 2, NW, NH / 2 - 5]} className="val">{n.label}</Label>
        </>
      ),
    }
  })
  const overlay = Object.entries(pointers).map(([i, label]) => {
    const at: Vec3 = [pos[+i][0] + NW / 2, pos[+i][1] + NW / 2, NH] // giữa mặt trên của đỉnh
    addTag(bb, at, 0, -60, label)
    return <Tag key={`p${i}`} at={at} dy={-60} hot>{label}</Tag>
  })
  return { floor, actors, viewBox: bb.viewBox(), overlay }
}

// Bảng quy hoạch động: mỗi ô đã tính là một khối, cao theo giá trị; ô chưa tính để trống trên sàn.
const CW = 50, CG = 8

function gridScene({ cells, rows, cols, marks, pointers = {} }: GridView): Scene {
  const bb = bounds()
  const max = Math.max(1, ...cells.flat().map(v => (typeof v === 'number' ? v : 0)))
  const w = cols.length * (CW + CG) - CG, d = rows.length * (CW + CG) - CG
  bb.addBox(-16, -16, -20, w + 32, d + 32, 20)
  const at = (i: number) => i * (CW + CG)
  const floor = (
    <g className="slab">
      <g transform={`translate(${proj(-16, -16, 0).join(' ')})`}><Box w={w + 32} d={d + 32} h={20} z={-20} /></g>
      {cells.flatMap((row, r) => row.map((_, c) => (
        <polygon key={`t${r}-${c}`} className="tile" points={points([[at(c), at(r), 0], [at(c) + CW, at(r), 0], [at(c) + CW, at(r) + CW, 0], [at(c), at(r) + CW, 0]])} />
      )))}
      {/* nhãn cột ở mép trước bên trái, nhãn hàng trên viền sàn bên phải: không bị khối che */}
      {cols.map((l, c) => <Label key={`c${c}`} at={[at(c) + CW / 2, d + 16, -14]} className="idx">{l}</Label>)}
      {rows.map((l, r) => <Label key={`r${r}`} at={[w + 9, at(r) + CW / 2, 0]} className="idx dark">{l}</Label>)}
    </g>
  )
  // Thấp để khối phía trước không che số của khối phía sau; ô ký hiệu (hậu, tường) cao cố định.
  const height = (v: number | string | null) => (v === null ? 0 : typeof v === 'string' ? 24 : 10 + (v / max) * 28)
  const actors = cells.flatMap((row, r) => row.flatMap((v, c): Actor[] => {
    if (v === null) return []
    const h = height(v)
    bb.addBox(at(c), at(r), 0, CW, CW, h)
    return [{
      key: `g${r}-${c}`,
      at: proj(at(c), at(r), 0),
      className: cn('cell', marks[`${r},${c}`]),
      body: (
        <>
          <Box w={CW} d={CW} h={h} />
          <Label at={[CW / 2, CW / 2, h - 2]} className="val">{v}</Label>
        </>
      ),
    }]
  }))
  const overlay = Object.entries(pointers).map(([key, label]) => {
    const [r, c] = key.split(',').map(Number)
    const anchor: Vec3 = [at(c) + CW / 2, at(r) + CW / 2, height(cells[r][c])]
    addTag(bb, anchor, 0, -60, label)
    return <Tag key={`p${key}`} at={anchor} dy={-60} hot>{label}</Tag>
  })
  return { floor, actors, viewBox: bb.viewBox(), overlay }
}

const LIFT = 140
const HOP = 56
const spring = { type: 'spring', stiffness: 320, damping: 26, mass: 0.9 } as const

// Một khối: rơi xuống khi xuất hiện, bay lên khi biến mất.
// Khi đổi chỗ, khối đi sang phải nhảy vòng lên trên, khối đi sang trái trượt bên dưới, nên không xuyên qua nhau.
function ActorG({ x, y, index, className, children }: { x: number; y: number; index: number; className: string; children: ReactNode }) {
  const prevX = useRef(x)
  // eslint-disable-next-line react-hooks/refs -- so với vị trí của lần render trước để biết hướng di chuyển
  const movingRight = x > prevX.current + 1
  useEffect(() => { prevX.current = x }, [x])
  const move = movingRight
    ? { x, y: [y, y - HOP, y], opacity: 1, transition: { duration: 0.5, ease: [0.3, 0.7, 0.3, 1] as const } }
    : { x, y, opacity: 1, transition: { ...spring, delay: Math.min(index * 0.03, 0.6) } } // Big-O có tới ~80 khối: chặn độ trễ
  return (
    <motion.g
      initial={{ x, y: y - LIFT, opacity: 0 }}
      animate={move}
      exit={{ y: y - LIFT, opacity: 0, transition: { duration: 0.22, ease: 'easeIn' } }}>
      <g className={className}>{children}</g>
    </motion.g>
  )
}

export default function Stage({ view }: { view: View }) {
  const { floor, actors, viewBox, overlay } = view.type === 'bigo' ? bigoScene(view) : view.type === 'graph' ? graphScene(view) : view.type === 'grid' ? gridScene(view) : barsScene(view)
  return (
    <svg className="iso block size-full overflow-visible" viewBox={viewBox} role="img" aria-label="Minh hoạ bước hiện tại">
      <defs>
        <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
          <path d="M0 0 10 5 0 10Z" fill="#868990" />
        </marker>
        <marker id="arrow-on" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
          <path d="M0 0 10 5 0 10Z" fill="#dd684f" />
        </marker>
        <pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="8" height="8" fill="#eac8bb" />
          <rect width="3.5" height="8" fill="#dd684f" />
        </pattern>
      </defs>
      {floor}
      <AnimatePresence>
        {actors.map(({ key, at: [x, y], className, body }, i) => (
          <ActorG key={key} x={x} y={y} index={i} className={className}>{body}</ActorG>
        ))}
      </AnimatePresence>
      {overlay}
    </svg>
  )
}
