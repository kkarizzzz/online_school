import { useUser } from '../../../entities/user';
import { useAuthModal } from './authModalStore';

/** Для своих элементов (карточки и т. п.): вошёл ли человек и как открыть окно входа или регистрации */
export const useAuthGate = () => {
    const { data: user } = useUser();
    const openAuth = useAuthModal((s) => s.open);
    return { isAuthed: Boolean(user), openAuth };
};
