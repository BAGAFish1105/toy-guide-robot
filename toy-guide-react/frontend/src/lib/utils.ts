import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function getToyIcon(category: string) {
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

export function getShelfRouteText(shelfArea: string) {
  if (shelfArea.startsWith("A区")) {
    return "从入口导购屏出发 → 向左前方走约 8 米 → 到达 A 区 → 查看对应货架";
  }
  if (shelfArea.startsWith("B区")) {
    return "从入口导购屏出发 → 向右前方走约 10 米 → 到达 B 区第二排 → 查看对应货架";
  }
  if (shelfArea.startsWith("C区")) {
    return "从入口导购屏出发 → 沿主通道直走约 12 米 → 到达 C 区 → 查看对应货架";
  }
  if (shelfArea.startsWith("D区")) {
    return "从入口导购屏出发 → 向右转进入互动玩具区 → 到达 D 区 → 查看对应货架";
  }
  return "从入口导购屏出发 → 按店内分区指示牌前往对应货架";
}
