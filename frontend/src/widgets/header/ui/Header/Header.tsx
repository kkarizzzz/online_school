import { useQueryClient } from '@tanstack/react-query';
import { Menu, X } from 'lucide-react';
import { useEffect, useRef, useState, type JSX } from 'react';
import { Link, useNavigate } from 'react-router';
import { useUser } from '../../../../entities/user';
import { AuthBlock, logoutUser } from '../../../../features/auth';
import { ThemeToggleBtn } from '../../../../features/theme-switcher';
import { headerMenu } from '../../../../shared/config/menu.helpers';
import { cn } from '../../../../shared/lib';
import { Container, Logo } from '../../../../shared/ui';
import { MobileMenu } from '../../../mobile-menu';
import styles from './Header.module.css';
import type { HeaderProps } from './Header.props';


export const Header = ( { className, ...props }: HeaderProps ): JSX.Element => {
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const { data: user, isLoading } = useUser();
  const queryClient = useQueryClient();

  const navigate = useNavigate();
  const headerRef = useRef<HTMLElement>(null);
  

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  // Высота шапки — в --header-h: под неё встают липкие панели и якорные ссылки
  useEffect(() => {
    const header = headerRef.current;
    if (!header) return;
    const observer = new ResizeObserver(() => {
      document.documentElement.style.setProperty('--header-h', `${header.offsetHeight}px`);
    });
    observer.observe(header);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    document.body.style.overflow = mobileOpen ? 'hidden' : '';
    return () => { document.body.style.overflow = ''; };
  }, [mobileOpen]);

  const handleLogout = async () => {
    try {
      await logoutUser();
      queryClient.setQueryData(['user'], null);
      navigate('/');
    } catch (error) {
      console.error('Ошибка при выходе', error)
    }
  };

  const handleCloseMobileMenu = () => setMobileOpen(false);

  return (
    <header ref={headerRef} className={cn(styles.header, {
      [styles.scrolled]: scrolled,
      className
    })} {...props}>
      <Container className={styles.headerContent}>
        {/* Logo */}
        <Logo variant="header" />

        {/* Desktop nav */}
        <nav className={styles.nav}>
          {headerMenu.map((item) => (
            <Link key={item.route} to={item.route} className={styles.navLink}>{item.name}</Link>
          ))}
        </nav>

        {/* Desktop actions */}
        <div className={styles.actionsGroup}>
          <ThemeToggleBtn iconSize={35} />

          <AuthBlock 
            user={user} 
            isLoading={isLoading} 
            onLogout={handleLogout} 
            className={styles.auth} 
          />

          {/* Hamburger */}
          <button
            className={styles.hamburger}
            onClick={() => setMobileOpen(o => !o)}
            aria-label={mobileOpen ? 'Закрыть меню' : 'Открыть меню'}
          >
            {mobileOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>
      </Container>

      {/* Mobile menu */}
      {mobileOpen && (
        <MobileMenu 
          user={user} 
          isLoading={isLoading} 
          onLogout={handleLogout} 
          onClose={handleCloseMobileMenu} 
        />
      )}
    </header>
  );
}
