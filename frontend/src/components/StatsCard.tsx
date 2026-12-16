import type { ReactNode } from 'react'
import { Sigma } from 'lucide-react'
import type { View } from '../contracts'
import { cn } from '../lib/cn'
import { ProgressBar } from './Sidebar'
import { Card, CardHead } from './ui'

const BIGO_ROWS = [['O(1)', 'hằng số'], ['O(log n)', 'logarit'], ['O(n)', 'tuyến tính'], ['O(n²)', 'bậc hai']]

function Row({ on, label, children }: { on?: boolean; label: ReactNode; children: ReactNode }) {
  return (
    <div className={cn('mx-2.5 flex items-center gap-2 rounded-lg px-2 py-[7px] text-[13.5px] transition-colors duration-300', on && 'bg-coral-100')}>
      {label}<span className="flex-1" />{children}
    </div>
  )
}

// key = giá trị: đổi số thì chip được dựng lại và chạy animation "nảy" lên.
function Num({ on, children }: { on?: boolean; children: ReactNode }) {
  return (
    <span key={String(children)} className={cn(
      'min-w-6 animate-tick-up rounded-md px-[7px] py-0.5 text-center text-[12.5px] font-bold tabular-nums transition-colors',
      on ? 'bg-coral text-white' : 'bg-sunk',
    )}>{children}</span>
  )
}

export default function StatsCard({ view }: { view: View }) {
  if (view.type === 'bigo') {
    return (
      <Card className="pb-3">
        <CardHead><Sigma size={16} className="text-coral" /> Số bước</CardHead>
        {BIGO_ROWS.map(([name, desc], i) => (
          <Row key={name} on={view.focus === i} label={<><b>{name}</b> <span className="text-xs text-ink-3">{desc}</span></>}>
            <Num key={view.counts[i]} on={view.focus === i}>{view.counts[i]}</Num>
          </Row>
        ))}
        <p className="mx-[18px] mt-2 text-[12.5px] text-ink-3">Số bước với n = {view.n} phần tử.</p>
      </Card>
    )
  }
  if (view.type === 'graph') {
    const names = (ids: number[]) => ids.map(i => view.nodes[i].label).join(' → ') || '—'
    return (
      <Card className="pb-3">
        <CardHead><Sigma size={16} className="text-coral" /> Số liệu</CardHead>
        <Row label={<b>Đã thăm</b>}>
          <ProgressBar value={view.visited.length / view.nodes.length} className="flex-[0_0_70px]" />
          <Num key={view.visited.length}>{view.visited.length}</Num>
        </Row>
        <p className="mx-[18px] text-[12.5px] text-ink-3">{names(view.visited)}</p>
        {view.pendingName && (
          <Row on={view.pending.length > 0} label={<b>{view.pendingName}</b>}>
            <Num key={names(view.pending)} on={view.pending.length > 0}>{names(view.pending).replaceAll(' → ', ', ')}</Num>
          </Row>
        )}
      </Card>
    )
  }
  if (view.type === 'grid') {
    const all = view.cells.flat(), done = all.filter(v => v !== null).length
    const cur = Object.entries(view.marks).find(([, m]) => m === 'cur' || m === 'ok')?.[0]
    const [r, c] = cur?.split(',').map(Number) ?? []
    return (
      <Card className="pb-3">
        <CardHead><Sigma size={16} className="text-coral" /> Số liệu</CardHead>
        <Row label={<b>Ô đã tính</b>}>
          <ProgressBar value={done / all.length} className="flex-[0_0_70px]" />
          <Num key={done}>{done}</Num>
        </Row>
        <Row label={<b>Kích thước bảng</b>}><Num>{view.rows.length} × {view.cols.length}</Num></Row>
        <Row on={!!cur} label={<b>Ô đang xét</b>}>
          <Num key={cur ?? '-'} on={!!cur}>{cur ? `(${r}, ${c}) = ${view.cells[r][c]}` : '—'}</Num>
        </Row>
      </Card>
    )
  }
  const marks = Object.entries(view.marks)
  const sorted = marks.filter(([, c]) => c === 'sorted').length
  const looking = marks.filter(([, c]) => c === 'cur' || c === 'swap').map(([i]) => view.a[+i]).join(', ')
  return (
    <Card className="pb-3">
      <CardHead><Sigma size={16} className="text-coral" /> Số liệu</CardHead>
      <Row label={<b>Phần tử</b>}><Num>{view.a.length}</Num></Row>
      <Row label={<b>Đã đúng chỗ</b>}>
        <ProgressBar value={sorted / (view.a.length || 1)} className="flex-[0_0_70px]" />
        <Num key={sorted}>{sorted}</Num>
      </Row>
      <Row on={!!looking} label={<b>Đang xét</b>}><Num key={looking} on={!!looking}>{looking || '—'}</Num></Row>
    </Card>
  )
}
