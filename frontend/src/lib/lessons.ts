import Fuse from 'fuse.js'
import type { LessonSummary } from '../contracts'

export function groupLessons(lessons: LessonSummary[]) {
  const groups = new Map<string, LessonSummary[]>()
  for (const l of lessons) groups.set(l.group, [...(groups.get(l.group) ?? []), l])
  return [...groups.entries()]
}

// Tìm gần đúng theo tên bài và tên nhóm; trả về null khi ô tìm kiếm trống (= hiện tất cả).
export function searchLessons(lessons: LessonSummary[], query: string): Set<string> | null {
  const q = query.trim()
  if (!q) return null
  const fuse = new Fuse(lessons, { keys: ['title', 'group'], threshold: 0.4, ignoreDiacritics: true })
  return new Set(fuse.search(q).map(r => r.item.id))
}

export const pad2 = (n: number) => String(n).padStart(2, '0')
