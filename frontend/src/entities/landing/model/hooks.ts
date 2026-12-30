import { useQuery } from '@tanstack/react-query';
import { landingRepository } from '../api/landingRepository';

/** Данные публичных страниц меняются только с релизом — держим их в кэше всю сессию */
export const useLanding = () =>
    useQuery({
        queryKey: ['landing'],
        queryFn: () => landingRepository.get(),
        staleTime: Infinity,
    });
