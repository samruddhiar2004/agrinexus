import React from 'react';
import { Gauge, Info } from 'lucide-react';
import { VpdInfo } from '../types';

interface VpdCardProps {
  vpd?: VpdInfo | null;
}

export const VpdCard: React.FC<VpdCardProps> = ({ vpd }) => {
  const vpdVal = vpd?.vpd_kpa ?? null;

  // Determine color and status badge
  let badgeColor = 'bg-emerald-50 text-emerald-700 border-emerald-200';
  let barColor = 'bg-emerald-500';

  if (vpd?.status === 'danger_low' || vpd?.status === 'danger_high') {
    badgeColor = 'bg-rose-50 text-rose-700 border-rose-200';
    barColor = 'bg-rose-500';
  } else if (vpd?.status === 'low') {
    badgeColor = 'bg-amber-50 text-amber-700 border-amber-200';
    barColor = 'bg-amber-500';
  }

  // Calculate gauge percentage (0 to 2.5 kPa max)
  const percent = vpdVal !== null ? Math.min(100, Math.max(0, (vpdVal / 2.5) * 100)) : 0;

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs flex flex-col justify-between">
      <div>
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-2">
            <div className="p-2.5 rounded-lg bg-teal-50 border border-teal-100 text-teal-600">
              <Gauge className="h-5 w-5" />
            </div>
            <div>
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">
                Vapor Pressure Deficit
              </span>
              <span className="text-[11px] text-slate-400">Canopy Transpiration Driver</span>
            </div>
          </div>
          <span className={`px-2 py-0.5 text-[11px] font-semibold rounded-full border ${badgeColor}`}>
            {vpd?.label || 'Awaiting Sensor Data'}
          </span>
        </div>

        <div className="mt-4 flex items-baseline gap-2">
          <span className="text-3xl font-bold tracking-tight text-slate-900 font-mono">
            {vpdVal !== null ? vpdVal.toFixed(2) : '--'}
          </span>
          <span className="text-sm font-medium text-slate-500">kPa</span>
        </div>

        {/* Visual Progress Gauge */}
        <div className="mt-3 space-y-1.5">
          <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
            <div
              className={`h-full ${barColor} transition-all duration-500 rounded-full`}
              style={{ width: `${percent}%` }}
            />
          </div>
          <div className="flex justify-between text-[10px] text-slate-400 font-mono">
            <span>0.0 (High RH)</span>
            <span className="text-emerald-600 font-semibold">0.8 - 1.2 (Target)</span>
            <span>2.5+ (Stress)</span>
          </div>
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
        <span>Transpiration Activity:</span>
        <span className="font-semibold text-slate-800">{vpd?.transpiration_rate || 'Optimal'}</span>
      </div>
    </div>
  );
};
