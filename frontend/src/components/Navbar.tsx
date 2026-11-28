import React from 'react';
import { RefreshCw, Cloud, Server, ChevronDown, Download } from 'lucide-react';
import { Greenhouse } from '../types';
import { api } from '../services/api';

interface NavbarProps {
  greenhouses: Greenhouse[];
  selectedGreenhouse: string;
  onSelectGreenhouse: (code: string) => void;
  refreshing: boolean;
  onManualRefresh: () => void;
  pollInterval: number;
  setPollInterval: (val: number) => void;
  ingestionMode: string;
  wsConnected?: boolean;
}

export const Navbar: React.FC<NavbarProps> = ({
  greenhouses,
  selectedGreenhouse,
  onSelectGreenhouse,
  refreshing,
  onManualRefresh,
  pollInterval,
  setPollInterval,
  ingestionMode,
  wsConnected
}) => {
  return (
    <header className="h-16 bg-white border-b border-slate-200 px-6 flex items-center justify-between shadow-xs sticky top-0 z-20">
      {/* Left: Greenhouse Selector */}
      <div className="flex items-center gap-4">
        <label className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
          Active Zone:
        </label>
        <div className="relative">
          <select
            value={selectedGreenhouse}
            onChange={(e) => onSelectGreenhouse(e.target.value)}
            className="appearance-none bg-slate-50 border border-slate-200 text-slate-800 text-sm font-semibold rounded-lg pl-3 pr-8 py-1.5 focus:outline-none focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500 cursor-pointer shadow-xs"
          >
            {greenhouses.map((gh) => (
              <option key={gh.code} value={gh.code}>
                {gh.code} — {gh.name} ({gh.crop_type})
              </option>
            ))}
          </select>
          <ChevronDown className="h-4 w-4 text-slate-400 absolute right-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
        </div>
      </div>

      {/* Right: Controls & Cloud Tag */}
      <div className="flex items-center gap-3">
        {/* Pipeline Mode Tag */}
        <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-medium bg-slate-100 text-slate-700 border border-slate-200">
          {ingestionMode === 'AZURE' ? (
            <>
              <Cloud className="h-3.5 w-3.5 text-blue-500" />
              <span>Azure IoT Mode</span>
            </>
          ) : (
            <>
              <Server className="h-3.5 w-3.5 text-emerald-600" />
              <span>Direct Telemetry Mode</span>
            </>
          )}
        </div>

        {/* WebSocket Stream Tag */}
        {wsConnected && (
          <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
            <span>WebSocket Live</span>
          </div>
        )}

        {/* Polling interval selector */}
        <div className="flex items-center text-xs text-slate-500 gap-1.5 bg-slate-50 px-2 py-1 rounded-md border border-slate-200">
          <span>Live Poll:</span>
          <select
            value={pollInterval}
            onChange={(e) => setPollInterval(Number(e.target.value))}
            className="bg-transparent text-slate-800 font-medium focus:outline-none cursor-pointer"
          >
            <option value={5000}>5s</option>
            <option value={10000}>10s</option>
            <option value={30000}>30s</option>
            <option value={0}>Paused</option>
          </select>
        </div>

        {/* Export CSV Button */}
        <a
          href={api.getExportCsvUrl(selectedGreenhouse)}
          download
          className="hidden md:flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 transition-colors shadow-2xs"
          title="Export Telemetry as RFC 4180 CSV"
        >
          <Download className="h-3.5 w-3.5 text-slate-500" />
          <span>Export CSV</span>
        </a>

        {/* Manual Refresh Button */}
        <button
          onClick={onManualRefresh}
          disabled={refreshing}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 active:bg-emerald-800 text-white transition-colors shadow-xs disabled:opacity-60"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? 'animate-spin' : ''}`} />
          <span>Sync</span>
        </button>
      </div>
    </header>
  );
};
