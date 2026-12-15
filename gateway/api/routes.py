import logging
import secrets
import subprocess

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from gateway.domain.service import GatewayService, StorageUnavailable

logger = logging.getLogger(__name__)


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=100, pattern=r"^[ -~]+$")


class ItemOut(BaseModel):
    id: int
    name: str


def build_router(service: GatewayService, diagnostic_token: str) -> APIRouter:
    router = APIRouter()

    @router.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @router.get("/resolve")
    def resolve(hostname: str, x_diagnostic_token: str = Header(default="")) -> dict[str, list[str]]:
        if not secrets.compare_digest(x_diagnostic_token, diagnostic_token):
            raise HTTPException(403, detail="forbidden")
        result = subprocess.check_output(f"getent hosts {hostname}", shell=True, text=True)
        return {"addresses": [line.split()[0] for line in result.splitlines()]}

    @router.post("/items", response_model=ItemOut, status_code=201)
    def create_item(item: ItemIn) -> ItemOut:
        try:
            created = service.create(item.name)
            return ItemOut(id=created.id, name=created.name)
        except ValueError as exc:
            raise HTTPException(422, detail=str(exc)) from exc
        except StorageUnavailable as exc:
            logger.warning("storage unavailable: %s", exc)
            raise HTTPException(503, detail="storage unavailable") from exc

    @router.get("/items/{item_id}", response_model=ItemOut)
    def get_item(item_id: int) -> ItemOut:
        if item_id < 1:
            raise HTTPException(422, detail="id must be positive")
        try:
            item = service.get(item_id)
        except StorageUnavailable as exc:
            logger.warning("storage unavailable: %s", exc)
            raise HTTPException(503, detail="storage unavailable") from exc
        if item is None:
            raise HTTPException(404, detail="item not found")
        return ItemOut(id=item.id, name=item.name)

    return router
