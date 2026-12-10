import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Mic, PlayCircle, Square } from 'lucide-react';
import Toolbar from './Toolbar';
import { playBeep, speakFallbackText } from '../utils/audioHelpers';
import type { InterviewQuestion, ListenAndRepeatItem, SpeakingSectionData } from '../types/toefl';

interface SpeakingViewProps {
  data: SpeakingSectionData;
  onRecordingComplete: (taskId: string, duration: number, blob: Blob | null) => Promise<void>;
  onCompleteSection: (answeredCount: number, totalCount: number) => void;
  isPaused: boolean;
  onPause: () => void;
  onCancel: () => void;
}

type SpeakingItem =
  | { kind: 'lr'; item: ListenAndRepeatItem }
  | { kind: 'interview'; item: InterviewQuestion };

const SpeakingView: React.FC<SpeakingViewProps> = ({
  data,
  onRecordingComplete,
  onCompleteSection,
  isPaused,
  onPause,
  onCancel,
}) => {
  const flatItems: SpeakingItem[] = useMemo(() => {
    const lr = (data.listenAndRepeat || []).map((item) => ({ kind: 'lr' as const, item }));
    const iv = (data.interview?.questions || []).map((item) => ({ kind: 'interview' as const, item }));
    return [...lr, ...iv];
  }, [data]);

  const [itemIdx, setItemIdx] = useState(0);
  const [speakingPhase, setSpeakingPhase] = useState<'idle' | 'playing' | 'prep' | 'recording' | 'done'>('idle');
  const [interviewPhase, setInterviewPhase] = useState<'overview' | 'scenario' | 'question'>('overview');
  const [countdown, setCountdown] = useState(0);
  const [volume, setVolume] = useState(80);
  const [audioBlocked, setAudioBlocked] = useState(false);
  const [recBars, setRecBars] = useState<number[]>(new Array(24).fill(0.05));
  const [recordedCount, setRecordedCount] = useState(0);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const streamRef = useRef<MediaStream | null>(null);
  const meterTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const runTokenRef = useRef(0);
  const recordingStartAtRef = useRef(0);
  const isStoppingRef = useRef(false);

  const current = flatItems[itemIdx];
  const lrTotal = data.listenAndRepeat.length;
  const ivTotal = data.interview.questions.length;

  const stopMediaAndTimers = useCallback(() => {
    runTokenRef.current++;
    if (audioRef.current) {
      try {
        audioRef.current.pause();
      } catch {
        // ignore
      }
      audioRef.current = null;
    }
    if (videoRef.current) {
      try {
        videoRef.current.pause();
      } catch {
        // ignore
      }
    }
    if ('speechSynthesis' in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {
        // ignore
      }
    }
    if (meterTimerRef.current) {
      clearInterval(meterTimerRef.current);
      meterTimerRef.current = null;
    }
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      try {
        mediaRecorderRef.current.stop();
      } catch {
        // ignore
      }
    }
  }, []);

  useEffect(() => {
    return () => {
      stopMediaAndTimers();
      streamRef.current?.getTracks().forEach((t) => t.stop());
      audioCtxRef.current?.close().catch(() => {});
    };
  }, [stopMediaAndTimers]);

  useEffect(() => {
    if (audioRef.current) audioRef.current.volume = volume / 100;
    if (videoRef.current) videoRef.current.volume = volume / 100;
  }, [volume]);

  const finishRecordingAndAdvance = useCallback(async () => {
    if (isStoppingRef.current || !current) return;
    isStoppingRef.current = true;

    if (meterTimerRef.current) {
      clearInterval(meterTimerRef.current);
      meterTimerRef.current = null;
    }

    const taskId = current.item.id;
    const elapsed = Math.max(1, Math.round((Date.now() - recordingStartAtRef.current) / 1000));

    let blob: Blob | null = null;
    const mr = mediaRecorderRef.current;
    if (mr && mr.state !== 'inactive') {
      blob = await new Promise<Blob | null>((resolve) => {
        mr.onstop = () => {
          const b = chunksRef.current.length ? new Blob(chunksRef.current, { type: mr.mimeType || 'audio/webm' }) : null;
          chunksRef.current = [];
          resolve(b);
        };
        try {
          mr.stop();
        } catch {
          resolve(null);
        }
      });
    }

    setSpeakingPhase('done');
    await onRecordingComplete(taskId, elapsed, blob).catch(() => {});
    setRecordedCount((c) => c + 1);

    setTimeout(() => {
      isStoppingRef.current = false;
      if (itemIdx < flatItems.length - 1) {
        setItemIdx((i) => i + 1);
      } else {
        onCompleteSection(recordedCount + 1, flatItems.length);
      }
    }, 700);
  }, [current, itemIdx, flatItems.length, onRecordingComplete, onCompleteSection, recordedCount]);

  const startRecordingPhase = useCallback(
    async (durationSec: number, token: number) => {
      if (runTokenRef.current !== token) return;
      setSpeakingPhase('prep');
      await new Promise((r) => setTimeout(r, 350));
      if (runTokenRef.current !== token) return;
      await playBeep(volume);
      if (runTokenRef.current !== token) return;

      setSpeakingPhase('recording');
      setCountdown(durationSec);
      recordingStartAtRef.current = Date.now();
      isStoppingRef.current = false;

      // Initialize MediaRecorder if mic available; fall back gracefully if not
      try {
        if (!streamRef.current || !streamRef.current.active) {
          streamRef.current = await navigator.mediaDevices.getUserMedia({ audio: true });
        }
        const stream = streamRef.current;
        const mr = new MediaRecorder(stream);
        chunksRef.current = [];
        mr.ondataavailable = (ev) => {
          if (ev.data.size > 0) chunksRef.current.push(ev.data);
        };
        mr.start(250);
        mediaRecorderRef.current = mr;

        const Ctx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
        if (!audioCtxRef.current || audioCtxRef.current.state === 'closed') {
          audioCtxRef.current = new Ctx();
        }
        const analyser = audioCtxRef.current.createAnalyser();
        analyser.fftSize = 64;
        const src = audioCtxRef.current.createMediaStreamSource(stream);
        src.connect(analyser);
        const arr = new Uint8Array(analyser.frequencyBinCount);

        meterTimerRef.current = setInterval(() => {
          analyser.getByteFrequencyData(arr);
          const bars = Array.from({ length: 24 }, (_, idx) => {
            const v = arr[idx % arr.length] / 255;
            return Math.max(0.08, v);
          });
          setRecBars(bars);
        }, 100);
      } catch {
        // Simulation fallback waveform if mic is unavailable
        meterTimerRef.current = setInterval(() => {
          setRecBars(Array.from({ length: 24 }, () => 0.12 + Math.random() * 0.25));
        }, 160);
      }
    },
    [volume]
  );

  // Recording countdown timer
  useEffect(() => {
    if (isPaused || speakingPhase !== 'recording') return;
    if (countdown <= 0) {
      finishRecordingAndAdvance();
      return;
    }
    const id = setTimeout(() => setCountdown((c) => c - 1), 1000);
    return () => clearTimeout(id);
  }, [isPaused, speakingPhase, countdown, finishRecordingAndAdvance]);

  const playAudioFile = useCallback(
    (src: string, fallbackText: string, token: number): Promise<void> => {
      return new Promise((resolve) => {
        if (runTokenRef.current !== token) {
          resolve();
          return;
        }
        setAudioBlocked(false);
        const audio = new Audio(src);
        audio.volume = volume / 100;
        audioRef.current = audio;

        const done = () => {
          if (runTokenRef.current === token) setAudioBlocked(false);
          resolve();
        };

        audio.addEventListener('ended', done);
        audio.addEventListener('error', () => {
          speakFallbackText(fallbackText, volume).then(done);
        });
        audio.play().catch(() => {
          if (runTokenRef.current !== token) {
            resolve();
            return;
          }
          setAudioBlocked(true);
          // Also allow fallback click handler to resolve via retry
          (audio as unknown as { _resolveBlocked?: () => void })._resolveBlocked = done;
          (audio as unknown as { _fallbackText?: string })._fallbackText = fallbackText;
        });
      });
    },
    [volume]
  );

  const retryBlockedPrompt = () => {
    const audio = audioRef.current as (HTMLAudioElement & {
      _resolveBlocked?: () => void;
      _fallbackText?: string;
    }) | null;
    if (!audio) return;
    setAudioBlocked(false);
    audio.play().catch(() => {
      speakFallbackText(audio._fallbackText || '', volume).then(() => {
        audio._resolveBlocked?.();
      });
    });
  };

  // Trigger each item's flow when itemIdx changes
  useEffect(() => {
    if (!current) return;
    stopMediaAndTimers();
    const token = ++runTokenRef.current;

    if (current.kind === 'lr') {
      setSpeakingPhase('playing');
      playAudioFile(current.item.audioSrc, current.item.sentence, token).then(() => {
        if (runTokenRef.current !== token) return;
        startRecordingPhase(current.item.recordingTime || 10, token);
      });
      return;
    }

    // Interview
    if (current.item.taskNumber === 8) {
      setInterviewPhase('overview');
      setSpeakingPhase('idle');
    } else {
      setInterviewPhase('question');
      setSpeakingPhase('playing');
      const runQ = async () => {
        if (current.item.videoSrc && videoRef.current) {
          videoRef.current.src = current.item.videoSrc;
          try {
            await videoRef.current.play();
            await new Promise<void>((res) => {
              if (!videoRef.current) return res();
              videoRef.current.onended = () => res();
              videoRef.current.onerror = () => res();
            });
          } catch {
            await playAudioFile(current.item.audioSrc, current.item.prompt, token);
          }
        } else {
          await playAudioFile(current.item.audioSrc, current.item.prompt, token);
        }
        if (runTokenRef.current !== token) return;
        startRecordingPhase(current.item.responseTime || 45, token);
      };
      runQ();
    }
  }, [current, itemIdx, playAudioFile, startRecordingPhase, stopMediaAndTimers]);

  const startInterviewFromOverview = async () => {
    if (!current || current.kind !== 'interview') return;
    const token = ++runTokenRef.current;
    setInterviewPhase('scenario');
    setSpeakingPhase('playing');
    await playAudioFile(data.interview.scenarioAudio, data.interview.scenario, token);
    if (runTokenRef.current !== token) return;
    setInterviewPhase('question');
    await playAudioFile(current.item.audioSrc, current.item.prompt, token);
    if (runTokenRef.current !== token) return;
    startRecordingPhase(current.item.responseTime || 45, token);
  };

  const rangeText = useMemo(() => {
    if (!current) return 'Question 1';
    if (current.kind === 'lr') {
      return `Listen & Repeat — Question ${itemIdx + 1} of ${lrTotal}`;
    }
    const pos = itemIdx - lrTotal + 1;
    return `Take an Interview — Question ${pos} of ${ivTotal}`;
  }, [current, itemIdx, lrTotal, ivTotal]);

  const activeScenePart =
    current?.kind === 'lr'
      ? data.sceneParts.find((p) => p.index === current.item.partIndex)
      : undefined;

  return (
    <div className="h-screen flex flex-col bg-slate-100 overflow-hidden">
      <Toolbar
        sectionLabel="SPEAKING"
        rangeText={rangeText}
        timeSeconds={0}
        showTimer={false}
        showVolume
        volumeLevel={volume}
        onVolumeChange={setVolume}
        showBack={false}
        showReview={false}
        showNext={current?.kind === 'interview' && current.item.taskNumber === 8 && interviewPhase === 'overview'}
        nextLabel="Continue"
        onNext={startInterviewFromOverview}
        onPause={onPause}
        onCancel={onCancel}
      />

      <div className="flex-1 bg-white overflow-y-auto p-6 lg:p-10 flex flex-col items-center justify-center">
        {/* PART 1: LISTEN AND REPEAT */}
        {current?.kind === 'lr' && (
          <div className="max-w-3xl w-full flex flex-col items-center space-y-6">
            <h2 className="text-2xl font-bold text-[#031f42] text-center">
              Listen and repeat only once.
            </h2>

            {audioBlocked && (
              <button
                type="button"
                onClick={retryBlockedPrompt}
                className="flex items-center gap-2 bg-red-50 border border-red-200 text-red-700 px-5 py-3 rounded-xl text-sm font-semibold hover:bg-red-100 cursor-pointer"
              >
                <PlayCircle size={18} />
                <span>Tap to play the sentence</span>
              </button>
            )}

            {/* Shared scene image + SVG highlight */}
            <div className="relative w-full max-w-[720px] rounded-xl overflow-hidden border border-slate-200 shadow-md bg-slate-50">
              <img
                src={data.sceneImage}
                alt={data.sceneTheme}
                className="w-full h-auto block"
              />
              <svg
                viewBox="0 0 800 480"
                preserveAspectRatio="none"
                className="absolute inset-0 w-full h-full pointer-events-none"
              >
                {activeScenePart && (
                  <rect
                    x={activeScenePart.box.x}
                    y={activeScenePart.box.y}
                    width={activeScenePart.box.w}
                    height={activeScenePart.box.h}
                    rx={10}
                    fill="rgba(37,99,235,0.14)"
                    stroke="#2563eb"
                    strokeWidth={4}
                  />
                )}
              </svg>
            </div>

            {activeScenePart && (
              <p className="text-xs font-semibold uppercase tracking-wider text-blue-600">
                Focus Area: {activeScenePart.label}
              </p>
            )}

            {/* Status / Waveform */}
            <div className="min-h-[110px] flex flex-col items-center justify-center gap-3">
              {speakingPhase === 'playing' && (
                <div className="flex items-center gap-2 text-sm font-medium text-blue-600">
                  <span className="w-2.5 h-2.5 rounded-full bg-blue-600 animate-ping" />
                  <span>Listening to the sentence...</span>
                </div>
              )}
              {speakingPhase === 'prep' && (
                <p className="text-sm font-medium text-slate-500">Get ready to repeat...</p>
              )}
              {speakingPhase === 'recording' && (
                <div className="flex flex-col items-center gap-3">
                  <div className="flex items-center gap-2 text-red-600 font-bold text-sm">
                    <span className="w-3 h-3 rounded-full bg-red-600 animate-pulse" />
                    <span>Recording — please repeat now</span>
                  </div>
                  <div className="flex items-end gap-1 h-12 px-4">
                    {recBars.map((lvl, i) => (
                      <div
                        key={i}
                        className="w-1.5 bg-[#005bff] rounded-full transition-all duration-100"
                        style={{ height: `${Math.round(6 + lvl * 42)}px` }}
                      />
                    ))}
                  </div>
                  <div className="flex items-center gap-4 text-sm text-slate-600">
                    <span>
                      Time remaining: <strong className="font-mono">{countdown}s</strong>
                    </span>
                    <button
                      type="button"
                      onClick={finishRecordingAndAdvance}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-red-600 hover:underline cursor-pointer"
                    >
                      <Square size={12} /> Stop Early
                    </button>
                  </div>
                </div>
              )}
              {speakingPhase === 'done' && (
                <p className="text-sm text-emerald-600 font-semibold">Saving response...</p>
              )}
            </div>
          </div>
        )}

        {/* PART 2: TAKE AN INTERVIEW */}
        {current?.kind === 'interview' && interviewPhase === 'overview' && (
          <div className="max-w-xl w-full space-y-5">
            <h2 className="text-3xl font-bold text-[#031f42]">Take an Interview</h2>
            <p className="text-slate-700 leading-relaxed">
              An interviewer will ask you four questions. Answer each question completely and speak naturally for the full time allowed.
            </p>
            <ul className="list-disc list-inside space-y-2 text-sm text-slate-600">
              <li>You will answer <strong>4 interview questions</strong>.</li>
              <li>You have <strong>45 seconds</strong> per answer.</li>
              <li>There is <strong>no preparation time</strong>.</li>
              <li>Recording starts automatically after the beep.</li>
            </ul>
            <p className="text-xs text-slate-500">
              Click <strong>Continue</strong> in the top bar (or below) to begin.
            </p>
            <button
              type="button"
              onClick={startInterviewFromOverview}
              className="px-6 py-3 rounded-xl bg-[#005bff] hover:bg-blue-600 text-white font-bold text-sm cursor-pointer"
            >
              Continue to Interview
            </button>
          </div>
        )}

        {current?.kind === 'interview' && interviewPhase === 'scenario' && (
          <div className="max-w-2xl w-full text-center space-y-6">
            <p className="text-lg lg:text-xl font-semibold text-[#031f42] leading-relaxed">
              {data.interview.scenario}
            </p>
            <div className="w-64 h-64 rounded-2xl bg-cyan-50 border border-cyan-200 mx-auto flex flex-col items-center justify-center p-4 shadow-sm">
              <img
                src={data.interview.interviewerImage}
                alt={data.interview.interviewerName}
                className="w-36 h-36 rounded-full border-4 border-white shadow"
              />
              <span className="mt-3 font-bold text-sm text-[#031f42]">
                {data.interview.interviewerName}
              </span>
              <span className="text-xs text-slate-500">Research Interviewer</span>
            </div>
            <p className="text-sm text-blue-600 font-medium animate-pulse">Listening to scenario...</p>
          </div>
        )}

        {current?.kind === 'interview' && interviewPhase === 'question' && (
          <div className="max-w-2xl w-full flex flex-col items-center space-y-6">
            <h2 className="text-2xl font-bold text-[#031f42] text-center">
              Please answer the interviewer&apos;s question.
            </h2>

            {audioBlocked && (
              <button
                type="button"
                onClick={retryBlockedPrompt}
                className="flex items-center gap-2 bg-red-50 border border-red-200 text-red-700 px-5 py-3 rounded-xl text-sm font-semibold hover:bg-red-100 cursor-pointer"
              >
                <PlayCircle size={18} />
                <span>Tap to play the question</span>
              </button>
            )}

            <div className="w-full max-w-lg aspect-video rounded-2xl bg-gradient-to-br from-slate-900 to-blue-950 border border-slate-800 flex flex-col items-center justify-center p-6 text-white relative overflow-hidden shadow-lg">
              {current.item.videoSrc ? (
                <video
                  ref={videoRef}
                  playsInline
                  className="w-full h-full object-cover absolute inset-0"
                />
              ) : (
                <>
                  <div
                    className={`rounded-full p-1 transition ${
                      speakingPhase === 'playing' ? 'ring-4 ring-cyan-400 animate-pulse' : ''
                    }`}
                  >
                    <img
                      src={data.interview.interviewerImage}
                      alt={data.interview.interviewerName}
                      className="w-28 h-28 rounded-full bg-white"
                    />
                  </div>
                  <p className="mt-3 font-bold text-base">{data.interview.interviewerName}</p>
                  <p className="text-xs text-cyan-300">
                    {speakingPhase === 'playing' ? 'Speaking...' : 'Listening to your response'}
                  </p>
                </>
              )}
            </div>

            <div className="min-h-[110px] flex flex-col items-center justify-center gap-3">
              {speakingPhase === 'playing' && (
                <div className="flex items-center gap-2 text-sm text-blue-600 font-medium">
                  <Mic size={16} className="animate-pulse" />
                  <span>Listening to the interviewer...</span>
                </div>
              )}
              {speakingPhase === 'prep' && (
                <p className="text-sm text-slate-500">Get ready to answer...</p>
              )}
              {speakingPhase === 'recording' && (
                <div className="flex flex-col items-center gap-3">
                  <div className="flex items-center gap-2 text-red-600 font-bold text-sm">
                    <span className="w-3 h-3 rounded-full bg-red-600 animate-pulse" />
                    <span>Recording — please answer now</span>
                  </div>
                  <div className="flex items-end gap-1 h-12 px-4">
                    {recBars.map((lvl, i) => (
                      <div
                        key={i}
                        className="w-1.5 bg-[#005bff] rounded-full transition-all duration-100"
                        style={{ height: `${Math.round(6 + lvl * 42)}px` }}
                      />
                    ))}
                  </div>
                  <div className="flex items-center gap-4 text-sm text-slate-600">
                    <span>
                      Time remaining: <strong className="font-mono">{countdown}s</strong>
                    </span>
                    <button
                      type="button"
                      onClick={finishRecordingAndAdvance}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-red-600 hover:underline cursor-pointer"
                    >
                      <Square size={12} /> Stop Early
                    </button>
                  </div>
                </div>
              )}
              {speakingPhase === 'done' && (
                <p className="text-sm text-emerald-600 font-semibold">Saving your response...</p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default SpeakingView;
