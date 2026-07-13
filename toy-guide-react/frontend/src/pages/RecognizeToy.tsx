import { useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { assetUrl, getVisionStatus, recognizeImage } from "@/lib/api";
import type { VisionResult, VisionStatus } from "@/types/toy";

const RECOGNIZE_INTERVAL = 800;
const JPEG_QUALITY = 0.8;
const CAPTURE_WIDTH = 640;
const CAPTURE_HEIGHT = 480;
const HISTORY_SIZE = 5;
const STABLE_COUNT = 3;
const CHANGE_COUNT = 3;
const MIN_STABLE_SCORE = 0.2;
const MIN_BRIGHTNESS = 38;

type PredictionHistoryItem = {
  label: string;
  score: number;
  status: "matched" | "uncertain" | "unknown";
};

type RealtimePhase = "scanning" | "stabilizing" | "matched" | "uncertain" | "unknown";

export default function RecognizeToy() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const recognizingRef = useRef(false);
  const historyRef = useRef<PredictionHistoryItem[]>([]);
  const resultHistoryRef = useRef<VisionResult[]>([]);
  const stableLabelRef = useRef<string | null>(null);
  const displayedLabelRef = useRef<string | null>(null);
  const differentLabelCountRef = useRef(0);
  const unknownCountRef = useRef(0);
  const cameraRequestRef = useRef(0);

  const [cameraOn, setCameraOn] = useState(false);
  const [visionStatus, setVisionStatus] = useState<VisionStatus | null>(null);
  const [result, setResult] = useState<VisionResult | null>(null);
  const [realtimePhase, setRealtimePhase] = useState<RealtimePhase>("scanning");
  const [phase, setPhase] = useState("正在启动摄像头…");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const openCamera = useCallback(async () => {
    setError("");
    if (streamRef.current) return;
    const requestId = ++cameraRequestRef.current;
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "environment", width: { ideal: CAPTURE_WIDTH }, height: { ideal: CAPTURE_HEIGHT } },
        audio: false,
      });
      if (requestId !== cameraRequestRef.current) {
        stream.getTracks().forEach((track) => track.stop());
        return;
      }
      streamRef.current = stream;
      setCameraOn(true);
      setRealtimePhase("scanning");
      setPhase("正在连续识别，请将商品保持在画面中央");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "无法打开摄像头");
      setPhase("摄像头启动失败");
    }
  }, []);

  useEffect(() => {
    let active = true;
    getVisionStatus()
      .then((status) => {
        if (!active) return;
        setVisionStatus(status);
        if (!status.ready) setPhase("后端索引尚未准备");
      })
      .catch((reason: Error) => active && setError(reason.message));
    void openCamera();
    return () => {
      active = false;
      cameraRequestRef.current += 1;
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
      recognizingRef.current = false;
    };
  }, [openCamera]);

  useEffect(() => {
    if (!cameraOn || !videoRef.current || !streamRef.current) return;
    videoRef.current.srcObject = streamRef.current;
    void videoRef.current.play().catch(() => undefined);
  }, [cameraOn]);

  function commitResult(response: VisionResult) {
    setResult(response);
    displayedLabelRef.current = response.candidates[0]?.label ?? null;
    setRealtimePhase(response.status);
    setPhase(response.status === "matched" ? "已稳定识别" : response.status === "uncertain" ? "存在多个相近候选" : "当前商品可能不在图库中");
  }

  const handleRealtimeResult = useCallback((response: VisionResult) => {
    const top = response.candidates[0];
    if (!top || response.status === "unknown") {
      unknownCountRef.current += 1;
      if (unknownCountRef.current >= CHANGE_COUNT) {
        stableLabelRef.current = null;
        differentLabelCountRef.current = 0;
        historyRef.current = [];
        resultHistoryRef.current = [];
        displayedLabelRef.current = null;
        setResult(null);
        setRealtimePhase("unknown");
        setPhase("当前商品可能不在图库中");
      }
      return;
    }
    unknownCountRef.current = 0;

    if (stableLabelRef.current && top.label !== stableLabelRef.current) {
      differentLabelCountRef.current += 1;
      if (differentLabelCountRef.current < CHANGE_COUNT) return;
      stableLabelRef.current = null;
      historyRef.current = [];
      resultHistoryRef.current = [];
      displayedLabelRef.current = null;
      setResult(null);
      setRealtimePhase("stabilizing");
    } else {
      differentLabelCountRef.current = 0;
    }

    const item: PredictionHistoryItem = { label: top.label, score: top.score, status: response.status };
    historyRef.current = [...historyRef.current, item].slice(-HISTORY_SIZE);
    resultHistoryRef.current = [...resultHistoryRef.current, response].slice(-HISTORY_SIZE);
    const matching = historyRef.current.filter((entry) => entry.label === top.label && entry.status !== "unknown");
    const averageScore = matching.reduce((sum, entry) => sum + entry.score, 0) / Math.max(matching.length, 1);

    if (matching.length >= STABLE_COUNT && averageScore >= MIN_STABLE_SCORE) {
      stableLabelRef.current = top.label;
      differentLabelCountRef.current = 0;
      const latest = [...resultHistoryRef.current].reverse().find((entry) => entry.candidates[0]?.label === top.label) ?? response;
      if (displayedLabelRef.current === top.label) {
        setRealtimePhase(latest.status);
        setPhase(latest.status === "matched" ? "已稳定识别" : "存在多个相近候选");
      } else {
        commitResult(latest);
      }
    } else {
      setRealtimePhase("stabilizing");
      setPhase(`正在确认：${top.name}`);
    }
  }, []);

  const captureCurrentFrame = useCallback(() => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas || video.readyState < 2 || recognizingRef.current) return;
    const context = canvas.getContext("2d", { willReadFrequently: true });
    if (!context) return;

    canvas.width = CAPTURE_WIDTH;
    canvas.height = CAPTURE_HEIGHT;
    context.drawImage(video, 0, 0, CAPTURE_WIDTH, CAPTURE_HEIGHT);
    const pixels = context.getImageData(0, 0, CAPTURE_WIDTH, CAPTURE_HEIGHT).data;
    let brightness = 0;
    let samplesChecked = 0;
    for (let index = 0; index < pixels.length; index += 64) {
      brightness += (pixels[index] * 0.299) + (pixels[index + 1] * 0.587) + (pixels[index + 2] * 0.114);
      samplesChecked += 1;
    }
    if (brightness / samplesChecked < MIN_BRIGHTNESS) {
      setPhase("画面较暗，请调整商品位置");
      return;
    }

    recognizingRef.current = true;
    setLoading(true);
    canvas.toBlob(async (blob) => {
      if (!blob) {
        recognizingRef.current = false;
        setLoading(false);
        return;
      }
      try {
        const response = await recognizeImage(blob, "realtime-frame.jpg");
        handleRealtimeResult(response);
        setError("");
      } catch (reason) {
        setError(reason instanceof Error ? reason.message : "实时识别失败");
      } finally {
        recognizingRef.current = false;
        setLoading(false);
      }
    }, "image/jpeg", JPEG_QUALITY);
  }, [handleRealtimeResult]);

  useEffect(() => {
    if (!cameraOn) return;
    const intervalId = window.setInterval(captureCurrentFrame, RECOGNIZE_INTERVAL);
    return () => window.clearInterval(intervalId);
  }, [cameraOn, captureCurrentFrame]);

  const statusText = realtimePhase === "scanning" ? "扫描中" : realtimePhase === "stabilizing" ? "确认中" : realtimePhase === "matched" ? "已匹配" : realtimePhase === "uncertain" ? "待确认" : "图库外";

  return (
    <div className="px-5 py-7 md:px-8">
      <header className="mb-6 grid gap-6 xl:grid-cols-[1.08fr_0.92fr] xl:items-start">
        <div><p className="text-sm font-black uppercase tracking-[0.28em] text-orange-500">SigLIP Product Matching</p><h1 className="mt-2 text-4xl font-black tracking-tight text-slate-950 md:text-6xl">玩具实时识别</h1></div>
        <div className="flex items-start justify-end gap-4">
          <Button asChild variant="secondary"><Link to="/">返回首页</Link></Button>
        </div>
      </header>

      <div className="grid gap-6 xl:grid-cols-[1.08fr_0.92fr]">
        <section className="rounded-3xl border border-slate-200 bg-white p-5 shadow-soft md:p-6">
          <div className="relative flex aspect-[4/3] items-center justify-center overflow-hidden rounded-2xl bg-slate-950">
            {cameraOn ? <video ref={videoRef} autoPlay playsInline muted className="h-full w-full object-contain" /> : <div className="px-8 text-center text-slate-400"><p className="font-bold">正在打开摄像头…</p></div>}
            {cameraOn && <div className="absolute left-4 top-4 rounded-full bg-slate-950/75 px-3 py-1.5 text-xs font-black text-white backdrop-blur"><span className="mr-2 inline-block h-2 w-2 rounded-full bg-emerald-400" />实时识别中</div>}
          </div>
          <canvas ref={canvasRef} className="hidden" />
        </section>

        <section className="rounded-3xl border border-slate-200 bg-white p-5 shadow-soft md:p-6">
          <div className="flex flex-wrap items-center justify-between gap-3"><h2 className="text-2xl font-black">识别结果</h2><div className="flex gap-2"><span className="rounded-full bg-orange-50 px-3 py-1 text-xs font-black text-orange-700">{statusText}</span><span className={`rounded-full px-3 py-1 text-xs font-black ${visionStatus?.ready ? "bg-emerald-100 text-emerald-700" : "bg-slate-100 text-slate-600"}`}>{visionStatus?.ready ? `SigLIP · ${visionStatus.class_count} 类` : "索引未就绪"}</span></div></div>
          <div className="mt-4 rounded-2xl bg-slate-50 p-4 font-bold text-slate-700">{loading && <span className="mr-2 inline-block animate-pulse">●</span>}{phase}</div>
          {error && <div className="mt-4 rounded-2xl bg-red-50 p-4 font-bold text-red-700">{error}</div>}
          {result && <div key={result.candidates[0]?.label} className="mt-5 animate-[fadeIn_220ms_ease-out]">
            <div className={`rounded-2xl p-4 ${result.status === "matched" ? "bg-emerald-50 text-emerald-800" : result.status === "uncertain" ? "bg-amber-50 text-amber-900" : "bg-slate-100 text-slate-700"}`}><div className="text-lg font-black">{result.status === "matched" ? "已稳定识别" : result.status === "uncertain" ? "存在多个相近候选" : "当前商品可能不在图库中"}</div><div className="mt-1 flex flex-wrap gap-x-5 text-sm font-bold"><span>Top-1 / Top-2 分差：{result.margin.toFixed(4)}</span><span>推理：{result.inference_ms} ms</span></div></div>
            <div className="mt-4 space-y-3">{result.candidates.map((candidate, index) => <article key={candidate.label} className="grid grid-cols-[92px_1fr] gap-4 rounded-2xl border border-slate-200 p-3 transition-colors duration-200"><img src={assetUrl(candidate.gallery_image_url)} alt={`${candidate.name} 参考图`} className="h-[92px] w-[92px] rounded-xl bg-slate-50 object-contain" /><div className="min-w-0 self-center"><div className="text-xs font-black uppercase tracking-wider text-orange-500">Top {index + 1}</div><h3 className="mt-1 truncate font-black text-slate-950">{candidate.name}</h3><div className="mt-2 flex items-center justify-between text-sm font-bold text-slate-600"><span>类别 {candidate.label}</span><span>{(candidate.score * 100).toFixed(2)}%</span></div><div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-100"><div className="h-full rounded-full bg-orange-500 transition-[width] duration-300" style={{ width: `${Math.max(0, Math.min(100, candidate.score * 100))}%` }} /></div></div></article>)}</div>
          </div>}
          {!result && !error && <p className="mt-5 rounded-2xl border border-dashed border-slate-200 p-8 text-center leading-7 text-slate-500">实时识别稳定后，这里会展示 Top-1、Top-2、Top-3 参考商品及相似度。</p>}
        </section>
      </div>
    </div>
  );
}
