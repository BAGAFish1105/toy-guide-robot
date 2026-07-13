from __future__ import annotations

import httpx


class ChassisError(RuntimeError):
    def __init__(self, message: str, code: str = "CHASSIS_ERROR", status_code: int = 502):
        super().__init__(message)
        self.code = code
        self.status_code = status_code


class ChassisClient:
    def __init__(self, base_url: str, timeout: float = 5.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def _request(self, method: str, path: str, json: dict | None = None) -> dict:
        if not self.base_url:
            raise ChassisError("真实模式未配置 CHASSIS_BASE_URL", "CHASSIS_URL_MISSING", 503)
        try:
            async with httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout) as client:
                response = await client.request(method, path, json=json)
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise ChassisError("底盘请求超时", "CHASSIS_TIMEOUT", 504) from exc
        except httpx.ConnectError as exc:
            raise ChassisError("无法连接底盘服务", "CHASSIS_OFFLINE", 503) from exc
        except httpx.HTTPStatusError as exc:
            code = "CHASSIS_BUSY" if exc.response.status_code == 409 else "CHASSIS_REJECTED"
            raise ChassisError("底盘服务拒绝请求", code, 409 if exc.response.status_code == 409 else 502) from exc
        try:
            body = response.json()
        except ValueError as exc:
            raise ChassisError("底盘返回了无效 JSON", "INVALID_CHASSIS_RESPONSE") from exc
        if not isinstance(body, dict):
            raise ChassisError("底盘返回格式不正确", "INVALID_CHASSIS_RESPONSE")
        return body

    async def start(self, payload: dict) -> dict:
        return await self._request("POST", "/api/navigation/tasks", payload)

    async def task(self, task_id: str) -> dict:
        return await self._request("GET", f"/api/navigation/tasks/{task_id}")

    async def cancel(self, task_id: str) -> dict:
        return await self._request("POST", f"/api/navigation/tasks/{task_id}/cancel")

    async def emergency_stop(self) -> dict:
        return await self._request("POST", "/api/navigation/emergency-stop")

    async def health(self) -> dict:
        return await self._request("GET", "/api/health")

