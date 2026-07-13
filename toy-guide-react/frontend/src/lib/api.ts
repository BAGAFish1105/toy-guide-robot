import type { ChatMessage, Toy, VisionResult, VisionSample, VisionStatus } from "@/types/toy";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    ...init,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function getToys() {
  return request<{ toys: Toy[] }>("/api/toys");
}

export function getToy(productId: string) {
  return request<{ toy: Toy }>(`/api/toys/${productId}`);
}

export function getHotToys() {
  return request<{ toys: Toy[] }>("/api/hot-toys");
}

export function recommendToys(payload: {
  child_age: number;
  max_budget: number;
  purpose: string;
  categories: string[];
}) {
  return request<{ toys: Toy[]; guide_text: string; error?: string }>("/api/recommend", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function askRobot(payload: { question: string; history: ChatMessage[] }) {
  return request<{ answer: string; related_toys: Toy[]; error?: string }>("/api/ask", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function recognizeToy(payload: { mock_product_id: string }) {
  return request<{ toy: Toy; intro_text: string; error?: string }>("/api/recognize", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function assetUrl(path: string) {
  if (!path) return "";
  if (/^(https?:|blob:|data:)/.test(path)) return path;
  return `${API_BASE}${path.startsWith("/") ? path : `/${path}`}`;
}

export function getVisionStatus() {
  return request<VisionStatus>("/api/vision/status");
}

export function getVisionSamples() {
  return request<{ samples: VisionSample[] }>("/api/vision/samples");
}

export async function recognizeImage(image: Blob, filename = "capture.jpg"): Promise<VisionResult> {
  const formData = new FormData();
  formData.append("image", image, filename);
  const response = await fetch(`${API_BASE}/api/vision/recognize`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    let message = `识别请求失败（${response.status}）`;
    try {
      const body = await response.json() as { detail?: string };
      if (body.detail) message = body.detail;
    } catch {
      // Keep the status-based fallback for non-JSON responses.
    }
    throw new Error(message);
  }
  return response.json() as Promise<VisionResult>;
}
