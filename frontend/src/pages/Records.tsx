import { FormEvent, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { createRecord, listRecords, CreateRecordInput } from '@/api/records';
import { listPatients } from '@/api/patients';
import { RoleGate } from '@/components/RoleGate';
import type { RecordType } from '@/types';

const RECORD_TYPES: RecordType[] = [
  'consultation',
  'diagnosis',
  'prescription',
  'lab_result',
  'imaging',
  'procedure',
  'discharge_summary',
  'note',
];

const empty: CreateRecordInput = {
  patient_id: 0,
  record_type: 'consultation',
  title: '',
};

export function RecordsPage() {
  const [filterType, setFilterType] = useState<RecordType | ''>('');
  const [filterPatient, setFilterPatient] = useState<number | ''>('');
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState<CreateRecordInput>(empty);
  const [error, setError] = useState<string | null>(null);
  const qc = useQueryClient();

  const { data: patients } = useQuery({ queryKey: ['patients-all'], queryFn: () => listPatients() });

  const { data, isLoading } = useQuery({
    queryKey: ['records', filterType, filterPatient],
    queryFn: () =>
      listRecords({
        record_type: (filterType || undefined) as RecordType | undefined,
        patient_id: filterPatient || undefined,
      }),
  });

  const create = useMutation({
    mutationFn: createRecord,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['records'] });
      setShowModal(false);
      setForm(empty);
    },
    onError: (err: any) => setError(err?.response?.data?.detail || 'Create failed'),
  });

  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    create.mutate(form);
  };

  const patientLabel = (id: number) => {
    const p = patients?.find((x) => x.id === id);
    return p ? `${p.first_name} ${p.last_name} (${p.medical_record_number})` : `#${id}`;
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1>Healthcare records</h1>
        <RoleGate allow={['admin', 'doctor']}>
          <button
            className="btn btn-primary"
            disabled={!patients || patients.length === 0}
            onClick={() => setShowModal(true)}
          >
            + New record
          </button>
        </RoleGate>
      </header>

      <div className="toolbar">
        <select value={filterType} onChange={(e) => setFilterType(e.target.value as RecordType | '')}>
          <option value="">All types</option>
          {RECORD_TYPES.map((t) => (
            <option key={t} value={t}>
              {t.replace('_', ' ')}
            </option>
          ))}
        </select>
        <select
          value={filterPatient}
          onChange={(e) => setFilterPatient(e.target.value ? Number(e.target.value) : '')}
        >
          <option value="">All patients</option>
          {patients?.map((p) => (
            <option key={p.id} value={p.id}>
              {patientLabel(p.id)}
            </option>
          ))}
        </select>
      </div>

      {isLoading ? (
        <div>Loading…</div>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Title</th>
              <th>Type</th>
              <th>Patient</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            {data?.length ? (
              data.map((r) => (
                <tr key={r.id}>
                  <td>{r.title}</td>
                  <td>
                    <span className="badge">{r.record_type}</span>
                  </td>
                  <td>{patientLabel(r.patient_id)}</td>
                  <td>{new Date(r.created_at).toLocaleString()}</td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={4} className="muted">
                  No records found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      )}

      {showModal && (
        <div className="modal-backdrop" onClick={() => setShowModal(false)}>
          <form className="modal" onClick={(e) => e.stopPropagation()} onSubmit={onSubmit}>
            <h2>New record</h2>
            <label>
              Patient
              <select
                required
                value={form.patient_id || ''}
                onChange={(e) => setForm({ ...form, patient_id: Number(e.target.value) })}
              >
                <option value="">Select a patient</option>
                {patients?.map((p) => (
                  <option key={p.id} value={p.id}>
                    {patientLabel(p.id)}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Type
              <select
                value={form.record_type}
                onChange={(e) => setForm({ ...form, record_type: e.target.value as RecordType })}
              >
                {RECORD_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t.replace('_', ' ')}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Title
              <input
                required
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
              />
            </label>
            <label>
              Diagnosis
              <textarea
                value={form.diagnosis ?? ''}
                onChange={(e) => setForm({ ...form, diagnosis: e.target.value })}
              />
            </label>
            <label>
              Notes
              <textarea
                value={form.notes ?? ''}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
              />
            </label>
            <label>
              Medications
              <input
                value={form.medications ?? ''}
                onChange={(e) => setForm({ ...form, medications: e.target.value })}
              />
            </label>
            {error && <div className="error">{String(error)}</div>}
            <div className="modal-actions">
              <button type="button" className="btn btn-ghost" onClick={() => setShowModal(false)}>
                Cancel
              </button>
              <button type="submit" className="btn btn-primary" disabled={create.isPending}>
                {create.isPending ? 'Saving…' : 'Save'}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
