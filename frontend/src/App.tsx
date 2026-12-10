import React, { useEffect, useState } from 'react';
import { ArrowRight, BookOpen, CheckCircle2, Headphones, Mic, PauseCircle, PenLine, Play, ShieldCheck } from 'lucide-react';
import ListeningView from './components/ListeningView';
import ReadingView from './components/ReadingView';
import ResultsView from './components/ResultsView';
import SpeakingView from './components/SpeakingView';
import SystemCheck from './components/SystemCheck';
import WritingView from './components/WritingView';
import { toeflApi } from './services/api';
import type { ScoreReport, SectionKey, TestBundle } from './types/toefl';

type Phase =
  | 'idle'
  | 'system-check'
  | 'instructions'
  | 'section-intro'
  | 'active'
  | 'section-complete'
  | 'calculating'
  | 'complete';

const SECTION_ORDER: SectionKey[] = ['reading', 'listening', 'writing', 'speaking'];
const SECTION_NAMES: Record<SectionKey, string> = {
  reading: 'Reading',
  listening: 'Listening',
  writing: 'Writing',
  speaking: 'Speaking',
};

const App: React.FC = () => {
  const [phase, setPhase] = useState<Phase>('idle');
  const [bundle, setBundle] = useState<TestBundle | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [selectedSection, setSelectedSection] = useState<SectionKey | null>(null);
  const [sectionIdx, setSectionIdx] = useState(0);

  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [sentenceOrders, setSentenceOrders] = useState<Record<string, string[]>>({});
  const [writingContent, setWritingContent] = useState<Record<string, string>>({});
  const [lastSectionStats, setLastSectionStats] = useState<{ answered: number; total: number }>({
    answered: 0,
    total: 0,
  });

  const [isPaused, setIsPaused] = useState(false);
  const [showCancelModal, setShowCancelModal] = useState(false);
  const [scoreReport, setScoreReport] = useState<ScoreReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  const currentSection: SectionKey = selectedSection || SECTION_ORDER[sectionIdx];

  // Escape key toggles Pause during active exam
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && phase === 'active') {
        setIsPaused((p) => !p);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [phase]);

  const startFlow = async (sec: SectionKey | null) => {
    setError(null);
    setSelectedSection(sec);
    setSectionIdx(sec ? SECTION_ORDER.indexOf(sec) : 0);
    setAnswers({});
    setSentenceOrders({});
    setWritingContent({});
    setScoreReport(null);
    setIsPaused(false);

    try {
      const [bundleRes, sessionRes] = await Promise.all([
        toeflApi.getTestBundle('test1'),
        toeflApi.startSession('test1', sec),
      ]);
      setBundle(bundleRes.data);
      setSessionId(sessionRes.data.id);
      setPhase('system-check');
    } catch {
      setError('Could not connect to the TOEFL simulator backend on http://localhost:8000.');
    }
  };

  const beginExamFromInstructions = () => {
    if (currentSection === 'writing' || currentSection === 'speaking') {
      setPhase('active');
    } else {
      setPhase('section-intro');
    }
  };

  const handleAnswerChange = (qid: string, val: string) => {
    setAnswers((prev) => {
      const next = { ...prev, [qid]: val };
      if (sessionId) {
        toeflApi.saveAnswers(sessionId, { answers: { [qid]: val } }).catch(() => {});
      }
      return next;
    });
  };

  const handleBasChange = (itemId: string, _blanks: string[], filledOrder: string[]) => {
    const joined = filledOrder.join(' | ');
    setSentenceOrders((prev) => ({ ...prev, [itemId]: filledOrder }));
    setAnswers((prev) => ({ ...prev, [itemId]: joined }));
    if (sessionId) {
      toeflApi
        .saveAnswers(sessionId, {
          answers: { [itemId]: joined },
          sentence_orders: { [itemId]: filledOrder },
        })
        .catch(() => {});
    }
  };

  const handleWritingChange = (taskId: string, text: string) => {
    setWritingContent((prev) => ({ ...prev, [taskId]: text }));
    if (sessionId) {
      toeflApi.saveAnswers(sessionId, { writing_content: { [taskId]: text } }).catch(() => {});
    }
  };

  const handleRouteModule2 = async (
    sec: 'reading' | 'listening',
    latestAnswers: Record<string, string>
  ): Promise<'hard' | 'easy'> => {
    if (!sessionId) return 'easy';
    await toeflApi.saveAnswers(sessionId, { answers: latestAnswers }).catch(() => {});
    const res = await toeflApi.routeModule2(sessionId, sec, latestAnswers);
    return res.data.routingPath;
  };

  const handleRecordingComplete = async (taskId: string, duration: number, blob: Blob | null) => {
    if (!sessionId) return;
    if (blob) {
      await toeflApi.uploadSpeakingAudio(sessionId, taskId, duration, blob);
    } else {
      // Save duration placeholder if browser has no mic
      await toeflApi.saveAnswers(sessionId, { answers: { [taskId]: `[mic_sim_${duration}s]` } });
    }
  };

  const handleSectionComplete = async (answered: number, total: number) => {
    setLastSectionStats({ answered, total });
    if (sessionId) {
      await toeflApi
        .saveAnswers(sessionId, {
          answers,
          sentence_orders: sentenceOrders,
          writing_content: writingContent,
        })
        .catch(() => {});
      await toeflApi.completeSection(sessionId, currentSection).catch(() => {});
    }
    setPhase('section-complete');
  };

  const proceedAfterSectionComplete = async () => {
    const isLast = Boolean(selectedSection) || sectionIdx >= SECTION_ORDER.length - 1;
    if (isLast) {
      setPhase('calculating');
      if (sessionId) {
        const res = await toeflApi.getScore(sessionId);
        setScoreReport(res.data);
      }
      setPhase('complete');
      return;
    }

    const nextIdx = sectionIdx + 1;
    const nextSec = SECTION_ORDER[nextIdx];
    setSectionIdx(nextIdx);
    if (nextSec === 'writing' || nextSec === 'speaking') {
      setPhase('active');
    } else {
      setPhase('section-intro');
    }
  };

  const handleUpdateSelfRatings = async (ratings: Record<string, number>) => {
    if (!sessionId) return;
    const res = await toeflApi.rateSelf(sessionId, ratings);
    setScoreReport(res.data);
  };

  const cancelExamNow = () => {
    setShowCancelModal(false);
    setIsPaused(false);
    setPhase('idle');
    setSessionId(null);
  };

  /* ═══════════════ PHASE: IDLE (LANDING) ═══════════════ */
  if (phase === 'idle') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[#031f42] via-[#092c5c] to-[#021630] text-white flex flex-col">
        <nav className="max-w-6xl w-full mx-auto px-6 py-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#005bff] to-[#00e2c5] flex items-center justify-center shadow-lg">
              <ShieldCheck size={22} className="text-white" />
            </div>
            <div>
              <span className="font-extrabold text-lg tracking-tight">TOEFL iBT</span>
              <span className="ml-2 text-xs font-bold uppercase tracking-widest text-teal-300">
                2026 Simulator
              </span>
            </div>
          </div>
          <span className="text-xs text-blue-200 bg-white/10 px-3 py-1 rounded-full">
            Practice Test 1 · 1–6 Band Scale
          </span>
        </nav>

        <main className="flex-1 max-w-5xl w-full mx-auto px-6 py-8 flex flex-col justify-center">
          <div className="text-center max-w-2xl mx-auto mb-10">
            <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight leading-tight">
              TOEFL iBT Full Practice Test 1
            </h1>
            <p className="text-blue-100/80 mt-3 text-base leading-relaxed">
              Full 2026 adaptive simulation across Reading, Listening, Writing, and Speaking — with embedded audio, interactive modules, ETS timers, and instant CEFR 1.0–6.0 scoring.
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
            {[
              { label: 'Sections', val: '4' },
              { label: 'Questions & Tasks', val: '120' },
              { label: 'Total Duration', val: '~90 min' },
              { label: 'Scoring Scale', val: '1.0 – 6.0' },
            ].map((stat) => (
              <div
                key={stat.label}
                className="bg-white/10 backdrop-blur-md border border-white/15 rounded-2xl p-4 text-center"
              >
                <div className="text-2xl font-extrabold text-white">{stat.val}</div>
                <div className="text-xs text-blue-200 mt-0.5">{stat.label}</div>
              </div>
            ))}
          </div>

          {error && (
            <div className="max-w-xl mx-auto mb-6 bg-red-500/20 border border-red-400/50 text-red-100 px-4 py-3 rounded-xl text-sm text-center">
              {error}
            </div>
          )}

          <div className="text-center mb-10">
            <button
              type="button"
              onClick={() => startFlow(null)}
              className="inline-flex items-center gap-3 bg-gradient-to-r from-[#005bff] to-[#00d4b8] text-white font-extrabold text-lg px-10 py-4 rounded-2xl shadow-xl shadow-blue-600/30 hover:scale-[1.02] active:scale-[0.98] transition cursor-pointer"
            >
              <Play size={20} fill="currentColor" />
              Start Full Test
            </button>
          </div>

          {/* Individual Section Launchers */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              {
                key: 'reading' as SectionKey,
                name: '1. Reading',
                meta: '50q · 21m + 9m · Adaptive',
                desc: 'Complete the Words, Daily Life (Email, Text, Notice), Academic Passages',
                icon: <BookOpen size={18} className="text-cyan-300" />,
              },
              {
                key: 'listening' as SectionKey,
                name: '2. Listening',
                meta: '47q · 20s/30s · Adaptive',
                desc: 'Choose a Response, Conversations, Announcements, Academic Talks',
                icon: <Headphones size={18} className="text-teal-300" />,
              },
              {
                key: 'writing' as SectionKey,
                name: '3. Writing',
                meta: '12 tasks · 6m + 7m + 10m',
                desc: 'Build a Sentence, Write an Email, Academic Discussion',
                icon: <PenLine size={18} className="text-amber-300" />,
              },
              {
                key: 'speaking' as SectionKey,
                name: '4. Speaking',
                meta: '11 tasks · ~8 min',
                desc: 'Listen & Repeat (Scene), Take an Interview (4 prompts)',
                icon: <Mic size={18} className="text-purple-300" />,
              },
            ].map((s) => (
              <button
                key={s.key}
                type="button"
                onClick={() => startFlow(s.key)}
                className="text-left bg-white/5 hover:bg-white/10 border border-white/10 rounded-2xl p-4 transition cursor-pointer flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    {s.icon}
                    <span className="text-[11px] font-mono text-blue-200">{s.meta}</span>
                  </div>
                  <h3 className="font-bold text-base text-white">{s.name}</h3>
                  <p className="text-xs text-blue-100/70 mt-1 leading-relaxed">{s.desc}</p>
                </div>
                <span className="mt-3 text-xs font-semibold text-teal-300 inline-flex items-center gap-1">
                  Practice Section <ArrowRight size={12} />
                </span>
              </button>
            ))}
          </div>
        </main>
      </div>
    );
  }

  /* ═══════════════ PHASE: SYSTEM CHECK ═══════════════ */
  if (phase === 'system-check') {
    const needsAudio = !selectedSection || selectedSection === 'listening' || selectedSection === 'speaking';
    const needsMic = !selectedSection || selectedSection === 'speaking';
    return (
      <SystemCheck
        needsAudio={needsAudio}
        needsMic={needsMic}
        onPass={() => setPhase('instructions')}
        onCancel={() => setPhase('idle')}
      />
    );
  }

  /* ═══════════════ PHASE: INSTRUCTIONS ═══════════════ */
  if (phase === 'instructions') {
    return (
      <div className="min-h-screen bg-slate-100 flex items-center justify-center p-6">
        <div className="bg-white rounded-2xl shadow-xl border border-slate-200 max-w-2xl w-full p-8 space-y-6">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-[#005bff]">
              2026 Official Simulation Format
            </span>
            <h2 className="text-2xl font-bold text-[#031f42] mt-1">
              {selectedSection
                ? `${SECTION_NAMES[selectedSection]} Section Instructions`
                : 'TOEFL iBT Full-Length Test Instructions'}
            </h2>
          </div>

          {!selectedSection ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
              <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
                <div className="font-bold text-[#031f42]">1. Reading</div>
                <div className="text-xs text-slate-500 mt-1">
                  50 questions · Module 1 (21m) + Adaptive Module 2 (9m)
                </div>
              </div>
              <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
                <div className="font-bold text-[#031f42]">2. Listening</div>
                <div className="text-xs text-slate-500 mt-1">
                  47 questions · Module 1 (32q) + Adaptive Module 2 (15q) · 20s/30s per question
                </div>
              </div>
              <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
                <div className="font-bold text-[#031f42]">3. Writing</div>
                <div className="text-xs text-slate-500 mt-1">
                  12 tasks · Build a Sentence (6m), Email (7m), Academic Discussion (10m)
                </div>
              </div>
              <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
                <div className="font-bold text-[#031f42]">4. Speaking</div>
                <div className="text-xs text-slate-500 mt-1">
                  11 tasks · Listen &amp; Repeat (7 items) + Take an Interview (4 questions)
                </div>
              </div>
            </div>
          ) : (
            <p className="text-sm text-slate-600 leading-relaxed">
              You are about to begin the <strong>{SECTION_NAMES[selectedSection]}</strong> practice section. Follow the on-screen directions and timers closely.
            </p>
          )}

          <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-xs text-amber-900">
            <strong>Important:</strong> Once you complete a section or module, you cannot return to it. Press <kbd className="px-1.5 py-0.5 bg-white border rounded font-mono">Esc</kbd> at any time to pause.
          </div>

          <button
            type="button"
            onClick={beginExamFromInstructions}
            className="w-full py-3.5 rounded-xl bg-[#005bff] hover:bg-blue-600 text-white font-bold text-sm transition cursor-pointer"
          >
            Begin {selectedSection ? SECTION_NAMES[selectedSection] : 'Full Test'}
          </button>
        </div>
      </div>
    );
  }

  /* ═══════════════ PHASE: SECTION INTRO ═══════════════ */
  if (phase === 'section-intro') {
    return (
      <div className="min-h-screen bg-slate-100 flex items-center justify-center p-6">
        <div className="bg-white rounded-2xl shadow-xl border border-slate-200 max-w-xl w-full p-8 space-y-5">
          <h2 className="text-2xl font-bold text-[#031f42]">
            {SECTION_NAMES[currentSection]} Section
          </h2>
          <hr className="border-slate-200" />
          {currentSection === 'reading' && (
            <div className="space-y-3 text-sm text-slate-600">
              <p>
                This section has <strong>2 adaptive modules</strong> totaling <strong>50 questions</strong>:
              </p>
              <ul className="list-disc list-inside space-y-1 text-xs">
                <li><strong>Module 1 (Router):</strong> 35 questions · up to 21 minutes (2 Complete the Words, 4 Daily Life texts, 1 Academic Passage).</li>
                <li><strong>Module 2 (Adaptive):</strong> 15 questions · up to 9 minutes (1 Complete the Words, 1 Academic Passage).</li>
              </ul>
              <p className="text-xs text-slate-500">
                You may use Back and Review within each active module.
              </p>
            </div>
          )}

          {currentSection === 'listening' && (
            <div className="space-y-3 text-sm text-slate-600">
              <p>
                This section has <strong>2 adaptive modules</strong> totaling <strong>47 questions</strong>:
              </p>
              <ul className="list-disc list-inside space-y-1 text-xs">
                <li><strong>Module 1 (Router):</strong> 32 questions (12 Choose a Response, 3 Conversations, 3 Announcements, 2 Academic Talks).</li>
                <li><strong>Module 2 (Adaptive):</strong> 15 questions (5 Choose a Response, 2 Conversations, 1 Announcement, 1 Academic Talk).</li>
              </ul>
              <p className="text-xs text-slate-500">
                Each audio clip plays <strong>once</strong>. You cannot go back. Each question has a 20-second limit (30 seconds for Academic Talks) starting when the audio ends.
              </p>
            </div>
          )}

          <button
            type="button"
            onClick={() => setPhase('active')}
            className="w-full py-3.5 rounded-xl bg-[#005bff] hover:bg-blue-600 text-white font-bold text-sm transition cursor-pointer"
          >
            Continue
          </button>
        </div>
      </div>
    );
  }

  /* ═══════════════ PHASE: ACTIVE EXAM ═══════════════ */
  if (phase === 'active' && bundle) {
    return (
      <>
        {currentSection === 'reading' && (
          <ReadingView
            data={bundle.reading}
            answers={answers}
            onAnswerChange={handleAnswerChange}
            onRouteModule2={(latest) => handleRouteModule2('reading', latest)}
            onCompleteSection={handleSectionComplete}
            isPaused={isPaused}
            onPause={() => setIsPaused(true)}
            onCancel={() => setShowCancelModal(true)}
          />
        )}

        {currentSection === 'listening' && (
          <ListeningView
            data={bundle.listening}
            answers={answers}
            onAnswerChange={handleAnswerChange}
            onRouteModule2={(latest) => handleRouteModule2('listening', latest)}
            onCompleteSection={handleSectionComplete}
            isPaused={isPaused}
            onPause={() => setIsPaused(true)}
            onCancel={() => setShowCancelModal(true)}
          />
        )}

        {currentSection === 'writing' && (
          <WritingView
            data={bundle.writing}
            answers={answers}
            sentenceOrders={sentenceOrders}
            writingContent={writingContent}
            onBasChange={handleBasChange}
            onWritingChange={handleWritingChange}
            onCompleteSection={handleSectionComplete}
            isPaused={isPaused}
            onPause={() => setIsPaused(true)}
            onCancel={() => setShowCancelModal(true)}
          />
        )}

        {currentSection === 'speaking' && (
          <SpeakingView
            data={bundle.speaking}
            onRecordingComplete={handleRecordingComplete}
            onCompleteSection={handleSectionComplete}
            isPaused={isPaused}
            onPause={() => setIsPaused(true)}
            onCancel={() => setShowCancelModal(true)}
          />
        )}

        {/* Pause Overlay */}
        {isPaused && (
          <div className="fixed inset-0 bg-slate-950/90 backdrop-blur-md text-white flex flex-col items-center justify-center p-6 z-50">
            <PauseCircle size={56} className="text-cyan-400 mb-4" />
            <h2 className="text-3xl font-bold mb-2">Exam Paused</h2>
            <p className="text-slate-300 text-sm mb-8">Your active timer is paused.</p>
            <button
              type="button"
              onClick={() => setIsPaused(false)}
              className="px-8 py-3 rounded-xl bg-[#005bff] hover:bg-blue-600 text-white font-bold text-sm cursor-pointer"
            >
              Resume Exam
            </button>
          </div>
        )}

        {/* Cancel Exam Modal */}
        {showCancelModal && (
          <div className="fixed inset-0 bg-black/60 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 space-y-4">
              <h3 className="text-xl font-bold text-[#031f42]">Cancel Exam?</h3>
              <p className="text-sm text-slate-600">
                Your current progress will be abandoned and you will return to the home screen.
              </p>
              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCancelModal(false)}
                  className="px-4 py-2 rounded-lg border border-slate-200 text-sm font-semibold text-slate-600 cursor-pointer"
                >
                  Continue Exam
                </button>
                <button
                  type="button"
                  onClick={cancelExamNow}
                  className="px-4 py-2 rounded-lg bg-red-600 hover:bg-red-700 text-white text-sm font-bold cursor-pointer"
                >
                  Yes, Quit
                </button>
              </div>
            </div>
          </div>
        )}
      </>
    );
  }

  /* ═══════════════ PHASE: SECTION COMPLETE ═══════════════ */
  if (phase === 'section-complete') {
    const isLast = Boolean(selectedSection) || sectionIdx >= SECTION_ORDER.length - 1;
    const nextSec = !isLast ? SECTION_NAMES[SECTION_ORDER[sectionIdx + 1]] : null;
    return (
      <div className="min-h-screen bg-slate-100 flex items-center justify-center p-6">
        <div className="bg-white rounded-2xl shadow-xl border border-slate-200 max-w-lg w-full p-8 text-center space-y-5">
          <CheckCircle2 size={54} className="text-emerald-500 mx-auto" />
          <h2 className="text-2xl font-bold text-[#031f42]">
            {SECTION_NAMES[currentSection]} Section Complete
          </h2>
          <p className="text-sm text-slate-600">
            You completed {lastSectionStats.answered} of {lastSectionStats.total} items in this section.
          </p>
          {nextSec && (
            <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-sm text-slate-600">
              Next section: <strong className="text-[#031f42]">{nextSec}</strong>
              <p className="text-xs text-slate-400 mt-1">
                You cannot return to the {SECTION_NAMES[currentSection]} section.
              </p>
            </div>
          )}
          <button
            type="button"
            onClick={proceedAfterSectionComplete}
            className="w-full py-3.5 rounded-xl bg-[#005bff] hover:bg-blue-600 text-white font-bold text-sm transition cursor-pointer"
          >
            {isLast ? 'Submit Test & View Results' : `Continue to ${nextSec}`}
          </button>
        </div>
      </div>
    );
  }

  /* ═══════════════ PHASE: CALCULATING ═══════════════ */
  if (phase === 'calculating') {
    return (
      <div className="min-h-screen bg-[#031f42] text-white flex flex-col items-center justify-center gap-4">
        <div className="w-12 h-12 border-4 border-teal-400 border-t-transparent rounded-full animate-spin" />
        <h2 className="text-2xl font-bold">Calculating Your TOEFL Band Scores...</h2>
        <p className="text-sm text-blue-200">Applying ETS 2026 conversion curves</p>
      </div>
    );
  }

  /* ═══════════════ PHASE: RESULTS ═══════════════ */
  if (phase === 'complete' && scoreReport) {
    return (
      <ResultsView
        report={scoreReport}
        onUpdateSelfRatings={handleUpdateSelfRatings}
        onRestart={() => setPhase('idle')}
      />
    );
  }

  return null;
};

export default App;
