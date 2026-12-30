import type { JSX } from 'react';
import { useLanding } from '../../../entities/landing';
import { FaqSection, LandingState, PricingSection, TrialCta } from '../../../widgets/landing';


/** Тарифы отдельной страницей: та же сетка, что на главной, и частые вопросы */
export const PricingPage = (): JSX.Element => {
    const { data, isError, refetch } = useLanding();

    if (!data) return <LandingState isError={isError} onRetry={() => refetch()} />;

    return (
        <>
            <PricingSection
                tariffs={data.tariffs}
                addon={data.addon}
                yearDiscount={data.yearDiscount}
                trialDays={data.trialDays}
                eyebrow="Тарифы"
            />
            <FaqSection trialDays={data.trialDays} />
            <TrialCta trialDays={data.trialDays} />
        </>
    );
};
