import { useEffect } from "react";
import { useLocation } from "react-router";

const HASH_WAIT_MS = 3000;
const HASH_POLL_MS = 50;


/** При переходе на новую страницу — наверх. С якорем (/#learning) — к блоку: ждём, пока он появится, данные страницы приходят не сразу */
export const useScrollToTop = (): void => {
    const { pathname, hash } = useLocation();

    useEffect(() => {
        if (!hash) {
            window.scrollTo(0, 0);
            return;
        }

        const id = decodeURIComponent(hash.slice(1));
        const startedAt = Date.now();
        const timer = setInterval(() => {
            const target = document.getElementById(id);
            if (!target && Date.now() - startedAt < HASH_WAIT_MS) return;
            clearInterval(timer);
            target?.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, HASH_POLL_MS);

        return () => clearInterval(timer);
    }, [pathname, hash]);
}
