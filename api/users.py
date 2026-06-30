"""用户模块路由。

关键点：路由写的是「相对路径」——空串 "" 表示模块根，"/{user_id}" 表示模块下的子路径。
真正的 URL 前缀（/users）由主应用在 include_router 时决定，
所以这个 router 可以被灵活挂载到任意前缀下。
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter()


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    age: int = Field(..., ge=0, le=150)


# 内存存储 + 自增 id（演示用，真实项目换成数据库）
users: list[dict] = []
next_id = 1


@router.get("", summary="获取用户列表")
async def list_users():
    return users


@router.post("", status_code=status.HTTP_201_CREATED, summary="创建用户")
async def create_user(user: UserCreate):
    global next_id
    users.append({"id": next_id, **user.model_dump()})
    next_id += 1
    return users[-1]


@router.get("/{user_id}", summary="获取单个用户")
async def get_user(user_id: int):
    for u in users:
        if u["id"] == user_id:
            return u
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"id={user_id} 的用户不存在")
