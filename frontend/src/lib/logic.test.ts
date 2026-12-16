import { describe, expect, it } from 'vitest'
import { InputsForm } from '../contracts'
import { cellKeys } from './iso'
import { groupLessons, searchLessons } from './lessons'

describe('cellKeys', () => {
  it('giữ key theo giá trị để khối trượt khi đổi chỗ', () => {
    expect(cellKeys([5, 2, 8])).toEqual(['5#1', '2#1', '8#1'])
    expect(cellKeys([2, 5, 8])).toEqual(['2#1', '5#1', '8#1'])
  })
  it('phân biệt giá trị trùng theo thứ tự xuất hiện', () => {
    expect(cellKeys([3, 1, 3])).toEqual(['3#1', '1#1', '3#2'])
  })
})

const lessons = [
  { id: 'big-o', group: 'Nền tảng', title: 'Big-O Notation' },
  { id: 'binary-search', group: 'Tìm kiếm', title: 'Tìm kiếm nhị phân' },
  { id: 'bubble-sort', group: 'Sắp xếp', title: 'Bubble Sort' },
]

describe('lessons', () => {
  it('nhóm theo thứ tự xuất hiện', () => {
    expect(groupLessons(lessons).map(([g]) => g)).toEqual(['Nền tảng', 'Tìm kiếm', 'Sắp xếp'])
  })
  it('tìm gần đúng, không cần dấu', () => {
    expect(searchLessons(lessons, '')).toBeNull()
    expect(searchLessons(lessons, 'nhi phan')).toEqual(new Set(['binary-search']))
    expect(searchLessons(lessons, 'buble')!.has('bubble-sort')).toBe(true)
  })
})

describe('InputsForm schema', () => {
  it('chấp nhận dữ liệu hợp lệ', () => {
    expect(InputsForm.parse({ data: ' 5, 2,8 ', target: '9' })).toEqual({ data: [5, 2, 8], target: 9 })
    expect(InputsForm.parse({ data: '1,2' })).toEqual({ data: [1, 2], target: undefined })
  })
  it.each([
    [{ data: '1,a' }, 'số nguyên'],
    [{ data: '5' }, 'từ 2 đến 20 phần tử'],
    [{ data: '1,150' }, 'từ 1 đến 99'],
    [{ data: '1.5,2' }, 'số nguyên'],
    [{ data: '1,2', target: '' }, 'Giá trị cần tìm'],
    [{ data: '1,2', target: '0' }, 'Giá trị cần tìm'],
  ])('báo lỗi tiếng Việt cho %j', (input, msg) => {
    const r = InputsForm.safeParse(input)
    expect(r.success).toBe(false)
    expect(r.error!.issues[0].message).toContain(msg)
    expect(r.error!.issues[0].path).toHaveLength(1) // lỗi gắn ở trường, không ở phần tử
  })
})
