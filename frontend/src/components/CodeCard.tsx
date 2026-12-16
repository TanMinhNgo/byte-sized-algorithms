import { ListOrdered } from 'lucide-react'
import { cn } from '../lib/cn'
import { Card, CardHead } from './ui'

// \b không nhận chữ có dấu, nên tự kiểm tra ranh giới chữ bằng \p{L}.
const KW = /(?<!\p{L})(for|if|while|return|else|lặp|từ|đến|và|mỗi|trong)(?!\p{L})/u

export default function CodeCard({ code, line }: { code: string[]; line: number }) {
  return (
    <Card className="overflow-hidden">
      <CardHead><ListOrdered size={16} className="text-coral" /> Giả mã</CardHead>
      <ol className="code-lines m-0 max-h-[260px] list-none overflow-auto border-t border-line bg-code pt-2.5 pb-3 font-mono text-[12.3px] text-code-fg">
        {code.map((c, i) => (
          <li key={i} className={cn(
            'flex border-l-2 border-transparent py-0.5 pr-3.5 whitespace-pre transition-colors duration-300',
            i === line && 'border-coral bg-coral/15',
          )}>
            {/* bọc trong span: khoảng trắng đứng riêng trong flex sẽ bị bỏ */}
            <span>{c ? c.split(KW).map((part, j) => (j % 2 ? <span key={j} className="text-code-kw">{part}</span> : part)) : ' '}</span>
          </li>
        ))}
      </ol>
    </Card>
  )
}
