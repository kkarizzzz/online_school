import { API, apiClient } from '../../../shared/api';
import type { Landing, LandingDto } from '../model/types';

const toLanding = (d: LandingDto): Landing => ({
    trialDays: d.trial_days,
    examDate: new Date(d.exam_date),
    examDateNote: d.exam_date_note,
    subjects: d.subjects.map((s) => ({
        id: s.id,
        label: s.label,
        nameDative: s.name_dative,
        description: s.description,
        durationMin: s.duration_min,
        maxScore: s.max_score,
        facts: s.facts,
        parts: s.parts,
        numbers: s.numbers.map((n) => ({ number: n.number, part: n.part, maxScore: n.max_score, title: n.title })),
        scaleYear: s.scale_year,
        scale: s.scale,
        scaleNote: s.scale_note,
        order: s.order,
        plan: s.plan,
    })),
    planStages: d.plan_stages,
    tariffs: d.tariffs.map((t) => ({
        id: t.id,
        eyebrow: t.eyebrow,
        name: t.name,
        badge: t.badge,
        featured: t.featured,
        priceMonth: t.price_month,
        priceYear: t.price_year,
        oldPrice: t.old_price,
        features: t.features,
    })),
    yearDiscount: d.year_discount,
    addon: {
        title: d.addon.title,
        text: d.addon.text,
        priceOne: d.addon.price_one,
        pricePack: d.addon.price_pack,
        packSize: d.addon.pack_size,
    },
    results: {
        year: d.results.year,
        avgScore: d.results.avg_score,
        share90: d.results.share_90,
        growth: d.results.growth,
    },
    reviews: d.reviews,
});

export const landingRepository = {
    /** Всё для публичных страниц одним запросом: предметы и экзамены, тарифы, отзывы */
    async get(): Promise<Landing> {
        const { data } = await apiClient.get<LandingDto>(API.landing);
        return toLanding(data);
    },
};
