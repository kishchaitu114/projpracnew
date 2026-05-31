import { api } from './client';
import type { DashboardStats } from '@/types';

export async function getStats() {
  const r = await api.get<DashboardStats>('/dashboard/stats');
  return r.data;
}
