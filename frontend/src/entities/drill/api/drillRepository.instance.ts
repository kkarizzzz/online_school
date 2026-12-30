import type { DrillRepository } from './DrillRepository';
import { HttpDrillRepository } from './HttpDrillRepository';

export const drillRepository: DrillRepository = new HttpDrillRepository();
