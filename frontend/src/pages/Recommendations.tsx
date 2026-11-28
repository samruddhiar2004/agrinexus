import React, { useState } from 'react';
import { Lightbulb, Droplets, Wind, ThermometerSnowflake, Sprout, Info, CheckCircle2 } from 'lucide-react';
import { Recommendation } from '../types';

interface RecommendationsProps {
  recommendations: Recommendation[];
}

export const Recommendations: React.FC<RecommendationsProps> = ({
  recommendations
}) => {
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');

  const categories = [
    { id: 'ALL', label: 'All Recommendations', icon: Lightbulb },
    { id: 'IRRIGATION', label: 'Irrigation', icon: Droplets },
    { id: 'VENTILATION', label: 'Ventilation', icon: Wind },
    { id: 'CLIMATE', label: 'Climate & Heat', icon: ThermometerSnowflake },
    { id: 'SOIL_MANAGEMENT', label: 'Soil & Fertigation', icon: Sprout }
  ];

  const filtered = recommendations.filter((r) => {
    if (selectedCategory !== 'ALL' && r.category !== selectedCategory) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-xl font-bold text-slate-900">Crop Intelligence & Agronomic Guidance</h1>
        <p className="text-xs text-slate-500">
          Automated rule-based recommendations generated dynamically from live IoT telemetry observations.
        </p>
      </div>

      {/* Category Pills */}
      <div className="flex flex-wrap gap-2">
        {categories.map((cat) => {
          const Icon = cat.icon;
          const isSelected = selectedCategory === cat.id;
          return (
            <button
              key={cat.id}
              onClick={() => setSelectedCategory(cat.id)}
              className={`flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs font-semibold transition-all border ${
                isSelected
                  ? 'bg-emerald-600 text-white border-emerald-600 shadow-xs'
                  : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
              }`}
            >
              <Icon className="h-3.5 w-3.5" />
              <span>{cat.label}</span>
            </button>
          );
        })}
      </div>

      {/* Advisory Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {filtered.length === 0 ? (
          <div className="col-span-full bg-white rounded-xl border border-slate-200 p-12 text-center flex flex-col items-center justify-center gap-3 shadow-xs">
            <CheckCircle2 className="h-10 w-10 text-emerald-500" />
            <h3 className="text-base font-bold text-slate-800">No Action Required</h3>
            <p className="text-xs text-slate-500 max-w-sm">
              Current sensor readings reflect steady-state agricultural conditions without detected stress factors.
            </p>
          </div>
        ) : (
          filtered.map((rec) => {
            const isHighPriority = rec.priority === 'CRITICAL' || rec.priority === 'HIGH';

            return (
              <div
                key={rec.recommendation_id}
                className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs flex flex-col justify-between hover:shadow-md transition-shadow space-y-4"
              >
                <div className="space-y-3">
                  {/* Category & Priority Badge */}
                  <div className="flex items-center justify-between">
                    <span className="px-2.5 py-0.5 rounded text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                      {rec.category}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider ${
                        isHighPriority
                          ? 'bg-rose-100 text-rose-800 border border-rose-200'
                          : 'bg-slate-100 text-slate-700 border border-slate-200'
                      }`}
                    >
                      {rec.priority} Priority
                    </span>
                  </div>

                  {/* Title & Detected Condition */}
                  <div>
                    <h2 className="text-base font-bold text-slate-900 leading-snug">{rec.title}</h2>
                    <p className="text-xs text-amber-700 font-medium mt-1">
                      Detected Condition: {rec.detected_condition}
                    </p>
                  </div>

                  {/* Action Directive */}
                  <div className="bg-slate-50 p-3.5 rounded-lg border border-slate-200/80">
                    <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block mb-1">
                      Recommended Agricultural Action:
                    </span>
                    <p className="text-xs text-slate-800 leading-relaxed font-medium">
                      {rec.suggested_action}
                    </p>
                  </div>
                </div>

                {/* Footer metadata */}
                <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400 font-mono">
                  <span>Zone: {rec.greenhouse_id}</span>
                  <span>Telemetry: {rec.relevant_readings}</span>
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* Advisory Disclaimer */}
      <div className="bg-slate-100/70 rounded-xl p-4 border border-slate-200 flex items-start gap-3 text-xs text-slate-500">
        <Info className="h-4 w-4 shrink-0 mt-0.5 text-slate-400" />
        <p className="leading-relaxed">
          <strong>Agronomic Notice:</strong> AgriNexus recommendations are generated through deterministic
          threshold heuristics and microclimate rule engines for precision greenhouse management. Field operators
          should verify automated advice against cultivar-specific agronomic guidelines and local weather forecasts.
        </p>
      </div>
    </div>
  );
};
