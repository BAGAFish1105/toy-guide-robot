"use client";

import { Mic } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { cn } from "@/lib/utils";

interface AIVoiceInputProps {
  onStart?: () => void;
  onStop?: (duration: number) => void;
  visualizerBars?: number;
  demoMode?: boolean;
  demoInterval?: number;
  className?: string;
  disabled?: boolean;
  listening?: boolean;
  idleText?: string;
  listeningText?: string;
}

export function AIVoiceInput({
  onStart,
  onStop,
  visualizerBars = 48,
  demoMode = false,
  demoInterval = 3000,
  className,
  disabled = false,
  listening,
  idleText = "Click to speak",
  listeningText = "Listening...",
}: AIVoiceInputProps) {
  const [internalListening, setInternalListening] = useState(false);
  const [time, setTime] = useState(0);
  const [isClient, setIsClient] = useState(false);
  const [isDemo, setIsDemo] = useState(demoMode);
  const lastDurationRef = useRef(0);

  const isControlled = listening !== undefined;
  const submitted = listening ?? internalListening;

  useEffect(() => {
    setIsClient(true);
  }, []);

  useEffect(() => {
    if (!submitted) {
      setTime(0);
      lastDurationRef.current = 0;
      return;
    }

    const intervalId = setInterval(() => {
      setTime((t) => {
        const next = t + 1;
        lastDurationRef.current = next;
        return next;
      });
    }, 1000);

    return () => {
      clearInterval(intervalId);
    };
  }, [submitted]);

  useEffect(() => {
    if (!isDemo) return;

    let timeoutId: ReturnType<typeof setTimeout> | undefined;

    const runAnimation = () => {
      setInternalListening(true);

      timeoutId = setTimeout(() => {
        setInternalListening(false);
        timeoutId = setTimeout(runAnimation, 1000);
      }, demoInterval);
    };

    const initialTimeout = setTimeout(runAnimation, 100);

    return () => {
      if (timeoutId) clearTimeout(timeoutId);
      clearTimeout(initialTimeout);
    };
  }, [isDemo, demoInterval]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;

    return `${mins.toString().padStart(2, "0")}:${secs
      .toString()
      .padStart(2, "0")}`;
  };

  const handleClick = () => {
    if (disabled) return;

    if (isDemo) {
      setIsDemo(false);
      setInternalListening(false);
      return;
    }

    if (submitted) {
      onStop?.(lastDurationRef.current);
      if (!isControlled) setInternalListening(false);
      return;
    }

    onStart?.();
    if (!isControlled) setInternalListening(true);
  };

  return (
    <div className={cn("w-full py-4", className)}>
      <div className="relative mx-auto flex w-full max-w-xl flex-col items-center gap-2">
        <button
          className={cn(
            "group flex h-20 w-20 items-center justify-center rounded-2xl transition-colors",
            submitted
              ? "bg-transparent"
              : "bg-transparent hover:bg-black/10 dark:hover:bg-white/10",
            disabled && "cursor-not-allowed opacity-50"
          )}
          type="button"
          onClick={handleClick}
          disabled={disabled}
        >
          {submitted ? (
            <div
              className="h-7 w-7 cursor-pointer rounded-sm bg-black animate-spin dark:bg-white"
              style={{ animationDuration: "3s" }}
            />
          ) : (
            <Mic className="h-8 w-8 text-black/70 dark:text-white/70" />
          )}
        </button>

        <span
          className={cn(
            "font-mono text-sm transition-opacity duration-300",
            submitted
              ? "text-black/70 dark:text-white/70"
              : "text-black/30 dark:text-white/30"
          )}
        >
          {formatTime(time)}
        </span>

        <div className="flex h-5 w-80 items-center justify-center gap-0.5">
          {[...Array(visualizerBars)].map((_, i) => (
            <div
              key={i}
              className={cn(
                "w-0.5 rounded-full transition-all duration-300",
                submitted
                  ? "animate-pulse bg-black/50 dark:bg-white/50"
                  : "h-1 bg-black/10 dark:bg-white/10"
              )}
              style={
                submitted && isClient
                  ? {
                      height: `${20 + Math.random() * 80}%`,
                      animationDelay: `${i * 0.05}s`,
                    }
                  : undefined
              }
            />
          ))}
        </div>

        <p className="h-5 text-sm font-bold text-black/70 dark:text-white/70">
          {submitted ? listeningText : idleText}
        </p>
      </div>
    </div>
  );
}
