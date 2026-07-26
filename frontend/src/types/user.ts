export interface RoleRef {
  id: string;
  name: string;
}

export interface UserRead {
  id: string;
  full_name: string;
  email: string;
  cedula: string;
  ruc: string | null;
  phone: string | null;
  phone_verified: boolean;
  email_verified: boolean;
  preferred_language: string;
  status: string;
  created_at: string;
  updated_at: string;
  roles: RoleRef[];
}

export interface UserUpdate {
  full_name?: string;
  email?: string;
  cedula?: string;
  ruc?: string;
  phone?: string;
  status?: string;
  role_ids?: string[];
}

export interface ChangePasswordRequest {
  current_password: string;
  new_password: string;
}

export interface UserListResponse {
  items: UserRead[];
  total: number;
  skip: number;
  limit: number;
}

export interface PermissionsResponse {
  permissions: string[];
}
