export interface McqOption {
  id: string;
  text: string;
}

export interface CtwWord {
  id: string;
  position: number;
  displayText: string;
  answerLength: number;
}

export interface CompleteTheWordsItem {
  id: string;
  type: 'complete_the_words';
  paragraph: string;
  words: CtwWord[];
  points: number;
}

export interface DailyLifeMessage {
  sender: string;
  time: string;
  text: string;
}

export interface McqQuestion {
  id: string;
  qtype?: string;
  type?: string;
  stem: string;
  highlightText?: string | null;
  options: McqOption[];
}

export interface ReadDailyLifeItem {
  id: string;
  type: 'read_daily_life';
  textType: 'email' | 'notice' | 'text_chain';
  title: string;
  to?: string;
  from?: string;
  date?: string;
  subject?: string;
  body?: string;
  text?: string;
  messages?: DailyLifeMessage[];
  questions: McqQuestion[];
}

export interface AcademicPassageItem {
  id: string;
  type: 'academic_passage';
  title: string;
  text: string;
  questions: McqQuestion[];
}

export interface ReadingModule {
  completeTheWords: CompleteTheWordsItem[];
  dailyLife?: ReadDailyLifeItem[];
  academicPassages: AcademicPassageItem[];
}

export interface ReadingSectionData extends ReadingModule {
  id: string;
  title: string;
  format: string;
  moduleTimeLimits: number[];
  module2Hard: ReadingModule;
  module2Easy: ReadingModule;
}

export interface ListeningChooseResponse {
  id: string;
  type: 'choose_response';
  speakerGender: string;
  audio: string;
  image: string;
  stem: string;
  transcript: string;
  options: McqOption[];
}

export interface ListeningContextItem {
  id: string;
  title: string;
  audio: string;
  image: string;
  speakerGender?: string;
  transcript: string;
  questions: McqQuestion[];
}

export interface ListeningModule {
  id: string;
  title: string;
  chooseResponse: ListeningChooseResponse[];
  conversations: ListeningContextItem[];
  announcements: ListeningContextItem[];
  academicTalks: ListeningContextItem[];
}

export interface ListeningSectionData {
  id: string;
  title: string;
  format: string;
  timeLimit: number;
  modules: ListeningModule[];
  module2Hard: ListeningModule;
  module2Easy: ListeningModule;
}

export interface BuildASentenceItem {
  id: string;
  type: 'build_a_sentence';
  prompt: string;
  context: string;
  speakerName: string;
  speakerImage: string;
  speakerLine: string;
  respondentName: string;
  respondentImage: string;
  answerPrefix: string;
  answerSuffix: string;
  numBlanks: number;
  wordChunks: string[];
  extraWord: string | null;
}

export interface WriteEmailTask {
  id: string;
  type: 'write_email';
  directions: string;
  situation: string;
  taskInstructions: string;
  requiredPoints: string[];
  recipient: string;
  subject: string;
  writeTime: number;
  targetWords: { min: number; max?: number };
  scoringRubric: Record<string, string>;
}

export interface AcademicDiscussionTask {
  id: string;
  type: 'academic_discussion';
  topicIntro: string;
  directions: string;
  professorPrompt: { name: string; image: string; text: string };
  studentResponses: { name: string; image: string; text: string }[];
  writeTime: number;
  targetWords: { min: number };
  scoringRubric: Record<string, string>;
}

export interface WritingSectionData {
  id: string;
  title: string;
  format: string;
  moduleDurations: number[];
  buildASentence: BuildASentenceItem[];
  writeAnEmail: WriteEmailTask;
  academicDiscussion: AcademicDiscussionTask;
}

export interface ScenePart {
  index: number;
  label: string;
  box: { x: number; y: number; w: number; h: number };
}

export interface ListenAndRepeatItem {
  id: string;
  taskNumber: number;
  type: 'listen_and_repeat';
  partIndex: number;
  sentence: string;
  audioSrc: string;
  recordingTime: number;
}

export interface InterviewQuestion {
  id: string;
  taskNumber: number;
  type: 'interview_video';
  questionType: string;
  audioSrc: string;
  videoSrc: string;
  prompt: string;
  responseTime: number;
  prepTime: number;
}

export interface SpeakingSectionData {
  id: string;
  title: string;
  format: string;
  sceneImage: string;
  sceneTheme: string;
  sceneParts: ScenePart[];
  listenAndRepeat: ListenAndRepeatItem[];
  interview: {
    topic: string;
    interviewerName: string;
    interviewerImage: string;
    scenario: string;
    scenarioAudio: string;
    questions: InterviewQuestion[];
    scoringRubric: Record<string, string>;
  };
}

export interface TestBundle {
  id: string;
  title: string;
  format: string;
  reading: ReadingSectionData;
  listening: ListeningSectionData;
  writing: WritingSectionData;
  speaking: SpeakingSectionData;
}

export type SectionKey = 'reading' | 'listening' | 'writing' | 'speaking';

export interface ScoreReport {
  session_id: string;
  test_id: string;
  selected_section: SectionKey | null;
  overallBand: number;
  cefrLevel: string;
  totalScaled: number;
  reading: {
    raw: number;
    total: number;
    scaled: number;
    band: number;
    cefr: string;
    routingPath: 'hard' | 'easy';
    module1Correct: number;
    module1Total: number;
    module1Pct: number;
    byType: Record<string, { correct: number; total: number }>;
    perQuestion: Array<{
      id: string;
      module: number;
      taskType: string;
      prompt: string;
      contextTitle?: string;
      userAnswer: string;
      correctAnswer: string;
      fullWord?: string;
      correct: boolean;
      explanation: string;
    }>;
  };
  listening: {
    raw: number;
    total: number;
    scaled: number;
    band: number;
    cefr: string;
    routingPath: 'hard' | 'easy';
    module1Correct: number;
    module1Total: number;
    module1Pct: number;
    byType: Record<string, { correct: number; total: number }>;
    perQuestion: Array<{
      id: string;
      module: number;
      taskType: string;
      contextTitle?: string;
      prompt: string;
      transcript: string;
      userAnswer: string;
      correctAnswer: string;
      correct: boolean;
      explanation: string;
    }>;
  };
  writing: {
    scaled: number;
    band: number;
    cefr: string;
    averageTaskScore: number;
    buildSentence: {
      correct: number;
      total: number;
      items: Array<{
        id: string;
        speakerLine: string;
        answerPrefix: string;
        answerSuffix: string;
        userAnswer: string;
        correctAnswer: string;
        correct: boolean;
        explanation: string;
      }>;
    };
    tasks: Array<{
      id: string;
      type: string;
      title: string;
      prompt: string;
      requiredPoints?: string[];
      response: string;
      wordCount: number;
      score: number;
      isSelfRated: boolean;
      rubric: Record<string, string>;
    }>;
  };
  speaking: {
    scaled: number;
    band: number;
    cefr: string;
    averageTaskScore: number;
    tasks: Array<{
      id: string;
      taskNumber: number;
      type: string;
      title: string;
      prompt: string;
      audioUrl: string | null;
      duration: number;
      score: number;
      isSelfRated: boolean;
      rubric?: Record<string, string>;
    }>;
  };
}
