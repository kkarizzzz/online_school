import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { drillRepository } from '../api/drillRepository.instance';
import type { DrillResult } from './types';

export const drillKeys = {
    numbers: ['drill', 'numbers'] as const,
};

/** Номера второй части с прототипами и прогрессом — для дороги и страницы отработки */
export const useDrillNumbers = () =>
    useQuery({
        queryKey: drillKeys.numbers,
        queryFn: () => drillRepository.getNumbers(),
        staleTime: 60_000,
    });

/** Самооценка попытки; после неё прогресс прототипов пересчитывается */
export const useDrillResult = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: ({ topicId, taskId, result }: { topicId: number; taskId: number; result: DrillResult }) =>
            drillRepository.sendResult(topicId, taskId, result),
        onSuccess: () => {
            void queryClient.invalidateQueries({ queryKey: drillKeys.numbers });
            void queryClient.invalidateQueries({ queryKey: ['stats'] });
        },
    });
};
