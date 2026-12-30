import type { JSX } from 'react';
import { Button, Loader } from '../../../../shared/ui';
import styles from './LandingState.module.css';

/** Пока данные страницы грузятся или не загрузились */
export const LandingState = ({ isError, onRetry }: { isError?: boolean; onRetry?: () => void }): JSX.Element => (
    <div className={styles.state}>
        {isError ? (
            <>
                <p>Не удалось загрузить страницу. Проверьте соединение и попробуйте ещё раз.</p>
                {onRetry && <Button type="button" variant="outline" size="s" radius={14} onClick={onRetry}>Повторить</Button>}
            </>
        ) : (
            <Loader size="l" text="Загружаем" />
        )}
    </div>
);
