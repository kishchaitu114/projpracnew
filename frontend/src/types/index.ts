export type Role = 'admin' | 'doctor' | 'nurse';

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
  last_login_at: string | null;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Patient {
  id: number;
  medical_record_number: string;
  first_name: string;
  last_name: string;
  date_of_birth: string;
  gender: 'male' | 'female' | 'other' | 'unknown';
  ssn?: string | null;
  phone?: string | null;
  email?: string | null;
  address?: string | null;
  created_at: string;
  updated_at: string;
}

export type RecordType =
  | 'consultation'
  | 'diagnosis'
  | 'prescription'
  | 'lab_result'
  | 'imaging'
  | 'procedure'
  | 'discharge_summary'
  | 'note';

export interface HealthcareRecord {
  id: number;
  patient_id: number;
  record_type: RecordType;
  title: string;
  diagnosis?: string | null;
  notes?: string | null;
  medications?: string | null;
  attachments_uri?: string | null;
  created_by_id: number;
  created_at: string;
  updated_at: string;
}

export interface DashboardStats {
  patients: number;
  records: number;
  users: number;
  recent_logins: number;
  current_user_role: Role;
}
