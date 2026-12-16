import { useEffect, useRef, useState } from 'react'
import { ArrowLeft, ArrowRight, Check, CircleHelp, Lightbulb, X } from 'lucide-react'
import { useAnswer } from '../api'
import type { AnswerResult, Lesson, LessonSummary } from '../contracts'
import { cn } from '../lib/cn'
import { Button, Card } from './ui'

type Answered = AnswerResult & { picked: string }

function Quiz({ choices, result, pending, error, onPick }: {
  choices: string[]; result?: Answered; pending: boolean; error?: string; onPick: (c: string) => void
}) {
  return (
    <div className="grid gap-1.5 rounded-[10px] border border-line-strong bg-sunk px-3 py-2.5">
      <b className="eyebrow flex items-center gap-1.5 text-[10.5px] text-coral"><CircleHelp size={13} /> Luyện tập: bước tiếp theo là gì?</b>
      {choices.map(c => {
        const right = result && c === result.expected, wrong = result && c === result.picked && !result.correct
        return (
          <button key={c} type="button" disabled={!!result || pending} onClick={() => onPick(c)}
            className={cn('flex items-center gap-2 rounded-ctl border border-line-strong bg-paper px-2.5 py-1.5 text-left text-[13px] font-semibold text-ink-2 transition',
              'hover:enabled:border-ink-4 disabled:cursor-default',
              right && 'border-coral bg-coral text-white', wrong && 'border-coral-300 text-coral-ink line-through')}>
            <span className="flex-1">{c}</span>{right && <Check size={15} />}{wrong && <X size={15} />}
          </button>
        )
      })}
      <p role="status" className="text-[12.5px] text-ink-3">
        {error ?? (result && `${result.correct ? 'Đúng rồi!' : 'Chưa đúng.'} Điểm bài này: ${result.score.correct}/${result.score.total} (chỉ tính lần trả lời đầu).`)}
      </p>
    </div>
  )
}

type Props = {
  lesson: Lesson
  idx: number
  go: (i: number) => void
  nextLesson?: LessonSummary
  onNextLesson: () => void
}

export default function StepCard({ lesson, idx, go, nextLesson, onNextLesson }: Props) {
  const { steps } = lesson
  const step = steps[idx]
  const last = idx === steps.length - 1

  // Kết quả theo bài + bước + dữ liệu: quay lại bước cũ vẫn thấy câu đã trả lời.
  const [answers, setAnswers] = useState<Record<string, Answered>>({})
  const answer = useAnswer()
  const qkey = `${lesson.id}:${JSON.stringify(lesson.inputs)}:${idx}`
  const result = answers[qkey]
  const hideNext = !!step.quiz && !result // không lộ đáp án trên nút Tiếp
  const pick = (c: string) => answer.mutate({ lessonId: lesson.id, step: idx, answer: c, inputs: lesson.inputs },
    { onSuccess: r => setAnswers(a => ({ ...a, [qkey]: { ...r, picked: c } })) })

  // Hướng trượt của nội dung: tới thì vào từ phải, lùi thì vào từ trái.
  const prev = useRef(idx)
  // eslint-disable-next-line react-hooks/refs -- chỉ đọc giá trị của lần render trước để chọn hướng
  const anim = idx >= prev.current ? 'animate-from-right' : 'animate-from-left'
  useEffect(() => { prev.current = idx }, [idx])

  return (
    <Card className="flex min-h-[270px] flex-col gap-2.5 overflow-hidden p-4">
      <header className="flex items-center gap-2">
        <span className="eyebrow flex-1">Bước {idx + 1} / {steps.length}</span>
        <span className="rounded-md bg-coral-200 px-2 py-[3px] text-[10.5px] font-extrabold tracking-[.06em] text-coral-ink uppercase inset-ring inset-ring-coral-300">
          {lesson.tag}
        </span>
      </header>

      <div key={idx} className={`grid gap-2.5 ${anim}`}>
        <h2 className="text-xl font-extrabold tracking-tight">{step.title}</h2>
        {/* text là HTML do backend tự soạn (chỉ có <b>), con số người dùng nhập đã được kiểm tra là số nguyên */}
        <p className="text-sm/relaxed text-ink-2 [&_b]:text-ink" dangerouslySetInnerHTML={{ __html: step.text }} />
        {step.note && (
          <aside className="flex gap-2.5 rounded-[10px] border border-coral-200 bg-coral-50 px-3 py-2.5">
            <span className="grid size-[26px] flex-none place-items-center rounded-[7px] bg-coral-200 text-coral-ink"><Lightbulb size={15} /></span>
            <div>
              <b className="eyebrow text-[10.5px] text-coral">Lưu ý</b>
              <p className="mt-0.5 text-[13px] text-ink-2">{step.note}</p>
            </div>
          </aside>
        )}
        {step.quiz && (
          <Quiz choices={step.quiz.choices} result={result} pending={answer.isPending} onPick={pick}
            error={answer.isError && answer.variables?.step === idx ? answer.error.message : undefined} />
        )}
      </div>

      <footer className="mt-auto flex items-center gap-2 pt-1.5">
        <Button onClick={() => go(idx - 1)} disabled={idx === 0}><ArrowLeft size={15} /> Trước</Button>
        {!last ? (
          <Button variant="primary" className="min-w-0 flex-1 justify-between" onClick={() => go(idx + 1)}>
            <span className="truncate">{hideNext ? 'Tiếp' : `Tiếp: ${steps[idx + 1].title}`}</span> <ArrowRight size={16} />
          </Button>
        ) : nextLesson ? (
          <Button variant="primary" className="min-w-0 flex-1 justify-between" onClick={onNextLesson}>
            <span className="truncate">Bài tiếp: {nextLesson.title}</span> <ArrowRight size={16} />
          </Button>
        ) : (
          <Button variant="primary" className="flex-1" disabled>Đã học hết khoá</Button>
        )}
      </footer>
    </Card>
  )
}
