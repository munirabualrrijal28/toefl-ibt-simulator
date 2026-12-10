import React, { useState } from 'react';
import { ChevronLeft, ChevronRight, ClipboardList, Eye, EyeOff, Pause, Volume2, XCircle } from 'lucide-react';
import { formatMMSS } from '../utils/audioHelpers';

interface ToolbarProps {
  sectionLabel: string;
  rangeText: string;
  timeSeconds: number;
  isTimeLow?: boolean;
  showTimer?: boolean;
  showVolume?: boolean;
  volumeLevel?: number;
  onVolumeChange?: (val: number) => void;
  showReview?: boolean;
  onOpenReview?: () => void;
  showBack?: boolean;
  backDisabled?: boolean;
  onBack?: () => void;
  showNext?: boolean;
  nextDisabled?: boolean;
  nextLabel?: string;
  onNext?: () => void;
  onPause: () => void;
  onCancel: () => void;
}

const Toolbar: React.FC<ToolbarProps> = ({
  sectionLabel,
  rangeText,
  timeSeconds,
  isTimeLow = false,
  showTimer = true,
  showVolume = false,
  volumeLevel = 80,
  onVolumeChange,
  showReview = false,
  onOpenReview,
  showBack = false,
  backDisabled = false,
  onBack,
  showNext = true,
  nextDisabled = false,
  nextLabel = 'Next',
  onNext,
  onPause,
  onCancel,
}) => {
  const [timerHidden, setTimerHidden] = useState(false);
  const [volumeOpen, setVolumeOpen] = useState(false);

  return (
    <header className="h-14 bg-[#031f42] text-white px-4 lg:px-6 flex items-center justify-between border-b border-white/10 shrink-0 select-none z-30">
      {/* Left: Pause & Cancel */}
      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={onPause}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-white/10 hover:bg-white/20 text-xs font-semibold transition cursor-pointer"
        >
          <Pause size={13} />
          <span className="hidden sm:inline">Pause exam</span>
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-white/10 hover:bg-red-500/80 text-xs font-semibold transition cursor-pointer"
        >
          <XCircle size={13} />
          <span className="hidden sm:inline">Cancel exam</span>
        </button>
      </div>

      {/* Center: Section + Question Range */}
      <div className="flex items-center gap-3 text-sm">
        <span className="font-bold tracking-wider uppercase text-cyan-300 text-xs sm:text-sm">
          {sectionLabel}
        </span>
        <span className="h-4 w-px bg-white/25" />
        <span className="text-white/90 font-medium text-xs sm:text-sm">{rangeText}</span>
      </div>

      {/* Right: Volume, Timer, Review, Back, Next */}
      <div className="flex items-center gap-2 sm:gap-3">
        {showVolume && (
          <div className="relative">
            <button
              type="button"
              onClick={() => setVolumeOpen((v) => !v)}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-md bg-white/10 hover:bg-white/20 text-xs font-semibold transition cursor-pointer"
            >
              <Volume2 size={14} />
              <span className="hidden md:inline">Volume</span>
            </button>
            {volumeOpen && (
              <div className="absolute right-0 top-11 bg-white text-slate-800 rounded-lg shadow-xl border border-slate-200 p-3 w-44 z-50">
                <input
                  type="range"
                  min={0}
                  max={100}
                  value={volumeLevel}
                  onChange={(e) => onVolumeChange?.(Number(e.target.value))}
                  className="w-full accent-[#005bff]"
                />
                <div className="flex justify-between text-[11px] text-slate-500 mt-1">
                  <span>Mute</span>
                  <span className="font-semibold text-slate-700">{volumeLevel}%</span>
                  <span>Max</span>
                </div>
              </div>
            )}
          </div>
        )}

        {showTimer && (
          <div className="flex items-center gap-1.5">
            {!timerHidden && (
              <span
                className={`font-mono font-bold text-sm px-2.5 py-1 rounded ${
                  isTimeLow
                    ? 'bg-red-500/25 text-red-200 animate-pulse'
                    : 'bg-white/10 text-white'
                }`}
              >
                {formatMMSS(timeSeconds)}
              </span>
            )}
            <button
              type="button"
              onClick={() => setTimerHidden((h) => !h)}
              className="inline-flex items-center gap-1 px-2 py-1.5 rounded-md bg-white/10 hover:bg-white/20 text-xs font-medium transition cursor-pointer"
              title={timerHidden ? 'Show Time' : 'Hide Time'}
            >
              {timerHidden ? <Eye size={13} /> : <EyeOff size={13} />}
              <span className="hidden lg:inline">{timerHidden ? 'Show Time' : 'Hide Time'}</span>
            </button>
          </div>
        )}

        <div className="flex items-center gap-1.5 pl-1 border-l border-white/15">
          {showReview && (
            <button
              type="button"
              onClick={onOpenReview}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-md bg-white/15 hover:bg-white/25 text-xs font-semibold transition cursor-pointer"
            >
              <ClipboardList size={14} />
              <span>Review</span>
            </button>
          )}
          {showBack && (
            <button
              type="button"
              disabled={backDisabled}
              onClick={onBack}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-md bg-white/15 hover:bg-white/25 disabled:opacity-40 disabled:cursor-not-allowed text-xs font-semibold transition cursor-pointer"
            >
              <ChevronLeft size={14} />
              <span>Back</span>
            </button>
          )}
          {showNext && (
            <button
              type="button"
              disabled={nextDisabled}
              onClick={onNext}
              className="inline-flex items-center gap-1 px-3.5 py-1.5 rounded-md bg-[#005bff] hover:bg-blue-500 disabled:opacity-40 disabled:cursor-not-allowed text-xs font-bold transition cursor-pointer"
            >
              <span>{nextLabel}</span>
              <ChevronRight size={14} />
            </button>
          )}
        </div>
      </div>
    </header>
  );
};

export default Toolbar;
