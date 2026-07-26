export interface AuditLogEntry {
  id: string;
  user_id: string | null;
  event_type: string;
  timestamp: string;
  ip_address: string | null;
  metadata_json: Record<string, unknown> | null;
}

export interface AuditLogResponse {
  items: AuditLogEntry[];
  total: number;
  skip: number;
  limit: number;
}
