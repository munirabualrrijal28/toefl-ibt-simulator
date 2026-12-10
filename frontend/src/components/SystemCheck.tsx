import React, { useEffect, useRef, useState } from 'react';
import { CheckCircle2, Database, Mic, Monitor, Volume2, XCircle } from 'lucide-react';
import { toeflApi } from '../services/api';
import { playBeep } from '../utils/audioHelpers';

interface SystemCheckProps {
  needsAudio: boolean;
  needsMic: boolean;
  onPass: () => void;
  onCancel: () => void;
}

type CheckState = 'pending' | 'pass' | 'fail';

const SystemCheck: React.FC<SystemCheckProps> = ({ needsAudio, needsMic, onPass, onCancel }) => {
  const [screenCheck, setScreenCheck] = useState<CheckState>('pending');
  const [storageCheck, setStorageCheck] = useState<CheckState>('pending');
  const [audioCheck, setAudioCheck] = useState<CheckState>(needsAudio ? 'pending' : 'pass');
  const [micCheck, setMicCheck] = useState<CheckState>(needsMic ? 'pending' : 'pass');
  const [micLevel, setMicLevel] = useState(0);
  const [micDetected, setMicDetected] = useState(false);
  const [micOverride, setMicOverride] = useState(false);
  const [micHelpVisible, setMicHelpVisible] = useState(false);
  const streamRef = useRef<MediaStream | null>(null);

  useEffect(() => {
    const t1 = setTimeout(() => setScreenCheck('pass'), 250);

    toeflApi
      .health()
      .then(() => setStorageCheck('pass'))
      .catch(() => setStorageCheck('fail'));

    if (needsAudio) {
      setTimeout(() => {
        const ok =
          typeof Audio !== 'undefined' ||
          typeof AudioContext !== 'undefined' ||
          'speechSynthesis' in window;
        setAudioCheck(ok ? 'pass' : 'fail');
      }, 400);
    }

    let rafId = 0;
    let audioCtx: AudioContext | null = null;
    let helpTimer: ReturnType<typeof setTimeout> | null = null;

    if (needsMic) {
      helpTimer = setTimeout(() => setMicHelpVisible(true), 4500);
      navigator.mediaDevices
        ?.getUserMedia({ audio: true })
        .then((stream) => {
          streamRef.current = stream;
          setMicCheck('pass');
          const Ctx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
          audioCtx = new Ctx();
          const source = audioCtx.createMediaStreamSource(stream);
          const analyser = audioCtx.createAnalyser();
          analyser.fftSize = 256;
          source.connect(analyser);
          const data = new Uint8Array(analyser.frequencyBinCount);

          const tick = () => {
            analyser.getByteFrequencyData(data);
            const avg = data.reduce((a, b) => a + b, 0) / data.length;
            const lvl = Math.min(100, Math.round(avg * 1.8));
            setMicLevel(lvl);
            if (lvl >= 6) setMicDetected(true);
            rafId = requestAnimationFrame(tick);
          };
          tick();
        })
        .catch(() => {
          setMicCheck('fail');
          setMicHelpVisible(true);
        });
    }

    return () => {
      clearTimeout(t1);
      if (helpTimer) clearTimeout(helpTimer);
      if (rafId) cancelAnimationFrame(rafId);
      streamRef.current?.getTracks().forEach((t) => t.stop());
      audioCtx?.close().catch(() => {});
    };
  }, [needsAudio, needsMic]);

  const allReady =
    screenCheck === 'pass' &&
    storageCheck === 'pass' &&
    (!needsAudio || audioCheck === 'pass') &&
    (!needsMic || micDetected || micOverride || micCheck === 'fail');

  const renderBadge = (st: CheckState) => {
    if (st === 'pending') {
      return <div className="w-5 h-5 border-2 border-slate-300 border-t-blue-600 rounded-full animate-spin" />;
    }
    if (st === 'pass') return <CheckCircle2 size={20} className="text-emerald-500" />;
    return <XCircle size={20} className="text-red-500" />;
  };

  return (
    <div className="min-h-screen bg-slate-100 flex items-center justify-center p-6">
      <div className="bg-white rounded-2xl shadow-xl border border-slate-200 max-w-lg w-full p-8">
        <h2 className="text-2xl font-bold text-[#031f42] mb-1">System Check</h2>
        <p className="text-slate-500 text-sm mb-7">
          Verifying your browser, audio, microphone, and backend server before the test starts.
        </p>

        <div className="divide-y divide-slate-100">
          <div className="py-3.5 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Monitor size={18} className="text-slate-400" />
              <span className="text-sm font-medium text-slate-700">Device &amp; Display</span>
            </div>
            {renderBadge(screenCheck)}
          </div>

          {needsAudio && (
            <div className="py-3.5 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Volume2 size={18} className="text-slate-400" />
                <span className="text-sm font-medium text-slate-700">Audio Playback</span>
              </div>
              <div className="flex items-center gap-3">
                <button
                  type="button"
                  onClick={() => playBeep(80)}
                  className="text-xs font-semibold text-blue-600 hover:underline cursor-pointer"
                >
                  Test Sound
                </button>
                {renderBadge(audioCheck)}
              </div>
            </div>
          )}

          {needsMic && (
            <div className="py-3.5 space-y-2">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Mic size={18} className="text-slate-400" />
                  <span className="text-sm font-medium text-slate-700">Microphone Access</span>
                </div>
                <div className="flex items-center gap-3">
                  {micCheck === 'pass' && (
                    <div className="w-24 h-2 bg-slate-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-emerald-500 transition-all duration-100"
                        style={{ width: `${micLevel}%` }}
                      />
                    </div>
                  )}
                  {micDetected ? (
                    <CheckCircle2 size={20} className="text-emerald-500" />
                  ) : (
                    renderBadge(micCheck)
                  )}
                </div>
              </div>

              {!micDetected && !micOverride && (
                <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 text-xs text-amber-800 space-y-1.5">
                  <p>
                    {micCheck === 'fail'
                      ? 'Microphone permission was blocked or no mic was detected. You can still continue in simulation mode.'
                      : 'Say a few words aloud to test your microphone level.'}
                  </p>
                  {micHelpVisible && micCheck !== 'fail' && (
                    <button
                      type="button"
                      onClick={() => setMicOverride(true)}
                      className="underline font-semibold cursor-pointer"
                    >
                      Continue without mic verification
                    </button>
                  )}
                </div>
              )}
            </div>
          )}

          <div className="py-3.5 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Database size={18} className="text-slate-400" />
              <span className="text-sm font-medium text-slate-700">Simulator API &amp; Storage</span>
            </div>
            {renderBadge(storageCheck)}
          </div>
          {storageCheck === 'fail' && (
            <p className="pt-2 text-xs text-red-600">
              Cannot reach FastAPI backend at http://localhost:8000. Please start uvicorn first.
            </p>
          )}
        </div>

        <div className="flex gap-3 mt-8">
          <button
            type="button"
            onClick={onCancel}
            className="px-5 py-3 rounded-xl border border-slate-200 text-slate-600 font-semibold text-sm hover:bg-slate-50 cursor-pointer"
          >
            Back
          </button>
          <button
            type="button"
            disabled={!allReady}
            onClick={onPass}
            className="flex-1 py-3 rounded-xl bg-[#005bff] text-white font-bold text-sm hover:bg-blue-600 disabled:bg-slate-200 disabled:text-slate-400 transition cursor-pointer"
          >
            Begin Test
          </button>
        </div>
      </div>
    </div>
  );
};

export default SystemCheck;
