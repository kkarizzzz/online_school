import { ArrowRight, Check, RefreshCw, X, Zap } from 'lucide-react';
import { useMemo, useState, type JSX } from 'react';
import { Link } from 'react-router';
import { QuestionFigure, useWarmupQuestions, type ReviewQuestion } from '../../../../entities/review-question';
import { cn, OPTION_LETTERS, shuffle } from '../../../../shared/lib';
import { MathText } from '../../../../shared/ui';
import styles from './WarmupCard.module.css';
import type { WarmupCardProps } from './WarmupCard.props';

const WARMUP_ROUTE = '/profile/learning/quick-review?mode=warmup';


/** «Разминка» на главной: лёгкий вопрос прямо на странице, ответ проверяется сразу */
export const WarmupCard = ({ batch = 10, className, ...props }: WarmupCardProps): JSX.Element | null => {
    const { data: questions, refetch, isFetching, isError } = useWarmupQuestions(batch);
    const [index, setIndex] = useState(0);
    const [solved, setSolved] = useState({ answers: 0, correct: 0 });

    if (isError) return null;
    const question = questions?.[index];

    // Пачка кончилась — берём новую случайную
    const next = (): void => {
        if (questions && index + 1 < questions.length) setIndex(index + 1);
        else void refetch().then(() => setIndex(0));
    };

    return (
        <section className={cn('glass', styles.card, className)} aria-labelledby="warmup-title" {...props}>
            <header className={styles.head}>
                <span className={styles.icon}><Zap size={20} /></span>
                <div className={styles.headText}>
                    <h2 className={styles.title} id="warmup-title">Разминка</h2>
                    <p className={styles.subtitle}>Вопрос в одно действие — освежить старые темы</p>
                </div>
                {solved.answers > 0 && <span className={styles.score}>{solved.correct} из {solved.answers}</span>}
            </header>

            {question && !isFetching ? (
                <WarmupQuestion
                    key={question.id}
                    question={question}
                    onAnswer={(correct) => setSolved((s) => ({ answers: s.answers + 1, correct: s.correct + Number(correct) }))}
                    onNext={next}
                />
            ) : (
                <p className={styles.loading}>Подбираем вопрос…</p>
            )}

            <Link to={WARMUP_ROUTE} className={styles.more}>
                <span className={styles.moreIcon}><Zap size={18} /></span>
                <span className={styles.moreText}>
                    <span className={styles.moreTitle}>Перейти к разминке</span>
                    <span className={styles.moreHint}>Лёгкие вопросы подряд, без ограничений</span>
                </span>
                <span className={styles.moreArrow}><ArrowRight size={20} /></span>
            </Link>
        </section>
    );
};


interface WarmupQuestionProps {
    question: ReviewQuestion;
    onAnswer: (correct: boolean) => void;
    onNext: () => void;
}

/** Вопрос с вариантами: options[0] — правильный, на экране они перемешаны */
const WarmupQuestion = ({ question, onAnswer, onNext }: WarmupQuestionProps): JSX.Element => {
    const order = useMemo(() => shuffle(question.options.map((_, i) => i)), [question]);
    const [picked, setPicked] = useState<number | null>(null);
    const answered = picked !== null;

    const pick = (option: number): void => {
        if (answered) return;
        setPicked(option);
        onAnswer(option === 0);
    };

    return (
        <div className={styles.body}>
            <span className={styles.topic}>{question.topic}</span>
            <MathText className={styles.question} text={question.q} />
            {question.figure && <QuestionFigure src={question.figure} />}

            <div className={styles.options} role="group" aria-label="Варианты ответа">
                {order.map((option, position) => {
                    const right = answered && option === 0;
                    const wrong = answered && option === picked && option !== 0;
                    return (
                        <button
                            key={option}
                            type="button"
                            className={cn(styles.option, { [styles.right]: right, [styles.wrong]: wrong })}
                            disabled={answered}
                            onClick={() => pick(option)}
                        >
                            <span className={styles.letter}>{OPTION_LETTERS[position]}</span>
                            <MathText className={styles.optionText} text={question.options[option]} />
                            {right && <Check size={16} />}
                            {wrong && <X size={16} />}
                        </button>
                    );
                })}
            </div>

            {answered && (
                <div className={cn(styles.fb, picked === 0 ? styles.fbOk : styles.fbBad)}>
                    <p><b>{picked === 0 ? 'Верно!' : 'Неверно.'}</b> <MathText text={question.explain} /></p>
                    <button type="button" className={styles.next} onClick={onNext}>
                        <RefreshCw size={15} />Ещё вопрос
                    </button>
                </div>
            )}
        </div>
    );
};
