import { FormEvent, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { createPatient, listPatients, CreatePatientInput } from '@/api/patients';
import { RoleGate } from '@/components/RoleGate';

const empty: CreatePatientInput = {
  medical_record_number: '',
  first_name: '',
  last_name: '',
  date_of_birth: '',
  gender: 'unknown',
};

export function PatientsPage() {
  const [q, setQ] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState<CreatePatientInput>(empty);
  const [error, setError] = useState<string | null>(null);
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['patients', q],
    queryFn: () => listPatients({ q: q || undefined }),
  });

  const create = useMutation({
    mutationFn: createPatient,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['patients'] });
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

  return (
    <div className="page">
      <header className="page-header">
        <h1>Patients</h1>
        <RoleGate allow={['admin', 'doctor']}>
          <button className="btn btn-primary" onClick={() => setShowModal(true)}>
            + Add patient
          </button>
        </RoleGate>
      </header>

      <div className="toolbar">
        <input
          placeholder="Search by MRN…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
      </div>

      {isLoading ? (
        <div>Loading…</div>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>MRN</th>
              <th>Name</th>
              <th>DOB</th>
              <th>Gender</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            {data?.length ? (
              data.map((p) => (
                <tr key={p.id}>
                  <td>{p.medical_record_number}</td>
                  <td>
                    {p.first_name} {p.last_name}
                  </td>
                  <td>{p.date_of_birth}</td>
                  <td>{p.gender}</td>
                  <td>{new Date(p.created_at).toLocaleDateString()}</td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={5} className="muted">
                  No patients yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      )}

      {showModal && (
        <div className="modal-backdrop" onClick={() => setShowModal(false)}>
          <form className="modal" onClick={(e) => e.stopPropagation()} onSubmit={onSubmit}>
            <h2>New patient</h2>
            <div className="grid-2">
              <label>
                MRN
                <input
                  required
                  value={form.medical_record_number}
                  onChange={(e) =>
                    setForm({ ...form, medical_record_number: e.target.value })
                  }
                />
              </label>
              <label>
                DOB
                <input
                  required
                  type="date"
                  value={form.date_of_birth}
                  onChange={(e) =>
                    setForm({ ...form, date_of_birth: e.target.value })
                  }
                />
              </label>
              <label>
                First name
                <input
                  required
                  value={form.first_name}
                  onChange={(e) => setForm({ ...form, first_name: e.target.value })}
                />
              </label>
              <label>
                Last name
                <input
                  required
                  value={form.last_name}
                  onChange={(e) => setForm({ ...form, last_name: e.target.value })}
                />
              </label>
              <label>
                Gender
                <select
                  value={form.gender}
                  onChange={(e) =>
                    setForm({ ...form, gender: e.target.value as CreatePatientInput['gender'] })
                  }
                >
                  <option value="unknown">Unknown</option>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                </select>
              </label>
              <label>
                Phone
                <input
                  value={form.phone ?? ''}
                  onChange={(e) => setForm({ ...form, phone: e.target.value })}
                />
              </label>
              <label className="col-span-2">
                Address
                <input
                  value={form.address ?? ''}
                  onChange={(e) => setForm({ ...form, address: e.target.value })}
                />
              </label>
            </div>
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
