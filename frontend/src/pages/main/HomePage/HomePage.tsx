import type { JSX } from 'react';
import { useLanding } from '../../../entities/landing';
import {
    AudienceSection, HomeHero, LandingState, LearningSection, LessonSection, PricingSection, ResultsSection,
    SubjectsSection, TrialCta, TrialWeekSection,
} from '../../../widgets/landing';
import s from '../../../widgets/landing/ui/landing.module.css';


export const HomePage = (): JSX.Element => {
    const { data, isError, refetch } = useLanding();

    if (!data) return <LandingState isError={isError} onRetry={() => refetch()} />;

    return (
        <>
            <HomeHero trialDays={data.trialDays} />
            <SubjectsSection subjects={data.subjects} />
            <LearningSection />
            <LessonSection />
            <TrialWeekSection trialDays={data.trialDays} />
            <AudienceSection examDate={data.examDate} />
            <PricingSection tariffs={data.tariffs} addon={data.addon} yearDiscount={data.yearDiscount} trialDays={data.trialDays} />
            <ResultsSection
                reviews={data.reviews}
                limit={3}
                withLink
                alt
                eyebrow={`§ 07 · Выпускники ${data.results.year}`}
                title={<>Было → <span className={s.accent}>стало.</span></>}
            />
            <TrialCta trialDays={data.trialDays} />
        </>
    );
};
