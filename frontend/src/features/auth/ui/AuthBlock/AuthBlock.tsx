import { type JSX } from 'react';
import { Link } from 'react-router';
import { cn } from '../../../../shared/lib';
import { Button, Loader } from '../../../../shared/ui';
import { useAuthModal } from '../../model/authModalStore';
import styles from './AuthBlock.module.css';
import type { AuthBlockProps } from './AuthBlock.props';


export const AuthBlock = ( { user, isLoading, onLogout, isMobile, className, ...props }: AuthBlockProps ): JSX.Element => {
    const openAuth = useAuthModal((s) => s.open);

    return (
        <div className={cn(className)} {...props}>
            {isLoading ? (
                <Loader size="s" className={styles.loadingWrapper} />
            ) : user ? (
                <div className={isMobile ? styles.mobileUserProfile : styles.userProfile}>
                    <Link to="/profile" className={styles.userName}>
                        {user.firstName}
                    </Link>
                    <Button 
                        variant="danger" 
                        size="s" 
                        onClick={onLogout} 
                        radius={18}
                    >
                        Выйти
                    </Button>
                </div>
            ) : (
                <>
                    <Button type="button" variant="soft" size="s" radius={12} onClick={() => openAuth('login')}>
                        Войти
                    </Button>

                    <Button type="button" variant="primary" size="s" radius={12} disableJump onClick={() => openAuth('register')}>
                        7 дней бесплатно
                    </Button>
                </>
            )}
        </div>
    )
}