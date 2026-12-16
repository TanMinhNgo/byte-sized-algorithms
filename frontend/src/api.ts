import axios, { isAxiosError } from 'axios'
import { keepPreviousData, useMutation, useQuery } from '@tanstack/react-query'
import { z } from 'zod'
import { AnswerResult, Lesson, LessonSummary, type Inputs } from './contracts'

export const userId = localStorage.getItem('userId') ?? crypto.randomUUID()
localStorage.setItem('userId', userId)

const http = axios.create({ baseURL: '/api' })

// Đổi lỗi HTTP thành câu tiếng Việt: backend trả `detail` là chuỗi cho lỗi nghiệp vụ.
http.interceptors.response.use(undefined, (err: unknown) => {
  if (isAxiosError(err)) {
    const detail: unknown = err.response?.data?.detail
    const status = err.response?.status
    const msg = typeof detail === 'string' ? detail
      : status === 422 ? 'Dữ liệu không hợp lệ'
      : status ? `Lỗi ${status}` : 'Không kết nối được tới máy chủ'
    return Promise.reject(new Error(msg))
  }
  return Promise.reject(err)
})

export type LessonParams = { data?: string; target?: string }

export const useLessons = () =>
  useQuery({
    queryKey: ['lessons'],
    queryFn: async () => z.array(LessonSummary).parse((await http.get('/lessons')).data),
  })

export const useProgress = () =>
  useQuery({
    queryKey: ['progress', userId],
    queryFn: async () => z.array(z.string()).parse((await http.get(`/progress/${userId}`)).data),
  })

export const useLesson = (id: string, params: LessonParams) =>
  useQuery({
    queryKey: ['lesson', id, params],
    queryFn: async () => Lesson.parse((await http.get(`/lessons/${id}`, { params })).data),
    placeholderData: keepPreviousData, // giữ hình cũ trong lúc tải dữ liệu mới
    retry: false, // lỗi 422 do người dùng nhập sai, thử lại vô ích
  })

export const useMarkDone = () =>
  useMutation({
    mutationFn: (lessonId: string) => http.put(`/progress/${userId}/${lessonId}`),
    // Cập nhật lạc quan: hiện ✓ ngay, lỗi thì trả lại như cũ.
    onMutate: async (lessonId, ctx) => {
      const key = ['progress', userId]
      await ctx.client.cancelQueries({ queryKey: key })
      const prev = ctx.client.getQueryData<string[]>(key)
      ctx.client.setQueryData<string[]>(key, (old = []) => (old.includes(lessonId) ? old : [...old, lessonId]))
      return { prev }
    },
    onError: (_e, _id, res, ctx) => ctx.client.setQueryData(['progress', userId], res?.prev),
  })

export const useAnswer = () =>
  useMutation({
    mutationFn: async (a: { lessonId: string; step: number; answer: string; inputs: Inputs }) =>
      AnswerResult.parse((await http.post('/answers', {
        user_id: userId, lesson_id: a.lessonId, step: a.step, answer: a.answer,
        data: a.inputs.data?.join(','), target: a.inputs.target,
      })).data),
  })
