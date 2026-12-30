import { type JSX, type ReactNode } from 'react';
import { Link } from 'react-router';
import { useUser } from '../../../../entities/user';
import { Button } from '../../../../shared/ui';
import type { ButtonOwnProps } from '../../../../shared/ui/Button/Button.props';
import { useAuthModal } from '../../model/authModalStore';
import type { AuthMode } from '../../model/types';


type AuthTriggerProps = Omit<ButtonOwnProps, 'as'> & {
    /** Что открыть гостю: регистрацию (по умолчанию) или вход */
    mode?: AuthMode;
    /** Что человек хотел открыть — подпись в окне */
    reason?: string;
    /** Куда вести, если уже вошёл */
    authedTo?: string;
    className?: string;
    children: ReactNode;
};

/** Кнопка «7 дней бесплатно» и подобные: гостю открывает окно регистрации, вошедшему — ведёт в кабинет */
export const AuthTrigger = ({ mode = 'register', reason, authedTo = '/profile/learning', children, ...props }: AuthTriggerProps): JSX.Element => {
    const { data: user } = useUser();
    const open = useAuthModal((s) => s.open);

    if (user) {
        return <Button as={Link} to={authedTo} {...props}>{children}</Button>;
    }
    return <Button type="button" onClick={() => open(mode, reason)} {...props}>{children}</Button>;
};

