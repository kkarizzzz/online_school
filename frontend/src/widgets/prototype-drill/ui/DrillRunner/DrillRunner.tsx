import { BookOpen, CircleCheck, CircleDashed, CircleDot, Lightbulb, RotateCcw, Trophy } from 'lucide-react';
import { useState, type JSX } from 'react';
import { Link } from 'react-router';
import { isMastered, useDrillResult, drillRepository, type DrillResult, type Prototype } from '../../../../entities/drill';
import { lessonRoute } from '../../../../entities/lesson';
import { practiceRepository } from '../../../../entities/practice-task';
import { cn, pluralize } from '../../../../shared/lib';
import { Button, Markdown } from '../../../../shared/ui';
import { STATUS_LABEL, firstPrototype, firstStep, initialState, nextPrototype, type DrillState } from '../../model/DrillSession';
import styles from './DrillRunner.module.css';
import type { DrillRunnerProps } from './DrillRunner.props';

const RESULTS: { id: DrillResult; label: string; note: string }[] = [
    { id: 'solved', label: 'Решил верно', note: 'ответ и обоснование совпали с решением' },
    { id: 'partial', label: 'Есть ошибка', note: 'ход верный, но ошибка или пропущен шаг' },
    { id: 'failed', label: 'Не решил', note: 'не получилось довести до ответа' },
];

const StatusIcon = ({ p }: { p: Prototype }): JSX.Element =>
    p.reviewDue ? <RotateCcw size={18} /> : p.status === 'mastered' ? <CircleCheck size={18} />
        : p.status === 'learning' ? <CircleDot size={18} /> : <CircleDashed size={18} />;


/**
 * Отработка прототипов номера второй части: задача → сверка с решением и критериями → самооценка →
 * следующий шаг по сценарию (похожая задача, задача с подсказкой, теория или следующий прототип)
 */
export const DrillRunner = ({ drill }: DrillRunnerProps): JSX.Element => {
    const [state, setState] = useState<DrillState>(initialState);
    const result = useDrillResult();
    const current = drill.prototypes.find((p) => p.topicId === state.prototypeId) ?? null;
    const mastered = drill.prototypes.filter(isMastered).length;

    const start = async (topicId: number, guided?: boolean) => {
        setState({ ...initialState, phase: 'loading', prototypeId: topicId });
        try {
            const next = await drillRepository.nextTask(topicId);
            const useHint = guided ?? next.guided;
            const [task, solution] = await Promise.all([
                practiceRepository.getTask(next.taskId),
                useHint ? practiceRepository.getSolution(next.taskId) : Promise.resolve(null),
            ]);
            setState({ ...initialState, phase: 'solve', prototypeId: topicId, task, solution, guided: useHint });
        } catch {
            setState({ ...initialState, prototypeId: topicId, error: 'Не удалось загрузить задачу. Попробуйте ещё раз.' });
        }
    };

    const check = async () => {
        if (!state.task) return;
        const solution = state.solution ?? await practiceRepository.getSolution(state.task.id).catch(() => null);
        setState((s) => ({ ...s, phase: 'check', solution }));
    };

    const assess = (value: DrillResult) => {
        if (!state.task || state.prototypeId === null) return;
        result.mutate(
            { topicId: state.prototypeId, taskId: state.task.id, result: value },
            { onSuccess: (step) => setState((s) => ({ ...s, phase: 'step', step })) },
        );
    };

    const goNext = () => {
        const next = state.prototypeId !== null ? nextPrototype(drill, state.prototypeId) : firstPrototype(drill);
        if (next) void start(next.topicId);
        else setState(initialState);
    };

    const hint = state.guided ? firstStep(state.solution) : null;
    const first = firstPrototype(drill);

    return (
        <div className={styles.layout}>
            <aside className={cn('glass', styles.side)} aria-label="Прототипы">
                <div className={styles.sideHead}>
                    <p className={styles.label}>Прототипы №{drill.number}</p>
                    <p className={styles.muted}>Освоено {mastered} из {drill.prototypes.length}</p>
                </div>
                <ul className={styles.list}>
                    {drill.prototypes.map((p) => (
                        <li key={p.topicId}>
                            <button
                                type="button"
                                className={cn(styles.proto, {
                                    [styles.active]: p.topicId === state.prototypeId,
                                    [styles.done]: isMastered(p),
                                    [styles.review]: p.reviewDue,
                                })}
                                onClick={() => void start(p.topicId)}
                            >
                                <StatusIcon p={p} />
                                <span className={styles.protoName}>{p.name}</span>
                                <span className={styles.protoMeta}>
                                    {STATUS_LABEL(p)} &middot; {pluralize(p.taskCount, 'задача', 'задачи', 'задач')}
                                </span>
                            </button>
                        </li>
                    ))}
                </ul>
                {drill.theory.length > 0 && (
                    <div className={styles.theory}>
                        <p className={styles.label}>Теория к номеру</p>
                        {drill.theory.map((t) => (
                            <Link key={t.topicId} to={lessonRoute(t.lessonId)} className={styles.theoryLink}>
                                <BookOpen size={16} />{t.name}
                            </Link>
                        ))}
                    </div>
                )}
            </aside>

            <section className={cn('glass', styles.main)} aria-live="polite">
                {state.phase === 'pick' && (
                    <div className={styles.intro}>
                        <h2 className={styles.title}>Отработка №{drill.number} · {drill.title}</h2>
                        <p className={styles.muted}>
                            Решайте задачи на бумаге, потом сверяйтесь с решением и критериями и честно отмечайте результат.
                            По нему сценарий сам решит, что дальше: похожая задача, подсказка, теория или следующий прототип.
                            Прототип засчитывается, когда решён с первой попытки или дважды подряд.
                        </p>
                        {state.error && <p className={styles.error}>{state.error}</p>}
                        {first ? (
                            <Button size="l" disableJump onClick={() => void start(first.topicId)}>
                                {first.reviewDue ? 'Повторить' : first.status ? 'Продолжить' : 'Начать'}: {first.name}
                            </Button>
                        ) : (
                            <p className={styles.success}><Trophy size={20} />Все прототипы освоены. Повторение откроется через неделю.</p>
                        )}
                    </div>
                )}

                {state.phase === 'loading' && <p className={styles.muted}>Подбираем задачу…</p>}

                {(state.phase === 'solve' || state.phase === 'check' || state.phase === 'step') && state.task && current && (
                    <>
                        <div className={styles.taskHead}>
                            <p className={styles.label}>{current.name} &middot; №{drill.number} &middot; до {pluralize(drill.maxScore, 'балла', 'баллов', 'баллов')}</p>
                            {state.guided && <span className={styles.badge}>с подсказкой</span>}
                        </div>
                        {state.task.sharedText && <Markdown source={state.task.sharedText} />}
                        <Markdown className={styles.condition} source={state.task.condition} />

                        {hint && state.phase === 'solve' && (
                            <details className={styles.hint} open>
                                <summary><Lightbulb size={16} />Первый шаг</summary>
                                <Markdown source={hint} />
                            </details>
                        )}

                        {state.phase === 'solve' && (
                            <Button size="m" disableJump onClick={() => void check()}>Показать решение и критерии</Button>
                        )}

                        {state.phase !== 'solve' && (
                            <section className={styles.solution} aria-label="Решение">
                                <p className={styles.label}>Решение</p>
                                {state.solution?.solution
                                    ? <Markdown source={state.solution.solution} />
                                    : <p className={styles.muted}>Разбора к этой задаче пока нет — сверьтесь с ответом.</p>}
                                {state.solution && <p className={styles.answer}>Ответ: <b>{state.solution.correctAnswer}</b></p>}
                                <p className={styles.criteria}>
                                    Максимум — {pluralize(drill.maxScore, 'балл', 'балла', 'баллов')}: верный ответ и обоснование каждого шага.
                                    Ответ без решения оценивается в 0 баллов.
                                </p>
                            </section>
                        )}

                        {state.phase === 'check' && (
                            <div className={styles.assess}>
                                <p className={styles.label}>Как получилось?</p>
                                <div className={styles.assessRow}>
                                    {RESULTS.map((r) => (
                                        <button key={r.id} type="button" className={cn(styles.assessBtn, styles[r.id])}
                                            disabled={result.isPending} onClick={() => assess(r.id)}>
                                            <b>{r.label}</b><span>{r.note}</span>
                                        </button>
                                    ))}
                                </div>
                            </div>
                        )}

                        {state.phase === 'step' && state.step && (
                            <div className={cn(styles.step, styles[`step_${state.step.action}`])}>
                                <p>{state.step.message}</p>
                                {state.step.action === 'theory' && (
                                    <div className={styles.stepLinks}>
                                        {drill.theory.map((t) => (
                                            <Link key={t.topicId} to={lessonRoute(t.lessonId)} className={styles.theoryLink}>
                                                <BookOpen size={16} />{t.name}
                                            </Link>
                                        ))}
                                    </div>
                                )}
                                <div className={styles.stepActions}>
                                    {state.step.action === 'next_prototype' ? (
                                        <Button size="m" disableJump onClick={goNext}>Следующий прототип</Button>
                                    ) : (
                                        <Button size="m" disableJump onClick={() => void start(current.topicId, state.step!.guided)}>
                                            {state.step.guided ? 'Задача с подсказкой' : 'Похожая задача'}
                                        </Button>
                                    )}
                                    {state.step.action !== 'next_prototype' && (
                                        <Button size="m" variant="soft" disableJump onClick={goNext}>Другой прототип</Button>
                                    )}
                                </div>
                            </div>
                        )}
                    </>
                )}
            </section>
        </div>
    );
};
