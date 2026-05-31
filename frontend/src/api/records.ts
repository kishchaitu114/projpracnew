import { api } from './client';
import type { HealthcareRecord, RecordType } from '@/types';

export async function listRecords(params?: {
  patient_id?: number;
  record_type?: RecordType;
  limit?: number;
  offset?: number;
}) {
  const r = await api.get<HealthcareRecord[]>('/records', { params });
  return r.data;
}

export type CreateRecordInput = {
  patient_id: number;
  record_type: RecordType;
  title: string;
  diagnosis?: string;
  notes?: string;
  medications?: string;
};

export async function createRecord(input: CreateRecordInput) {
  const r = await api.post<HealthcareRecord>('/records', input);
  return r.data;
}

export async function deleteRecord(id: number) {
  await api.delete(`/records/${id}`);
}
