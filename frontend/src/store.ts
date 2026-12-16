// Trạng thái giao diện dùng chung giữa thanh trên, cây khoá học và trang bài học.
import { create } from 'zustand'

type UiState = {
  search: string
  menuOpen: boolean
  playing: boolean
  theme: 'dark' | 'light'
  setSearch: (search: string) => void
  setMenuOpen: (open: boolean) => void
  setPlaying: (playing: boolean) => void
  toggleTheme: () => void
}

export const useUi = create<UiState>(set => ({
  search: '',
  menuOpen: false,
  playing: false,
  theme: localStorage.getItem('theme') === 'light' ? 'light' : 'dark',
  setSearch: search => set({ search }),
  setMenuOpen: menuOpen => set({ menuOpen }),
  setPlaying: playing => set({ playing }),
  toggleTheme: () => set(s => {
    const theme = s.theme === 'dark' ? 'light' : 'dark'
    localStorage.setItem('theme', theme)
    return { theme }
  }),
}))
