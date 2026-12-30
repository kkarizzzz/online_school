/** Данные публичных страниц: главная, «Выпускникам», «Родителям», «Тарифы» (GET /landing) */

export type SubjectId = 'math' | 'russian' | 'informatics' | 'physics';

export type ExamNumber = {
    number: number;
    part: number;
    maxScore: number;
    title: string;
};

export type ExamPart = {
    part: number;
    title: string;
    caption: string;
    first: number;
    last: number;
};

export type ExamFact = { value: string; label: string };

export type PlanStep = { title: string; text: string; tabs: string[] };

export type PlanStage = { months: number[]; label: string };

/** Шаг «самого дешёвого» пути к баллам: номер и сколько баллов взять за него */
export type EasyStep = { number: number; points: number };

export type SubjectExam = {
    id: SubjectId;
    label: string;
    nameDative: string;
    description: string;
    durationMin: number;
    maxScore: number;
    facts: ExamFact[];
    parts: ExamPart[];
    numbers: ExamNumber[];
    scaleYear: number;
    /** Тестовый балл, индекс — первичный балл */
    scale: number[];
    scaleNote: string;
    order: EasyStep[];
    plan: PlanStep[];
};

export type Tariff = {
    id: string;
    eyebrow: string;
    name: string;
    badge: string | null;
    featured: boolean;
    priceMonth: number;
    /** В месяц при оплате до экзамена */
    priceYear: number;
    oldPrice: number | null;
    features: string[];
};

export type Addon = {
    title: string;
    text: string;
    priceOne: number;
    pricePack: number;
    packSize: number;
};

export type Results = {
    year: number;
    avgScore: number;
    share90: number;
    growth: number;
};

export type Review = {
    name: string;
    subject: SubjectId;
    score: number;
    before: number;
    university: string;
    text: string;
};

export type Landing = {
    trialDays: number;
    examDate: Date;
    examDateNote: string;
    subjects: SubjectExam[];
    planStages: PlanStage[];
    tariffs: Tariff[];
    yearDiscount: number;
    addon: Addon;
    results: Results;
    reviews: Review[];
};


// ------------------------------ ответ сервера ------------------------------

export type LandingDto = {
    trial_days: number;
    exam_date: string;
    exam_date_note: string;
    subjects: {
        id: SubjectId;
        label: string;
        name_dative: string;
        description: string;
        duration_min: number;
        max_score: number;
        facts: ExamFact[];
        parts: ExamPart[];
        numbers: { number: number; part: number; max_score: number; title: string }[];
        scale_year: number;
        scale: number[];
        scale_note: string;
        order: EasyStep[];
        plan: PlanStep[];
    }[];
    plan_stages: PlanStage[];
    tariffs: {
        id: string;
        eyebrow: string;
        name: string;
        badge: string | null;
        featured: boolean;
        price_month: number;
        price_year: number;
        old_price: number | null;
        features: string[];
    }[];
    year_discount: number;
    addon: { title: string; text: string; price_one: number; price_pack: number; pack_size: number };
    results: { year: number; avg_score: number; share_90: number; growth: number };
    reviews: Review[];
};
