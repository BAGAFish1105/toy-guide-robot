import { useMemo, useRef, useState } from "react";
import { AIVoiceInput } from "@/components/ui/ai-voice-input";

type SpeechRecognitionConstructor = new () => SpeechRecognition;

interface VoiceRecognitionEvent {
  results: ArrayLike<{ 0: { transcript: string } }>;
}

interface SpeechRecognition extends EventTarget {
  lang: string;
  interimResults: boolean;
  continuous: boolean;
  start: () => void;
  stop: () => void;
  onresult: ((event: VoiceRecognitionEvent) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
}

declare global {
  interface Window {
    SpeechRecognition?: SpeechRecognitionConstructor;
    webkitSpeechRecognition?: SpeechRecognitionConstructor;
  }
}

export default function VoiceInput({
  label,
  onResult,
  disabled,
}: {
  label: string;
  onResult: (text: string) => void;
  disabled?: boolean;
}) {
  const [listening, setListening] = useState(false);
  const [error, setError] = useState("");
  const recognitionRef = useRef<SpeechRecognition | null>(null);

  const SpeechRecognitionApi = useMemo(() => {
    return window.SpeechRecognition || window.webkitSpeechRecognition;
  }, []);

  const supported = Boolean(SpeechRecognitionApi);

  function startListening() {
    if (disabled || listening) return;

    if (!SpeechRecognitionApi) {
      setError("当前浏览器不支持语音识别，请使用 Chrome 浏览器。");
      return;
    }

    setError("");
    setListening(true);

    const recognition = new SpeechRecognitionApi();

    recognitionRef.current = recognition;
    recognition.lang = "zh-CN";
    recognition.interimResults = false;
    recognition.continuous = false;

    recognition.onresult = (event) => {
      const text = event.results[0]?.[0]?.transcript?.trim();

      if (text) {
        onResult(text);
      }
    };

    recognition.onerror = () => {
      setError("语音识别失败，请重试。");
      setListening(false);
    };

    recognition.onend = () => {
      setListening(false);
      recognitionRef.current = null;
    };

    recognition.start();
  }

  function stopListening() {
    if (!listening) return;

    recognitionRef.current?.stop();
    setListening(false);
  }

  return (
    <div className="rounded-3xl border border-slate-200 bg-white/95 p-6 shadow-soft">
      <AIVoiceInput
        disabled={disabled || !supported}
        listening={listening}
        idleText={label}
        listeningText="正在聆听..."
        onStart={startListening}
        onStop={stopListening}
        visualizerBars={48}
      />

      {!supported && (
        <p className="mt-3 text-center text-sm font-bold text-orange-700">
          当前浏览器不支持语音识别，请使用 Chrome 浏览器。
        </p>
      )}

      {error && (
        <p className="mt-3 text-center text-sm font-bold text-red-600">
          {error}
        </p>
      )}
    </div>
  );
}
