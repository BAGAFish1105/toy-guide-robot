import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { getToy } from "@/lib/api";
import { cancelNavigationTask, createNavigationTask, emergencyStop, getNavigationTask } from "@/lib/navigationApi";
import type { NavigationStatus, NavigationTask } from "@/types/navigation";
import type { Toy } from "@/types/toy";

const TERMINAL: NavigationStatus[] = ["arrived", "failed", "cancelled", "emergency_stopped"];
const STATUS_LABEL: Record<NavigationStatus, string> = {
  accepted: "任务已接收", navigating: "正在前往目标货架", paused_obstacle: "前方有障碍，正在等待",
  arrived: "已到达目标货架", failed: "导航任务失败", cancelled: "导航已取消", emergency_stopped: "机器人已紧急停止",
};

export default function NavigationPage() {
  const { productId = "" } = useParams();
  const navigate = useNavigate();
  const startedRef = useRef(false);
  const returnTimerRef = useRef<number | null>(null);
  const [toy, setToy] = useState<Toy | null>(null);
  const [task, setTask] = useState<NavigationTask | null>(null);
  const [taskId, setTaskId] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    if (startedRef.current) return;
    startedRef.current = true;
    getToy(productId).then(async ({ toy: product }) => {
      setToy(product);
      const shelfId = product.shelf_id || (/^[A-J]区/.test(product.shelf_area) ? `shelf_${product.shelf_area[0]}01` : "");
      if (!shelfId) throw new Error("该商品尚未配置可导航货架");
      const created = await createNavigationTask(product.product_id, shelfId);
      if (!created.task_id) throw new Error("后端未返回导航任务编号");
      setTaskId(created.task_id);
    }).catch((reason) => setError(reason instanceof Error ? reason.message : "无法启动实体导航"));
  }, [productId]);

  useEffect(() => {
    if (!taskId) return;
    let active = true;
    const poll = async () => {
      try {
        const next = await getNavigationTask(taskId);
        if (!active) return;
        setTask(next);
        if (TERMINAL.includes(next.status)) {
          returnTimerRef.current = window.setTimeout(() => navigate(`/product/${productId}`, { replace: true }), 1800);
        }
      } catch (reason) {
        if (active) setError(reason instanceof Error ? reason.message : "无法读取导航状态");
      }
    };
    void poll();
    const timer = window.setInterval(() => { if (!task || !TERMINAL.includes(task.status)) void poll(); }, 1000);
    return () => { active = false; window.clearInterval(timer); if (returnTimerRef.current !== null) window.clearTimeout(returnTimerRef.current); };
  }, [navigate, productId, taskId, task?.status]);

  async function cancel() {
    if (!taskId) return;
    try { await cancelNavigationTask(taskId); setTask(await getNavigationTask(taskId)); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "取消导航失败"); }
  }

  async function stopNow() {
    if (!window.confirm("紧急停止会立即中止机器人运动，确定执行吗？")) return;
    try { await emergencyStop(); if (taskId) setTask(await getNavigationTask(taskId)); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "紧急停止失败"); }
  }

  const status = task?.status;
  const ended = status ? TERMINAL.includes(status) : false;
  const progress = status === "arrived" ? 100 : task?.progress ?? 0;

  return (
    <main className="flex min-h-[100dvh] w-full items-center bg-[#faf9f5] px-5 py-8 text-slate-950 md:px-10">
      <div className="mx-auto grid w-full max-w-6xl gap-10 lg:grid-cols-[1fr_1.15fr] lg:items-center">
        <section>
          <p className="text-sm font-black uppercase tracking-[0.26em] text-orange-600">实体导航</p>
          <h1 className="mt-4 max-w-[12ch] text-5xl font-black leading-[0.98] tracking-tighter md:text-7xl">{status ? STATUS_LABEL[status] : error ? "导航未能启动" : "正在连接机器人"}</h1>
          <p className="mt-6 max-w-xl text-lg leading-8 text-slate-600">{toy ? `目标：${toy.toy_name}，${toy.shelf_area}` : "正在读取商品与货架信息，请稍候。"}</p>
        </section>

        <section className="rounded-3xl border border-orange-100 bg-white p-6 shadow-soft md:p-9">
          <div className="flex items-end justify-between gap-6"><div><p className="text-sm font-bold text-slate-500">导航进度</p><p className="mt-2 text-2xl font-black text-slate-900">{task?.message || (error ? "请返回商品页后重试" : "正在创建导航任务")}</p></div><strong className="text-5xl font-black tabular-nums text-orange-600">{progress}%</strong></div>
          <div className="mt-8 h-4 overflow-hidden rounded-full bg-orange-100"><div className="h-full rounded-full bg-orange-600 transition-[width] duration-700" style={{ width: `${progress}%` }} /></div>
          {task && <dl className="mt-8 grid gap-4 border-t border-slate-100 pt-6 sm:grid-cols-2"><div><dt className="text-sm text-slate-500">目标节点</dt><dd className="mt-1 font-black">{task.target_node}</dd></div><div><dt className="text-sm text-slate-500">当前节点</dt><dd className="mt-1 font-black">{task.current_node || "等待出发"}</dd></div></dl>}
          {error && <div className="mt-6 rounded-2xl bg-red-50 p-4 font-bold text-red-700">{error}</div>}
          {ended && <p className="mt-6 font-bold text-orange-700">导航已经结束，即将返回商品详情页面。</p>}
          <div className="mt-8 flex flex-wrap gap-3">
            {!ended && taskId && <><Button variant="outline" onClick={cancel}>取消导航</Button><Button className="bg-red-600 text-white hover:bg-red-700" onClick={stopNow}>紧急停止</Button></>}
            {error && <Button onClick={() => navigate(`/product/${productId}`, { replace: true })}>返回商品详情</Button>}
          </div>
        </section>
      </div>
    </main>
  );
}
