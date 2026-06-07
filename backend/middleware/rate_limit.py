"""
限流中间件 - 基于IP的请求频率限制（低内存实现）
"""
import time
from collections import defaultdict
from fastapi import Request, HTTPException


class RateLimitMiddleware:
    """简单的内存限流器（2GB服务器友好）

    默认：每个IP每分钟最多60次请求
    """

    def __init__(self, max_requests: int = 60, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict[str, list[float]] = defaultdict(list)

    def _cleanup(self):
        """清理过期记录，控制内存占用"""
        now = time.time()
        for ip in list(self.requests.keys()):
            self.requests[ip] = [
                t for t in self.requests[ip]
                if now - t < self.window_seconds
            ]
            if not self.requests[ip]:
                del self.requests[ip]

    async def __call__(self, request: Request, call_next):
        # 跳过静态文件和文档
        path = request.url.path
        if path.startswith("/assets") or path.startswith("/favicon"):
            return await call_next(request)

        # 获取客户端IP
        forwarded = request.headers.get("X-Forwarded-For")
        ip = forwarded.split(",")[0].strip() if forwarded else request.client.host

        now = time.time()
        # 清理此IP的过期记录
        self.requests[ip] = [
            t for t in self.requests[ip]
            if now - t < self.window_seconds
        ]

        if len(self.requests[ip]) >= self.max_requests:
            raise HTTPException(
                status_code=429,
                detail="请求过于频繁，请稍后再试"
            )

        self.requests[ip].append(now)

        # 定期清理全局记录（控制内存）
        total_records = sum(len(v) for v in self.requests.values())
        if total_records > 1000:
            self._cleanup()

        return await call_next(request)
