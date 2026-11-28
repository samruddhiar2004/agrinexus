import React from 'react';
import { Sliders, Wind, Droplet, SunMedium, CloudFog, Lightbulb, Power } from 'lucide-react';
import { ActuatorSystem, Actuator } from '../types';

interface ActuatorControlPanelProps {
  actuatorSystem?: ActuatorSystem | null;
  greenhouseId: string;
  onToggleActuator: (actuatorId: string) => void;
  onToggleMode: (mode: 'AUTO' | 'MANUAL') => void;
}

export const ActuatorControlPanel: React.FC<ActuatorControlPanelProps> = ({
  actuatorSystem,
  greenhouseId,
  onToggleActuator,
  onToggleMode
}) => {
  const mode = actuatorSystem?.mode || 'AUTO';
  const actuators = actuatorSystem?.actuators || [];

  const getIcon = (type: string) => {
    switch (type) {
      case 'VENTILATION':
        return Wind;
      case 'IRRIGATION':
        return Droplet;
      case 'COOLING_HUMIDITY':
        return CloudFog;
      case 'SHADING':
        return SunMedium;
      case 'LIGHTING':
        return Lightbulb;
      default:
        return Power;
    }
  };

  const isActive = (state: string) => {
    return ['ON', 'OPEN', 'DEPLOYED'].includes(state);
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-5">
      {/* Header and AUTO / MANUAL Mode Switch */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <div className="p-2.5 rounded-lg bg-indigo-50 border border-indigo-100 text-indigo-600">
            <Sliders className="h-5 w-5" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Autonomous Actuators & Climate Equipment
            </h2>
            <p className="text-xs text-slate-400">
              Closed-loop mechanical automation for {greenhouseId}
            </p>
          </div>
        </div>

        {/* Mode Selector */}
        <div className="flex items-center gap-2 self-start sm:self-auto bg-slate-100 p-1 rounded-lg border border-slate-200 text-xs">
          <button
            onClick={() => onToggleMode('AUTO')}
            className={`px-3 py-1.5 rounded-md font-semibold transition-all ${
              mode === 'AUTO'
                ? 'bg-emerald-600 text-white shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            AUTO (Autonomous)
          </button>
          <button
            onClick={() => onToggleMode('MANUAL')}
            className={`px-3 py-1.5 rounded-md font-semibold transition-all ${
              mode === 'MANUAL'
                ? 'bg-amber-600 text-white shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            MANUAL OVERRIDE
          </button>
        </div>
      </div>

      {/* Actuators Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {actuators.map((act) => {
          const Icon = getIcon(act.type);
          const active = isActive(act.state);

          return (
            <div
              key={act.id}
              className={`p-4 rounded-xl border transition-all flex flex-col justify-between ${
                active
                  ? 'border-emerald-200 bg-emerald-50/30'
                  : 'border-slate-200 bg-slate-50/50'
              }`}
            >
              <div>
                <div className="flex items-center justify-between">
                  <div
                    className={`p-2 rounded-lg border ${
                      active
                        ? 'bg-emerald-100 border-emerald-200 text-emerald-700'
                        : 'bg-slate-100 border-slate-200 text-slate-500'
                    }`}
                  >
                    <Icon className="h-4 w-4" />
                  </div>

                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold tracking-wider uppercase border ${
                      active
                        ? 'bg-emerald-100 text-emerald-800 border-emerald-300'
                        : 'bg-slate-200 text-slate-600 border-slate-300'
                    }`}
                  >
                    {act.state}
                  </span>
                </div>

                <h3 className="font-bold text-xs text-slate-900 mt-2.5 leading-snug">
                  {act.name}
                </h3>
                <p className="text-[11px] text-slate-500 mt-1 leading-relaxed">
                  {act.auto_rule}
                </p>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-200/60 flex items-center justify-between">
                <span className="text-[10px] text-slate-400 font-mono">
                  {act.id}
                </span>

                <button
                  onClick={() => onToggleActuator(act.id)}
                  className={`px-2.5 py-1 text-xs font-semibold rounded-md border transition-colors shadow-2xs ${
                    active
                      ? 'bg-white hover:bg-slate-50 text-rose-700 border-rose-200'
                      : 'bg-white hover:bg-slate-50 text-emerald-700 border-emerald-200'
                  }`}
                >
                  {active ? 'Deactivate' : 'Engage'}
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
