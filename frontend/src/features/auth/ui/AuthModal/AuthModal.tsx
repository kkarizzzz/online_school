import { useEffect, useState, type JSX } from 'react';
import { ModalWindow } from '../../../../shared/ui';
import { useAuthModal } from '../../model/authModalStore';
import type { AuthMode, AuthValues } from '../../model/types';
import { CodeStep } from '../CodeStep/CodeStep';
import { PhoneStep } from '../PhoneStep/PhoneStep';
import styles from './AuthModal.module.css';


type AuthFlowProps = {
    mode: AuthMode;
    reason: string | null;
    onSwitchMode: (mode: AuthMode) => void;
    onDone: () => void;
};

/** Телефон → код. Своё состояние: при новом открытии или смене режима компонент создаётся заново */
const AuthFlow = ({ mode, reason, onSwitchMode, onDone }: AuthFlowProps): JSX.Element => {
    const [authData, setAuthData] = useState<AuthValues | null>(null);

    if (authData) {
        return (
            <CodeStep
                mode={mode}
                phoneNumber={authData.phoneNumber}
                firstName={authData.firstName}
                role={authData.role}
                onChangeNumber={() => setAuthData(null)}
                // Ученик после регистрации — сразу к урокам пробной недели, остальные — в профиль
                redirectTo={mode === 'register' && authData.role !== 'parent' ? '/profile/learning' : '/profile'}
                onDone={onDone}
                className={styles.step}
            />
        );
    }

    const subtitle = mode === 'register'
        ? reason
            ? `Чтобы открыть «${reason}», создайте аккаунт — первые 7 дней бесплатно.`
            : 'Первые 7 дней — бесплатно, без карты и автосписаний.'
        : 'Отправим код в СМС на ваш номер.';

    return (
        <PhoneStep
            mode={mode}
            subtitle={subtitle}
            onSuccess={setAuthData}
            onSwitchMode={onSwitchMode}
            className={styles.step}
        />
    );
};


/** Вход и регистрация поверх публичной страницы: те же шаги, что на /login и /register */
export const AuthModal = (): JSX.Element => {
    const { isOpen, mode, reason, session, setMode, close } = useAuthModal();

    // Страница под окном не прокручивается
    useEffect(() => {
        if (!isOpen) return;
        const prev = document.body.style.overflow;
        document.body.style.overflow = 'hidden';
        return () => { document.body.style.overflow = prev; };
    }, [isOpen]);

    return (
        <ModalWindow isOpen={isOpen} onClose={close} className={styles.modal} aria-label={mode === 'register' ? 'Регистрация' : 'Вход'}>
            <AuthFlow key={`${session}-${mode}`} mode={mode} reason={reason} onSwitchMode={setMode} onDone={close} />
        </ModalWindow>
    );
};
