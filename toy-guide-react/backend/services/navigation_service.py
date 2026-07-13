from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path

from pydantic import ValidationError

from clients.chassis_client import ChassisClient, ChassisError
from models.navigation import NavigationHealth, NavigationTask


TERMINAL = {"arrived", "failed", "cancelled", "emergency_stopped"}


class NavigationService:
    def __init__(self, routes_path: Path) -> None:
        mode = os.getenv("NAVIGATION_MODE", "mock").lower()
        self.mode = mode if mode in {"mock", "real"} else "mock"
        self.routes_path = routes_path
        self.tasks: dict[str, NavigationTask] = {}
        self.client = ChassisClient(
            os.getenv("CHASSIS_BASE_URL", ""),
            float(os.getenv("CHASSIS_TIMEOUT_SECONDS", "5")),
        )

    def routes(self) -> dict:
        try:
            data = json.loads(self.routes_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError("导航路线配置不可用") from exc
        return data

    def route_for(self, shelf_id: str) -> dict | None:
        return self.routes().get(shelf_id)

    async def create(self, product_id: str, shelf_id: str) -> NavigationTask:
        route = self.route_for(shelf_id)
        if route is None:
            raise KeyError(shelf_id)
        task_id = f"nav_{time.strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}"
        task = NavigationTask(
            task_id=task_id, route_id=route["route_id"], target_node=route["target_node"],
            product_id=product_id, shelf_id=shelf_id, created_at=time.time(),
        )
        if self.mode == "real":
            response = await self.client.start(task.model_dump(include={"task_id", "route_id", "target_node", "product_id"}))
            if response.get("accepted") is False or response.get("success") is False:
                raise ChassisError("底盘未接受导航任务", "CHASSIS_REJECTED", 409)
        self.tasks[task_id] = task
        return task

    def _mock_update(self, task: NavigationTask) -> NavigationTask:
        if task.status in TERMINAL:
            return task
        elapsed = time.time() - task.created_at
        if elapsed < 1:
            return task
        progress = min(100, int((elapsed - 1) / 14 * 100))
        task.progress = progress
        task.status = "arrived" if progress >= 100 else "navigating"
        task.message = "已到达目标货架" if task.status == "arrived" else "正在前往目标货架"
        task.current_node = task.target_node if task.status == "arrived" else f"route_progress_{progress}"
        return task

    async def get(self, task_id: str) -> NavigationTask | None:
        task = self.tasks.get(task_id)
        if task is None:
            return None
        if self.mode == "mock":
            return self._mock_update(task)
        if task.status not in TERMINAL:
            data = await self.client.task(task_id)
            updates = {field: data[field] for field in ("status", "progress", "current_node", "message", "error_code") if field in data}
            try:
                task = NavigationTask.model_validate({**task.model_dump(), **updates})
            except ValidationError as exc:
                raise ChassisError("底盘任务状态格式不正确", "INVALID_CHASSIS_RESPONSE") from exc
            self.tasks[task_id] = task
        return task

    async def cancel(self, task_id: str) -> NavigationTask | None:
        task = self.tasks.get(task_id)
        if task is None:
            return None
        if task.status in TERMINAL:
            return task
        if self.mode == "real":
            await self.client.cancel(task_id)
        task.status, task.message = "cancelled", "导航任务已取消"
        return task

    async def emergency_stop(self) -> list[NavigationTask]:
        if self.mode == "real":
            await self.client.emergency_stop()
        affected = []
        for task in self.tasks.values():
            if task.status not in TERMINAL:
                task.status, task.message = "emergency_stopped", "导航已紧急停止"
                affected.append(task)
        return affected

    async def health(self) -> NavigationHealth:
        current = next((t.task_id for t in self.tasks.values() if t.status not in TERMINAL), None)
        if self.mode == "mock":
            return NavigationHealth(online=True, navigation_ready=True, current_task_id=current, battery=82, mode="mock")
        data = await self.client.health()
        return NavigationHealth(
            online=bool(data.get("online", True)), navigation_ready=bool(data.get("navigation_ready", False)),
            current_task_id=data.get("current_task_id", current), battery=data.get("battery"), mode="real",
        )
