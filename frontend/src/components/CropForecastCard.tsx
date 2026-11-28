import React from 'react';
import { Calendar, Sprout, TrendingUp, Droplets, Scale } from 'lucide-react';
import { CropGrowthForecast } from '../types';

interface CropForecastCardProps {
  forecast?: CropGrowthForecast | null;
}

export const CropForecastCard: React.FC<CropForecastCardProps> = ({ forecast }) => {
  const stage = forecast?.phenological_stage || 'Active Flowering & Early Fruit Set';
  const progress = forecast?.cycle_progress_percent ?? 58.5;
  const daysLeft = forecast?.estimated_days_to_harvest ?? 38;
  const yieldKg = forecast?.projected_yield_kg_sqm ?? 28.5;
  const yieldTonnes = forecast?.projected_yield_tonnes ?? 34.2;
  const gdd = forecast?.accumulated_gdd ?? 784.0;
  const targetGdd = forecast?.target_cycle_gdd ?? 1200.0;

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <div className="p-2 rounded-lg bg-emerald-50 border border-emerald-100 text-emerald-600">
              <Sprout className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">Crop Phenology & Harvest Yield AI</h2>
              <p className="text-xs text-slate-400">Thermal GDD integration & biometric stage forecasting</p>
            </div>
          </div>

          <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
            {forecast?.crop_type || 'Heirloom Tomatoes'}
          </span>
        </div>

        {/* Current Stage */}
        <div className="bg-slate-50 p-3.5 rounded-lg border border-slate-100 space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500 font-medium">Physiological Stage:</span>
            <span className="font-bold text-slate-900">{stage}</span>
          </div>

          {/* GDD Progress Bar */}
          <div className="space-y-1">
            <div className="flex justify-between text-[11px] text-slate-400 font-mono">
              <span>Accumulated Thermal Units:</span>
              <span className="text-slate-700 font-semibold">{gdd} / {targetGdd} GDD</span>
            </div>
            <div className="w-full h-2 bg-slate-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-emerald-500 rounded-full transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        </div>

        {/* 3 Metric Badges */}
        <div className="grid grid-cols-3 gap-3 mt-4 text-center">
          <div className="p-2.5 rounded-lg border border-slate-100 bg-slate-50/50">
            <span className="text-[10px] text-slate-400 uppercase tracking-wider block font-medium">
              Harvest Window
            </span>
            <span className="text-base font-bold text-slate-900 font-mono">
              ~{daysLeft} Days
            </span>
          </div>

          <div className="p-2.5 rounded-lg border border-slate-100 bg-slate-50/50">
            <span className="text-[10px] text-slate-400 uppercase tracking-wider block font-medium">
              Expected Density
            </span>
            <span className="text-base font-bold text-slate-900 font-mono">
              {yieldKg} kg/m²
            </span>
          </div>

          <div className="p-2.5 rounded-lg border border-slate-100 bg-slate-50/50">
            <span className="text-[10px] text-slate-400 uppercase tracking-wider block font-medium">
              Yield Forecast
            </span>
            <span className="text-base font-bold text-emerald-600 font-mono">
              {yieldTonnes} Tonnes
            </span>
          </div>
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-400">
        <span className="flex items-center gap-1">
          <Droplets className="h-3.5 w-3.5 text-sky-500" />
          Water Absorption: <strong>{forecast?.water_use_efficiency || '94.2% Optimal'}</strong>
        </span>
        <span className="text-[10px] font-mono">Model: GDD-T10</span>
      </div>
    </div>
  );
};
