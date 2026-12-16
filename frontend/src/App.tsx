import { useEffect } from 'react'
import { Link, Navigate, Route, Routes, useNavigate, useParams, useSearchParams } from 'react-router'
import { Menu, Moon, Search, Sun } from 'lucide-react'
import { useLesson, useLessons, useMarkDone, useProgress } from './api'
import type { LessonSummary } from './contracts'
import { groupLessons, pad2 } from './lib/lessons'
import { useUi } from './store'
import CodeCard from './components/CodeCard'
import InputsForm from './components/InputsForm'
import Sidebar from './components/Sidebar'
import Stage from './components/Stage'
import StatsCard from './components/StatsCard'
import StepCard from './components/StepCard'
import Stepper from './components/Stepper'
import { Card, IconButton } from './components/ui'

function Logo() {
  return (
    <Link to="/" className="flex items-center gap-2 text-[19px] font-extrabold tracking-tight" aria-label="Trang chủ AlgoBước">
      <svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true">
        <rect width="24" height="24" rx="6" fill="#202226" />
        <path d="M12 5 19 8.5 12 12 5 8.5Z" fill="#e8694e" />
        <path d="M5 12 12 15.5 19 12M5 15.5 12 19 19 15.5" fill="none" stroke="#f2f0eb" strokeWidth="1.6" strokeLinejoin="round" />
      </svg>
      Algo<span className="-ml-1 rounded-[7px] bg-coral px-[7px] pt-px pb-0.5 text-white shadow-coral">Bước</span>
    </Link>
  )
}

function TopBar() {
  const { search, setSearch, menuOpen, setMenuOpen, theme, toggleTheme } = useUi()
  useEffect(() => { document.documentElement.dataset.theme = theme }, [theme])
  return (
    <header className="sticky top-0 z-20 flex h-[62px] items-center gap-3 border-b border-line bg-page px-5">
      <IconButton className="xl:hidden" onClick={() => setMenuOpen(!menuOpen)} aria-label="Danh sách bài học"><Menu size={18} /></IconButton>
      <Logo />
      <span className="ml-6 rounded-ctl bg-coral px-4 py-[7px] text-sm font-semibold text-white shadow-coral max-xl:hidden">Học</span>
      <span className="flex-1 max-md:hidden" />
      <label className="flex h-[38px] w-[260px] items-center gap-2 rounded-ctl border border-line-strong bg-paper px-3 text-ink-3 shadow-ctl max-md:w-auto max-md:flex-1">
        <Search size={16} />
        <input type="search" placeholder="Tìm bài học..." value={search} onChange={e => setSearch(e.target.value)}
          aria-label="Tìm bài học" className="min-w-0 flex-1 bg-transparent text-ink outline-none" />
      </label>
      <IconButton onClick={toggleTheme} aria-label={theme === 'dark' ? 'Chuyển sang giao diện sáng' : 'Chuyển sang giao diện tối'}>
        {theme === 'dark' ? <Sun size={17} /> : <Moon size={17} />}
      </IconButton>
    </header>
  )
}

export default function App() {
  const lessons = useLessons()
  const progress = useProgress()

  if (lessons.isError) return <p className="p-10 text-coral-ink">Không kết nối được tới máy chủ. Hãy chạy backend ở cổng 8765.</p>
  if (!lessons.data) return null

  return (
    <>
      <TopBar />
      <Routes>
        <Route path="/" element={<Navigate to={`/${lessons.data[0].id}`} replace />} />
        <Route path="/:lessonId/:step?" element={<LessonRoute lessons={lessons.data} done={progress.data ?? []} />} />
      </Routes>
    </>
  )
}

type PageProps = { lessons: LessonSummary[]; done: string[] }

function LessonRoute(props: PageProps) {
  const { lessonId = '' } = useParams()
  // key: đổi bài thì dựng lại trang (reset ô nhập, cuộn thanh bước)
  return <LessonPage key={lessonId} lessonId={lessonId} {...props} />
}

function LessonPage({ lessonId, lessons, done }: PageProps & { lessonId: string }) {
  const { step } = useParams()
  const [sp] = useSearchParams()
  const navigate = useNavigate()
  const params = Object.fromEntries(sp)
  const { data: lesson, error } = useLesson(lessonId, params)
  const markDone = useMarkDone()
  const { menuOpen, setMenuOpen, playing, setPlaying } = useUi()

  const total = lesson?.steps.length ?? 1
  const idx = Math.min(Math.max((Number(step) || 1) - 1, 0), total - 1)
  const qs = sp.size ? `?${sp}` : ''
  const go = (i: number) => navigate(`/${lessonId}/${Math.min(Math.max(i, 0), total - 1) + 1}${qs}`, { replace: true })
  const goManual = (i: number) => { setPlaying(false); go(i) }

  const pos = lessons.findIndex(l => l.id === lessonId)
  const meta = lessons[pos] as LessonSummary | undefined
  const nextLesson = lessons[pos + 1]
  const isDone = done.includes(lessonId)

  // Tới bước cuối thì ghi nhận đã học xong bài.
  useEffect(() => {
    if (lesson && idx === total - 1 && !isDone) markDone.mutate(lessonId)
  }, [lesson, idx, total, isDone, lessonId]) // eslint-disable-line react-hooks/exhaustive-deps -- markDone đổi mỗi render

  // Tự chạy: mỗi 750ms sang bước kế, hết bài thì dừng.
  useEffect(() => {
    if (!playing) return
    const t = setTimeout(() => (idx < total - 1 ? go(idx + 1) : setPlaying(false)), 750)
    return () => clearTimeout(t)
  })

  useEffect(() => () => setPlaying(false), [setPlaying]) // rời bài thì tắt tự chạy

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).closest('input, textarea')) return
      if (e.key === 'ArrowRight') goManual(idx + 1)
      else if (e.key === 'ArrowLeft') goManual(idx - 1)
    }
    addEventListener('keydown', onKey)
    return () => removeEventListener('keydown', onKey)
  })

  useEffect(() => { if (meta) document.title = `${meta.title} · AlgoBước` }, [meta])

  if (!meta) return <Navigate to="/" replace />

  const groups = groupLessons(lessons)
  const gi = groups.findIndex(([g]) => g === meta.group)
  const groupItems = groups[gi][1]
  const reset = () => navigate(`/${lessonId}/1`, { replace: true })

  return (
    <div className="grid grid-cols-[minmax(0,1fr)] items-start gap-4 p-4 max-sm:p-2.5 lg:grid-cols-[minmax(0,1fr)_360px] xl:grid-cols-[270px_minmax(0,1fr)_400px]">
      {menuOpen && <div className="fixed inset-0 z-30 animate-fresh-in bg-[#060708a8] xl:hidden" onClick={() => setMenuOpen(false)} />}
      <Sidebar lessons={lessons} done={done} activeId={lessonId} />

      <Card className="animate-fresh-in p-[18px]">
        <header className="mb-3.5 flex items-center justify-between gap-4">
          <h1 className="text-[30px] font-extrabold tracking-[-.03em]">{meta.title}</h1>
          <div className="grid justify-items-end gap-[3px] text-sm">
            <span>
              <span className="mr-1 rounded-[5px] bg-ink px-1.5 py-px text-[11px] font-extrabold text-page">{pad2(gi + 1)}</span>
              <b>{meta.group}</b>
            </span>
            <span className="eyebrow text-ink-3">Bài {groupItems.findIndex(l => l.id === lessonId) + 1} / {groupItems.length}</span>
          </div>
        </header>

        {lesson && (
          <InputsForm key={JSON.stringify(lesson.inputs)} inputs={lesson.inputs}
            serverError={sp.size ? error?.message : undefined}
            onRun={p => navigate(`/${lessonId}/1?${new URLSearchParams(p)}`, { replace: true })} onReset={reset} />
        )}

        <section aria-label="Minh hoạ" className="stage-grid relative h-[440px] overflow-hidden rounded-xl border border-line shadow-ctl max-md:h-[340px]">
          {lesson ? <Stage view={lesson.steps[idx].view} /> : error && (
            <div className="grid h-full place-content-center justify-items-center gap-3 text-coral-ink">
              <p>{error.message}</p>
              <button className="rounded-ctl border border-line-strong px-3 py-1.5 text-ink-2" onClick={reset}>Dùng dữ liệu mặc định</button>
            </div>
          )}
        </section>

        {lesson && (
          <Stepper steps={lesson.steps} idx={idx} go={goManual} playing={playing}
            onPlay={() => { if (idx === total - 1) go(0); setPlaying(!playing) }} />
        )}
      </Card>

      {lesson && (
        <div className="grid min-w-0 gap-4">
          <StepCard lesson={lesson} idx={idx} go={goManual} nextLesson={nextLesson} onNextLesson={() => navigate(`/${nextLesson.id}`)} />
          <CodeCard code={lesson.code} line={lesson.steps[idx].line} />
          <StatsCard view={lesson.steps[idx].view} />
        </div>
      )}
    </div>
  )
}
