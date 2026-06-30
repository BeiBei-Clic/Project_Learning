"""公共依赖：被多个 router / 接口共享的逻辑（鉴权、日志等）写在这里。

依赖（Depends）是 FastAPI 复用逻辑的核心机制：一处定义，处处注入。
下面的 log_request 会被主应用在 include_router 时挂到整个用户模块上。
"""

from fastapi import Request


def log_request(request: Request):
    """打印每次请求的方法和路径，演示「公共依赖」的复用。"""
    print(f"[访问] {request.method} {request.url.path}")
