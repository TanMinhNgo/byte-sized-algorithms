import { useEffect, useRef } from 'react'
import { ChevronLeft, ChevronRight, Pause, Play } from 'lucide-react'
import type { Step } from '../contracts'
import { cn } from '../lib/cn'
import { IconButton } from './ui'

type Props = { steps: Step[]; idx: number; go: (i: number) => void; playing: boolean; onPlay: () => void }

export default function Stepper({ steps, idx, go, playing, onPlay }: Props) {
  const list = useRef<HTMLOListElement>(null)

  // Giữ bước đang xem ở giữa thanh cuộn.
  useEffect(() => {
    const ol = list.current
    const li = ol?.children[idx] as HTMLElement | undefined
    if (ol && li) ol.scrollTo({ left: li.offsetLeft - ol.clientWidth / 2 + li.offsetWidth / 2, behavior: 'smooth' })
  }, [idx])

  const scroll = (dir: number) => list.current?.scrollBy({ left: dir * list.current.clientWidth * 0.7, behavior: 'smooth' })

  return (
    <div className="mt-3.5 rounded-xl border border-line bg-raised px-3.5 py-3">
      <div className="flex items-center gap-2.5 text-[12.5px]">
        <span className="eyebrow">Trong bài này</span>
        <span className="flex-1" />
        <span className="flex items-center gap-1 text-[11.5px] text-ink-3 max-md:hidden">
          <Kbd>←</Kbd><Kbd>→</Kbd> chuyển bước
        </span>
        <IconButton className="size-[26px] rounded-md" onClick={onPlay} aria-label={playing ? 'Tạm dừng' : 'Tự chạy'}>
          {playing ? <Pause size={13} /> : <Play size={13} />}
        </IconButton>
        <b>Bước {idx + 1} / {steps.length}</b>
      </div>
      <div className="mt-2.5 flex items-center gap-2">
        <IconButton className="size-[26px] rounded-md" onClick={() => scroll(-1)} aria-label="Cuộn lùi"><ChevronLeft size={15} /></IconButton>
        <ol ref={list} className="flex flex-1 overflow-x-auto [scrollbar-width:none]">
          {steps.map((s, i) => {
            const state = i < idx ? 'past' : i === idx ? 'now' : ''
            return (
              <li key={i} className={cn('step-link relative flex-[0_0_128px]', state)}>
                <button onClick={() => go(i)} aria-current={i === idx ? 'step' : undefined}
                  className="group grid w-full justify-items-center gap-1.5 px-1">
                  <span className={cn(
                    'grid size-[27px] place-items-center rounded-full border-[1.5px] text-xs font-bold transition duration-250 ease-out-soft',
                    state === 'now' ? 'scale-108 border-coral bg-coral text-white shadow-coral ring-4 ring-coral-50'
                      : state === 'past' ? 'border-coral-300 bg-coral-100 text-coral-ink'
                      : 'border-line-strong bg-paper text-ink-2 group-hover:border-ink-4',
                  )}>{i + 1}</span>
                  <span className={cn('max-w-full truncate text-[11.5px] transition-colors', state === 'now' ? 'font-semibold text-ink' : 'text-ink-3')}>
                    {i > idx && steps[i - 1].quiz ? '?' : s.title /* bước là đáp án của câu hỏi luyện tập: chưa tới thì giấu */}
                  </span>
                </button>
              </li>
            )
          })}
        </ol>
        <IconButton className="size-[26px] rounded-md" onClick={() => scroll(1)} aria-label="Cuộn tới"><ChevronRight size={15} /></IconButton>
      </div>
    </div>
  )
}

const Kbd = ({ children }: { children: string }) => (
  <kbd className="inline-grid h-[18px] min-w-[18px] place-items-center rounded border border-b-2 border-line-strong bg-paper px-1 text-[10px] text-ink-2">
    {children}
  </kbd>
)
