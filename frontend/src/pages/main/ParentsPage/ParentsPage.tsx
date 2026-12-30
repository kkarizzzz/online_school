import type { JSX } from 'react';
import { useLanding } from '../../../entities/landing';
import { FaqSection, ParentDashboard, ParentPromise, ParentReport, ParentsHero, TrialCta } from '../../../widgets/landing';


/** «Родителям»: что видно в кабинете родителя, недельный отчёт, как учим, частые вопросы */
export const ParentsPage = (): JSX.Element => {
    // Страница почти вся статичная — пока данные не пришли, берём неделю по умолчанию
    const { data } = useLanding();
    const trialDays = data?.trialDays ?? 7;

    return (
        <>
            <ParentsHero trialDays={trialDays} />
            <ParentDashboard />
            <ParentReport />
            <ParentPromise />
            <FaqSection trialDays={trialDays} />
            <TrialCta trialDays={trialDays} />
        </>
    );
};
