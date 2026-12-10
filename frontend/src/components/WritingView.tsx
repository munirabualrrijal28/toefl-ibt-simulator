import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';
import Toolbar from './Toolbar';
import type { BuildASentenceItem, WritingSectionData } from '../types/toefl';

interface WritingViewProps {
  data: WritingSectionData;
  answers: Record<string, string>;
  sentenceOrders: Record<string, string[]>;
  writingContent: Record<string, string>;
  onBasChange: (itemId: string, blanks: string[], filledOrder: string[]) => void;
  onWritingChange: (taskId: string, text: string) => void;
  onCompleteSection: (answeredCount: number, totalCount: number) => void;
  isPaused: boolean;
  onPause: () => void;
  onCancel: () => void;
}

type WritingSubPhase = 'intro' | 'active' | 'time-remaining' | 'end-of-module';

const WritingView: React.FC<WritingViewProps> = ({
  data,
  sentenceOrders,
  writingContent,
  onBasChange,
  onWritingChange,
  onCompleteSection,
  isPaused,
  onPause,
  onCancel,
}) => {
  const durations = data.moduleDurations?.length === 3 ? data.moduleDurations : [360, 420, 600];

  const [moduleIndex, setModuleIndex] = useState<0 | 1 | 2>(0);
  const [subPhase, setSubPhase] = useState<WritingSubPhase>('intro');
  const [basIdx, setBasIdx] = useState(0);
  const [timeLeft, setTimeLeft] = useState<number>(durations[0]);

  // Per-item blanks array preserving exact slot positions (including empty '')
  const [blanksMap, setBlanksMap] = useState<Record<string, string[]>>({});
  const [seenBas, setSeenBas] = useState<Record<string, boolean>>({});
  const [showReview, setShowReview] = useState(false);
  const [wcHidden, setWcHidden] = useState<Record<string, boolean>>({});
  const [showSubmitConfirm, setShowSubmitConfirm] = useState(false);

  // Undo/Redo history for email & discussion editors
  const historyRef = useRef<Record<string, { undo: string[]; redo: string[] }>>({});
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  const basItems = data.buildASentence || [];
  const currentBas: BuildASentenceItem | undefined = basItems[basIdx];

  useEffect(() => {
    if (moduleIndex === 0 && subPhase === 'active' && currentBas) {
      setSeenBas((prev) => (prev[currentBas.id] ? prev : { ...prev, [currentBas.id]: true }));
    }
  }, [moduleIndex, subPhase, currentBas]);

  const finishWritingSection = () => {
    const basAnswered = basItems.filter((b) => (sentenceOrders[b.id] || []).length > 0).length;
    const emailDone = (writingContent[data.writeAnEmail.id] || '').trim().length > 0 ? 1 : 0;
    const discDone = (writingContent[data.academicDiscussion.id] || '').trim().length > 0 ? 1 : 0;
    onCompleteSection(basAnswered + emailDone + discDone, basItems.length + 2);
  };

  const advanceToNextModule = () => {
    if (moduleIndex < 2) {
      const nextMod = (moduleIndex + 1) as 1 | 2;
      setModuleIndex(nextMod);
      setSubPhase('intro');
      setTimeLeft(durations[nextMod]);
      setShowReview(false);
    } else {
      finishWritingSection();
    }
  };

  // Module countdown clock
  useEffect(() => {
    if (isPaused || subPhase !== 'active') return;
    const id = setInterval(() => {
      setTimeLeft((t) => {
        if (t <= 1) {
          clearInterval(id);
          setTimeout(() => advanceToNextModule(), 0);
          return 0;
        }
        return t - 1;
      });
    }, 1000);
    return () => clearInterval(id);
  });

  // Build a Sentence slot manipulation
  const getBlanks = (item: BuildASentenceItem): string[] => {
    const existing = blanksMap[item.id];
    if (existing && existing.length === item.numBlanks) return existing;
    return new Array(item.numBlanks).fill('');
  };

  const commitBlanks = (item: BuildASentenceItem, next: string[]) => {
    setBlanksMap((prev) => ({ ...prev, [item.id]: next }));
    onBasChange(
      item.id,
      next,
      next.filter((x) => Boolean(x))
    );
  };

  const placeChunkAt = (item: BuildASentenceItem, chunk: string, slotIdx: number) => {
    const next = [...getBlanks(item)];
    const prevIdx = next.indexOf(chunk);
    if (prevIdx === slotIdx) return;
    if (prevIdx >= 0) {
      // Swap with target slot if occupied
      const occupying = next[slotIdx];
      next[slotIdx] = chunk;
      next[prevIdx] = occupying || '';
    } else {
      next[slotIdx] = chunk;
    }
    commitBlanks(item, next);
  };

  const fillNextBlank = (item: BuildASentenceItem, chunk: string) => {
    const next = [...getBlanks(item)];
    if (next.includes(chunk)) return;
    const emptyIdx = next.findIndex((x) => !x);
    if (emptyIdx === -1) return;
    next[emptyIdx] = chunk;
    commitBlanks(item, next);
  };

  const clearBlank = (item: BuildASentenceItem, slotIdx: number) => {
    const next = [...getBlanks(item)];
    if (!next[slotIdx]) return;
    next[slotIdx] = '';
    commitBlanks(item, next);
  };

  const displayChunkInBlank = (item: BuildASentenceItem, chunk: string, idx: number) => {
    if (!chunk) return '';
    if (idx === 0 && !/[A-Za-z]/.test(item.answerPrefix || '')) {
      return chunk.charAt(0).toUpperCase() + chunk.slice(1);
    }
    return chunk;
  };

  // Text editor helpers for Email & Discussion
  const updateEditorText = (taskId: string, nextVal: string, recordHistory = true) => {
    if (recordHistory) {
      const h = historyRef.current[taskId] || { undo: [writingContent[taskId] || ''], redo: [] };
      if (h.undo[h.undo.length - 1] !== nextVal) {
        h.undo.push(nextVal);
        if (h.undo.length > 80) h.undo.shift();
        h.redo = [];
      }
      historyRef.current[taskId] = h;
    }
    onWritingChange(taskId, nextVal);
  };

  const editorUndo = (taskId: string) => {
    const h = historyRef.current[taskId];
    if (!h || h.undo.length <= 1) return;
    const cur = h.undo.pop()!;
    h.redo.push(cur);
    updateEditorText(taskId, h.undo[h.undo.length - 1], false);
  };

  const editorRedo = (taskId: string) => {
    const h = historyRef.current[taskId];
    if (!h || h.redo.length === 0) return;
    const next = h.redo.pop()!;
    h.undo.push(next);
    updateEditorText(taskId, next, false);
  };

  const editorCut = async (taskId: string) => {
    const ta = textareaRef.current;
    if (!ta) return;
    const start = ta.selectionStart;
    const end = ta.selectionEnd;
    if (start === end) return;
    const selected = ta.value.slice(start, end);
    try {
      await navigator.clipboard.writeText(selected);
    } catch {
      // Clipboard may be blocked in non-HTTPS
    }
    const nextVal = ta.value.slice(0, start) + ta.value.slice(end);
    updateEditorText(taskId, nextVal);
  };

  const editorPaste = async (taskId: string) => {
    const ta = textareaRef.current;
    if (!ta) return;
    try {
      const clip = await navigator.clipboard.readText();
      const start = ta.selectionStart;
      const end = ta.selectionEnd;
      const nextVal = ta.value.slice(0, start) + clip + ta.value.slice(end);
      updateEditorText(taskId, nextVal);
    } catch {
      // Fallback noop if clipboard denied
    }
  };

  const countWords = (text: string) =>
    text.trim() ? text.trim().split(/\s+/).filter(Boolean).length : 0;

  const moduleTitles = ['Build a Sentence', 'Write an Email', 'Write for an Academic Discussion'];

  const rangeText = useMemo(() => {
    const totals = [basItems.length, 1, 1];
    const total = totals[moduleIndex];
    if (subPhase === 'intro') return `Questions 1 of ${total}`;
    if (subPhase === 'time-remaining' || subPhase === 'end-of-module') {
      return `Questions ${total} of ${total}`;
    }
    const cur = moduleIndex === 0 ? basIdx + 1 : 1;
    return `Question ${cur} of ${total}`;
  }, [basItems.length, moduleIndex, subPhase, basIdx]);

  const handleNext = () => {
    if (subPhase === 'intro') {
      setTimeLeft(durations[moduleIndex]);
      setSubPhase('active');
      if (moduleIndex === 0) setBasIdx(0);
      return;
    }
    if (subPhase === 'time-remaining' || subPhase === 'end-of-module') {
      advanceToNextModule();
      return;
    }
    if (moduleIndex === 0) {
      if (basIdx < basItems.length - 1) {
        setBasIdx((i) => i + 1);
      } else {
        setSubPhase('time-remaining');
      }
      return;
    }
    if (moduleIndex === 1) {
      setSubPhase('end-of-module');
      return;
    }
    setShowSubmitConfirm(true);
  };

  const handleBack = () => {
    if (moduleIndex !== 0) return;
    if (subPhase === 'time-remaining') {
      setSubPhase('active');
      setBasIdx(basItems.length - 1);
      return;
    }
    if (subPhase === 'active' && basIdx > 0) {
      setBasIdx((i) => i - 1);
    }
  };

  const nextLabel =
    subPhase === 'time-remaining' ||
    subPhase === 'end-of-module' ||
    (subPhase === 'active' && (moduleIndex > 0 || basIdx >= basItems.length - 1))
      ? 'Continue'
      : 'Next';

  const renderEditorToolbar = (taskId: string, text: string) => (
    <div className="bg-slate-100 border-b border-slate-200 px-3 py-2 flex items-center gap-2 flex-wrap">
      {[
        { label: 'Cut', fn: () => editorCut(taskId) },
        { label: 'Paste', fn: () => editorPaste(taskId) },
        { label: 'Undo', fn: () => editorUndo(taskId) },
        { label: 'Redo', fn: () => editorRedo(taskId) },
      ].map((btn) => (
        <button
          key={btn.label}
          type="button"
          onClick={btn.fn}
          className="px-2.5 py-1 rounded bg-white border border-slate-300 text-xs font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer"
        >
          {btn.label}
        </button>
      ))}
      <div className="ml-auto flex items-center gap-2 text-xs text-slate-600">
        {!wcHidden[taskId] && (
          <span className="font-semibold">Word Count: {countWords(text)}</span>
        )}
        <button
          type="button"
          onClick={() => setWcHidden((p) => ({ ...p, [taskId]: !p[taskId] }))}
          className="p-1 rounded hover:bg-slate-200 text-slate-500 cursor-pointer"
          title={wcHidden[taskId] ? 'Show word count' : 'Hide word count'}
        >
          {wcHidden[taskId] ? <Eye size={15} /> : <EyeOff size={15} />}
        </button>
      </div>
    </div>
  );

  return (
    <div className="h-screen flex flex-col bg-slate-100 overflow-hidden">
      <Toolbar
        sectionLabel="WRITING"
        rangeText={rangeText}
        timeSeconds={subPhase === 'intro' ? durations[moduleIndex] : timeLeft}
        isTimeLow={subPhase === 'active' && timeLeft > 0 && timeLeft <= 60}
        showReview={moduleIndex === 0 && subPhase === 'active'}
        onOpenReview={() => setShowReview(true)}
        showBack={moduleIndex === 0 && (subPhase === 'active' || subPhase === 'time-remaining')}
        backDisabled={subPhase === 'active' && basIdx === 0}
        onBack={handleBack}
        showNext
        nextLabel={nextLabel}
        onNext={handleNext}
        onPause={onPause}
        onCancel={onCancel}
      />

      <div className="flex-1 flex overflow-hidden bg-white">
        {subPhase === 'intro' && (
          <div className="flex-1 flex items-center justify-center p-8 overflow-y-auto">
            <div className="max-w-2xl w-full space-y-4">
              <h2 className="text-3xl font-bold text-[#031f42]">{moduleTitles[moduleIndex]}</h2>
              <hr className="border-slate-200" />
              {moduleIndex === 0 && (
                <p className="text-slate-600 leading-relaxed">
                  In this part you will see <strong>{basItems.length} items</strong>. For each one, arrange the given word chunks into an appropriate response. You will have <strong>6 minutes</strong> for all ten items.
                </p>
              )}
              {moduleIndex === 1 && (
                <p className="text-slate-600 leading-relaxed">
                  In this part you will read a short situation and write an email in response. You will have <strong>7 minutes</strong> to read the prompt and write your email. Address all three bullet points clearly.
                </p>
              )}
              {moduleIndex === 2 && (
                <p className="text-slate-600 leading-relaxed">
                  In this part you will read a professor&apos;s question and two classmates&apos; replies, and write a post contributing to the discussion. You will have <strong>10 minutes</strong>. An effective response contains at least 100 words.
                </p>
              )}
              <p className="text-sm text-slate-500">
                Click <strong>Next</strong> in the top toolbar to begin this part.
              </p>
            </div>
          </div>
        )}

        {subPhase === 'time-remaining' && (
          <div className="flex-1 flex items-center justify-center p-8">
            <div className="max-w-2xl w-full space-y-4">
              <h2 className="text-2xl font-bold text-[#031f42]">Time Remaining</h2>
              <hr className="border-slate-200" />
              <p className="text-slate-600 leading-relaxed">
                You have seen all 10 items in <strong>Build a Sentence</strong>. While time remains, you can select <strong>Back</strong> or <strong>Review</strong> to check your answers.
              </p>
              <p className="text-slate-600">
                Select <strong>Continue</strong> to proceed to <strong>Write an Email</strong>.
              </p>
            </div>
          </div>
        )}

        {subPhase === 'end-of-module' && (
          <div className="flex-1 flex items-center justify-center p-8">
            <div className="max-w-2xl w-full space-y-4">
              <h2 className="text-2xl font-bold text-[#031f42]">End of Write an Email</h2>
              <hr className="border-slate-200" />
              <p className="text-slate-600">
                Your time for Write an Email has ended. Select <strong>Continue</strong> to go to <strong>Write for an Academic Discussion</strong>.
              </p>
            </div>
          </div>
        )}

        {/* MODULE 1: BUILD A SENTENCE */}
        {subPhase === 'active' && moduleIndex === 0 && currentBas && (
          <div className="flex-1 overflow-y-auto p-6 lg:p-10 flex flex-col items-center">
            <div className="max-w-3xl w-full space-y-8 my-auto">
              <div>
                <h3 className="text-xl font-bold text-[#031f42]">{currentBas.prompt}</h3>
                <p className="text-xs text-slate-400 mt-1">{currentBas.context}</p>
              </div>

              {/* Speaker row */}
              <div className="flex items-center gap-4">
                <img
                  src={currentBas.speakerImage}
                  alt={currentBas.speakerName}
                  className="w-14 h-14 rounded-full border border-slate-200 bg-slate-50 shrink-0"
                />
                <div className="bg-slate-100 border border-slate-200 rounded-2xl rounded-tl-sm px-5 py-3.5 text-slate-800 text-base font-medium shadow-xs">
                  {currentBas.speakerLine}
                </div>
              </div>

              {/* Respondent row with interactive blank slots */}
              <div className="flex items-start gap-4">
                <img
                  src={currentBas.respondentImage}
                  alt={currentBas.respondentName}
                  className="w-14 h-14 rounded-full border border-slate-200 bg-slate-50 shrink-0 mt-1"
                />
                <div className="flex-1 bg-blue-50/40 border border-blue-100 rounded-2xl p-5 flex flex-wrap items-center gap-2 text-base leading-loose">
                  {currentBas.answerPrefix && (
                    <span className="font-semibold text-slate-800 mr-1">
                      {currentBas.answerPrefix}
                    </span>
                  )}
                  {getBlanks(currentBas).map((filledChunk, idx) => (
                    <button
                      key={idx}
                      type="button"
                      draggable={Boolean(filledChunk)}
                      onDragStart={(e) => {
                        if (filledChunk) e.dataTransfer.setData('text/plain', filledChunk);
                      }}
                      onDragOver={(e) => e.preventDefault()}
                      onDrop={(e) => {
                        e.preventDefault();
                        const chunk = e.dataTransfer.getData('text/plain');
                        if (chunk) placeChunkAt(currentBas, chunk, idx);
                      }}
                      onClick={() => filledChunk && clearBlank(currentBas, idx)}
                      title={filledChunk ? 'Click to remove, or drag to swap' : 'Click a word below or drag here'}
                      className={`min-w-[76px] h-9 px-3 rounded-lg font-semibold text-sm transition cursor-pointer border-b-2 ${
                        filledChunk
                          ? 'bg-[#005bff] text-white border-blue-700 shadow-xs hover:bg-blue-600'
                          : 'bg-white text-slate-300 border-slate-400 border-dashed hover:border-[#005bff]'
                      }`}
                    >
                      {filledChunk ? displayChunkInBlank(currentBas, filledChunk, idx) : '______'}
                    </button>
                  ))}
                  <span className="font-bold text-slate-800 text-lg">{currentBas.answerSuffix}</span>
                </div>
              </div>

              {/* Word chunk pool */}
              <div className="pt-2">
                <p className="text-xs text-slate-400 mb-3">
                  Click or drag word chunks into the blanks above (one chunk may be extra). Click a placed chunk to remove it.
                </p>
                <div className="flex flex-wrap items-center justify-center gap-3 bg-slate-50 border border-slate-200 rounded-xl p-5">
                  {currentBas.wordChunks.map((chunk, idx) => {
                    const used = getBlanks(currentBas).includes(chunk);
                    return (
                      <React.Fragment key={`${chunk}-${idx}`}>
                        <button
                          type="button"
                          draggable={!used}
                          disabled={used}
                          onDragStart={(e) => e.dataTransfer.setData('text/plain', chunk)}
                          onClick={() => fillNextBlank(currentBas, chunk)}
                          className={`px-3.5 py-2 rounded-lg text-sm font-semibold border transition ${
                            used
                              ? 'bg-slate-100 text-slate-300 border-slate-200 cursor-default line-through'
                              : 'bg-white text-slate-800 border-slate-300 shadow-xs hover:border-[#005bff] hover:text-[#005bff] cursor-pointer active:scale-95'
                          }`}
                        >
                          {chunk}
                        </button>
                        {idx < currentBas.wordChunks.length - 1 && (
                          <span className="text-slate-300 font-light select-none">/</span>
                        )}
                      </React.Fragment>
                    );
                  })}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* MODULE 2: WRITE AN EMAIL */}
        {subPhase === 'active' && moduleIndex === 1 && (
          <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
            <div className="lg:w-1/2 bg-slate-50 border-b lg:border-b-0 lg:border-r border-slate-200 p-6 lg:p-8 overflow-y-auto space-y-4">
              <h3 className="text-xl font-bold text-[#031f42]">Write an email.</h3>
              <p className="text-sm lg:text-[15px] text-slate-700 leading-relaxed">
                {data.writeAnEmail.situation}
              </p>
              <p className="text-sm font-bold text-slate-800 pt-1">
                {data.writeAnEmail.taskInstructions}
              </p>
              <ul className="list-disc list-inside space-y-2 text-sm text-slate-700">
                {data.writeAnEmail.requiredPoints.map((pt, i) => (
                  <li key={i}>{pt}</li>
                ))}
              </ul>
              <p className="text-xs text-slate-500 pt-2">
                Write as much as you can in complete sentences. Aim for around 100–150 words.
              </p>
            </div>

            <div className="lg:w-1/2 p-5 lg:p-6 flex flex-col bg-white overflow-hidden">
              <p className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                Your Response
              </p>
              <div className="flex-1 flex flex-col border border-slate-300 rounded-xl overflow-hidden shadow-xs">
                <div className="bg-slate-50 border-b border-slate-200 px-4 py-2.5 text-xs space-y-1">
                  <div>
                    <span className="font-bold text-slate-500 w-16 inline-block">To:</span>
                    <span className="text-slate-800">{data.writeAnEmail.recipient}</span>
                  </div>
                  <div>
                    <span className="font-bold text-slate-500 w-16 inline-block">Subject:</span>
                    <span className="font-semibold text-slate-900">{data.writeAnEmail.subject}</span>
                  </div>
                </div>
                {renderEditorToolbar(
                  data.writeAnEmail.id,
                  writingContent[data.writeAnEmail.id] || ''
                )}
                <textarea
                  ref={textareaRef}
                  value={writingContent[data.writeAnEmail.id] || ''}
                  onChange={(e) => updateEditorText(data.writeAnEmail.id, e.target.value)}
                  placeholder="Write your email response here..."
                  className="flex-1 p-4 text-sm leading-relaxed text-slate-800 outline-none resize-none"
                />
              </div>
            </div>
          </div>
        )}

        {/* MODULE 3: ACADEMIC DISCUSSION */}
        {subPhase === 'active' && moduleIndex === 2 && (
          <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
            <div className="lg:w-1/2 bg-slate-50 border-b lg:border-b-0 lg:border-r border-slate-200 p-6 lg:p-8 overflow-y-auto space-y-4">
              <p className="text-sm text-slate-700 leading-relaxed">
                {data.academicDiscussion.topicIntro}
              </p>
              <p className="text-sm font-bold text-slate-800">
                In your response, you should do the following:
              </p>
              <ul className="list-disc list-inside text-sm text-slate-700 space-y-1">
                <li>Express and support your opinion.</li>
                <li>Make a contribution to the discussion in your own words.</li>
              </ul>
              <p className="text-xs text-slate-500">
                An effective response will contain at least 100 words.
              </p>

              <div className="pt-4 border-t border-slate-200 flex flex-col items-center">
                <img
                  src={data.academicDiscussion.professorPrompt.image}
                  alt={data.academicDiscussion.professorPrompt.name}
                  className="w-20 h-20 rounded-full border-2 border-blue-200 bg-white mb-2"
                />
                <span className="font-bold text-sm text-[#031f42] mb-3">
                  {data.academicDiscussion.professorPrompt.name}
                </span>
                <p className="text-sm text-slate-700 leading-relaxed bg-white p-4 rounded-xl border border-slate-200">
                  {data.academicDiscussion.professorPrompt.text}
                </p>
              </div>
            </div>

            <div className="lg:w-1/2 bg-white flex flex-col overflow-hidden">
              <div className="p-5 space-y-3 max-h-[45%] overflow-y-auto border-b border-slate-200">
                {data.academicDiscussion.studentResponses.map((st, idx) => (
                  <div
                    key={idx}
                    className="flex items-start gap-3 bg-slate-50 border border-slate-200 rounded-xl p-3.5"
                  >
                    <img
                      src={st.image}
                      alt={st.name}
                      className="w-10 h-10 rounded-full shrink-0 border border-slate-200 bg-white"
                    />
                    <div>
                      <div className="text-xs font-bold text-[#031f42] mb-0.5">{st.name}</div>
                      <p className="text-xs text-slate-700 leading-relaxed">{st.text}</p>
                    </div>
                  </div>
                ))}
              </div>

              <div className="flex-1 p-5 flex flex-col overflow-hidden">
                <div className="flex-1 flex flex-col border border-slate-300 rounded-xl overflow-hidden shadow-xs">
                  {renderEditorToolbar(
                    data.academicDiscussion.id,
                    writingContent[data.academicDiscussion.id] || ''
                  )}
                  <textarea
                    ref={textareaRef}
                    value={writingContent[data.academicDiscussion.id] || ''}
                    onChange={(e) => updateEditorText(data.academicDiscussion.id, e.target.value)}
                    placeholder="Write your discussion post here..."
                    className="flex-1 p-4 text-sm leading-relaxed text-slate-800 outline-none resize-none"
                  />
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* BAS Review Modal */}
      {showReview && (
        <div
          className="fixed inset-0 bg-black/55 flex items-center justify-center p-4 z-50"
          onClick={() => setShowReview(false)}
        >
          <div
            className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6"
            onClick={(e) => e.stopPropagation()}
          >
            <h3 className="text-lg font-bold text-[#031f42] mb-3">
              Review — Build a Sentence
            </h3>
            <div className="grid grid-cols-5 gap-2 my-4">
              {basItems.map((b, idx) => {
                const isAns = (sentenceOrders[b.id] || []).length > 0;
                const isSeen = seenBas[b.id];
                return (
                  <button
                    key={b.id}
                    type="button"
                    onClick={() => {
                      setBasIdx(idx);
                      setShowReview(false);
                    }}
                    className={`h-10 rounded-lg text-xs font-bold border cursor-pointer ${
                      idx === basIdx ? 'ring-2 ring-[#005bff]' : ''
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
                className="px-4 py-2 rounded-lg bg-slate-100 text-xs font-semibold cursor-pointer"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Submit Writing Confirm Modal */}
      {showSubmitConfirm && (
        <div className="fixed inset-0 bg-black/55 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 space-y-4">
            <h3 className="text-lg font-bold text-[#031f42]">Submit Writing Section?</h3>
            <p className="text-sm text-slate-600">
              Once you submit the Writing section, you cannot return to it.
            </p>
            <div className="flex justify-end gap-3 pt-2">
              <button
                type="button"
                onClick={() => setShowSubmitConfirm(false)}
                className="px-4 py-2 rounded-lg border border-slate-200 text-sm font-semibold text-slate-600 cursor-pointer"
              >
                Keep Editing
              </button>
              <button
                type="button"
                onClick={() => {
                  setShowSubmitConfirm(false);
                  finishWritingSection();
                }}
                className="px-5 py-2 rounded-lg bg-[#005bff] text-white text-sm font-bold cursor-pointer"
              >
                Submit Writing
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default WritingView;
