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

// Nhãn viên thuốc nằm phía trên điểm `at`, nối bằng một vạch đứng.
const TAG_RISE = 40
const tagWidth = (s: string) => s.length * 8 + 22

function Tag({ at, children }: { at: Vec3; children: string }) {
  const [x, y] = proj(...at)
  const w = tagWidth(children), top = y - TAG_RISE
  return (
    <g className="tag">
      <line x1={x} y1={y} x2={x} y2={top + 14} />
      <circle cx={x} cy={y} r="3.5" />
      <rect x={x - w / 2} y={top - 14} width={w} height="28" rx="7" />
      <text x={x} y={top + 5}>{children}</text>
    </g>
  )
}

type Actor = { key: string; at: [number, number]; className: string; body: ReactNode }
type Scene = { floor: ReactNode; actors: Actor[]; viewBox: string }

const W = 46, GAP = 12, D = 46

function barsScene({ a, marks }: BarsView): Scene {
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
    </g>
  )
  return { floor, actors, viewBox: bb.viewBox() }
}

const BIGO = ['O(1)', 'O(log n)', 'O(n)', 'O(n²)']

function bigoScene({ n, focus, counts }: BigOView): Scene {
  const bb = bounds()
  const actors: Actor[] = []
  // Bậc thang chéo lên phải, đủ thưa để nhãn không đè lên cột bên cạnh; cột xa vẽ trước để cột gần che lên.
  for (let i = 3; i >= 0; i--) {
    const x = i * 40, y = -i * 150, w = 70
    const h = 26 + Math.sqrt(counts[i]) * 12 // thang căn bậc hai để n² vẫn vừa khung
    const label = `${counts[i]} bước`
    bb.addBox(x, y, 0, w, w, h)
    const [tx, ty] = proj(x + w / 2, y + w / 2, h)
    bb.add(tx - tagWidth(label) / 2, ty - TAG_RISE - 14)
    bb.add(tx + tagWidth(label) / 2, ty - TAG_RISE - 14)
    actors.push({
      key: `p${i}-${counts[i]}`, // số bước đổi thì khối cũ bay đi, khối mới rơi xuống
      at: proj(x, y, 0),
      className: cn('cell pedestal', focus != null && focus !== i && 'dim', focus === i && 'cur'),
      body: (
        <>
          <Box w={w} d={w} h={h} />
          <Label at={[w / 2, w, h / 2 - 5]} className="val">{BIGO[i]}</Label>
          <Tag at={[w / 2, w / 2, h]}>{label}</Tag>
        </>
      ),
    })
  }
  const cx = (bb.b.x0 + bb.b.x1) / 2, top = bb.b.y0 - 40
  bb.add(cx, top - 16)
  const floor = (
    <motion.g key={`n${n}`} className="tag hot" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
      <rect x={cx - 42} y={top - 15} width="84" height="30" rx="7" />
      <text x={cx} y={top + 5}>n = {n}</text>
    </motion.g>
  )
  return { floor, actors, viewBox: bb.viewBox() }
}

// Đồ thị: mỗi đỉnh là một khối thấp đặt trên sàn theo toạ độ lưới, cạnh là đường kẻ trên sàn.
const SP = 120, NW = 44, NH = 30

function graphScene({ nodes, edges, marks }: GraphView): Scene {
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
      {edges.map(([u, v]) => {
        const [x1, y1] = proj(...c(u)), [x2, y2] = proj(...c(v))
        const on = marks[u] === 'sorted' && marks[v] !== undefined || marks[v] === 'sorted' && marks[u] !== undefined
        return <line key={`${u}-${v}`} x1={x1} y1={y1} x2={x2} y2={y2} className={cn('edge', on && 'on')} />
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
  return { floor, actors, viewBox: bb.viewBox() }
}

// Bảng quy hoạch động: mỗi ô đã tính là một khối, cao theo giá trị; ô chưa tính để trống trên sàn.
const CW = 50, CG = 8

function gridScene({ cells, rows, cols, marks }: GridView): Scene {
  const bb = bounds()
  const max = Math.max(1, ...cells.flat().map(v => v ?? 0))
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
  const actors = cells.flatMap((row, r) => row.flatMap((v, c): Actor[] => {
    if (v === null) return []
    const h = 10 + (v / max) * 28 // thấp để khối phía trước không che số của khối phía sau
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
  return { floor, actors, viewBox: bb.viewBox() }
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
    : { x, y, opacity: 1, transition: { ...spring, delay: index * 0.03 } }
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
  const { floor, actors, viewBox } = view.type === 'bigo' ? bigoScene(view) : view.type === 'graph' ? graphScene(view) : view.type === 'grid' ? gridScene(view) : barsScene(view)
  return (
    <svg className="iso block size-full overflow-visible" viewBox={viewBox} role="img" aria-label="Minh hoạ bước hiện tại">
      <defs>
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
    </svg>
  )
}
