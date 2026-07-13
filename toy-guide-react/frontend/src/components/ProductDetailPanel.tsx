import type { ReactNode } from "react";
import { getToyIcon } from "@/lib/utils";
import type { Toy } from "@/types/toy";

export default function ProductDetailPanel({ toy }: { toy: Toy }) {
  return (
    <section className="rounded-3xl border border-slate-200 bg-white/94 p-6 shadow-soft lg:p-8">
      <div className="grid gap-8 lg:grid-cols-[0.9fr_1.1fr]">
        <div className="flex min-h-[360px] flex-col items-center justify-center rounded-3xl border border-orange-200 bg-gradient-to-b from-white to-orange-50 p-8">
          <div className="flex h-40 w-40 items-center justify-center rounded-3xl border border-orange-100 bg-white text-8xl shadow-lg shadow-orange-500/10">
            {getToyIcon(toy.category)}
          </div>
          <p className="mt-5 text-base font-black text-orange-700">商品图片展示区</p>
          <p className="mt-1 text-sm text-orange-600">后续可替换为真实图片</p>
        </div>
        <div>
          <h1 className="text-4xl font-black tracking-tight text-slate-950">{toy.toy_name}</h1>
          <div className="mt-4 flex flex-wrap gap-2">
            <Badge>{toy.category}</Badge>
            <Badge className="bg-blue-50 text-blue-700">{toy.sub_category}</Badge>
            <Badge className="bg-slate-100 text-slate-700">{toy.budget_level}</Badge>
          </div>
          <div className="mt-6 grid grid-cols-1 gap-4 md:grid-cols-2">
            <Info label="适合年龄" value={`${toy.age_min} - ${toy.age_max} 岁`} />
            <Info label="价格范围" value={`${toy.price_min} - ${toy.price_max} 元`} />
            <Info label="能力培养" value={toy.ability_focus} />
            <Info label="货架位置" value={toy.shelf_area} />
          </div>
          <div className="mt-6 rounded-3xl border-l-4 border-orange-500 bg-orange-50 p-5 text-base leading-8 text-slate-700">
            <span className="font-black text-orange-700">推荐卖点：</span>
            <br />
            {toy.selling_points}
          </div>
        </div>
      </div>
      <div className="mt-6 grid gap-4 lg:grid-cols-3">
        <SectionCard title="玩法说明" content={toy.demo_script} />
        <SectionCard title="安全提示" content={toy.safety_notes} />
        <SectionCard title="货架引导" content={`这款商品位于：${toy.shelf_area}。顾客可以根据货架位置前往对应区域查看实物。`} />
      </div>
    </section>
  );
}

function Badge({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <span className={`rounded-full border border-orange-200 bg-orange-50 px-4 py-2 text-sm font-black text-orange-700 ${className}`}>{children}</span>;
}

function Info({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
      <div className="text-sm font-bold text-slate-500">{label}</div>
      <div className="mt-2 text-lg font-black text-slate-950">{value}</div>
    </div>
  );
}

function SectionCard({ title, content }: { title: string; content: string }) {
  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-5">
      <h3 className="text-xl font-black text-slate-950">{title}</h3>
      <p className="mt-3 text-base leading-8 text-slate-700">{content}</p>
    </div>
  );
}
