import { type JSX } from 'react';
import { Link } from 'react-router';
import { AuthBlock } from '../../../../features/auth';
import { headerMenu } from '../../../../shared/config/menu.helpers';
import { cn } from '../../../../shared/lib';
import styles from './MobileMenu.module.css';
import type { MobileMenuProps } from './MobileMenu.props';


export const MobileMenu = ( { user, isLoading, onLogout, onClose, className, ...props }: MobileMenuProps ): JSX.Element => {
    return (
        <div className={cn(styles.mobileMenu, className)} {...props}>
            {headerMenu.map((item) => (
                <Link
                    key={item.route}
                    to={item.route}
                    className={styles.mobileLink} 
                    onClick={onClose}
                >
                    {item.name}
                </Link>
            ))}

            {/* Кнопки входа открывают окно поверх страницы — меню закрываем */}
            <AuthBlock 
                user={user} 
                isLoading={isLoading} 
                onLogout={onLogout} 
                isMobile 
                className={styles.mobileAuth} 
                onClick={(e) => { if ((e.target as HTMLElement).closest('button, a')) onClose(); }}
            />
        </div>
    );
};