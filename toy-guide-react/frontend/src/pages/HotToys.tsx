import { useEffect, useState } from "react";

import { getHotToys } from "@/lib/api";
import StickyScroll from "@/components/ui/sticky-scroll";
import type { Toy } from "@/types/toy";

export default function HotToys() {
  const [toys, setToys] = useState<Toy[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadHotToys() {
      try {
        setLoading(true);
        setError("");

        const data = await getHotToys();
        setToys(data.toys || []);
      } catch (err) {
        console.error(err);
        setError("热门玩具加载失败，请检查后端是否启动。");
      } finally {
        setLoading(false);
      }
    }

    loadHotToys();
  }, []);

  if (loading) {
    return (
      <main className="grid min-h-screen place-content-center bg-slate-950 text-white">
        <div className="text-center">
          <div className="mx-auto mb-5 h-12 w-12 animate-spin rounded-full border-4 border-white/20 border-t-orange-400" />
          <p className="text-lg font-black">正在加载热门玩具...</p>
        </div>
      </main>
    );
  }

  if (error) {
    return (
      <main className="grid min-h-screen place-content-center bg-slate-950 px-8 text-white">
        <div className="max-w-xl rounded-3xl border border-red-400/30 bg-red-500/10 p-8 text-center">
          <h1 className="text-2xl font-black text-red-300">加载失败</h1>
          <p className="mt-4 text-white/70">{error}</p>
        </div>
      </main>
    );
  }

  return <StickyScroll toys={toys} />;
}
