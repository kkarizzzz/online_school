import type { JSX } from 'react';
import { Link, useParams } from 'react-router';
import { useDrillNumbers } from '../../../../entities/drill';
import { Container } from '../../../../shared/ui';
import { PageHeader } from '../../../../widgets/page-header';
import { DrillRunner } from '../../../../widgets/prototype-drill';
import styles from './DrillPage.module.css';


/** Отработка прототипов одного номера второй части — этап дороги после теории этого номера */
export const DrillPage = (): JSX.Element => {
    const { number = '' } = useParams();
    const { data: numbers, isPending } = useDrillNumbers();
    const drill = numbers?.find((n) => n.number === Number(number));

    return (
        <Container variant='page' className={styles.page}>
            <p className={styles.crumb}><Link to="/profile/learning/theory">Теория</Link> &middot; Отработка прототипов</p>
            <PageHeader title={drill ? `Отработка №${drill.number}` : 'Отработка прототипов'} />
            {drill ? <DrillRunner key={drill.number} drill={drill} />
                : <p className={styles.message}>{isPending ? 'Загружаем прототипы…' : `Отработки для номера ${number} нет.`}</p>}
        </Container>
    );
};
