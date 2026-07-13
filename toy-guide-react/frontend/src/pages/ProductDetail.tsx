import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import ProductDetailPanel from "@/components/ProductDetailPanel";
import PurchaseActions from "@/components/PurchaseActions";
import { Button } from "@/components/ui/button";
import { getToy } from "@/lib/api";
import type { Toy } from "@/types/toy";

export default function ProductDetail() {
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
          <h1 className="text-4xl font-black tracking-tight text-slate-950">商品详情</h1>
          <p className="mt-2 text-lg text-slate-600">查看商品信息、玩法说明、安全提示和货架位置。</p>
        </div>
        <Button asChild variant="secondary"><Link to="/">返回首页</Link></Button>
      </div>
      {loading && <div className="h-[520px] animate-pulse rounded-3xl bg-white/70" />}
      {error && <div className="rounded-3xl border border-red-200 bg-red-50 p-5 font-bold text-red-700">{error}</div>}
      {toy && (
        <>
          <ProductDetailPanel toy={toy} />
          <div className="mt-6 grid gap-3 md:grid-cols-2">
            <Button asChild size="lg"><Link to={`/demo/${toy.product_id}`}>查看玩法演示</Link></Button>
            <Button asChild size="lg" variant="secondary"><Link to="/hot">返回热门玩具</Link></Button>
          </div>
          <PurchaseActions toy={toy} />
        </>
      )}
    </div>
  );
}
