import type { DrillNumber } from '../../../../entities/drill';

export interface DrillCardProps {
    drill: DrillNumber;
    /** На узком экране карточка — шторка снизу */
    open: boolean;
    onClose: () => void;
}
