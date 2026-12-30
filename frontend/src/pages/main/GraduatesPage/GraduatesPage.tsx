import type { JSX } from 'react';
import { useSearchParams } from 'react-router';
import { useLanding, type SubjectId } from '../../../entities/landing';
import {
    ExamMapSection, GraduatesHero, LandingState, PlanSection, ResultsSection, ScoreCalculator, SubjectBar, TrialCta,
} from '../../../widgets/landing';
import s from '../../../widgets/landing/ui/landing.module.css';


/** «Выпускникам»: таймер, план по месяцам, карта номеров и калькулятор — по выбранному предмету (?subject=) */
export const GraduatesPage = (): JSX.Element => {
    const { data, isError, refetch } = useLanding();
    const [params, setParams] = useSearchParams();

    if (!data) return <LandingState isError={isError} onRetry={() => refetch()} />;

    const subject = data.subjects.find((x) => x.id === params.get('subject')) ?? data.subjects[0];
    const selectSubject = (id: SubjectId) => setParams((p) => {
        p.set('subject', id);
        return p;
    }, { replace: true, preventScrollReset: true });

    return (
        <>
            <GraduatesHero examDate={data.examDate} examDateNote={data.examDateNote} trialDays={data.trialDays} />
            <SubjectBar subjects={data.subjects} value={subject.id} onChange={selectSubject} />
            <PlanSection subject={subject} stages={data.planStages} />
            <ExamMapSection subject={subject} />
            <ScoreCalculator subject={subject} />
            <ResultsSection
                id="results"
                reviews={data.reviews}
                results={data.results}
                eyebrow={`§ 04 · Выпуск ${data.results.year}`}
                title={<>Как сдали <span className={s.accent}>те, кто шёл по плану.</span></>}
            />
            <TrialCta trialDays={data.trialDays} />
        </>
    );
};
