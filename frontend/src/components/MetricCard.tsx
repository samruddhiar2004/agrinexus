import React from 'react';
import { LucideIcon } from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string | number | null | undefined;
  unit: string;
  targetRange?: string;
  status?: 'optimal' | 'warning' | 'critical' | 'neutral';
  icon: LucideIcon;
  iconBgColor?: string;
  iconColor?: string;
  subtext?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  unit,
  targetRange,
  status = 'optimal',
  icon: Icon,
  iconBgColor = 'bg-emerald-50 border-emerald-100',
  iconColor = 'text-emerald-600',
  subtext
}) => {
  const getStatusBadge = () => {
    switch (status) {
      case 'critical':
        return (
          <span className="px-2 py-0.5 text-[11px] font-semibold rounded-full bg-rose-50 text-rose-700 border border-rose-200">
            Critical
          </span>
        );
      case 'warning':
        return (
          <span className="px-2 py-0.5 text-[11px] font-semibold rounded-full bg-amber-50 text-amber-700 border border-amber-200">
            Warning
          </span>
        );
      case 'optimal':
        return (
          <span className="px-2 py-0.5 text-[11px] font-semibold rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
            Optimal
          </span>
        );
      default:
        return null;
    }
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between">
        <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
          {title}
        </span>
        <div className={`p-2.5 rounded-lg border ${iconBgColor}`}>
          <Icon className={`h-5 w-5 ${iconColor}`} />
        </div>
      </div>

      <div className="mt-3 flex items-baseline gap-1.5">
        <span className="text-3xl font-bold tracking-tight text-slate-900">
          {value !== null && value !== undefined ? value : '--'}
        </span>
        <span className="text-sm font-medium text-slate-500">{unit}</span>
      </div>

      <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
        {targetRange && (
          <span className="text-slate-500">
            Target: <span className="font-semibold text-slate-700">{targetRange}</span>
          </span>
        )}
        {subtext && !targetRange && (
          <span className="text-slate-400">{subtext}</span>
        )}
        {getStatusBadge()}
      </div>
    </div>
  );
};
