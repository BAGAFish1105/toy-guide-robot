"use client";

import { ReactLenis } from "lenis/react";
import { motion, useScroll, useTransform } from "framer-motion";
import { forwardRef } from "react";
import { useNavigate } from "react-router-dom";

import type { Toy } from "@/types/toy";
import { SparklesText } from "@/components/ui/sparkles-text";

interface StickyScrollProps {
  toys: Toy[];
}

function getToyIcon(category: string) {
  const iconMap: Record<string, string> = {
    积木拼搭: "🧱",
    益智认知: "🧩",
    科学探索: "🔬",
    艺术手工: "🎨",
    车辆模型: "🚗",
    毛绒陪伴: "🧸",
    角色扮演: "🏠",
    音乐玩具: "🎹",
    运动户外: "🏀",
    智能科技: "🤖",
  };

  return iconMap[category] || "🎁";
}

function ToyStickyCard({ toy }: { toy: Toy }) {
  const navigate = useNavigate();
  const icon = getToyIcon(toy.category);

  return (
    <button
      type="button"
      onClick={() => navigate(`/product/${toy.product_id}`)}
      className="group w-full text-left"
    >
      <article className="relative min-h-[320px] overflow-hidden rounded-3xl border border-orange-100 bg-white p-6 shadow-xl transition-all duration-300 hover:-translate-y-1 hover:shadow-2xl">
        <div className="absolute right-5 top-5 rounded-full bg-orange-50 px-3 py-1 text-xs font-black text-orange-600">
          {toy.shelf_area}
        </div>

        <div className="mb-5 flex h-20 w-20 items-center justify-center rounded-3xl bg-gradient-to-br from-orange-50 to-orange-100 text-5xl shadow-inner">
          {icon}
        </div>

        <div className="mb-4 flex flex-wrap gap-2">
          <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-600">
            {toy.category}
          </span>
          <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-bold text-blue-600">
            {toy.sub_category}
          </span>
        </div>

        <h3 className="text-xl font-black leading-tight tracking-tight text-slate-950">
          {toy.toy_name}
        </h3>

        <div className="mt-4 grid grid-cols-2 gap-2">
          <div className="rounded-2xl bg-slate-50 p-3">
            <p className="text-xs font-bold text-slate-400">适合年龄</p>
            <p className="mt-1 text-base font-black text-slate-900">
              {toy.age_min}-{toy.age_max} 岁
            </p>
          </div>

          <div className="rounded-2xl bg-slate-50 p-3">
            <p className="text-xs font-bold text-slate-400">价格范围</p>
            <p className="mt-1 text-base font-black text-slate-900">
              {toy.price_min}-{toy.price_max} 元
            </p>
          </div>
        </div>

        <p className="mt-4 line-clamp-2 text-sm leading-6 text-slate-500">
          {toy.selling_points}
        </p>

        <div className="mt-4 inline-flex rounded-full bg-orange-500 px-5 py-2 text-sm font-black text-white transition group-hover:bg-orange-600">
          查看详情
        </div>
      </article>
    </button>
  );
}

const StickyScroll = forwardRef<HTMLElement, StickyScrollProps>(
  ({ toys }, ref) => {
    const leftToys = toys.filter((_, index) => index % 3 === 0);
    const middleToys = toys.filter((_, index) => index % 3 === 1);
    const rightToys = toys.filter((_, index) => index % 3 === 2);
    const { scrollYProgress } = useScroll();
    const heroTextOpacity = useTransform(scrollYProgress, [0, 0.82, 1], [1, 1, 0]);
    const heroTextY = useTransform(scrollYProgress, [0, 0.82, 1], [0, 0, -80]);

    return (
      <ReactLenis root>
        <main ref={ref} className="bg-slate-950">
          <section className="sticky top-0 grid h-screen w-full place-content-center overflow-hidden bg-slate-950 text-white">
            <div className="absolute bottom-0 left-0 right-0 top-0 bg-[linear-gradient(to_right,#ffffff14_1px,transparent_1px),linear-gradient(to_bottom,#ffffff14_1px,transparent_1px)] bg-[size:54px_54px] [mask-image:radial-gradient(ellipse_60%_50%_at_50%_0%,#000_70%,transparent_100%)]" />

            <motion.div
              className="relative z-10 px-8 text-center"
              style={{
                opacity: heroTextOpacity,
                y: heroTextY,
              }}
            >
              <SparklesText
                text="/ Hot Toys"
                sparklesCount={6}
                colors={{
                  first: "#fb923c",
                  second: "#facc15",
                }}
                className="mb-6 bg-gradient-to-b from-orange-300 via-orange-400 to-orange-900 bg-clip-text text-sm font-black uppercase tracking-[0.35em] text-transparent"
              />

              <SparklesText
                text="热门玩具推荐"
                sparklesCount={14}
                colors={{
                  first: "#fb923c",
                  second: "#facc15",
                }}
                className="bg-gradient-to-b from-white via-orange-100 to-slate-600 bg-clip-text text-5xl font-black leading-[120%] tracking-tight text-transparent md:text-7xl"
              />

              <SparklesText
                text="下滑浏览精选商品"
                sparklesCount={12}
                colors={{
                  first: "#38bdf8",
                  second: "#facc15",
                }}
                className="mt-4 bg-gradient-to-b from-white via-sky-100 to-slate-700 bg-clip-text text-4xl font-black leading-[120%] tracking-tight text-transparent md:text-6xl"
              />
            </motion.div>
          </section>

          <section className="w-full bg-slate-950 px-4 pb-20 text-white md:px-8">
            <div className="grid grid-cols-1 gap-3 lg:grid-cols-12">
              <div className="grid content-start gap-3 lg:col-span-4">
                {leftToys.map((toy) => (
                  <ToyStickyCard key={toy.product_id} toy={toy} />
                ))}
              </div>

              <div className="grid content-start gap-6 lg:sticky lg:top-6 lg:col-span-4 lg:h-[calc(100vh-48px)]">
                {middleToys.slice(0, 2).map((toy) => (
                  <ToyStickyCard key={toy.product_id} toy={toy} />
                ))}
              </div>

              <div className="grid content-start gap-2 lg:col-span-4">
                {rightToys.map((toy) => (
                  <ToyStickyCard key={toy.product_id} toy={toy} />
                ))}
              </div>
            </div>
          </section>

          <footer className="bg-slate-950">
            <h1 className="translate-y-12 bg-gradient-to-r from-gray-300 to-gray-700 bg-clip-text text-center text-[13vw] font-black uppercase leading-[100%] text-transparent">
              toys
            </h1>

            <div className="relative z-10 grid h-36 place-content-center rounded-tl-full rounded-tr-full bg-black text-2xl text-white" />
          </footer>
        </main>
      </ReactLenis>
    );
  },
);

StickyScroll.displayName = "StickyScroll";

export default StickyScroll;
