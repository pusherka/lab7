from collections.abc import Callable

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from storage_service.domain.service import ItemService


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=100, pattern=r"^[ -~]+$")


class ItemOut(BaseModel):
    id: int
    name: str


def build_router(service: ItemService, database_healthy: Callable[[], bool]) -> APIRouter:
    router = APIRouter()

    @router.get("/live")
    def live() -> dict[str, str]:
        return {"status": "ok"}

    @router.get("/health")
    def health() -> dict[str, str]:
        if not database_healthy():
            raise HTTPException(503, detail="database unavailable")
        return {"status": "ok"}

    @router.post("/items", response_model=ItemOut, status_code=201)
    def create_item(item: ItemIn) -> ItemOut:
        try:
            created = service.create(item.name)
        except ValueError as exc:
            raise HTTPException(422, detail=str(exc)) from exc
        return ItemOut(id=created.id, name=created.name)

    @router.get("/items/{item_id}", response_model=ItemOut)
    def get_item(item_id: int) -> ItemOut:
        try:
            item = service.get(item_id)
        except ValueError as exc:
            raise HTTPException(422, detail=str(exc)) from exc
        if item is None:
            raise HTTPException(404, detail="item not found")
        return ItemOut(id=item.id, name=item.name)

    return router
