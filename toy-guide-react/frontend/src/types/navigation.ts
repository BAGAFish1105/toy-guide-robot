export type NavigationStatus =
  | "accepted" | "navigating" | "paused_obstacle" | "arrived"
  | "failed" | "cancelled" | "emergency_stopped";

export interface NavigationTask {
  task_id: string;
  route_id: string;
  target_node: string;
  product_id: string;
  shelf_id: string;
  status: NavigationStatus;
  progress: number;
  current_node: string | null;
  message: string;
  error_code: string | null;
  created_at: number;
}

export interface NavigationActionResponse {
  success: boolean;
  task_id: string | null;
  status: NavigationStatus | null;
  message: string;
}

export interface NavigationHealth {
  online: boolean;
  navigation_ready: boolean;
  current_task_id: string | null;
  battery: number | null;
  mode: "mock" | "real";
}

