import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { getToyIcon } from "@/lib/utils";
import type { Toy } from "@/types/toy";

export default function ToyCard({ toy, detailLink, hideDescription = false }: { toy: Toy; detailLink?: string; hideDescription?: boolean }) {
  return (
    <article className="rounded-3xl border border-slate-200 bg-white/92 p-5 shadow-soft">
      <div className="flex min-h-56 flex-col">
        <div className="flex items-start gap-4">
          <div className="flex h-20 w-20 shrink-0 items-center justify-center rounded-3xl border border-orange-100 bg-orange-50 text-5xl">
            {getToyIcon(toy.category)}
          </div>
          <div>
            <h3 className="text-xl font-black leading-snug text-slate-950">{toy.toy_name}</h3>
            <p className="mt-2 text-sm font-bold text-orange-700">{toy.category} / {toy.sub_category}</p>
          </div>
        </div>
        <div className="mt-5 grid grid-cols-2 gap-3 text-sm">
          <Info label="适龄" value={`${toy.age_min} - ${toy.age_max} 岁`} />
          <Info label="价格" value={`${toy.price_min} - ${toy.price_max} 元`} />
          <Info label="能力" value={toy.ability_focus} />
          <Info label="货架" value={toy.shelf_area} />
        </div>
        {!hideDescription && <p className="mt-4 flex-1 rounded-2xl bg-orange-50 p-4 text-sm leading-7 text-slate-700">{toy.selling_points}</p>}
        <Button asChild className="mt-5 w-full" variant="outline">
          <Link to={detailLink || `/product/${toy.product_id}`}>查看详情</Link>
        </Button>
      </div>
    </article>
  );
}

function Info({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-2xl bg-slate-50 p-3">
      <div className="text-xs font-bold text-slate-500">{label}</div>
      <div className="mt-1 text-sm font-black text-slate-900">{value}</div>
    </div>
  );
}
