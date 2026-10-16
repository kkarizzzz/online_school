import { useQuery } from '@tanstack/react-query';
import { reviewQuestionRepository } from '../api/reviewQuestionRepository.instance';

export const useReviewQuestions = () =>
    useQuery({
        queryKey: ['review', 'questions'],
        queryFn: () => reviewQuestionRepository.getQuestions(),
        staleTime: Infinity,
    });

/** Пачка случайных лёгких вопросов; refetch() приносит новую */
export const useWarmupQuestions = (count: number) =>
    useQuery({
        queryKey: ['review', 'warmup', count],
        queryFn: () => reviewQuestionRepository.getWarmup(count),
        staleTime: Infinity,
        gcTime: 0,
    });
