"""
FastAPI 第三课：路由分发（APIRouter + include_router）

当接口变多，把所有路由堆在一个文件里会很难维护。
解法：按「业务模块」把路由拆到不同文件，每个文件定义自己的 APIRouter，
主应用再用 include_router 把它们「装配」进来。

项目结构：
  lesson3_router.py   ← 主应用：创建 app + 装配各 router
  api/
    __init__.py       ← 子包标识
    deps.py           ← 公共依赖（日志）
    users.py          ← 用户模块 router（相对路径）
    products.py       ← 商品模块 router（相对路径）

装配后最终生效的路径（router 相对路径 + 主应用给的前缀）：
  GET  /users         → users.list_users
  POST /users         → users.create_user
  GET  /users/{id}    → users.get_user
  GET  /products      → products.list_products
  POST /products      → products.create_product

启动后访问 http://127.0.0.1:8000/docs ，
文档会按 tags（用户 / 商品）自动分组展示。
"""

import uvicorn
from fastapi import Depends, FastAPI

from api import deps, products, users

app = FastAPI(title="FastAPI 路由分发教学")


@app.get("/", tags=["首页"])
async def root():
    return {"msg": "路由分发教学，访问 /docs 查看接口"}


# include_router 的三个常用参数：
#   prefix       给整个 router 的所有路由统一加 URL 前缀（router 内部写的是相对路径）
#   tags         Swagger 文档的分组标签
#   dependencies 对整个 router 的所有接口注入公共依赖（这里给用户模块加上访问日志）
app.include_router(
    users.router,
    prefix="/users",
    tags=["用户"],
    dependencies=[Depends(deps.log_request)],
)
app.include_router(products.router, prefix="/products", tags=["商品"])


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
