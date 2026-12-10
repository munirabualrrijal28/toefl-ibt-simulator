import React, { useEffect, useMemo, useRef, useState } from 'react';
import Toolbar from './Toolbar';
import type {
  AcademicPassageItem,
  CompleteTheWordsItem,
  McqQuestion,
  ReadDailyLifeItem,
  ReadingSectionData,
} from '../types/toefl';

interface ReadingViewProps {
  data: ReadingSectionData;
  answers: Record<string, string>;
  onAnswerChange: (questionId: string, value: string) => void;
  onRouteModule2: (answers: Record<string, string>) => Promise<'hard' | 'easy'>;
  onCompleteSection: (answeredCount: number, totalCount: number) => void;
  isPaused: boolean;
  onPause: () => void;
  onCancel: () => void;
}

type ReadingFlatItem =
  | { kind: 'ctw'; item: CompleteTheWordsItem; questionIds: string[] }
  | { kind: 'daily_life'; item: ReadDailyLifeItem; questionIds: string[] }
  | { kind: 'academic'; item: AcademicPassageItem; questionIds: string[] };

const ReadingView: React.FC<ReadingViewProps> = ({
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

  const [itemIdx, setItemIdx] = useState(0);
  const [qIdx, setQIdx] = useState(0);
  const [seenIds, setSeenIds] = useState<Record<string, boolean>>({});
  const [showTimeRemaining, setShowTimeRemaining] = useState(false);
  const [showEndOfModule, setShowEndOfModule] = useState(false);
  const [moduleTimeUp, setModuleTimeUp] = useState(false);
  const [showReview, setShowReview] = useState(false);

  const m1Time = data.moduleTimeLimits?.[0] ?? 1260;
  const m2Time = data.moduleTimeLimits?.[1] ?? 540;
  const [timeLeft, setTimeLeft] = useState<number>(m1Time);
  const ctwInputRefs = useRef<Record<string, HTMLInputElement | null>>({});

  // Build flat items for active module
  const moduleItems: ReadingFlatItem[] = useMemo(() => {
    const mod =
      moduleNo === 1
        ? data
        : routingPath === 'hard'
        ? data.module2Hard
        : data.module2Easy;
    const list: ReadingFlatItem[] = [];
    for (const ctw of mod.completeTheWords || []) {
      list.push({
        kind: 'ctw',
        item: ctw,
        questionIds: (ctw.words || []).map((w) => w.id),
      });
    }
    for (const dl of mod.dailyLife || []) {
      list.push({
        kind: 'daily_life',
        item: dl,
        questionIds: (dl.questions || []).map((q) => q.id),
      });
    }
    for (const ap of mod.academicPassages || []) {
      list.push({
        kind: 'academic',
        item: ap,
        questionIds: (ap.questions || []).map((q) => q.id),
      });
    }
    return list;
  }, [data, moduleNo, routingPath]);

  const allModuleQuestionIds = useMemo(
    () => moduleItems.flatMap((it) => it.questionIds),
    [moduleItems]
  );

  const currentItem = moduleItems[itemIdx];

  const linearIndex = useMemo(() => {
    let idx = 0;
    for (let i = 0; i < itemIdx && i < moduleItems.length; i++) {
      idx += moduleItems[i].questionIds.length;
    }
    return idx + qIdx;
  }, [moduleItems, itemIdx, qIdx]);

  // Mark current question(s) as seen
  useEffect(() => {
    if (!currentItem || showTimeRemaining || showEndOfModule) return;
    if (currentItem.kind === 'ctw') {
      setSeenIds((prev) => {
        const next = { ...prev };
        let changed = false;
        for (const id of currentItem.questionIds) {
          if (!next[id]) {
            next[id] = true;
            changed = true;
          }
        }
        return changed ? next : prev;
      });
    } else {
      const qid = currentItem.questionIds[qIdx];
      if (qid && !seenIds[qid]) {
        setSeenIds((prev) => ({ ...prev, [qid]: true }));
      }
    }
  }, [currentItem, qIdx, showTimeRemaining, showEndOfModule, seenIds]);

  // Module countdown clock
  useEffect(() => {
    if (isPaused || showEndOfModule || routingLoading) return;
    const id = setInterval(() => {
      setTimeLeft((t) => {
        if (t <= 1) {
          clearInterval(id);
          setModuleTimeUp(true);
          setShowReview(false);
          setShowTimeRemaining(false);
          setShowEndOfModule(true);
          return 0;
        }
        return t - 1;
      });
    }, 1000);
    return () => clearInterval(id);
  }, [isPaused, showEndOfModule, routingLoading, moduleNo]);

  // Count answered across both modules
  const countAnsweredIn = (ids: string[]) =>
    ids.filter((id) => Boolean(answers[id] && answers[id].trim() !== '')).length;

  const totalSectionQuestions = useMemo(() => {
    const m1Count =
      (data.completeTheWords || []).reduce((s, c) => s + c.words.length, 0) +
      (data.dailyLife || []).reduce((s, d) => s + d.questions.length, 0) +
      (data.academicPassages || []).reduce((s, a) => s + a.questions.length, 0);
    const m2 = routingPath === 'hard' ? data.module2Hard : data.module2Easy;
    const m2Count =
      (m2.completeTheWords || []).reduce((s, c) => s + c.words.length, 0) +
      (m2.dailyLife || []).reduce((s, d) => s + d.questions.length, 0) +
      (m2.academicPassages || []).reduce((s, a) => s + a.questions.length, 0);
    return m1Count + m2Count;
  }, [data, routingPath]);

  const handleNext = async () => {
    if (showEndOfModule) {
      if (moduleNo === 1) {
        setRoutingLoading(true);
        try {
          const path = await onRouteModule2(answers);
          setRoutingPath(path);
        } catch {
          setRoutingPath('easy');
        } finally {
          setRoutingLoading(false);
        }
        setShowEndOfModule(false);
        setShowTimeRemaining(false);
        setModuleTimeUp(false);
        setModuleNo(2);
        setItemIdx(0);
        setQIdx(0);
        setTimeLeft(m2Time);
        return;
      }
      const totalAnswered = Object.keys(answers).filter(
        (k) => k.startsWith('r1-') && answers[k]?.trim()
      ).length;
      onCompleteSection(totalAnswered, totalSectionQuestions);
      return;
    }

    if (showTimeRemaining) {
      setShowTimeRemaining(false);
      setShowEndOfModule(true);
      return;
    }

    if (!currentItem) return;

    if (currentItem.kind === 'ctw') {
      if (itemIdx < moduleItems.length - 1) {
        setItemIdx((i) => i + 1);
        setQIdx(0);
      } else {
        setShowTimeRemaining(true);
      }
      return;
    }

    if (qIdx < currentItem.questionIds.length - 1) {
      setQIdx((q) => q + 1);
      return;
    }

    if (itemIdx < moduleItems.length - 1) {
      setItemIdx((i) => i + 1);
      setQIdx(0);
      return;
    }

    setShowTimeRemaining(true);
  };

  const handleBack = () => {
    if (moduleTimeUp) return;
    if (showEndOfModule) {
      setShowEndOfModule(false);
      setShowTimeRemaining(true);
      return;
    }
    if (showTimeRemaining) {
      setShowTimeRemaining(false);
      const lastIdx = moduleItems.length - 1;
      setItemIdx(lastIdx);
      const last = moduleItems[lastIdx];
      setQIdx(last.kind === 'ctw' ? 0 : last.questionIds.length - 1);
      return;
    }
    if (currentItem?.kind !== 'ctw' && qIdx > 0) {
      setQIdx((q) => q - 1);
      return;
    }
    if (itemIdx > 0) {
      const prevIdx = itemIdx - 1;
      const prev = moduleItems[prevIdx];
      setItemIdx(prevIdx);
      setQIdx(prev.kind === 'ctw' ? 0 : prev.questionIds.length - 1);
    }
  };

  const jumpToLinear = (targetLinear: number) => {
    if (moduleTimeUp) return;
    let rem = targetLinear;
    for (let i = 0; i < moduleItems.length; i++) {
      const len = moduleItems[i].questionIds.length;
      if (rem < len) {
        setShowTimeRemaining(false);
        setShowEndOfModule(false);
        setItemIdx(i);
        setQIdx(moduleItems[i].kind === 'ctw' ? 0 : rem);
        setShowReview(false);
        return;
      }
      rem -= len;
    }
  };

  const rangeText = useMemo(() => {
    const total = allModuleQuestionIds.length;
    if (showTimeRemaining || showEndOfModule) {
      return `Questions ${total} of ${total} · Module ${moduleNo}`;
    }
    if (currentItem?.kind === 'ctw') {
      const start = linearIndex - qIdx + 1;
      const end = start + currentItem.item.words.length - 1;
      return `Questions ${start}–${end} of ${total} · Module ${moduleNo}`;
    }
    return `Question ${linearIndex + 1} of ${total} · Module ${moduleNo}`;
  }, [allModuleQuestionIds.length, currentItem, linearIndex, qIdx, moduleNo, showTimeRemaining, showEndOfModule]);

  const isFirstPage =
    moduleTimeUp || (itemIdx === 0 && qIdx === 0 && !showTimeRemaining && !showEndOfModule);

  const renderCtwParagraph = (ctw: CompleteTheWordsItem) => {
    const segments = ctw.paragraph.split(/([A-Za-z]*_{2,})/g);
    let gapCursor = 0;

    return (
      <p className="text-[17px] leading-[2.45] text-slate-800 font-serif">
        {segments.map((seg, i) => {
          const match = /^([A-Za-z]*)(_{2,})$/.exec(seg);
          if (!match) return <span key={i}>{seg}</span>;

          const word = ctw.words[gapCursor];
          const myGapIndex = gapCursor;
          gapCursor++;
          if (!word) return <span key={i}>{seg}</span>;

          const val = answers[word.id] || '';
          const len = word.answerLength;
          return (
            <span
              key={word.id}
              className="inline-flex items-baseline whitespace-nowrap mx-0.5 align-baseline"
            >
              <span className="font-serif text-slate-900">{match[1] || word.displayText}</span>
              <span className="relative inline-block ml-[1px]">
                <input
                  ref={(el) => {
                    ctwInputRefs.current[word.id] = el;
                  }}
                  type="text"
                  maxLength={len}
                  value={val}
                  aria-label={`Blank ${myGapIndex + 1} for ${word.displayText}`}
                  onChange={(e) => {
                    const clean = e.target.value.replace(/[^A-Za-z]/g, '').slice(0, len);
                    onAnswerChange(word.id, clean);
                    if (clean.length === len && myGapIndex + 1 < ctw.words.length) {
                      const nextWord = ctw.words[myGapIndex + 1];
                      ctwInputRefs.current[nextWord.id]?.focus();
                    }
                  }}
                  onKeyDown={(e) => {
                    if (e.key === 'Backspace' && !val && myGapIndex > 0) {
                      const prevWord = ctw.words[myGapIndex - 1];
                      ctwInputRefs.current[prevWord.id]?.focus();
                    }
                  }}
                  style={{ width: `${len * 1.15 + 0.5}ch` }}
                  className="font-mono text-[15px] font-semibold text-[#005bff] bg-blue-50/70 border-b-2 border-slate-500 focus:border-[#005bff] focus:bg-blue-100/70 outline-none px-1 py-0.5 text-center rounded-t tracking-widest transition"
                  placeholder={'_'.repeat(len)}
                />
              </span>
            </span>
          );
        })}
      </p>
    );
  };

  const renderMcqRight = (q: McqQuestion) => {
    const selected = answers[q.id];
    return (
      <div className="flex-1 bg-white p-6 lg:p-8 overflow-y-auto">
        <p className="text-base lg:text-lg font-bold text-slate-900 leading-relaxed mb-5">
          {q.stem}
        </p>
        <div className="space-y-3">
          {q.options.map((opt, idx) => {
            const isSel = selected === opt.id;
            return (
              <button
                key={opt.id}
                type="button"
                onClick={() => onAnswerChange(q.id, opt.id)}
                className={`w-full text-left p-4 rounded-xl border-2 flex items-start gap-3.5 transition cursor-pointer ${
                  isSel
                    ? 'border-[#005bff] bg-blue-50/70 shadow-sm'
                    : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                }`}
              >
                <span
                  className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold shrink-0 mt-0.5 ${
                    isSel ? 'bg-[#005bff] text-white' : 'bg-slate-100 text-slate-600'
                  }`}
                >
                  {String.fromCharCode(65 + idx)}
                </span>
                <span className="text-sm lg:text-[15px] text-slate-800 font-medium leading-snug">
                  {opt.text}
                </span>
              </button>
            );
          })}
        </div>
      </div>
    );
  };

  const renderPassageWithHighlight = (text: string, highlight?: string | null) => {
    const paras = text.split('\n\n');
    return paras.map((p, idx) => {
      if (highlight && p.includes(highlight)) {
        const parts = p.split(highlight);
        return (
          <p key={idx} className="mb-4 text-[15px] leading-[1.85] text-slate-700 font-serif">
            {parts[0]}
            <mark className="bg-amber-200/80 text-slate-900 px-1 rounded">{highlight}</mark>
            {parts.slice(1).join(highlight)}
          </p>
        );
      }
      return (
        <p key={idx} className="mb-4 text-[15px] leading-[1.85] text-slate-700 font-serif">
          {p}
        </p>
      );
    });
  };

  return (
    <div className="h-screen flex flex-col bg-slate-100 overflow-hidden">
      <Toolbar
        sectionLabel="READING"
        rangeText={rangeText}
        timeSeconds={timeLeft}
        isTimeLow={timeLeft > 0 && timeLeft <= 180}
        showReview={!moduleTimeUp}
        onOpenReview={() => setShowReview(true)}
        showBack
        backDisabled={isFirstPage}
        onBack={handleBack}
        showNext
        nextDisabled={routingLoading}
        nextLabel={showTimeRemaining || showEndOfModule ? 'Continue' : 'Next'}
        onNext={handleNext}
        onPause={onPause}
        onCancel={onCancel}
      />

      {/* Body */}
      <div className="flex-1 flex overflow-hidden">
        {routingLoading && (
          <div className="flex-1 flex flex-col items-center justify-center bg-white gap-3">
            <div className="w-10 h-10 border-4 border-[#005bff] border-t-transparent rounded-full animate-spin" />
            <p className="text-sm font-semibold text-slate-600">
              Routing Module 2 difficulty based on Module 1 performance...
            </p>
          </div>
        )}

        {!routingLoading && showTimeRemaining && !showEndOfModule && (
          <div className="flex-1 bg-white flex items-center justify-center p-8 overflow-y-auto">
            <div className="max-w-xl w-full space-y-4">
              <h2 className="text-2xl font-bold text-[#031f42]">Time Remaining</h2>
              <hr className="border-slate-200" />
              <p className="text-slate-600 leading-relaxed">
                You have seen all the questions in Module {moduleNo} of the Reading section. As long as there is time remaining, you can use <strong>Back</strong> or <strong>Review</strong> to check your work. Once you leave this module, you will not be able to return.
              </p>
              <p className="text-slate-600">
                Select <strong>Continue</strong> to leave Module {moduleNo}.
              </p>
            </div>
          </div>
        )}

        {!routingLoading && showEndOfModule && (
          <div className="flex-1 bg-white flex items-center justify-center p-8 overflow-y-auto">
            <div className="max-w-xl w-full space-y-4">
              <h2 className="text-2xl font-bold text-[#031f42]">End of Module {moduleNo}</h2>
              <hr className="border-slate-200" />
              {moduleNo === 1 ? (
                <p className="text-slate-600 leading-relaxed">
                  Module 1 of the Reading section is complete. Select <strong>Continue</strong> in the top toolbar to proceed to Module 2 (9 minutes).
                </p>
              ) : (
                <p className="text-slate-600 leading-relaxed">
                  Thank you for completing the Reading section. Select <strong>Continue</strong> to proceed.
                </p>
              )}
            </div>
          </div>
        )}

        {!routingLoading && !showTimeRemaining && !showEndOfModule && currentItem?.kind === 'ctw' && (
          <div className="flex-1 bg-slate-50 overflow-y-auto p-6 lg:p-10 flex justify-center">
            <div className="max-w-4xl w-full">
              <h3 className="text-lg font-bold text-[#031f42] mb-4">
                Fill in the missing letters in the paragraph.
              </h3>
              <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-7 lg:p-9">
                {renderCtwParagraph(currentItem.item)}
              </div>
              <p className="text-xs text-slate-400 mt-3">
                Tip: Type only the missing letters for each blank. Filling a box automatically advances to the next blank.
              </p>
            </div>
          </div>
        )}

        {!routingLoading &&
          !showTimeRemaining &&
          !showEndOfModule &&
          currentItem?.kind === 'daily_life' && (
            <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
              {/* Left stimulus */}
              <div className="lg:w-1/2 bg-slate-50 border-b lg:border-b-0 lg:border-r border-slate-200 p-6 lg:p-8 overflow-y-auto">
                {currentItem.item.textType === 'email' && (
                  <div>
                    <h3 className="text-base font-bold text-[#031f42] mb-3">Read an email.</h3>
                    <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
                      <div className="bg-slate-100/80 border-b border-slate-200 p-4 space-y-1 text-xs">
                        <div>
                          <span className="font-bold text-slate-500 w-16 inline-block">To:</span>
                          <span className="text-slate-800">{currentItem.item.to}</span>
                        </div>
                        <div>
                          <span className="font-bold text-slate-500 w-16 inline-block">From:</span>
                          <span className="text-slate-800">{currentItem.item.from}</span>
                        </div>
                        <div>
                          <span className="font-bold text-slate-500 w-16 inline-block">Date:</span>
                          <span className="text-slate-800">{currentItem.item.date}</span>
                        </div>
                        <div>
                          <span className="font-bold text-slate-500 w-16 inline-block">Subject:</span>
                          <span className="font-semibold text-slate-900">{currentItem.item.subject}</span>
                        </div>
                      </div>
                      <div className="p-5 text-sm text-slate-700 leading-relaxed whitespace-pre-line">
                        {currentItem.item.body}
                      </div>
                    </div>
                  </div>
                )}

                {currentItem.item.textType === 'notice' && (
                  <div>
                    <h3 className="text-base font-bold text-[#031f42] mb-3">Read a notice.</h3>
                    <div className="bg-white rounded-xl border-2 border-slate-300 shadow-sm p-6">
                      <div className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">
                        {currentItem.item.text}
                      </div>
                    </div>
                  </div>
                )}

                {currentItem.item.textType === 'text_chain' && (
                  <div className="flex flex-col items-center">
                    <h3 className="text-base font-bold text-[#031f42] mb-3 self-start">
                      Read a text message chain.
                    </h3>
                    <div className="w-full max-w-sm bg-slate-900 rounded-[32px] p-3 shadow-xl border-4 border-slate-800">
                      <div className="w-20 h-4 bg-slate-800 rounded-full mx-auto mb-2" />
                      <div className="bg-slate-100 rounded-2xl p-3.5 space-y-2.5 max-h-[380px] overflow-y-auto">
                        {(currentItem.item.messages || []).map((m, idx) => {
                          const isFirstSpeaker = idx % 2 === 0;
                          return (
                            <div
                              key={idx}
                              className={`flex flex-col ${isFirstSpeaker ? 'items-start' : 'items-end'}`}
                            >
                              <span className="text-[10px] font-semibold text-slate-500 mb-0.5 px-1">
                                {m.sender} · {m.time}
                              </span>
                              <div
                                className={`rounded-2xl px-3.5 py-2 text-xs leading-relaxed max-w-[85%] ${
                                  isFirstSpeaker
                                    ? 'bg-white text-slate-800 border border-slate-200'
                                    : 'bg-[#005bff] text-white'
                                }`}
                              >
                                {m.text}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                      <div className="w-24 h-1 bg-slate-700 rounded-full mx-auto mt-3" />
                    </div>
                  </div>
                )}
              </div>

              {/* Right Question */}
              {currentItem.item.questions[qIdx] && renderMcqRight(currentItem.item.questions[qIdx])}
            </div>
          )}

        {!routingLoading &&
          !showTimeRemaining &&
          !showEndOfModule &&
          currentItem?.kind === 'academic' && (
            <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
              <div className="lg:w-1/2 bg-slate-50 border-b lg:border-b-0 lg:border-r border-slate-200 p-6 lg:p-8 overflow-y-auto">
                <h4 className="text-lg font-bold text-[#031f42] mb-4">
                  {currentItem.item.title}
                </h4>
                {renderPassageWithHighlight(
                  currentItem.item.text,
                  currentItem.item.questions[qIdx]?.highlightText
                )}
              </div>
              {currentItem.item.questions[qIdx] && renderMcqRight(currentItem.item.questions[qIdx])}
            </div>
          )}
      </div>

      {/* Review Modal */}
      {showReview && (
        <div
          className="fixed inset-0 bg-black/55 flex items-center justify-center p-4 z-50"
          onClick={() => setShowReview(false)}
        >
          <div
            className="bg-white rounded-2xl shadow-2xl max-w-xl w-full p-6"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between mb-1">
              <h3 className="text-lg font-bold text-[#031f42]">
                Review Questions — Module {moduleNo}
              </h3>
              <span className="text-xs font-semibold text-slate-500">
                {countAnsweredIn(allModuleQuestionIds)} of {allModuleQuestionIds.length} answered
              </span>
            </div>

            <div className="flex items-center gap-4 text-xs text-slate-500 my-3">
              <span className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded-sm bg-emerald-500 inline-block" /> Answered
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded-sm bg-amber-400 inline-block" /> Unanswered
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded-sm bg-slate-200 inline-block" /> Not Seen
              </span>
            </div>

            <div className="grid grid-cols-7 sm:grid-cols-10 gap-2 my-4">
              {allModuleQuestionIds.map((qid, idx) => {
                const isAns = Boolean(answers[qid] && answers[qid].trim() !== '');
                const isSeen = Boolean(seenIds[qid]);
                const isCur = idx === linearIndex && !showTimeRemaining && !showEndOfModule;
                return (
                  <button
                    key={qid}
                    type="button"
                    onClick={() => jumpToLinear(idx)}
                    className={`h-9 rounded-lg text-xs font-bold border transition cursor-pointer ${
                      isCur
                        ? 'ring-2 ring-[#005bff] ring-offset-1'
                        : ''
                    } ${
                      isAns
                        ? 'bg-emerald-500 text-white border-emerald-600'
                        : isSeen
                        ? 'bg-amber-100 text-amber-800 border-amber-300'
                        : 'bg-slate-100 text-slate-500 border-slate-200'
                    }`}
                  >
                    {idx + 1}
                  </button>
                );
              })}
            </div>

            <div className="flex justify-end">
              <button
                type="button"
                onClick={() => setShowReview(false)}
                className="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-xs font-semibold text-slate-700 cursor-pointer"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ReadingView;
