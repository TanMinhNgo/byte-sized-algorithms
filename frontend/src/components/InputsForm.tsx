import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { InputsForm as Schema, type Inputs, type InputsFormIn, type InputsFormOut } from '../contracts'
import type { LessonParams } from '../api'
import { Button } from './ui'

type Props = { inputs: Inputs; serverError?: string; onRun: (p: LessonParams) => void; onReset: () => void }

const field = 'h-8 rounded-ctl border border-line-strong bg-raised px-2.5 font-mono text-[12.5px] text-ink aria-invalid:border-coral'

export default function InputsForm({ inputs, serverError, onRun, onReset }: Props) {
  const hasTarget = inputs.target !== undefined
  const { register, handleSubmit, formState: { errors } } = useForm<InputsFormIn, unknown, InputsFormOut>({
    resolver: zodResolver(Schema),
    defaultValues: { data: inputs.data?.join(', ') ?? '', target: hasTarget ? String(inputs.target) : undefined },
  })
  if (!inputs.data) return null

  const submit = handleSubmit(v => onRun({ data: v.data.join(','), ...(hasTarget ? { target: String(v.target) } : {}) }))
  const error = errors.data?.message ?? errors.target?.message ?? serverError

  return (
    <form onSubmit={submit} noValidate className="mb-3 flex flex-wrap items-center gap-2 text-[13px] font-semibold text-ink-2">
      <label className="flex items-center gap-1.5">
        Mảng <input {...register('data')} placeholder="5, 2, 8, 1" aria-invalid={!!errors.data} aria-describedby="in-error" className={`${field} w-[220px]`} />
      </label>
      {hasTarget && (
        <label className="flex items-center gap-1.5">
          Cần tìm <input {...register('target')} inputMode="numeric" aria-invalid={!!errors.target} aria-describedby="in-error" className={`${field} w-[70px]`} />
        </label>
      )}
      <Button type="submit" variant="primary" size="sm">Chạy</Button>
      <Button type="button" size="sm" onClick={onReset}>Mặc định</Button>
      <span id="in-error" role="alert" className="animate-fresh-in font-medium text-coral-ink">{error}</span>
    </form>
  )
}
