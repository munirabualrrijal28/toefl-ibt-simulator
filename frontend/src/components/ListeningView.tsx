import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Headphones, PlayCircle } from 'lucide-react';
import Toolbar from './Toolbar';
import { speakFallbackText } from '../utils/audioHelpers';
import type {
  ListeningChooseResponse,
  ListeningContextItem,
  ListeningSectionData,
  McqQuestion,
} from '../types/toefl';

interface ListeningViewProps {
  data: ListeningSectionData;
  answers: Record<string, string>;
  onAnswerChange: (questionId: string, value: string) => void;
  onRouteModule2: (answers: Record<string, string>) => Promise<'hard' | 'easy'>;
  onCompleteSection: (answeredCount: number, totalCount: number) => void;
  isPaused: boolean;
  onPause: () => void;
  onCancel: () => void;
}

type ListeningFlatItem =
  | {
      kind: 'choose_response';
      id: string;
      audio: string;
      image: string;
      transcript: string;
      questions: McqQuestion[];
    }
  | {
      kind: 'conversation' | 'announcement' | 'academic_talk';
      id: string;
      title: string;
      audio: string;
      image: string;
      transcript: string;
      questions: McqQuestion[];
    };

const ListeningView: React.FC<ListeningViewProps> = ({
  data,
  answers,
  onAnswerChange,
  onRouteModule2,
  onCompleteSection,
  isPaused,
  onPause,
  onCancel,
}) => {
  const [moduleNo, setModuleNo] = useState<1 | 2>(1);
  const [routingPath, setRoutingPath] = useState<'hard' | 'easy'>('hard');
  const [routingLoading, setRoutingLoading] = useState(false);
  const [showModuleComplete, setShowModuleComplete] = useState(false);

  const [itemIdx, setItemIdx] = useState(0);
  const [qIdx, setQIdx] = useState(0);
  const [phase, setPhase] = useState<'audio' | 'questions'>('questions');
  const [isAudioPlaying, setIsAudioPlaying] = useState(false);
  const [audioProgress, setAudioProgress] = useState(0);
  const [hasHeardAudio, setHasHeardAudio] = useState(false);
  const [audioBlocked, setAudioBlocked] = useState(false);
  const [volume, setVolume] = useState(80);
  const [questionTimeLeft, setQuestionTimeLeft] = useState(20);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const playedItemIdsRef = useRef<Record<string, boolean>>({});
  const activePlayTokenRef = useRef(0);

  const moduleItems: ListeningFlatItem[] = useMemo(() => {
    const mod =
      moduleNo === 1
        ? data.modules[0]
        : routingPath === 'hard'
        ? data.module2Hard
        : data.module2Easy;
    if (!mod) return [];
    const list: ListeningFlatItem[] = [];
    for (const cr of mod.chooseResponse as ListeningChooseResponse[]) {
      list.push({
        kind: 'choose_response',
        id: cr.id,
        audio: cr.audio,
        image: cr.image,
        transcript: cr.transcript,
        questions: [{ id: cr.id, stem: cr.stem, options: cr.options }],
      });
    }
    const pushCtx = (arr: ListeningContextItem[], kind: 'conversation' | 'announcement' | 'academic_talk') => {
      for (const ctx of arr || []) {
        list.push({
          kind,
          id: ctx.id,
          title: ctx.title,
          audio: ctx.audio,
          image: ctx.image,
          transcript: ctx.transcript,
          questions: ctx.questions,
        });
      }
    };
    pushCtx(mod.conversations, 'conversation');
    pushCtx(mod.announcements, 'announcement');
    pushCtx(mod.academicTalks, 'academic_talk');
    return list;
  }, [data, moduleNo, routingPath]);

  const currentItem = moduleItems[itemIdx];
  const currentQuestion = currentItem?.questions[qIdx];

  const totalModuleQuestions = useMemo(
    () => moduleItems.reduce((s, it) => s + it.questions.length, 0),
    [moduleItems]
  );

  const linearQuestionIndex = useMemo(() => {
    let idx = 0;
    for (let i = 0; i < itemIdx && i < moduleItems.length; i++) {
      idx += moduleItems[i].questions.length;
    }
    return idx + qIdx;
  }, [moduleItems, itemIdx, qIdx]);

  const stopAudio = useCallback(() => {
    activePlayTokenRef.current++;
    if (audioRef.current) {
      try {
        audioRef.current.pause();
        audioRef.current.currentTime = 0;
      } catch {
        // ignore
      }
      audioRef.current = null;
    }
    if ('speechSynthesis' in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {
        // ignore
      }
    }
    setIsAudioPlaying(false);
    setAudioProgress(0);
    setAudioBlocked(false);
  }, []);

  const perQuestionBudget = (kind?: ListeningFlatItem['kind']) =>
    kind === 'academic_talk' ? 30 : 20;

  const startClipForCurrentItem = useCallback(
    (item: ListeningFlatItem) => {
      stopAudio();
      const token = ++activePlayTokenRef.current;
      const budget = perQuestionBudget(item.kind);
      setQuestionTimeLeft(budget);
      setHasHeardAudio(false);
      setAudioBlocked(false);
      setIsAudioPlaying(true);
      setAudioProgress(0);

      if (item.kind !== 'choose_response') {
        setPhase('audio');
      } else {
        setPhase('questions');
      }

      const finishAudio = () => {
        if (activePlayTokenRef.current !== token) return;
        setIsAudioPlaying(false);
        setAudioProgress(100);
        setHasHeardAudio(true);
        setAudioBlocked(false);
        setPhase('questions');
        setQuestionTimeLeft(budget);
      };

      const audio = new Audio(item.audio);
      audio.volume = volume / 100;
      audioRef.current = audio;

      audio.addEventListener('timeupdate', () => {
        if (activePlayTokenRef.current !== token) return;
        if (audio.duration > 0) {
          setAudioProgress(Math.round((audio.currentTime / audio.duration) * 100));
        }
      });

      audio.addEventListener('ended', finishAudio);
      audio.addEventListener('error', () => {
        if (activePlayTokenRef.current !== token) return;
        speakFallbackText(item.transcript, volume).then(finishAudio);
      });

      audio.play().catch(() => {
        if (activePlayTokenRef.current !== token) return;
        setIsAudioPlaying(false);
        setAudioBlocked(true);
      });
    },
    [stopAudio, volume]
  );

  const retryBlockedAudio = () => {
    if (!currentItem) return;
    setAudioBlocked(false);
    if (audioRef.current) {
      setIsAudioPlaying(true);
      const token = activePlayTokenRef.current;
      audioRef.current.play().catch(() => {
        if (activePlayTokenRef.current !== token) return;
        speakFallbackText(currentItem.transcript, volume).then(() => {
          if (activePlayTokenRef.current !== token) return;
          setIsAudioPlaying(false);
          setHasHeardAudio(true);
          setPhase('questions');
        });
      });
    } else {
      startClipForCurrentItem(currentItem);
    }
  };

  // Sync audio volume slider dynamically
  useEffect(() => {
    if (audioRef.current) {
      audioRef.current.volume = volume / 100;
    }
  }, [volume]);

  // Trigger audio once when entering a new item
  useEffect(() => {
    if (!currentItem || showModuleComplete || routingLoading) return;
    if (!playedItemIdsRef.current[currentItem.id]) {
      playedItemIdsRef.current[currentItem.id] = true;
      startClipForCurrentItem(currentItem);
    }
  }, [currentItem, showModuleComplete, routingLoading, startClipForCurrentItem]);

  // Cleanup on unmount
  useEffect(() => {
    return () => stopAudio();
  }, [stopAudio]);

  const advanceQuestion = useCallback(() => {
    if (!currentItem) return;

    if (qIdx < currentItem.questions.length - 1) {
      setQIdx((q) => q + 1);
      setQuestionTimeLeft(perQuestionBudget(currentItem.kind));
      return;
    }

    stopAudio();

    if (itemIdx < moduleItems.length - 1) {
      setItemIdx((i) => i + 1);
      setQIdx(0);
      return;
    }

    if (moduleNo === 1) {
      setShowModuleComplete(true);
      return;
    }

    const answered = Object.keys(answers).filter(
      (k) => k.startsWith('l1-') && answers[k]?.trim()
    ).length;
    const m1Total = 32;
    const m2Total = totalModuleQuestions;
    onCompleteSection(answered, m1Total + m2Total);
  }, [
    currentItem,
    qIdx,
    itemIdx,
    moduleItems.length,
    moduleNo,
    answers,
    totalModuleQuestions,
    onCompleteSection,
    stopAudio,
  ]);

  // Per-question 20s / 30s countdown once audio finishes
  useEffect(() => {
    if (
      isPaused ||
      isAudioPlaying ||
      audioBlocked ||
      !hasHeardAudio ||
      showModuleComplete ||
      routingLoading ||
      phase !== 'questions'
    ) {
      return;
    }
    const id = setInterval(() => {
      setQuestionTimeLeft((t) => {
        if (t <= 1) {
          clearInterval(id);
          setTimeout(() => advanceQuestion(), 0);
          return 0;
        }
        return t - 1;
      });
    }, 1000);
    return () => clearInterval(id);
  }, [
    isPaused,
    isAudioPlaying,
    audioBlocked,
    hasHeardAudio,
    showModuleComplete,
    routingLoading,
    phase,
    advanceQuestion,
  ]);

  const handleStartModule2 = async () => {
    setRoutingLoading(true);
    try {
      const path = await onRouteModule2(answers);
      setRoutingPath(path);
    } catch {
      setRoutingPath('easy');
    } finally {
      setRoutingLoading(false);
    }
    setShowModuleComplete(false);
    setModuleNo(2);
    setItemIdx(0);
    setQIdx(0);
  };

  if (routingLoading) {
    return (
      <div className="h-screen flex flex-col items-center justify-center bg-white gap-3">
        <div className="w-10 h-10 border-4 border-[#005bff] border-t-transparent rounded-full animate-spin" />
        <p className="text-sm font-semibold text-slate-600">
          Preparing Module 2 based on Module 1 performance...
        </p>
      </div>
    );
  }

  if (showModuleComplete) {
    return (
      <div className="min-h-screen bg-slate-100 flex items-center justify-center p-6">
        <div className="bg-white rounded-2xl shadow-xl border border-slate-200 max-w-lg w-full p-8 text-center space-y-5">
          <div className="w-14 h-14 rounded-full bg-teal-50 text-teal-600 flex items-center justify-center mx-auto">
            <Headphones size={28} />
          </div>
          <h2 className="text-2xl font-bold text-[#031f42]">
            End of Module 1 of the Listening Section
          </h2>
          <p className="text-sm text-slate-600 leading-relaxed">
            You will now begin Module 2 (15 questions, including an academic talk). The same rules apply: audio plays once, you cannot return to previous questions, and each question has 20 seconds (30 seconds for the academic talk).
          </p>
          <button
            type="button"
            onClick={handleStartModule2}
            className="w-full py-3.5 rounded-xl bg-[#005bff] hover:bg-blue-600 text-white font-bold text-sm transition cursor-pointer"
          >
            Continue to Module 2
          </button>
        </div>
      </div>
    );
  }

  const nextDisabled =
    isAudioPlaying || audioBlocked || (currentItem?.kind !== 'choose_response' && phase === 'audio');

  return (
    <div className="h-screen flex flex-col bg-slate-100 overflow-hidden">
      <Toolbar
        sectionLabel="LISTENING"
        rangeText={`Question ${linearQuestionIndex + 1} of ${totalModuleQuestions} · Module ${moduleNo}`}
        timeSeconds={questionTimeLeft}
        isTimeLow={!isAudioPlaying && questionTimeLeft > 0 && questionTimeLeft <= 5}
        showVolume
        volumeLevel={volume}
        onVolumeChange={setVolume}
        showBack={false}
        showReview={false}
        showNext
        nextDisabled={nextDisabled}
        nextLabel="Next"
        onNext={advanceQuestion}
        onPause={onPause}
        onCancel={onCancel}
      />

      <div className="flex-1 flex overflow-hidden bg-white">
        {currentItem && currentItem.kind === 'choose_response' && (
          <div className="flex-1 flex flex-col items-center justify-center p-6 lg:p-10 overflow-y-auto">
            <h2 className="text-xl font-bold text-[#031f42] mb-6">Choose the best response.</h2>

            {audioBlocked && (
              <button
                type="button"
                onClick={retryBlockedAudio}
                className="mb-6 flex items-center gap-3 bg-red-50 border border-red-200 text-red-700 px-5 py-3 rounded-xl text-sm font-semibold hover:bg-red-100 transition cursor-pointer"
              >
                <PlayCircle size={20} />
                <span>Tap to play the audio clip</span>
              </button>
            )}

            <div className="w-full max-w-4xl grid grid-cols-1 md:grid-cols-2 gap-8 items-center">
              <div className="flex flex-col items-center">
                <div className="w-56 h-56 rounded-2xl bg-slate-50 border border-slate-200 p-4 flex items-center justify-center shadow-sm">
                  <img
                    src={currentItem.image}
                    alt="Speaker"
                    className="w-40 h-40 object-contain"
                  />
                </div>
                <div className="w-56 mt-4">
                  <div className="h-2 bg-slate-200 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-[#005bff] transition-all duration-150"
                      style={{ width: `${isAudioPlaying ? audioProgress : hasHeardAudio ? 100 : 0}%` }}
                    />
                  </div>
                  <p className="text-xs text-slate-400 text-center mt-1.5">
                    {isAudioPlaying
                      ? 'Listening to statement...'
                      : hasHeardAudio
                      ? 'Select the best response'
                      : 'Preparing audio...'}
                  </p>
                </div>
              </div>

              <div className="space-y-3">
                {currentQuestion?.options.map((opt, idx) => {
                  const sel = answers[currentQuestion.id] === opt.id;
                  const disabled = !hasHeardAudio && !answers[currentQuestion.id];
                  return (
                    <button
                      key={opt.id}
                      type="button"
                      disabled={disabled}
                      onClick={() => onAnswerChange(currentQuestion.id, opt.id)}
                      className={`w-full text-left p-4 rounded-xl border-2 flex items-start gap-3 transition ${
                        disabled
                          ? 'opacity-45 cursor-not-allowed border-slate-200 bg-slate-50'
                          : sel
                          ? 'border-[#005bff] bg-blue-50/70 shadow-sm cursor-pointer'
                          : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50 cursor-pointer'
                      }`}
                    >
                      <span
                        className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
                          sel ? 'bg-[#005bff] text-white' : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {String.fromCharCode(65 + idx)}
                      </span>
                      <span className="text-sm font-medium text-slate-800">{opt.text}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {currentItem && currentItem.kind !== 'choose_response' && phase === 'audio' && (
          <div className="flex-1 flex flex-col items-center justify-center p-6">
            <h2 className="text-xl font-bold text-[#031f42] mb-6 text-center">
              {currentItem.title}
            </h2>

            {audioBlocked && (
              <button
                type="button"
                onClick={retryBlockedAudio}
                className="mb-5 flex items-center gap-3 bg-red-50 border border-red-200 text-red-700 px-5 py-3 rounded-xl text-sm font-semibold hover:bg-red-100 transition cursor-pointer"
              >
                <PlayCircle size={20} />
                <span>Tap to play the audio</span>
              </button>
            )}

            <div className="w-full max-w-md rounded-2xl overflow-hidden border border-slate-200 shadow-sm bg-slate-50">
              <img src={currentItem.image} alt={currentItem.title} className="w-full h-auto" />
            </div>

            <div className="w-full max-w-sm mt-6">
              <div className="h-2.5 bg-slate-200 rounded-full overflow-hidden">
                <div
                  className="h-full bg-[#005bff] transition-all duration-150"
                  style={{ width: `${audioProgress}%` }}
                />
              </div>
              <p className="text-xs text-slate-500 text-center mt-2">
                {isAudioPlaying
                  ? 'Audio playing — questions will appear when finished.'
                  : 'Preparing audio...'}
              </p>
            </div>
          </div>
        )}

        {currentItem && currentItem.kind !== 'choose_response' && phase === 'questions' && (
          <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
            <div className="lg:w-5/12 bg-slate-50 border-b lg:border-b-0 lg:border-r border-slate-200 p-6 flex flex-col items-center justify-center">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
                {currentItem.title}
              </p>
              <div className="w-full max-w-sm rounded-2xl overflow-hidden border border-slate-200 bg-white shadow-sm">
                <img src={currentItem.image} alt={currentItem.title} className="w-full h-auto" />
              </div>
            </div>

            <div className="lg:w-7/12 p-6 lg:p-10 overflow-y-auto flex flex-col justify-center">
              {currentQuestion && (
                <div className="max-w-xl w-full mx-auto">
                  <p className="text-lg font-bold text-[#031f42] leading-relaxed mb-6">
                    {currentQuestion.stem}
                  </p>
                  <div className="space-y-3">
                    {currentQuestion.options.map((opt, idx) => {
                      const sel = answers[currentQuestion.id] === opt.id;
                      return (
                        <button
                          key={opt.id}
                          type="button"
                          onClick={() => onAnswerChange(currentQuestion.id, opt.id)}
                          className={`w-full text-left p-4 rounded-xl border-2 flex items-start gap-3 transition cursor-pointer ${
                            sel
                              ? 'border-[#005bff] bg-blue-50/70 shadow-sm'
                              : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                          }`}
                        >
                          <span
                            className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
                              sel ? 'bg-[#005bff] text-white' : 'bg-slate-100 text-slate-600'
                            }`}
                          >
                            {String.fromCharCode(65 + idx)}
                          </span>
                          <span className="text-sm lg:text-[15px] font-medium text-slate-800">
                            {opt.text}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ListeningView;
