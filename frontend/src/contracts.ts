// Hợp đồng dữ liệu giữa frontend và backend. Phản hồi API được kiểm tra bằng zod trước khi dùng.
import { z } from 'zod'

export const Mark = z.enum(['cur', 'swap', 'ok', 'sorted', 'dim'])

export const BarsView = z.object({
  type: z.literal('bars'),
  a: z.array(z.number()),
  marks: z.record(z.string(), Mark),
  pointers: z.record(z.string(), z.string()).optional(), // chỉ_số → tên con trỏ (i, j, lo, mid…)
})

export const BigOView = z.object({
  type: z.literal('bigo'),
  n: z.number(),
  focus: z.number().nullable(),
  counts: z.tuple([z.number(), z.number(), z.number(), z.number()]),
})

export const GraphView = z.object({
  type: z.literal('graph'),
  nodes: z.array(z.object({ label: z.string(), x: z.number(), y: z.number() })),
  edges: z.array(z.tuple([z.number(), z.number()])),
  marks: z.record(z.string(), Mark),
  visited: z.array(z.number()),
  pending: z.array(z.number()),
  pendingName: z.string(),
  pointers: z.record(z.string(), z.string()).optional(), // đỉnh → tên (u, nút)
  directed: z.boolean().optional(), // vẽ mũi tên u → v
  weights: z.array(z.number().nullable()).optional(), // trọng số theo thứ tự edges
  edgeMarks: z.record(z.string(), Mark).optional(), // chỉ số cạnh → màu
})

export const GridView = z.object({
  type: z.literal('grid'),
  cells: z.array(z.array(z.union([z.number(), z.string()]).nullable())), // null = ô trống; chuỗi = ký hiệu (hậu, tường)
  rows: z.array(z.string()),
  cols: z.array(z.string()),
  marks: z.record(z.string(), Mark), // key "hàng,cột"
  pointers: z.record(z.string(), z.string()).optional(), // "hàng,cột" → tên (dp[i][j], kết quả)
})

export const View = z.discriminatedUnion('type', [BarsView, BigOView, GraphView, GridView])

export const Step = z.object({
  title: z.string(),
  text: z.string(),
  line: z.number(),
  note: z.string().nullish(),
  quiz: z.object({ choices: z.array(z.string()) }).nullish(), // đáp án chỉ backend biết
  view: View,
})

export const LessonSummary = z.object({ id: z.string(), group: z.string(), title: z.string() })

export const Inputs = z.object({ data: z.array(z.number()).optional(), target: z.number().optional() })

export const Lesson = LessonSummary.extend({
  tag: z.string(),
  code: z.array(z.string()),
  inputs: Inputs,
  steps: z.array(Step).min(1),
})

export type Mark = z.infer<typeof Mark>
export type BarsView = z.infer<typeof BarsView>
export type BigOView = z.infer<typeof BigOView>
export type GraphView = z.infer<typeof GraphView>
export type GridView = z.infer<typeof GridView>
export type View = z.infer<typeof View>
export type Step = z.infer<typeof Step>
export type LessonSummary = z.infer<typeof LessonSummary>
export type Lesson = z.infer<typeof Lesson>
export type Inputs = z.infer<typeof Inputs>

export const AnswerResult = z.object({
  correct: z.boolean(),
  expected: z.string(),
  score: z.object({ correct: z.number(), total: z.number() }),
})
export type AnswerResult = z.infer<typeof AnswerResult>

// Giới hạn trùng với backend (backend/main.py) để báo lỗi ngay ở form, backend vẫn kiểm tra lại.
export const LIMITS = { minLen: 2, maxLen: 20, minVal: 1, maxVal: 99 }

const intInRange = (label: string) =>
  z.number({ error: `${label} phải là số nguyên` }).int(`${label} phải là số nguyên`)
    .min(LIMITS.minVal, `${label} phải từ ${LIMITS.minVal} đến ${LIMITS.maxVal}`)
    .max(LIMITS.maxVal, `${label} phải từ ${LIMITS.minVal} đến ${LIMITS.maxVal}`)

const inRange = (n: number) => n >= LIMITS.minVal && n <= LIMITS.maxVal

// Mọi lỗi gắn vào chính trường `data` (không vào từng phần tử) để form hiện được một câu duy nhất.
export const InputsForm = z.object({
  data: z.string()
    .transform(s => s.split(',').map(x => x.trim()).filter(Boolean))
    .refine(xs => xs.every(x => /^-?\d+$/.test(x)), { message: 'Mảng chỉ được chứa số nguyên, cách nhau bởi dấu phẩy', abort: true })
    .transform(xs => xs.map(Number))
    .refine(xs => xs.length >= LIMITS.minLen && xs.length <= LIMITS.maxLen,
      { message: `Mảng cần từ ${LIMITS.minLen} đến ${LIMITS.maxLen} phần tử`, abort: true })
    .refine(xs => xs.every(inRange), { message: `Mỗi số phải từ ${LIMITS.minVal} đến ${LIMITS.maxVal}` }),
  target: z.string().optional()
    .transform(s => (s === undefined ? undefined : s.trim() === '' ? NaN : Number(s)))
    .pipe(intInRange('Giá trị cần tìm').optional()),
})
export type InputsFormIn = z.input<typeof InputsForm>
export type InputsFormOut = z.output<typeof InputsForm>
