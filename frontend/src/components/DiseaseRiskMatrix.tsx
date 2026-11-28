import React from 'react';
import { ShieldCheck, Bug, AlertCircle, ThermometerSun, Waves } from 'lucide-react';
import { DiseaseRisks } from '../types';

interface DiseaseRiskMatrixProps {
  risks?: DiseaseRisks | null;
}

export const DiseaseRiskMatrix: React.FC<DiseaseRiskMatrixProps> = ({ risks }) => {
  const healthScore = risks?.overall_health_score ?? 92.0;

  const items = [
    {
      name: 'Botrytis (Gray Mold)',
      score: risks?.botrytis_risk ?? 12.0,
      icon: Bug,
      detail: 'Driven by RH > 80% and cool surfaces'
    },
    {
      name: 'Powdery Mildew',
      score: risks?.powdery_mildew_risk ?? 18.0,
      icon: AlertCircle,
      detail: 'Moderate temperatures & humidity fluctuations'
    },
    {
      name: 'Heat Stress / Tipburn',
      score: risks?.heat_stress_risk ?? 14.0,
      icon: ThermometerSun,
      detail: 'Thermal peaks > 28°C causing calcium blockage'
    },
    {
      name: 'Root Hypoxia / Pythium',
      score: risks?.root_rot_risk ?? 10.0,
      icon: Waves,
      detail: 'Saturated substrates lacking oxygen'
    }
  ];

  const getBarColor = (val: number) => {
    if (val > 60) return 'bg-rose-500';
    if (val > 30) return 'bg-amber-500';
    return 'bg-emerald-500';
  };

  const getTextColor = (val: number) => {
    if (val > 60) return 'text-rose-600 font-bold';
    if (val > 30) return 'text-amber-600 font-semibold';
    return 'text-emerald-600 font-medium';
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <div className="p-2 rounded-lg bg-emerald-50 border border-emerald-100 text-emerald-600">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">Crop Health & Pathogen Risk Index</h2>
              <p className="text-xs text-slate-400">Microclimate-driven epidemiological assessment</p>
            </div>
          </div>

          <div className="text-right">
            <span className="text-[10px] text-slate-400 uppercase tracking-wider block font-medium">
              Vigor Score
            </span>
            <span className="text-xl font-bold font-mono text-emerald-600">
              {healthScore}%
            </span>
          </div>
        </div>

        {/* 4 Risk Metrics */}
        <div className="space-y-3.5 mt-2">
          {items.map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.name} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <Icon className="h-3.5 w-3.5 text-slate-400" />
                    <span className="font-semibold text-slate-800">{item.name}</span>
                  </div>
                  <span className={`font-mono text-xs ${getTextColor(item.score)}`}>
                    {item.score}% Risk
                  </span>
                </div>

                <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${getBarColor(item.score)} transition-all duration-500 rounded-full`}
                    style={{ width: `${item.score}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-slate-100 text-[11px] text-slate-400">
        Continuous multi-vector pathogen risk monitoring computed in real-time.
      </div>
    </div>
  );
};
