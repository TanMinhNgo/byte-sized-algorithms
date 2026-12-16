import type { ButtonHTMLAttributes, HTMLAttributes } from 'react'
import { cn } from '../lib/cn'

export function Card({ className, ...props }: HTMLAttributes<HTMLElement>) {
  return <section className={cn('rounded-card border border-line bg-paper shadow-card', className)} {...props} />
}

export function CardHead({ className, ...props }: HTMLAttributes<HTMLElement>) {
  return <header className={cn('flex items-center gap-2 px-4 pt-3.5 pb-2.5 text-[15px] font-bold', className)} {...props} />
}

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'primary' | 'ghost'; size?: 'md' | 'sm' }

export function Button({ variant = 'ghost', size = 'md', className, ...props }: ButtonProps) {
  return (
    <button
      className={cn(
        'inline-flex items-center justify-center gap-2 rounded-ctl border font-semibold transition',
        'active:enabled:translate-y-px disabled:opacity-45',
        size === 'md' ? 'h-[38px] px-3.5 text-sm' : 'h-8 px-3 text-[13px]',
        variant === 'primary'
          ? 'border-coral bg-coral text-white shadow-coral hover:enabled:bg-coral-deep'
          : 'border-line-strong bg-paper text-ink-2 hover:enabled:border-ink-4',
        className,
      )}
      {...props}
    />
  )
}

export function IconButton({ className, ...props }: ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      className={cn(
        'grid size-[38px] place-items-center rounded-ctl border border-line-strong bg-paper shadow-ctl transition hover:enabled:border-ink-4',
        className,
      )}
      {...props}
    />
  )
}
