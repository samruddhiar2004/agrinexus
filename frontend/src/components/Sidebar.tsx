import React from 'react';
import {
  LayoutDashboard,
  Warehouse,
  Cpu,
  LineChart,
  Bell,
  Sparkles,
  Activity,
  Sprout,
  ChevronRight
} from 'lucide-react';

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  activeAlertCount: number;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  setActiveTab,
  activeAlertCount
}) => {
  const menuItems = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard },
    { id: 'greenhouses', label: 'Greenhouses', icon: Warehouse },
    { id: 'devices', label: 'IoT Devices', icon: Cpu },
    { id: 'analytics', label: 'Sensor Analytics', icon: LineChart },
    {
      id: 'alerts',
      label: 'Alerts & Events',
      icon: Bell,
      badge: activeAlertCount > 0 ? activeAlertCount : null
    },
    { id: 'recommendations', label: 'Recommendations', icon: Sparkles },
    { id: 'system', label: 'System & Cloud', icon: Activity },
  ];

  return (
    <aside className="w-64 bg-slate-900 text-slate-300 flex flex-col shrink-0 border-r border-slate-800 select-none">
      {/* Brand Header */}
      <div className="h-16 flex items-center px-6 gap-3 border-b border-slate-800/80 bg-slate-950/40">
        <div className="h-9 w-9 rounded-lg bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400 shadow-sm shadow-emerald-500/20">
          <Sprout className="h-5 w-5" />
        </div>
        <div>
          <span className="font-bold text-white text-lg tracking-tight flex items-center gap-1.5">
            Agri<span className="text-emerald-400">Nexus</span>
          </span>
          <p className="text-[10px] text-slate-400 font-medium tracking-wider uppercase">
            Azure Cloud Platform
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1.5 overflow-y-auto">
        <div className="px-3 pb-2 text-[11px] font-semibold tracking-wider text-slate-400 uppercase">
          Intelligence Suite
        </div>

        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all duration-150 ${
                isActive
                  ? 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 shadow-sm'
                  : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
              }`}
            >
              <div className="flex items-center gap-3">
                <Icon className={`h-4 w-4 ${isActive ? 'text-emerald-400' : 'text-slate-400'}`} />
                <span>{item.label}</span>
              </div>

              <div className="flex items-center gap-1.5">
                {item.badge !== null && item.badge !== undefined && (
                  <span className="px-1.5 py-0.5 text-xs font-semibold rounded-full bg-rose-500/20 text-rose-300 border border-rose-500/30 animate-pulse">
                    {item.badge}
                  </span>
                )}
                {isActive && <ChevronRight className="h-3.5 w-3.5 text-emerald-400" />}
              </div>
            </button>
          );
        })}
      </nav>

      {/* Cloud & Ingestion Mode Indicator */}
      <div className="p-4 border-t border-slate-800 bg-slate-950/30 text-xs">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span>Ingestion Pipeline</span>
          <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-ping" />
            Active
          </span>
        </div>
        <div className="text-[11px] text-slate-400 leading-relaxed font-mono">
          IoT Hub ⇄ FastAPI ⇄ Postgres
        </div>
      </div>
    </aside>
  );
};
