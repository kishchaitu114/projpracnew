import { api } from './client';
import type { Patient } from '@/types';

export async function listPatients(params?: { q?: string; limit?: number; offset?: number }) {
  const r = await api.get<Patient[]>('/patients', { params });
  return r.data;
}

export async function getPatient(id: number) {
  const r = await api.get<Patient>(`/patients/${id}`);
  return r.data;
}

export type CreatePatientInput = Omit<Patient, 'id' | 'created_at' | 'updated_at'>;

export async function createPatient(input: CreatePatientInput) {
  const r = await api.post<Patient>('/patients', input);
  return r.data;
}

export async function deletePatient(id: number) {
  await api.delete(`/patients/${id}`);
}
