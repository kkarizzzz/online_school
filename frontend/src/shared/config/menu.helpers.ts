import type { MenuItem } from "./types";


// «Преподаватели» и «Психологи» убраны: школа продаёт кабинет, а не наставников
export const headerMenu: MenuItem[] = [
    { route: '/#learning', name: 'Обучение' },
    { route: '/graduates', name: 'Выпускникам' },
    { route: '/parents', name: 'Родителям' },
    { route: '/pricing', name: 'Тарифы' },
];
