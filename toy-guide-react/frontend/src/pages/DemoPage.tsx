import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { getToy } from "@/lib/api";
import { getToyIcon } from "@/lib/utils";
import type { Toy } from "@/types/toy";

export default function DemoPage() {
  const { productId = "" } = useParams();
  const [toy, setToy] = useState<Toy | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getToy(productId)
      .then((data) => setToy(data.toy))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [productId]);

  return (
    <div>
      <div className="mb-6 flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
        <div>
          <h1 className="text-4xl font-black tracking-tight text-slate-950">玩法演示</h1>
          <p className="mt-2 text-lg text-slate-600">当前版本使用图文玩法讲解，后续可替换为商品短视频或 3D 展示。</p>
        </div>
        <Button asChild variant="secondary"><Link to="/">返回首页</Link></Button>
      </div>
      {loading && <div className="h-96 animate-pulse rounded-3xl bg-white/70" />}
      {error && <div className="rounded-3xl border border-red-200 bg-red-50 p-5 font-bold text-red-700">{error}</div>}
      {toy && (
        <section className="rounded-3xl border border-slate-200 bg-white/94 p-6 shadow-soft">
          <div className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
            <div className="flex min-h-72 flex-col items-center justify-center rounded-3xl bg-orange-50 text-center">
              <div className="text-8xl">{getToyIcon(toy.category)}</div>
              <div className="mt-4 text-2xl font-black">{toy.toy_name}</div>
              <div className="mt-2 text-slate-500">商品演示占位图</div>
            </div>
            <div>
              <h2 className="text-3xl font-black">{toy.toy_name}</h2>
              <p className="mt-3 text-lg font-bold text-orange-700">{toy.category} / {toy.sub_category}</p>
              <div className="mt-6 rounded-3xl border border-orange-200 bg-orange-50 p-6 text-lg leading-10 text-slate-700">
                {toy.demo_script}
              </div>
              <Button asChild className="mt-6" size="lg" variant="outline">
                <Link to={`/product/${toy.product_id}`}>返回商品详情</Link>
              </Button>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
