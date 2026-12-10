// Web Audio 880Hz beep + TTS fallback utilities for Listening & Speaking

let sharedBeepCtx: AudioContext | null = null;

export async function playBeep(volumePercent = 80): Promise<void> {
  try {
    const Ctx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    if (!Ctx) return;
    if (!sharedBeepCtx) sharedBeepCtx = new Ctx();
    if (sharedBeepCtx.state === 'suspended') {
      await sharedBeepCtx.resume().catch(() => {});
    }
    const osc = sharedBeepCtx.createOscillator();
    const gain = sharedBeepCtx.createGain();
    osc.type = 'sine';
    osc.frequency.value = 880;
    const vol = Math.min(0.35, (volumePercent / 100) * 0.35);
    gain.gain.setValueAtTime(0, sharedBeepCtx.currentTime);
    gain.gain.linearRampToValueAtTime(vol, sharedBeepCtx.currentTime + 0.02);
    gain.gain.linearRampToValueAtTime(0, sharedBeepCtx.currentTime + 0.22);
    osc.connect(gain).connect(sharedBeepCtx.destination);
    osc.start();
    osc.stop(sharedBeepCtx.currentTime + 0.25);
    await new Promise((r) => setTimeout(r, 270));
  } catch {
    // Ignore audio context issues
  }
}

export function speakFallbackText(text: string, volumePercent = 80): Promise<void> {
  return new Promise((resolve) => {
    if (!text || typeof window === 'undefined' || !('speechSynthesis' in window)) {
      setTimeout(resolve, 1500);
      return;
    }
    try {
      const synth = window.speechSynthesis;
      synth.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.rate = 0.96;
      u.volume = Math.max(0, Math.min(1, volumePercent / 100));
      let settled = false;
      const done = () => {
        if (!settled) {
          settled = true;
          resolve();
        }
      };
      u.onend = done;
      u.onerror = done;
      const approxMs = Math.min(60000, Math.max(2500, text.length * 65));
      setTimeout(done, approxMs + 1000);
      synth.speak(u);
    } catch {
      resolve();
    }
  });
}

export function formatMMSS(totalSeconds: number): string {
  const s = Math.max(0, Math.floor(totalSeconds));
  const m = Math.floor(s / 60);
  const rem = s % 60;
  return `${String(m).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
}
