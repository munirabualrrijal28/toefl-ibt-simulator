import axios from 'axios';
import type { ScoreReport, SectionKey, TestBundle } from '../types/toefl';

const api = axios.create({
  baseURL: 'http://localhost:8000',
});

export const toeflApi = {
  health: () => api.get<{ status: string; format: string }>('/health'),

  getTestBundle: (testId = 'test1') => api.get<TestBundle>(`/test/${testId}`),

  startSession: (testId = 'test1', selectedSection: SectionKey | null = null) =>
    api.post<{
      id: string;
      test_id: string;
      selected_section: SectionKey | null;
      current_section: SectionKey;
      created_at: string;
    }>('/session/start', {
      test_id: testId,
      selected_section: selectedSection,
    }),

  saveAnswers: (
    sessionId: string,
    payload: {
      answers?: Record<string, string>;
      sentence_orders?: Record<string, string[]>;
      writing_content?: Record<string, string>;
      current_section?: SectionKey;
    }
  ) => api.post(`/session/${sessionId}/save-answers`, payload),

  routeModule2: (sessionId: string, section: 'reading' | 'listening', answers: Record<string, string>) =>
    api.post<{
      module1Correct: number;
      module1Total: number;
      module1Pct: number;
      routingPath: 'hard' | 'easy';
    }>(`/session/${sessionId}/route/${section}`, { answers }),

  completeSection: (sessionId: string, section: SectionKey) =>
    api.post(`/session/${sessionId}/complete-section`, { section }),

  uploadSpeakingAudio: (sessionId: string, taskId: string, duration: number, blob: Blob) => {
    const form = new FormData();
    form.append('task_id', taskId);
    form.append('duration', String(duration));
    form.append('file', blob, `${taskId}.webm`);
    return api.post<{ task_id: string; audioUrl: string; duration: number }>(
      `/session/${sessionId}/upload-audio`,
      form
    );
  },

  rateSelf: (sessionId: string, ratings: Record<string, number>) =>
    api.post<ScoreReport>(`/session/${sessionId}/rate-self`, { ratings }),

  getScore: (sessionId: string) => api.get<ScoreReport>(`/session/${sessionId}/score`),
};

export default api;
