export interface PermissionRead {
  id: string;
  name: string;
  description: string | null;
}

export interface RoleRead {
  id: string;
  name: string;
  description: string | null;
  is_system: boolean;
  permissions: PermissionRead[];
}

export interface RoleCreate {
  name: string;
  description?: string;
  permission_ids: string[];
}

export interface RoleUpdate {
  name?: string;
  description?: string;
  permission_ids?: string[];
}

export interface SessionRead {
  id: string;
  created_at: string;
  expires_at: string;
  revoked: boolean;
  device_info: string | null;
}
