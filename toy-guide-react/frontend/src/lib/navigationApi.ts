import type { NavigationActionResponse, NavigationHealth, NavigationTask } from "@/types/navigation";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

async function navigationRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    ...init,
  });
  if (!response.ok) {
    let message = `导航请求失败（${response.status}）`;
    try {
      const body = await response.json() as { detail?: string | { message?: string } };
      if (typeof body.detail === "string") message = body.detail;
      else if (body.detail?.message) message = body.detail.message;
    } catch { /* use status message */ }
    throw new Error(message);
  }
  return response.json() as Promise<T>;
}

export function createNavigationTask(productId: string, shelfId: string) {
  return navigationRequest<NavigationActionResponse>("/api/navigation/tasks", {
    method: "POST", body: JSON.stringify({ product_id: productId, shelf_id: shelfId }),
  });
}
export function getNavigationTask(taskId: string) {
  return navigationRequest<NavigationTask>(`/api/navigation/tasks/${taskId}`);
}
export function cancelNavigationTask(taskId: string) {
  return navigationRequest<NavigationActionResponse>(`/api/navigation/tasks/${taskId}/cancel`, { method: "POST" });
}
export function emergencyStop() {
  return navigationRequest<NavigationActionResponse>("/api/navigation/emergency-stop", { method: "POST" });
}
export function getNavigationHealth() {
  return navigationRequest<NavigationHealth>("/api/navigation/health");
}

