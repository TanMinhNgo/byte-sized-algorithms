// Trạng thái giao diện dùng chung giữa thanh trên, cây khoá học và trang bài học.
import { create } from 'zustand'

type UiState = {
  search: string
  menuOpen: boolean
  playing: boolean
  setSearch: (search: string) => void
  setMenuOpen: (open: boolean) => void
  setPlaying: (playing: boolean) => void
}

export const useUi = create<UiState>(set => ({
  search: '',
  menuOpen: false,
  playing: false,
  setSearch: search => set({ search }),
  setMenuOpen: menuOpen => set({ menuOpen }),
  setPlaying: playing => set({ playing }),
}))
