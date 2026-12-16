import { useState } from 'react'
import { Link } from 'react-router'
import { ChevronRight, FileText, Folder, FolderOpen } from 'lucide-react'
import type { LessonSummary } from '../contracts'
import { cn } from '../lib/cn'
import { groupLessons, pad2, searchLessons } from '../lib/lessons'
import { useUi } from '../store'

type Props = { lessons: LessonSummary[]; done: string[]; activeId: string }

export default function Sidebar({ lessons, done, activeId }: Props) {
  const { search, menuOpen, setMenuOpen } = useUi()
  const activeGroup = lessons.find(l => l.id === activeId)?.group
  const [opened, setOpened] = useState(() => new Set(activeGroup ? [activeGroup] : []))
  const hits = searchLessons(lessons, search)

  const toggle = (g: string) => setOpened(prev => {
    const next = new Set(prev)
    if (next.has(g)) next.delete(g)
    else next.add(g)
    return next
  })

  return (
    <aside
      aria-label="Khoá học"
      className={cn(
        'flex flex-col rounded-card border border-line bg-paper shadow-card',
        'sticky top-[78px] max-h-[calc(100vh-94px)]',
        'max-xl:fixed max-xl:inset-y-0 max-xl:left-0 max-xl:z-40 max-xl:max-h-none max-xl:w-[290px] max-xl:rounded-l-none',
        'max-xl:transition-transform max-xl:duration-300 max-xl:ease-out-soft',
        menuOpen ? 'max-xl:translate-x-0' : 'max-xl:-translate-x-[105%]',
      )}
    >
      <header className="flex items-center justify-between px-4 pt-3.5 pb-2 font-bold">
        <span className="flex items-center gap-2"><Folder size={15} fill="currentColor" /> Khoá học</span>
        <span className="text-xs font-medium text-ink-3">{lessons.length} bài</span>
      </header>

      <nav className="flex-1 overflow-y-auto px-2 pt-1 pb-2">
        {groupLessons(lessons).map(([g, items], gi) => {
          const shown = hits ? items.filter(l => hits.has(l.id)) : items
          if (hits && !shown.length) return null
          const isOpen = !!hits || opened.has(g)
          const count = items.filter(l => done.includes(l.id)).length
          const Icon = isOpen ? FolderOpen : Folder
          return (
            <div key={g}>
              <button
                onClick={() => toggle(g)}
                aria-expanded={isOpen}
                className="flex w-full items-center gap-[7px] rounded-[7px] px-2 py-[7px] text-left text-[13.5px] font-semibold transition-colors hover:bg-white/5"
              >
                <ChevronRight size={14} className={cn('text-ink-3 transition-transform duration-300 ease-out-soft', isOpen && 'rotate-90')} />
                <Icon size={15} fill="currentColor" fillOpacity={0.15} className={g === activeGroup ? 'text-coral' : 'text-ink-3'} />
                <span className="flex-1">{pad2(gi + 1)}. {g}</span>
                <span className="text-xs text-ink-3 tabular-nums">{count}/{items.length}</span>
              </button>
              {isOpen && (
                <ul className="mt-0.5 mb-1.5 ml-[15px] animate-fresh-in border-l border-dashed border-line-strong pl-2.5">
                  {shown.map(l => {
                    const active = l.id === activeId
                    return (
                      <li key={l.id}>
                        <Link
                          to={`/${l.id}`}
                          onClick={() => setMenuOpen(false)}
                          className={cn(
                            'flex items-center gap-2 rounded-[7px] px-2 py-1.5 text-[13px] font-medium text-ink-2 transition-colors hover:bg-white/5 hover:text-ink',
                            active && 'bg-coral-200 text-ink inset-ring inset-ring-coral-300',
                          )}
                        >
                          <FileText size={14} className={cn('flex-none', active ? 'text-coral-ink' : 'text-ink-4')} />
                          <span className="flex-1">{l.title}</span>
                          {done.includes(l.id) && <span className="font-extrabold text-coral" aria-label="đã học">✓</span>}
                        </Link>
                      </li>
                    )
                  })}
                </ul>
              )}
            </div>
          )
        })}
        {hits?.size === 0 && <p className="p-2 text-ink-3">Không có kết quả</p>}
      </nav>

      <footer className="m-2 flex items-center gap-2.5 rounded-[10px] border border-line bg-raised px-3 py-2.5 text-[12.5px] font-semibold">
        <span>Tiến độ</span>
        <ProgressBar value={done.length / lessons.length} />
        <b>{done.length} / {lessons.length}</b>
      </footer>
    </aside>
  )
}

export function ProgressBar({ value, className }: { value: number; className?: string }) {
  return (
    <span className={cn('relative h-[5px] min-w-10 flex-1 overflow-hidden rounded-full bg-sunk', className)}>
      <i className="absolute inset-y-0 left-0 rounded-full bg-coral transition-[width] duration-500 ease-out-soft" style={{ width: `${value * 100}%` }} />
    </span>
  )
}
