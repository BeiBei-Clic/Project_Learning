"""
FastAPI 第二课：增删改查（CRUD）完整教学案例

本课演示如何用 FastAPI 实现一组标准的 REST 接口，覆盖：
  - Create  创建  POST   /users
  - Read    查询  GET    /users          （列表）
                       GET    /users/{id}     （单个）
  - Update  更新  PUT    /users/{id}     （整体替换）
                       PATCH  /users/{id}     （部分更新）
  - Delete  删除  DELETE /users/{id}

为聚焦于接口本身，数据存放在内存列表中，不引入数据库。
启动后在浏览器打开 http://127.0.0.1:8000/docs 即可看到自动生成的交互式文档，
可以直接在页面上点击「Try it out」测试每一个接口。

运行方式：python lesson2_crud.py
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
import uvicorn

app = FastAPI(title="FastAPI CRUD 教学")


# ----------------------------------------------------------------------
# 1. 定义数据模型（Pydantic）
# BaseModel 用来声明请求体 / 响应的结构和校验规则。
# 分别为「创建」「更新」「返回」三种场景建模，是 FastAPI 推荐的清晰写法。

class UserCreate(BaseModel):
    """创建用户时客户端提交的请求体。"""
    name: str = Field(..., min_length=1, max_length=50, description="用户名")
    age: int = Field(..., ge=0, le=150, description="年龄")
    email: str = Field(..., description="邮箱")


class UserUpdate(BaseModel):
    """更新用户时的请求体，所有字段都允许缺省（用于 PATCH 部分更新）。"""
    name: str | None = Field(default=None, min_length=1, max_length=50)
    age: int | None = Field(default=None, ge=0, le=150)
    email: str | None = None


class UserOut(BaseModel):
    """返回给客户端的用户数据，比 UserCreate 多一个 id。"""
    id: int
    name: str
    age: int
    email: str


# ----------------------------------------------------------------------
# 2. 内存存储
# 用一个列表模拟数据库表，用一个自增计数器模拟主键。
# 真实项目中把这里的读写换成 SQLAlchemy / 数据库调用即可。

users: list[dict] = []
next_id: int = 1


def _find(user_id: int) -> dict:
    """根据 id 查找记录；找不到就直接抛出 404 错误。"""
    for u in users:
        if u["id"] == user_id:
            return u
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"id={user_id} 的用户不存在")


# ----------------------------------------------------------------------
# 3. Create：创建用户
# status_code=201 是 REST 创建资源后应返回的状态码。
# response_model=UserOut 让 FastAPI 按该模型校验并过滤返回值。
@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserOut)
async def create_user(user: UserCreate):
    global next_id
    record = {"id": next_id, **user.model_dump()}
    users.append(record)
    next_id += 1
    return record


# ----------------------------------------------------------------------
# 4. Read：查询全部用户
@app.get("/users", response_model=list[UserOut])
async def list_users():
    return users


# 5. Read：按 id 查询单个用户
# {user_id} 是路径参数，声明为 int 后 FastAPI 会自动校验，非数字直接报 422。
@app.get("/users/{user_id}", response_model=UserOut)
async def get_user(user_id: int):
    return _find(user_id)


# ----------------------------------------------------------------------
# 6. Update：整体替换（PUT），要求提交完整的新对象
@app.put("/users/{user_id}", response_model=UserOut)
async def replace_user(user_id: int, user: UserCreate):
    record = _find(user_id)
    record.update(user.model_dump())
    return record


# 7. Update：部分更新（PATCH），只改客户端传过来的字段
@app.patch("/users/{user_id}", response_model=UserOut)
async def update_user(user_id: int, user: UserUpdate):
    record = _find(user_id)
    # exclude_unset=True 表示「只取客户端真正提交过的字段」，
    # 未提交的字段保持原值不变，这正是 PATCH 的语义。
    record.update(user.model_dump(exclude_unset=True))
    return record


# ----------------------------------------------------------------------
# 8. Delete：删除用户
# 204 表示成功且无内容返回，因此函数不需要 return。
@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    record = _find(user_id)
    users.remove(record)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
