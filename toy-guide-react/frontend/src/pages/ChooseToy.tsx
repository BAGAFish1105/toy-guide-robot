import type { ReactNode } from "react";
import { useEffect, useState } from "react";
import useEmblaCarousel from "embla-carousel-react";
import { Link } from "react-router-dom";
import ToyCard from "@/components/ToyCard";
import { Button } from "@/components/ui/button";
import { getToys, recommendToys } from "@/lib/api";
import type { Toy } from "@/types/toy";

const purposes = ["生日礼物", "益智学习", "亲子互动", "日常玩具", "节日礼物", "户外活动"];

export default function ChooseToy() {
  const [allToys, setAllToys] = useState<Toy[]>([]);
  const [childAge, setChildAge] = useState(5);
  const [maxBudget, setMaxBudget] = useState(150);
  const [purpose, setPurpose] = useState("生日礼物");
  const [categories, setCategories] = useState<string[]>([]);
  const [guideText, setGuideText] = useState("");
  const [results, setResults] = useState<Toy[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [recommendCarouselRef, recommendCarouselApi] = useEmblaCarousel({
    align: "start",
    loop: true,
    dragFree: false,
    skipSnaps: false,
  });

  useEffect(() => {
    getToys()
      .then((data) => setAllToys(data.toys))
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    recommendCarouselApi?.reInit();
  }, [recommendCarouselApi, results]);

  const categoryOptions = Array.from(new Set(allToys.map((toy) => toy.category))).sort();
  const selectedCategory = categories[0] ?? "";

  async function submit() {
    setLoading(true);
    setError("");
    setGuideText("");
    try {
      const data = await recommendToys({
        child_age: childAge,
        max_budget: maxBudget,
        purpose,
        categories,
      });
      setGuideText(data.guide_text);
      setResults(data.toys);
    } catch (err) {
      setError(err instanceof Error ? err.message : "推荐失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="px-8 py-12">
      <Header title="选购玩具" />
      <div className="grid gap-6 xl:grid-cols-[0.82fr_1.18fr]">
        <section className="rounded-3xl border border-slate-200 bg-white/94 p-6 shadow-soft">
          <h2 className="text-2xl font-black">需求询问</h2>
          <div className="mt-5 space-y-5">
            <Field label={`孩子年龄：${childAge} 岁`}>
              <input className="w-full" type="range" min={0} max={12} value={childAge} onChange={(event) => setChildAge(Number(event.target.value))} />
            </Field>
            <Field label={`最高预算：${maxBudget} 元`}>
              <input className="w-full" type="range" min={20} max={500} step={10} value={maxBudget} onChange={(event) => setMaxBudget(Number(event.target.value))} />
            </Field>
            <Field label="购买用途">
              <select className="field" value={purpose} onChange={(event) => setPurpose(event.target.value)}>
                {purposes.map((item) => <option key={item}>{item}</option>)}
              </select>
            </Field>
            <Field label="玩具分类">
              <select
                className="field"
                value={selectedCategory}
                onChange={(event) => {
                  const value = event.target.value;
                  setCategories(value ? [value] : []);
                }}
              >
                <option value="">全部分类</option>
                {categoryOptions.map((category) => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </select>
            </Field>
            <Button onClick={submit} disabled={loading} size="lg" className="h-16 w-full text-lg">
              {loading ? "正在生成推荐" : "生成推荐"}
            </Button>
          </div>
        </section>
        <section className="min-w-0">
          <div className="rounded-3xl border border-slate-200 bg-white/94 p-6 shadow-soft">
            <h2 className="text-2xl font-black">推荐结果</h2>
            {error && <div className="mt-4 rounded-2xl bg-red-50 p-4 font-bold text-red-700">{error}</div>}
            {!error && !guideText && results.length === 0 && <p className="mt-4 rounded-2xl bg-orange-50 p-5 text-slate-600">请先填写左侧需求，然后点击“生成推荐”。</p>}
            {guideText && <div className="mt-4 rounded-3xl bg-orange-50 p-5 text-base leading-8 text-slate-700 whitespace-pre-wrap">{guideText}</div>}
          </div>
          {loading && <div className="mt-5 h-72 animate-pulse rounded-3xl bg-white/70" />}
          {!loading && results.length > 0 && (
            <div ref={recommendCarouselRef} className="mt-5 w-full min-w-0 overflow-hidden touch-pan-y">
              <div className="-ml-5 flex cursor-grab select-none active:cursor-grabbing">
                {results.map((toy) => (
                  <div key={toy.product_id} className="w-[290px] min-w-0 shrink-0 grow-0 basis-[290px] pl-5">
                    <ToyCard toy={toy} hideDescription />
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

function Header({ title }: { title: string }) {
  return (
    <div className="mb-4 grid gap-6 xl:grid-cols-[0.82fr_1.18fr] xl:items-start">
      <div>
        <p className="mb-3 text-sm font-black uppercase tracking-[0.32em] text-orange-500">
          Choose a Toy
        </p>

        <h1 className="text-6xl font-black tracking-tight text-slate-950">
          {title}
        </h1>

      </div>
      <div className="flex items-start justify-end gap-4">
        <Button asChild variant="secondary"><Link to="/">返回首页</Link></Button>
      </div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-2 block text-sm font-black text-slate-700">{label}</span>
      {children}
    </label>
  );
}
