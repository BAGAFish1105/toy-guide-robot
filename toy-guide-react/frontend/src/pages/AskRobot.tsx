import { useEffect, useState } from "react";
import useEmblaCarousel from "embla-carousel-react";
import { Link } from "react-router-dom";
import ToyCard from "@/components/ToyCard";
import VoiceInput from "@/components/VoiceInput";
import { Button } from "@/components/ui/button";
import { askRobot } from "@/lib/api";
import type { ChatMessage, Toy } from "@/types/toy";

export default function AskRobot() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [latestQuestion, setLatestQuestion] = useState("");
  const [latestAnswer, setLatestAnswer] = useState("");
  const [relatedToys, setRelatedToys] = useState<Toy[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [relatedCarouselRef, relatedCarouselApi] = useEmblaCarousel({
    align: "start",
    loop: true,
    dragFree: false,
    skipSnaps: false,
  });

  useEffect(() => {
    relatedCarouselApi?.reInit();
  }, [relatedCarouselApi, relatedToys]);

  async function submitQuestion(question: string) {
    const trimmed = question.trim();
    if (!trimmed) return;

    const nextMessages: ChatMessage[] = [...messages, { role: "user", content: trimmed }];
    setMessages(nextMessages);
    setLatestQuestion(trimmed);
    setLoading(true);
    setError("");

    try {
      const data = await askRobot({ question: trimmed, history: messages });
      const assistantMessage: ChatMessage = { role: "assistant", content: data.answer };
      setMessages([...nextMessages, assistantMessage]);
      setLatestAnswer(data.answer);
      setRelatedToys(data.related_toys);
    } catch (err) {
      setError(err instanceof Error ? err.message : "问答失败");
    } finally {
      setLoading(false);
    }
  }

  function clear() {
    setMessages([]);
    setLatestQuestion("");
    setLatestAnswer("");
    setRelatedToys([]);
    setError("");
  }

  return (
    <div className="px-8 py-12">
      <div className="mb-8 grid gap-6 xl:grid-cols-[0.8fr_1.2fr] xl:items-start">
        <div>
          <p className="mb-3 text-sm font-black uppercase tracking-[0.32em] text-orange-500">
            Ask the Robot
          </p>

          <h1 className="text-6xl font-black tracking-tight text-slate-950">
            问机器人
          </h1>
        </div>
        <div className="flex items-start justify-end gap-4">
          <div className="flex gap-3">
            <Button onClick={clear} variant="secondary">清空对话</Button>
            <Button asChild variant="secondary"><Link to="/">返回首页</Link></Button>
          </div>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
        <section>
          <div className="rounded-3xl border border-slate-200 bg-white/94 p-6 shadow-soft">
            <h2 className="mt-4 text-3xl font-black">想了解什么玩具？</h2>
            <p className="mt-3 text-base leading-8 text-slate-600">可以询问推荐、适合年龄、安全性、玩法、价格范围和货架位置。</p>
          </div>
          <div className="mt-5">
            <VoiceInput label={latestAnswer ? "开始语音追问" : "开始语音提问"} onResult={submitQuestion} disabled={loading} />
          </div>
          {latestQuestion && (
            <div className="mt-5 rounded-3xl border border-slate-200 bg-white/94 p-6 shadow-soft">
              <div className="text-sm font-black text-slate-500">用户问题</div>
              <div className="mt-2 text-2xl font-black leading-10 text-slate-950">{latestQuestion}</div>
            </div>
          )}
        </section>

        <section className="min-w-0 space-y-5">
          {error && <div className="rounded-3xl border border-red-200 bg-red-50 p-5 font-bold text-red-700">{error}</div>}
          {!latestAnswer && !loading && !error && (
            <div className="rounded-3xl border border-dashed border-slate-300 bg-white/75 p-8 text-center text-slate-600">
              等待语音提问。
            </div>
          )}
          {loading && <div className="h-64 animate-pulse rounded-3xl bg-white/70" />}
          {latestAnswer && (
            <div className="rounded-3xl border border-slate-200 bg-white/94 p-6 shadow-soft">
              <div className="text-sm font-black text-green-700">机器人回答</div>
              <div className="mt-3 whitespace-pre-wrap text-lg leading-10 text-slate-700">{latestAnswer}</div>
            </div>
          )}
          {relatedToys.length > 0 && (
            <div className="min-w-0">
              <h2 className="mb-4 text-2xl font-black">相关玩具</h2>
              <div ref={relatedCarouselRef} className="w-full min-w-0 overflow-hidden touch-pan-y">
                <div className="-ml-5 flex cursor-grab select-none active:cursor-grabbing">
                  {relatedToys.map((toy) => (
                    <div key={toy.product_id} className="w-[290px] min-w-0 shrink-0 grow-0 basis-[290px] pl-5">
                      <ToyCard toy={toy} hideDescription />
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
