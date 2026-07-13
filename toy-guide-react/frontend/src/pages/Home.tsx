import {
  Camera,
  Flame,
  Gift,
  MessageCircle,
} from "lucide-react";

import {
  ServiceCarousel,
  type Service,
} from "@/components/ui/services-card";

const services: Service[] = [
  {
    number: "001",
    title: "帮我选玩具",
    description: "根据孩子年龄、预算、兴趣和购买用途，智能推荐合适的玩具。",
    icon: Gift,
    gradient:
      "from-purple-100 to-purple-200 dark:from-purple-900/50 dark:to-purple-800/50",
    path: "/choose",
  },
  {
    number: "002",
    title: "识别玩具",
    description: "拍摄玩具照片，识别商品信息，并查看对应详情和玩法。",
    icon: Camera,
    gradient:
      "from-green-100 to-green-200 dark:from-green-900/50 dark:to-green-800/50",
    path: "/recognize",
  },
  {
    number: "003",
    title: "问机器人",
    description: "询问玩法、适龄、安全性、价格范围和货架位置。",
    icon: MessageCircle,
    gradient:
      "from-red-100 to-red-200 dark:from-red-900/50 dark:to-red-800/50",
    path: "/qa",
  },
  {
    number: "004",
    title: "热门玩具",
    description: "快速浏览热门推荐，适合顾客不知道买什么时直接查看。",
    icon: Flame,
    gradient:
      "from-blue-100 to-blue-200 dark:from-blue-900/50 dark:to-blue-800/50",
    path: "/hot",
  },
];

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-orange-50 via-slate-50 to-blue-50 px-8 py-12">
      <section className="mx-auto mb-6 max-w-6xl">
        <div>
          <p className="mb-3 text-sm font-black uppercase tracking-[0.32em] text-orange-500">
            AI Toy Guide
          </p>

          <h1 className="text-6xl font-black tracking-tight text-slate-950">
            智能玩具导购机器人
          </h1>

          <p className="mt-5 max-w-2xl text-lg leading-8 text-slate-500">
            选择你想使用的导购功能，小玩会帮你完成推荐、识别、问答和热门玩具浏览。
          </p>
        </div>

      </section>

      <ServiceCarousel services={services} />
    </main>
  );
}
