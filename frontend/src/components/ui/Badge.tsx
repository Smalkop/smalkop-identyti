type BadgeVariant = 'success' | 'warning' | 'danger' | 'info' | 'neutral';

interface BadgeProps {
  variant?: BadgeVariant;
  children: string;
}

const styles: Record<BadgeVariant, string> = {
  success: 'bg-green-100 text-green-800',
  warning: 'bg-yellow-100 text-yellow-800',
  danger: 'bg-red-100 text-red-800',
  info: 'bg-blue-100 text-blue-800',
  neutral: 'bg-gray-100 text-gray-800',
};

const statusMap: Record<string, BadgeVariant> = {
  active: 'success',
  pending_verification: 'warning',
  inactive: 'danger',
  suspended: 'danger',
};

export function Badge({ variant = 'neutral', children }: BadgeProps) {
  const effectiveVariant = statusMap[children] ?? variant;
  return (
    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${styles[effectiveVariant]}`}>
      {children}
    </span>
  );
}
