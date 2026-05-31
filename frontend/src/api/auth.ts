import { api, tokenStorage } from './client';
import type { TokenPair, User } from '@/types';

export async function login(email: string, password: string) {
  const r = await api.post<TokenPair>('/auth/login', { email, password });
  tokenStorage.set(r.data.access_token, r.data.refresh_token);
  return r.data;
}

export async function me() {
  const r = await api.get<User>('/auth/me');
  return r.data;
}

export function logout() {
  tokenStorage.clear();
}
