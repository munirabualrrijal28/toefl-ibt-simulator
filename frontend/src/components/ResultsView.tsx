import React, { useState } from 'react';
import { BookOpen, CheckCircle2, Headphones, Mic, PenLine, RotateCcw, Trophy, XCircle } from 'lucide-react';
import type { ScoreReport, SectionKey } from '../types/toefl';

interface ResultsViewProps {
  report: ScoreReport;
  onUpdateSelfRatings: (ratings: Record<string, number>) => Promise<void>;
  onRestart: () => void;
}

const ResultsView: React.FC<ResultsViewProps> = ({ report, onUpdateSelfRatings, onRestart }) => {
  const defaultTab: SectionKey = report.selected_section || 'reading';
  const [activeTab, setActiveTab] = useState<SectionKey>(defaultTab);
  const [savingRating, setSavingRating] = useState(false);

  const visibleSections: SectionKey[] = report.selected_section
    ? [report.selected_section]
    : ['reading', 'listening', 'writing', 'speaking'];

  const handleRate = async (taskId: string, score: number) => {
    setSavingRating(true);
    try {
      await onUpdateSelfRatings({ [taskId]: score });
    } finally {
      setSavingRating(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100 pb-16">
      {/* Top Hero */}
      <div className="bg-gradient-to-br from-[#031f42] via-[#0b396d] to-[#005bff] text-white py-10 px-6 shadow-lg">
        <div className="max-w-5xl mx-auto">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div>
              <div className="inline-flex items-center gap-2 bg-white/10 px-3 py-1 rounded-full text-xs font-semibold uppercase tracking-wider text-cyan-200 mb-3">
                <Trophy size={14} /> TOEFL iBT 2026 Score Report
              </div>
              <h1 className="text-3xl font-extrabold tracking-tight">
                {report.selected_section
                  ? `${report.selected_section.toUpperCase()} Practice Results`
                  : 'Full-Length Test Complete'}
              </h1>
              <p className="text-blue-100 text-sm mt-1">
                Scored on the official 1.0–6.0 CEFR-aligned band scale
              </p>
            </div>

            <div className="flex items-center gap-6 bg-white/10 backdrop-blur-md border border-white/20 rounded-2xl px-7 py-4">
              <div className="text-center">
                <span className="block text-[11px] uppercase tracking-wider text-cyan-200 font-semibold">
                  Overall Band
                </span>
                <span className="text-5xl font-black text-white">
                  {report.overallBand.toFixed(1)}
                </span>
              </div>
              <div className="h-12 w-px bg-white/20" />
              <div className="text-center">
                <span className="block text-[11px] uppercase tracking-wider text-cyan-200 font-semibold">
                  CEFR Level
                </span>
                <span className="text-3xl font-extrabold text-teal-300">{report.cefrLevel}</span>
              </div>
              {!report.selected_section && (
                <>
                  <div className="h-12 w-px bg-white/20" />
                  <div className="text-center">
                    <span className="block text-[11px] uppercase tracking-wider text-cyan-200 font-semibold">
                      Scaled (0–120)
                    </span>
                    <span className="text-3xl font-extrabold text-white">{report.totalScaled}</span>
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Section Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-8">
            {visibleSections.includes('reading') && (
              <div className="bg-white/10 border border-white/15 rounded-xl p-4">
                <div className="flex items-center justify-between text-xs text-cyan-200 font-semibold uppercase">
                  <span className="flex items-center gap-1.5"><BookOpen size={14} /> Reading</span>
                  <span>{report.reading.cefr}</span>
                </div>
                <div className="text-3xl font-black mt-2">{report.reading.band.toFixed(1)}</div>
                <div className="text-xs text-blue-100 mt-1">
                  Raw: {report.reading.raw}/{report.reading.total} · Scaled: {report.reading.scaled}/30
                </div>
                <div className="mt-2 inline-block text-[11px] bg-white/15 px-2 py-0.5 rounded-full">
                  M2 Route: {report.reading.routingPath === 'hard' ? 'Hard Module' : 'Standard Module'} ({Math.round(report.reading.module1Pct * 100)}% on M1)
                </div>
              </div>
            )}

            {visibleSections.includes('listening') && (
              <div className="bg-white/10 border border-white/15 rounded-xl p-4">
                <div className="flex items-center justify-between text-xs text-cyan-200 font-semibold uppercase">
                  <span className="flex items-center gap-1.5"><Headphones size={14} /> Listening</span>
                  <span>{report.listening.cefr}</span>
                </div>
                <div className="text-3xl font-black mt-2">{report.listening.band.toFixed(1)}</div>
                <div className="text-xs text-blue-100 mt-1">
                  Raw: {report.listening.raw}/{report.listening.total} · Scaled: {report.listening.scaled}/30
                </div>
                <div className="mt-2 inline-block text-[11px] bg-white/15 px-2 py-0.5 rounded-full">
                  M2 Route: {report.listening.routingPath === 'hard' ? 'Hard Module' : 'Standard Module'} ({Math.round(report.listening.module1Pct * 100)}% on M1)
                </div>
              </div>
            )}

            {visibleSections.includes('writing') && (
              <div className="bg-white/10 border border-white/15 rounded-xl p-4">
                <div className="flex items-center justify-between text-xs text-cyan-200 font-semibold uppercase">
                  <span className="flex items-center gap-1.5"><PenLine size={14} /> Writing</span>
                  <span>{report.writing.cefr}</span>
                </div>
                <div className="text-3xl font-black mt-2">{report.writing.band.toFixed(1)}</div>
                <div className="text-xs text-blue-100 mt-1">
                  BAS: {report.writing.buildSentence.correct}/{report.writing.buildSentence.total} · Scaled: {report.writing.scaled}/30
                </div>
                <div className="mt-2 inline-block text-[11px] bg-white/15 px-2 py-0.5 rounded-full">
                  Avg Task: {report.writing.averageTaskScore}/5.0
                </div>
              </div>
            )}

            {visibleSections.includes('speaking') && (
              <div className="bg-white/10 border border-white/15 rounded-xl p-4">
                <div className="flex items-center justify-between text-xs text-cyan-200 font-semibold uppercase">
                  <span className="flex items-center gap-1.5"><Mic size={14} /> Speaking</span>
                  <span>{report.speaking.cefr}</span>
                </div>
                <div className="text-3xl font-black mt-2">{report.speaking.band.toFixed(1)}</div>
                <div className="text-xs text-blue-100 mt-1">
                  Tasks: {report.speaking.tasks.length} · Scaled: {report.speaking.scaled}/30
                </div>
                <div className="mt-2 inline-block text-[11px] bg-white/15 px-2 py-0.5 rounded-full">
                  Avg Task: {report.speaking.averageTaskScore}/5.0
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Review Tabs */}
      <div className="max-w-5xl mx-auto px-6 mt-8">
        <div className="flex items-center justify-between flex-wrap gap-4 mb-6">
          <div className="flex gap-2 bg-white p-1.5 rounded-xl border border-slate-200 shadow-xs">
            {visibleSections.map((sec) => (
              <button
                key={sec}
                type="button"
                onClick={() => setActiveTab(sec)}
                className={`px-4 py-2 rounded-lg text-xs font-bold uppercase tracking-wider transition cursor-pointer ${
                  activeTab === sec
                    ? 'bg-[#031f42] text-white'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                {sec}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={onRestart}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white border border-slate-300 text-slate-700 text-xs font-bold hover:bg-slate-50 shadow-xs cursor-pointer"
          >
            <RotateCcw size={14} /> Take Another Test
          </button>
        </div>

        {/* READING TAB */}
        {activeTab === 'reading' && (
          <div className="space-y-3">
            {report.reading.perQuestion.map((q, idx) => (
              <div
                key={q.id}
                className="bg-white rounded-xl border border-slate-200 p-4 flex items-start gap-3.5 shadow-xs"
              >
                {q.correct ? (
                  <CheckCircle2 size={20} className="text-emerald-500 shrink-0 mt-0.5" />
                ) : (
                  <XCircle size={20} className="text-red-500 shrink-0 mt-0.5" />
                )}
                <div className="flex-1 text-sm">
                  <div className="flex items-center gap-2 text-xs text-slate-400 mb-1">
                    <span className="font-bold text-slate-600">Q{idx + 1}</span>
                    <span>· Module {q.module}</span>
                    <span>· {q.taskType.replace(/_/g, ' ')}</span>
                    {q.contextTitle && <span>· {q.contextTitle}</span>}
                  </div>
                  <p className="font-semibold text-slate-800">{q.prompt}</p>
                  <div className="mt-2 flex flex-wrap gap-4 text-xs">
                    <span>
                      Your answer:{' '}
                      <strong className={q.correct ? 'text-emerald-600' : 'text-red-600'}>
                        {q.userAnswer || '(unanswered)'}
                      </strong>
                    </span>
                    {!q.correct && (
                      <span>
                        Correct:{' '}
                        <strong className="text-emerald-700">{q.correctAnswer}</strong>
                      </span>
                    )}
                  </div>
                  {q.explanation && (
                    <p className="mt-1.5 text-xs text-slate-500">{q.explanation}</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* LISTENING TAB */}
        {activeTab === 'listening' && (
          <div className="space-y-3">
            {report.listening.perQuestion.map((q, idx) => (
              <div
                key={q.id}
                className="bg-white rounded-xl border border-slate-200 p-4 flex items-start gap-3.5 shadow-xs"
              >
                {q.correct ? (
                  <CheckCircle2 size={20} className="text-emerald-500 shrink-0 mt-0.5" />
                ) : (
                  <XCircle size={20} className="text-red-500 shrink-0 mt-0.5" />
                )}
                <div className="flex-1 text-sm">
                  <div className="flex items-center gap-2 text-xs text-slate-400 mb-1">
                    <span className="font-bold text-slate-600">Q{idx + 1}</span>
                    <span>· Module {q.module}</span>
                    <span>· {q.taskType.replace(/_/g, ' ')}</span>
                  </div>
                  <p className="font-semibold text-slate-800">{q.prompt}</p>
                  <div className="mt-2 flex flex-wrap gap-4 text-xs">
                    <span>
                      Your answer:{' '}
                      <strong className={q.correct ? 'text-emerald-600' : 'text-red-600'}>
                        {q.userAnswer || '(unanswered)'}
                      </strong>
                    </span>
                    {!q.correct && (
                      <span>
                        Correct:{' '}
                        <strong className="text-emerald-700">{q.correctAnswer}</strong>
                      </span>
                    )}
                  </div>
                  {q.explanation && (
                    <p className="mt-1.5 text-xs text-slate-500">{q.explanation}</p>
                  )}
                  {q.transcript && (
                    <details className="mt-2 text-xs text-slate-500 bg-slate-50 rounded-lg p-2.5 border border-slate-200">
                      <summary className="cursor-pointer font-semibold text-slate-600">
                        View Audio Transcript
                      </summary>
                      <p className="mt-1.5 whitespace-pre-line leading-relaxed">{q.transcript}</p>
                    </details>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* WRITING TAB */}
        {activeTab === 'writing' && (
          <div className="space-y-6">
            <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-3">
              <h3 className="font-bold text-[#031f42]">
                Module 1: Build a Sentence ({report.writing.buildSentence.correct}/
                {report.writing.buildSentence.total})
              </h3>
              <div className="divide-y divide-slate-100">
                {report.writing.buildSentence.items.map((b, idx) => (
                  <div key={b.id} className="py-3 flex items-start gap-3 text-sm">
                    {b.correct ? (
                      <CheckCircle2 size={18} className="text-emerald-500 shrink-0 mt-0.5" />
                    ) : (
                      <XCircle size={18} className="text-red-500 shrink-0 mt-0.5" />
                    )}
                    <div>
                      <p className="text-xs text-slate-400">
                        Item {idx + 1} — Prompt: &ldquo;{b.speakerLine}&rdquo;
                      </p>
                      <p className="text-xs mt-1">
                        Your arrangement:{' '}
                        <strong className={b.correct ? 'text-emerald-700' : 'text-red-600'}>
                          {b.answerPrefix ? `${b.answerPrefix} ` : ''}
                          {b.userAnswer}
                          {b.answerSuffix}
                        </strong>
                      </p>
                      {!b.correct && (
                        <p className="text-xs text-emerald-700 mt-0.5">
                          Expected: <strong>{b.correctAnswer}</strong>
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {report.writing.tasks.map((t) => (
              <div
                key={t.id}
                className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-3"
              >
                <div className="flex items-center justify-between flex-wrap gap-2">
                  <h3 className="font-bold text-[#031f42]">{t.title}</h3>
                  <span className="text-xs font-semibold text-slate-500">
                    {t.wordCount} words · Score: {t.score}/5.0 ({t.isSelfRated ? 'Self-rated' : 'Estimated'})
                  </span>
                </div>
                <p className="text-xs text-slate-500 bg-slate-50 p-3 rounded-lg border border-slate-200">
                  {t.prompt}
                </p>
                <div className="bg-blue-50/40 border border-blue-100 rounded-lg p-4 text-sm text-slate-800 whitespace-pre-line">
                  {t.response || '(No response written)'}
                </div>
                <div className="pt-2 border-t border-slate-100">
                  <p className="text-xs font-semibold text-slate-600 mb-2">
                    Self-rate against official ETS 0–5 rubric (updates Writing &amp; Overall Band):
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {[0, 1, 2, 3, 4, 5].map((n) => (
                      <button
                        key={n}
                        type="button"
                        disabled={savingRating}
                        onClick={() => handleRate(t.id, n)}
                        title={t.rubric[String(n)] || ''}
                        className={`px-3 py-1.5 rounded-lg text-xs font-bold border cursor-pointer ${
                          Math.round(t.score) === n
                            ? 'bg-[#005bff] text-white border-[#005bff]'
                            : 'bg-white text-slate-700 border-slate-300 hover:bg-slate-50'
                        }`}
                      >
                        {n} / 5
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* SPEAKING TAB */}
        {activeTab === 'speaking' && (
          <div className="space-y-4">
            {report.speaking.tasks.map((t) => (
              <div
                key={t.id}
                className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-3"
              >
                <div className="flex items-center justify-between flex-wrap gap-2">
                  <h3 className="font-bold text-[#031f42]">{t.title}</h3>
                  <span className="text-xs font-semibold text-slate-500">
                    Duration: {t.duration}s · Score: {t.score}/5.0 ({t.isSelfRated ? 'Self-rated' : 'Estimated'})
                  </span>
                </div>
                <p className="text-sm text-slate-700 bg-slate-50 p-3 rounded-lg border border-slate-200">
                  {t.prompt}
                </p>
                {t.audioUrl ? (
                  <audio controls src={t.audioUrl} className="w-full h-10" />
                ) : (
                  <p className="text-xs text-slate-400 italic">No microphone audio captured for this task.</p>
                )}
                <div className="flex items-center gap-2 flex-wrap pt-1">
                  <span className="text-xs font-semibold text-slate-500 mr-1">Rate (0–5):</span>
                  {[0, 1, 2, 3, 4, 5].map((n) => (
                    <button
                      key={n}
                      type="button"
                      disabled={savingRating}
                      onClick={() => handleRate(t.id, n)}
                      className={`px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer ${
                        Math.round(t.score) === n
                          ? 'bg-[#005bff] text-white border-[#005bff]'
                          : 'bg-white text-slate-700 border-slate-300 hover:bg-slate-50'
                      }`}
                    >
                      {n}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ResultsView;
