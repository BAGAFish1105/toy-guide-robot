import type { ReactNode } from "react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import type { Toy } from "@/types/toy";

type ActionType = "staff" | "phone" | "";

export default function PurchaseActions({ toy }: { toy: Toy }) {
  const navigate = useNavigate();
  const [action, setAction] = useState<ActionType>("");

  return (
    <section className="mt-6 rounded-3xl border border-slate-200 bg-white/94 p-6 shadow-soft">
      <h2 className="text-2xl font-black text-slate-950">下一步可以这样做</h2>
      <p className="mt-2 text-slate-600">启动实体导航、呼叫店员协助，或把商品信息发送到手机。</p>
      <div className="mt-5 grid gap-3 md:grid-cols-3">
        <Button onClick={() => navigate(`/navigation/${toy.product_id}`)}>带我去货架</Button>
        <Button onClick={() => setAction("staff")} variant="secondary">呼叫店员</Button>
        <Button onClick={() => setAction("phone")} variant="outline">发送到手机</Button>
      </div>
      {action === "staff" && <Result title="店员协助"><p>已记录协助请求，目标为 <b>{toy.toy_name}</b>（{toy.shelf_area}）。</p></Result>}
      {action === "phone" && <Result title="发送到手机"><p>请使用手机扫描商品二维码，保存商品信息和货架位置。</p><div className="mt-4 h-36 w-36 rounded-2xl border-[10px] border-white bg-[linear-gradient(90deg,#0f172a_10px,transparent_10px),linear-gradient(#0f172a_10px,transparent_10px)] bg-[length:24px_24px] shadow-lg" /></Result>}
    </section>
  );
}

function Result({ title, children }: { title: string; children: ReactNode }) {
  return <div className="mt-5 rounded-3xl border border-orange-200 bg-orange-50 p-5 text-base leading-8 text-slate-700"><h3 className="mb-3 text-xl font-black text-orange-800">{title}</h3>{children}</div>;
}
