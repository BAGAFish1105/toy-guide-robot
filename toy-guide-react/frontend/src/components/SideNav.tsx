import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { AnimatedSidebarText } from "@/components/ui/animated-sidebar-text";

const NAV_ITEMS = [
  {
    id: "home",
    title: "首页",
    path: "/",
  },
  {
    id: "choose",
    title: "帮我选玩具",
    path: "/choose",
  },
  {
    id: "recognize",
    title: "识别玩具",
    path: "/recognize",
  },
  {
    id: "qa",
    title: "问机器人",
    path: "/qa",
  },
  {
    id: "hot",
    title: "热门玩具",
    path: "/hot",
  },
];

const ROUTE_ROBOTS: Record<string, { src: string; alt: string }> = {
  "/": { src: "/images/robot-teddy.png", alt: "智能玩具导购机器人" },
  "/choose": { src: "/images/robot-choose.png", alt: "帮我选玩具机器人" },
  "/recognize": { src: "/images/robot-recognize.png", alt: "拿着放大镜识别玩具的机器人" },
  "/qa": { src: "/images/robot-ask.png", alt: "问机器人" },
};

export default function SideNav() {
  const navigate = useNavigate();
  const location = useLocation();
  const [hoveredIndex, setHoveredIndex] = useState<number | null>(null);
  const routeRobot = ROUTE_ROBOTS[location.pathname];

  return (
    <aside className="fixed inset-y-0 left-0 right-auto z-50 hidden h-screen w-[300px] overflow-y-auto border-r border-orange-100 bg-[#faf9f5] px-8 py-8 text-[#3d3929] shadow-sm lg:flex lg:flex-col">
      <div>
        <p className="mb-2 text-xs font-black uppercase tracking-[0.32em] text-[#c96442]">
          / Toy Guide
        </p>

        <h2 className="text-2xl font-black tracking-tight">
          智能玩具导购
        </h2>
      </div>

      <nav className="mt-14 flex flex-col space-y-5">
        {NAV_ITEMS.map((item, index) => {
          const routeActive = location.pathname === item.path;
          const hoverActive = hoveredIndex === index;
          const active = routeActive || hoverActive;

          return (
            <button
              key={item.id}
              type="button"
              onClick={() => navigate(item.path)}
              onMouseEnter={() => setHoveredIndex(index)}
              onMouseLeave={() => setHoveredIndex(null)}
              className="group text-left"
            >
              <AnimatedSidebarText
                text={item.title}
                active={active}
                className={[
                  "cursor-pointer text-3xl font-black tracking-tighter transition-colors",
                  active
                    ? "text-[#c96442]"
                    : "text-[#3d3929] group-hover:text-[#c96442]",
                ].join(" ")}
              />
            </button>
          );
        })}
      </nav>

      {routeRobot && (
        <div className="mt-8 flex justify-center overflow-visible">
          <img
            src={routeRobot.src}
            alt={routeRobot.alt}
            className={`h-auto object-contain ${location.pathname === "/qa" ? "w-[160px] -translate-x-6 translate-y-6" : "w-[220px]"} ${location.pathname === "/" ? "-translate-x-6" : ""}`}
          />
        </div>
      )}

    </aside>
  );
}
