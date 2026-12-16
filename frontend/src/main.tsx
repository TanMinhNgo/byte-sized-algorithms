import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { HashRouter } from 'react-router'
import { MotionConfig } from 'motion/react'
import App from './App'
import './index.css'

// Dữ liệu bài học không đổi trong một phiên nên không cần tải lại.
const queryClient = new QueryClient({ defaultOptions: { queries: { staleTime: Infinity } } })

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <HashRouter>
        <MotionConfig reducedMotion="user">
          <App />
        </MotionConfig>
      </HashRouter>
    </QueryClientProvider>
  </StrictMode>,
)
