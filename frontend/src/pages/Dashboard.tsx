import { useQuery } from '@tanstack/react-query';
import { getStats } from '@/api/dashboard';
import { useAuth } from '@/context/AuthContext';

export function DashboardPage() {
  const { user } = useAuth();
  const { data, isLoading, error } = useQuery({ queryKey: ['stats'], queryFn: getStats });

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1>Welcome, {user?.full_name}</h1>
          <p className="muted">Role: {user?.role}</p>
        </div>
      </header>

      {isLoading && <div>Loading stats…</div>}
      {error && <div className="error">Failed to load stats</div>}

      {data && (
        <div className="cards">
          <StatCard label="Patients" value={data.patients} />
          <StatCard label="Healthcare Records" value={data.records} />
          {user?.role === 'admin' && <StatCard label="Users" value={data.users} />}
          {user?.role === 'admin' && (
            <StatCard label="Recent Logins (24h)" value={data.recent_logins} />
          )}
        </div>
      )}

      <section className="panel">
        <h2>Compliance posture</h2>
        <ul className="check-list">
          <li>PHI fields encrypted at rest (Fernet)</li>
          <li>Audit logging on access &amp; mutations</li>
          <li>Role-based access control enforced server-side</li>
          <li>Secure HTTP headers (CSP, HSTS, X-Frame-Options)</li>
          <li>JWT auth with refresh rotation</li>
        </ul>
      </section>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: number }) {
  return (
    <div className="card stat">
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
    </div>
  );
}
