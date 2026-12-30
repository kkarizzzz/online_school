import { create } from 'zustand'
import type { AuthMode } from './types'

/** Окно входа и регистрации на публичных страницах: открыть может любая кнопка, окно одно — в MainLayout */
type AuthModalStore = {
    isOpen: boolean;
    mode: AuthMode;
    /** Что человек хотел открыть — подпись в окне: «Чтобы открыть «Банк заданий», …» */
    reason: string | null;
    /** Номер открытия: окно начинает с первого шага при каждом открытии */
    session: number;
    open: (mode: AuthMode, reason?: string | null) => void;
    setMode: (mode: AuthMode) => void;
    close: () => void;
}

export const useAuthModal = create<AuthModalStore>()((set) => ({
    isOpen: false,
    mode: 'register',
    reason: null,
    session: 0,
    open: (mode, reason = null) => set((s) => ({ isOpen: true, mode, reason, session: s.session + 1 })),
    setMode: (mode) => set({ mode }),
    close: () => set({ isOpen: false }),
}))
