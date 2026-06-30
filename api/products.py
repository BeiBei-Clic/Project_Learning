"""商品模块路由：第二个业务模块，用来演示「多模块分发」。

和 users.py 结构完全一样，只是业务不同——
说明每新增一个业务模块，照着这个套路再加一个文件即可，互不影响。
"""

from fastapi import APIRouter, status
from pydantic import BaseModel, Field

router = APIRouter()


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)


products: list[dict] = []
next_id = 1


@router.get("", summary="获取商品列表")
async def list_products():
    return products


@router.post("", status_code=status.HTTP_201_CREATED, summary="创建商品")
async def create_product(product: ProductCreate):
    global next_id
    products.append({"id": next_id, **product.model_dump()})
    next_id += 1
    return products[-1]
